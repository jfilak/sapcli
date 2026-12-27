"""ABAP CLI commands"""

import sys

import sap.cli.core
import sap.cli.helpers
import sap.cli.object
import sap.adt.feeds
import sap.adt.shortdumps
import sap.adt.system
import sap.adt.textsearch
import sap.adt.uri
import sap.errors
import sap.platform.abap.run


# The runtime dumps feed is handled by a dedicated command with richer columns.
_DUMPS_FEED_URL = '/sap/bc/adt/runtime/dumps'


def _print_feed_entries(console, entries):
    """Prints ATOM feed entries as a Title/Id table."""

    columns = (
        sap.cli.helpers.TableWriter.Columns()
        ('title', 'Title', formatter=lambda x: x.replace('\n', ' '))
        ('id', 'Id')
        .done()
    )

    sap.cli.helpers.TableWriter(entries, columns).printout(console)


class FeedsCommandGroup(sap.cli.core.CommandGroup):
    """Commands for ADT feeds"""

    def __init__(self):
        super().__init__('feeds', description='ADT feeds')


class ShortDumpsCommandGroup(sap.cli.core.CommandGroup):
    """Commands for ABAP runtime short dumps"""

    def __init__(self):
        super().__init__('shortdumps', description='ABAP runtime errors (short dumps)')


class CommandGroup(sap.cli.core.CommandGroup):
    """Commands for ABAP"""

    def __init__(self):
        super().__init__('abap',
                         description='Run ABAP code, find objects, search in sources, and print system information,'
                                     ' feeds, and short dumps')
        self.short_dumps_grp = ShortDumpsCommandGroup()
        self.feeds_grp = FeedsCommandGroup()

    def install_parser(self, arg_parser):
        activation_group = super().install_parser(arg_parser)

        self.install_sub_group(activation_group, self.feeds_grp)

        self.install_sub_group(activation_group, self.short_dumps_grp)


def _parse_definitions(define_args):
    """Turns a list of NAME=VALUE strings into a {NAME: VALUE} dict.

    The value may contain '=' (only the first one separates name and value).
    The name must follow the preprocessor token name grammar, otherwise the
    definition could never match a token.
    """

    definitions = {}

    for item in define_args:
        name, separator, value = item.partition('=')
        if not separator or not sap.platform.abap.run.TOKEN_NAME_RE.fullmatch(name):
            raise sap.errors.SAPCliError(f'Invalid --define value (expected NAME=VALUE): {item}')

        definitions[name] = value

    return definitions


@CommandGroup.argument('-D', '--define', type=str, action='append', metavar='NAME=VALUE',
                       help='Replace {{NAME}} tokens in the source with VALUE (repeatable)')
@CommandGroup.argument('--package', type=str, default=sap.platform.abap.run.DEFAULT_PACKAGE,
                       help=f'Package of the temporary class (default: {sap.platform.abap.run.DEFAULT_PACKAGE})')
@CommandGroup.argument('--prefix', type=str, default=sap.platform.abap.run.DEFAULT_PREFIX,
                       help=f'Prefix of the temporary class name (default: {sap.platform.abap.run.DEFAULT_PREFIX})')
@CommandGroup.argument('source', type=str, help='Path to a file with ABAP statements or - for stdin')
@CommandGroup.examples('echo "out->write( |Jakub is { sy-uname }| )." | sapcli abap run -',
                       'sapcli abap run victorious.abap --define WHO=Jakub')
@CommandGroup.command()
def run(connection, args):
    """Runs ABAP statements from a file or stdin and prints out what they write to the object out

       The statements are put into the method IF_OO_ADT_CLASSRUN~MAIN of a
       temporary class which is deleted after the run.
    """

    console = args.console_factory()

    if args.source == '-':
        user_code = sys.stdin.read()
    else:
        with open(args.source, 'r', encoding='utf-8') as source_file:
            user_code = source_file.read()

    user_code = sap.platform.abap.run.preprocess(user_code, _parse_definitions(args.define or []))

    result = sap.platform.abap.run.execute_abap(
        connection,
        user_code,
        prefix=args.prefix,
        package=args.package
    )

    console.printout(result)


@CommandGroup.argument('--key', type=str, default=None, help='Print only the value for the given key')
@CommandGroup.command()
def systeminfo(connection, args):
    """Prints out system information: system ID, client, user, release, etc."""

    console = args.console_factory()

    info = sap.adt.system.get_information(connection)

    if args.key:
        value = info.get(args.key)
        if value is not None:
            console.printout(value)
    else:
        for entry in info:
            console.printout(f'{entry.identity}: {entry.title}')


@CommandGroup.command()
def find(connection, args):
    """Find ABAP objects of all types by name

       To search only for objects of a single type, run the command find of its
       command group, e.g. sapcli class find. To search in sources, run
       sapcli abap textsearch.
    """

    return sap.cli.object.find_objects(connection, args)


sap.cli.object.declare_find_arguments(CommandGroup.get_command_declaration(find))


@CommandGroup.argument('--max-results', type=int, default=50,
                       help='Maximum number of sources (e.g. class methods) with the text, not lines (default: 50)')
@CommandGroup.argument('--responsible', type=str, action='append', metavar='USER',
                       help='Search only in objects of this responsible user (repeatable)')
@CommandGroup.argument('--name', type=str, action='append',
                       help='Search only in the object of this name, without wildcards (repeatable)')
@CommandGroup.argument('--type', type=str, action='append',
                       help='Search only in objects of this type, e.g. CLAS, INTF, PROG, FUGR, FUNC, DDLS, or MSAG'
                            ' (repeatable)')
@CommandGroup.argument('--package', type=str, action='append',
                       help='Search only in this package and its subpackages (repeatable)')
@CommandGroup.argument('text', type=str,
                       help='Whole words, wildcards * and ? are supported; for an exact phrase, add double quotes'
                            ' protected from the shell; case-insensitive')
@CommandGroup.examples('sapcli abap textsearch cl_abap_typedescr --package \'$AWESOME_SAPCLI\'',
                       'sapcli abap textsearch \'"select single"\' --type CLAS --type PROG')
@CommandGroup.command()
def textsearch(connection, args):
    """Search for a text in ABAP sources, text elements, messages, CDS views, etc.

       The full-text index must be active in the system, which is not the
       default. The documentation of this command describes how to activate it.
    """

    console = args.console_factory()

    if not args.text.strip():
        raise sap.errors.SAPCliError('No text to search for provided')

    if args.max_results <= 0:
        raise sap.errors.SAPCliError(f'Maximum number of results must be positive, got: {args.max_results}')

    for name in args.name or []:
        # ADT would silently find nothing
        if '*' in name or '?' in name:
            raise sap.errors.SAPCliError(f'Object names must not contain wildcards, got: {name}')

    result = sap.adt.textsearch.text_search(
        connection,
        args.text,
        packages=args.package,
        object_types=args.type,
        object_names=args.name,
        responsibles=args.responsible,
        max_results=args.max_results
    )

    for hit in result.hits:
        location = sap.adt.uri.format_source_name(hit.uri)
        if hit.line is not None:
            location = f'{location}:{hit.line}'

        console.printout(f'{location}: {hit.text}')

    if result.has_more:
        console.printerr('More results exist: use filters or increase --max-results')


@FeedsCommandGroup.command('list')
def feeds_list(connection, args):
    """List the ADT feeds available on the system"""

    console = args.console_factory()

    _print_feed_entries(console, sap.adt.feeds.list_feeds(connection))


@FeedsCommandGroup.argument('id', type=str, help='ADT Feed URL')
@FeedsCommandGroup.command('read')
def feeds_read(connection, args):
    """Read a single ADT feed by its URL"""

    console = args.console_factory()

    feed_url = args.id.strip()
    if not feed_url:
        raise sap.errors.SAPCliError('No feed URL provided')

    if feed_url == _DUMPS_FEED_URL:
        # The runtime dumps feed is a special case with its own richer command
        dump_list(connection, args)
        return

    _print_feed_entries(console, sap.adt.feeds.read_feed(connection, feed_url))


@ShortDumpsCommandGroup.command('list')
def dump_list(connection, args):
    """List ABAP runtime short dumps"""

    console = args.console_factory()

    entries = sap.adt.shortdumps.list_dumps(connection)

    columns = (
        sap.cli.helpers.TableWriter.Columns()
        ('author', 'Author', default='')
        ('title', 'Title', formatter=lambda x: x.replace('\n', ' '))
        ('updated', 'Updated')
        ('id', 'Id', formatter=lambda x: x.split('/')[-1])
        .done()
    )

    sap.cli.helpers.TableWriter(entries, columns).printout(console)


@ShortDumpsCommandGroup.argument('id', type=str, help='Dump ID')
@ShortDumpsCommandGroup.command('show')
def dump_show(connection, args):
    """Show a formatted ABAP runtime short dump by its ID"""

    console = args.console_factory()

    console.printout(sap.adt.shortdumps.read_dump(connection, args.id))
