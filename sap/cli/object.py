"""ADT Object CLI templates"""

import sys
import os
import shlex
import subprocess
import tempfile
import collections

import sap.cli.core
from sap.cli.core import InvalidCommandLineError
import sap.errors

import sap.adt
import sap.adt.checks
import sap.adt.errors
import sap.adt.objectproperties
import sap.adt.search
import sap.adt.textelements
import sap.adt.wb
import sap.adt.whereused
import sap.cli.elementinfo
import sap.cli.helpers
import sap.cli.wb
from sap.config import config_get
from sap.http.errors import HTTPRequestError


# ADT quick search returns descriptions only if it gets the type without the
# subtype, e.g. CLAS. These types must be searched including the subtype because
# they share the type, and so the maximum number of results, with other objects.
FIND_BY_SUBTYPE = ('FUGR/FF', 'PROG/I', 'PROG/P', 'TABL/DS', 'TABL/DT')

_NAME_INDEX = 0
_SUFFIX_INDEX = 1


def object_name_from_source_file(filesystem_path):
    """Splits the given file system path into object name and suffix.

       It is expected that the object name makes the file name prefix up to
       the first dot.

       Example:
         ./src/object.abap
                      ^^^^--- suffix (the 2nd return value)
               ^^^^^^-------- object name (the 1st return value)
    """

    basename = os.path.basename(filesystem_path)
    parts = basename.split('.', 1)

    if len(parts) <= 1 or not parts[_NAME_INDEX] or not parts[_SUFFIX_INDEX]:
        raise InvalidCommandLineError(f'"{basename}" does not match the pattern NAME.SUFFIX')

    return parts


def edit_text_in_editor(content, suffix='.abap'):
    """Writes content to a temporary file, opens it in the user's editor,
       and returns the (possibly modified) content after the editor exits.

       The editor is selected from the environment variables in the order
       SAPCLI_EDITOR, EDITOR, VISUAL and falls back to 'vi'.
    """

    editor = (os.environ.get('SAPCLI_EDITOR')
              or os.environ.get('EDITOR')
              or os.environ.get('VISUAL')
              or 'vi')

    handle, path = tempfile.mkstemp(suffix=suffix)
    try:
        with os.fdopen(handle, 'w', encoding='utf8') as tmp:
            tmp.write(content)

        try:
            result = subprocess.run(shlex.split(editor) + [path], check=False)
        except (ValueError, OSError) as ex:
            raise sap.errors.SAPCliError(
                f'Failed to launch the editor "{editor}": {ex}') from ex

        if result.returncode != 0:
            raise sap.errors.SAPCliError(
                f'The editor "{editor}" exited with non-zero status {result.returncode}')

        with open(path, 'r', encoding='utf8') as tmp:
            return tmp.read()
    finally:
        os.unlink(path)


def write_args_to_objects(command, connection, args, metadata=None):
    """Converts parameters of the action 'write object' into a iteration of
       objects with the text lines content
    """

    name = args.name
    text_lines = None

    if name == '-':
        for filepath in args.source:
            if filepath == '-':
                raise InvalidCommandLineError('Source file cannot be - when Object name is - too')

            obj = command.instance_from_file_path(connection, filepath, args, metadata=metadata)

            with open(filepath, 'r', encoding='utf8') as filesrc:
                text_lines = filesrc.readlines()

            yield (obj, text_lines)

    elif len(args.source) == 1:
        if args.source[0] == '-':
            text_lines = sys.stdin.readlines()
        else:
            with open(args.source[0], 'r', encoding='utf8') as filesrc:
                text_lines = filesrc.readlines()

        yield (command.instance(connection, args.name, args, metadata=metadata), text_lines)

    else:
        raise InvalidCommandLineError('Source file can be a list only when Object name is -')


def printout_activation_stats(console, stats):
    """Prints out activation statistics"""

    console.printout('Warnings:', stats.warnings)
    console.printout('Errors:', stats.errors)


def printout_adt_object(console, prefix, obj):
    """Prints out ADT object in identifiable way"""

    console.printout(f'{prefix}{obj.objtype.code} {obj.name}')


def activate_object_list(activator, object_enumerable, count, console):
    """Starts object activation and handles results"""

    try:
        stats = activator.activate_sequentially(object_enumerable, count)
    except sap.cli.wb.StopObjectActivation as ex:
        console.printout('Activation has stopped')

        printout_activation_stats(console, ex.stats)

        if ex.stats.active_objects:
            console.printout('Active objects:')
            for obj in ex.stats.active_objects:
                printout_adt_object(console, '  ', obj)

        return 1

    console.printout('Activation has finished')
    printout_activation_stats(console, stats)

    if stats.inactive_objects:
        console.printout('Inactive objects:')
        for obj in stats.inactive_objects:
            printout_adt_object(console, '  ', obj)

        return 1

    return 1 if stats.errors > 0 else 0


def print_object_list(console, items, long_format):
    """Prints out the items which are tuples (type, name, description)

       The long format prints all the values aligned to columns, but items
       without type are always printed as the name only.
    """

    typed_items = [item for item in items if item[0] is not None]
    type_width = max((len(typ) for typ, _, _ in typed_items), default=0)
    name_width = max((len(name) for _, name, _ in typed_items), default=0)

    for typ, name, description in items:
        if long_format and typ is not None:
            console.printout(f'{typ:<{type_width}}  {name:<{name_width}}  {description}')
        else:
            console.printout(name)


def declare_find_arguments(find_cmd):
    """Declares the arguments of the commands find used by the function find_objects"""

    find_cmd.append_argument('pattern', type=str,
                             help='Object name pattern: * matches any text and ? a single character; '
                                  '* is always added to the end')
    find_cmd.append_argument('--max-results', type=int, default=51, help='Maximum number of results')


def find_objects(connection, args, object_type=None):
    """Prints out ABAP objects found by name; objects of all types are searched
       if the ADT type code (e.g. CLAS/OC) is not given.
    """

    console = args.console_factory()

    pattern = args.pattern.strip()
    if not pattern:
        raise sap.errors.SAPCliError('No search pattern provided')

    if args.max_results <= 0:
        raise sap.errors.SAPCliError(f'Maximum number of results must be positive, got: {args.max_results}')

    if not pattern.endswith('*'):
        pattern = pattern + '*'

    by_subtype = object_type in FIND_BY_SUBTYPE
    search_type = object_type
    if object_type is not None and not by_subtype:
        search_type = object_type.split('/')[0]

    search = sap.adt.search.ADTSearch(connection)
    references = search.quick_search(pattern, max_results=args.max_results, object_type=search_type).references

    if object_type is not None:
        # Drop other subtypes, e.g. ENHO/XHH if ENHO/XHB is searched
        references = [reference for reference in references if reference.typ == object_type]

    columns = (
        sap.cli.helpers.TableWriter.Columns()
        ('typ', 'Object type')
        ('name', 'Name')
        ('description', 'Description', formatter=lambda description: description or '')
        .done()
    )

    # An empty column would look like objects without description
    visible_columns = ['typ', 'name'] if by_subtype else None

    sap.cli.helpers.TableWriter(references, columns, visible_columns=visible_columns).printout(console)

    return 0


def _fetch_object_properties(connection, obj, console):
    """Returns ADT Object Properties or None if the system does not provide them"""

    try:
        return sap.adt.objectproperties.fetch_object_properties(connection, obj.full_adt_uri)
    except sap.adt.errors.ExceptionResourceNotFound:
        # Older systems do not have the resource - handled below by the warning
        pass
    except HTTPRequestError as ex:
        # The same case but without the ADT exception in the response body
        if ex.status_code != 404:
            raise

    console.printerr(f'warning: ADT Object Properties are not available for {obj.name}, '
                     'printing only the object metadata')
    return None


def _format_component(properties, facet):
    """Formats the most specific component of the given facet"""

    components = properties.get_facet(facet)
    if not components:
        return None

    component = components[-1]
    return f'{component.name} ({component.text})' if component.text else component.name


def _format_change(timestamp, user):
    """Formats ADT timestamp and user; ADT uses midnight if it knows only the date"""

    if not timestamp:
        return None

    when = timestamp.removesuffix('T00:00:00Z').removesuffix('Z').replace('T', ' ')
    return f'{when} by {user}' if user else when


def _build_object_properties(obj, properties):
    """Returns pairs (label, value) for the given fetched object and its ADT
       Object Properties which can be None
    """

    package = obj.coredata.package_reference.name
    app_component = None
    software_component = None
    language_version = obj.abap_language_version
    api_state = None

    if properties is not None:
        app_component = _format_component(properties, sap.adt.objectproperties.FACET_APPLICATION_COMPONENT)
        software_component = _format_component(properties, sap.adt.objectproperties.FACET_SOFTWARE_COMPONENT)

        for prop in properties.get_facet(sap.adt.objectproperties.FACET_ABAP_LANGUAGE_VERSION):
            language_version = prop.display_name

        # The state of the parent object (e.g. Function Group) says nothing
        # about the state of its parts (e.g. Function Module) which can have
        # the same name as the parent.
        is_function_group_part = isinstance(obj, (sap.adt.FunctionModule, sap.adt.FunctionInclude))
        if properties.object.name == obj.name and not is_function_group_part:
            states = properties.get_facet(sap.adt.objectproperties.FACET_API_STATE)
            # ADT can return the same state several times
            api_state = ', '.join(dict.fromkeys(state.name for state in states))

    return [
        ('Name', obj.name),
        ('Type', obj.objtype.code),
        ('Description', obj.description),
        ('Version', obj.active),
        # Packages reference themselves
        ('Package', None if isinstance(obj, sap.adt.Package) and package == obj.name else package),
        ('Application Component', app_component),
        ('Software Component', software_component),
        ('Responsible', obj.coredata.responsible),
        ('Created', _format_change(obj.created_at, obj.created_by)),
        ('Changed', _format_change(obj.changed_at, obj.changed_by)),
        ('Original Language', obj.coredata.master_language),
        ('ABAP Language Version', language_version),
        ('API State', api_state),
    ]


def print_object_properties(connection, obj, console, get_type_properties=None):
    """Fetches the given object and prints out its properties which have a value.

       The callable get_type_properties takes the fetched object and returns
       pairs (label, value) specific for the object type.
    """

    try:
        obj.fetch()
    except sap.adt.errors.ExceptionResourceNotFound:
        console.printerr(f'{obj} not found')
        return sap.cli.core.EXIT_CODE_NOT_FOUND
    except HTTPRequestError as ex:
        # The same case but without the ADT exception in the response body
        if ex.status_code != 404:
            raise

        console.printerr(f'{obj} not found')
        return sap.cli.core.EXIT_CODE_NOT_FOUND

    rows = _build_object_properties(obj, _fetch_object_properties(connection, obj, console))
    if get_type_properties is not None:
        rows.extend(get_type_properties(obj))

    rows = [(label, value) for label, value in rows if value]
    # The common labels fit in 21 characters, only longer type specific labels widen the column
    width = max([21, *(len(label) for label, _ in rows)])

    for label, value in rows:
        console.printout(f'{label:<{width}} : {value}')

    return sap.cli.core.EXIT_CODE_OK


# pylint: disable=too-many-public-methods
class CommandGroupObjectTemplate(sap.cli.core.CommandGroup):
    """Template Class converting command line parameters to ADT Object methods
       calls.
    """

    # Descendants can override it to name the object type
    name_help = 'ABAP object name'

    # Descendants set it to the ADT object type code (e.g. CLAS/OC) to get
    # the command find
    object_type = None

    # Descendants with the attribute object_type supported by ADT Element Info
    # set it to True to get the command describe
    has_describe = False

    def instance(self, connection, name, args, metadata=None):
        """Returns new instance of the ADT Object proxy class"""

        raise NotImplementedError()

    def instance_from_file_path(self, connection, filepath, args, metadata=None):
        """Returns new instance of the ADT Object proxy class
           where the object name should be deduced from
           the given file path.
        """

        name, _ = object_name_from_source_file(filepath)
        return self.instance(connection, name, args, metadata=metadata)

    def build_new_metadata(self, connection, args):
        """Creates an instance of the ADT Object Metadata class for a new object"""

        raise NotImplementedError()

    def define_create(self, commands):
        """Declares the Create command with its parameters and returns
           the definition.

           Notice, that this command does not declare the parameter package
           which should be create by descendants if necessary.
        """

        create_cmd = commands.add_command(self.create_object, name='create')
        create_cmd.append_argument('name', help=self.name_help)
        create_cmd.append_argument('description', help='Short description of the new object')
        create_cmd.declare_corrnr()

        return create_cmd

    def define_read(self, commands):
        """Declares the Read command with its parameters and returns
           the definition
        """

        read_cmd = commands.add_command(self.read_object_text, name='read')
        read_cmd.append_argument('name', help=self.name_help)

        return read_cmd

    def define_write(self, commands):
        """Declares the Write command with its parameters and returns
           the definition.
        """

        write_cmd = commands.add_command(self.write_object_text, name='write')
        write_cmd.append_argument('name',
                                  help=f'{self.name_help} or - for getting it from the source file name')
        write_cmd.append_argument('source', nargs='+',
                                  help='a path or - for reading stdin; multiple allowed only when name is -')
        write_cmd.append_argument('-a', '--activate', action='store_true',
                                  default=False, help='activate after write')
        write_cmd.append_argument('--ignore-errors', action='store_true',
                                  default=False, help='Do not stop activation in case of errors')
        write_cmd.append_argument('--warning-errors', action='store_true',
                                  default=False, help='Treat Activation warnings as errors')
        write_cmd.append_argument('--check', dest='check', action='store_true', default=None,
                                  help='Run abapCheckRun before writing source code'
                                       ' (overrides SAPCLI_CHECK_BEFORE_SAVE)')
        write_cmd.append_argument('--no-check', dest='check', action='store_false',
                                  help='Skip abapCheckRun before writing source code'
                                       ' (overrides SAPCLI_CHECK_BEFORE_SAVE)')
        write_cmd.declare_corrnr()

        return write_cmd

    def define_activate(self, commands):
        """Declares the Activate command with its parameters and returns the
           definition.

           Notice that it allows multiple names on input.
        """

        activate_cmd = commands.add_command(self.activate_objects, name='activate')
        activate_cmd.append_argument('name', nargs='+', help=self.name_help)
        activate_cmd.append_argument('--ignore-errors', action='store_true',
                                     default=False, help='Do not stop activation in case of errors')
        activate_cmd.append_argument('--warning-errors', action='store_true',
                                     default=False, help='Treat Activation warnings as errors')

        return activate_cmd

    def define_delete(self, commands):
        """Declares the Delete command with its parameters and returns
           the definition.
        """

        delete_cmd = commands.add_command(self.delete_object, name='delete')
        delete_cmd.append_argument('name', nargs='+', help=self.name_help)
        delete_cmd.declare_corrnr()

        return delete_cmd

    def define_whereused(self, commands):
        """Declares the Where-Used command with its parameters and returns
           the definition.
        """

        whereused_cmd = commands.add_command(self.whereused_object, name='whereused')
        whereused_cmd.append_argument('name', help=self.name_help)
        whereused_cmd.append_argument('--line', type=int, default=None,
                                      help='Line number for position-based where-used (requires --column;'
                                           ' only valid for source-backed objects such as classes, includes, programs)')
        whereused_cmd.append_argument('--column', type=int, default=None,
                                      help='Column number for position-based where-used (requires --line)')

        return whereused_cmd

    def define_edit(self, commands):
        """Declares the Edit command with its parameters and returns
           the definition.
        """

        edit_cmd = commands.add_command(self.edit_object, name='edit')
        edit_cmd.append_argument('name', help=self.name_help)
        edit_cmd.append_argument('-a', '--activate', action='store_true',
                                 default=False, help='activate after edit; nothing is activated if there are no changes')
        edit_cmd.append_argument('--ignore-errors', action='store_true',
                                 default=False, help='Do not stop activation in case of errors')
        edit_cmd.append_argument('--warning-errors', action='store_true',
                                 default=False, help='Treat Activation warnings as errors')
        edit_cmd.append_argument('--check', dest='check', action='store_true', default=None,
                                 help='Run abapCheckRun before writing source code'
                                      ' (overrides SAPCLI_CHECK_BEFORE_SAVE)')
        edit_cmd.append_argument('--no-check', dest='check', action='store_false',
                                 help='Skip abapCheckRun before writing source code'
                                      ' (overrides SAPCLI_CHECK_BEFORE_SAVE)')
        edit_cmd.declare_corrnr()

        return edit_cmd

    def define_properties(self, commands):
        """Declares the Properties command with its parameters and returns
           the definition.
        """

        properties_cmd = commands.add_command(self.print_properties, name='properties')
        properties_cmd.append_argument('name', help=self.name_help)
        return properties_cmd

    def define_find(self, commands):
        """Declares the Find command with its parameters and returns
           the definition.
        """

        find_cmd = commands.add_command(self.find_objects, name='find')
        declare_find_arguments(find_cmd)
        find_cmd.append_examples(f'sapcli {self.name} find "*AWESOME*"')

        return find_cmd

    def define_describe(self, commands):
        """Declares the Describe command with its parameters and returns
           the definition.
        """

        describe_cmd = commands.add_command(self.describe_object, name='describe')
        describe_cmd.append_argument('name', help=self.name_help)
        describe_cmd.append_argument('-o', '--output', choices=sap.cli.elementinfo.OUTPUT_FORMATS, default='human',
                                     help='Output format (default: human)')

        return describe_cmd

    @staticmethod
    def declare_describe_resolve_types(describe_cmd):
        """Declares the argument of the Describe command for objects with parameters"""

        describe_cmd.append_argument('--resolve-types', action='store_true', default=False,
                                     help='Print also the technical types of ABAP Dictionary types')

    def define(self):
        """Defines the commands Create, Read, Write, Activate, and Delete
           and returns the command list
        """

        cls = self.__class__

        if hasattr(cls, '_instance'):
            return None

        # pylint: disable=protected-access
        cls._instance = self

        commands = cls.get_commands()

        self.define_create(commands)
        self.define_read(commands)
        self.define_write(commands)
        self.define_activate(commands)
        self.define_delete(commands)
        self.define_whereused(commands)
        self.define_edit(commands)
        self.define_properties(commands)

        if self.object_type is not None:
            self.define_find(commands)

        if self.has_describe:
            self.define_describe(commands)

        return commands

    def build_new_object(self, connection, args, metadata):
        """Creates an instance of the ADT Object proxy class for a new object"""

        return self.instance(connection, args.name, args, metadata=metadata)

    def create_object(self, connection, args):
        """Creates a new object with the given name and description"""

        metadata = self.build_new_metadata(connection, args)
        obj = self.build_new_object(connection, args, metadata)

        obj.description = args.description

        obj.create(corrnr=args.corrnr)

    def read_object_text(self, connection, args):
        """Prints out the source code of the given object"""

        obj = self.instance(connection, args.name, args)
        args.console_factory().printout(obj.text)

    def delete_object(self, connection, args):
        """Deletes the given objects"""

        console = args.console_factory()

        for name in args.name:
            obj = self.instance(connection, name, args)

            console.printout(f'Deleting {name} ...')
            obj.delete(corrnr=args.corrnr)
            console.printout(f'Deleted {name}')

    def whereused_object(self, connection, args):
        """Finds objects that reference the given object"""

        console = args.console_factory()

        if (args.line is None) != (args.column is None):
            console.printerr('error: --line and --column must be provided together')
            return 1

        if args.line is not None and (args.line < 1 or args.column < 1):
            console.printerr('error: --line and --column must be positive integers')
            return 1

        obj = self.instance(connection, args.name, args)

        uri = obj.full_adt_uri
        if args.line is not None:
            try:
                source_path = obj.OBJTYPE.get_uri_for_type('text/plain')
            except (sap.errors.SAPCliError, TypeError):
                console.printerr(f'error: position-based where-used is not supported for {type(obj).__name__}')
                return 1
            # Strip query string — source/main path must come before any query parameters
            base_uri = uri.split('?')[0]
            uri = f'{base_uri}{source_path}#start={args.line},{args.column}'

        result = sap.adt.whereused.where_used(connection, uri)

        for ref_obj in result.referenced_objects:
            adt_obj = ref_obj.adt_object
            typ = adt_obj.typ or ''
            console.printout(f'  {typ} {adt_obj.name}')

        return 0

    def build_activator(self, args):
        """For children to customize"""

        activator = sap.cli.wb.ObjectActivationWorker()

        activator.continue_on_errors = args.ignore_errors
        activator.warnings_as_errors = args.warning_errors

        return activator

    def _save_object_text(self, obj, code, check_before_save, corrnr=None, editor=None):
        """Runs the optional pre-check and writes the source code, with a
           post-failure recheck to surface a readable diagnostic instead of
           the cryptic ADT save error.

           If an already open editor is given, the source is written through it
           so the PUT happens while the caller's lock is still held. Otherwise
           the object is locked and unlocked implicitly around the write.
        """

        if isinstance(obj, sap.adt.textelements.TextElements):
            # Text symbols are not ABAP source code, so abapCheckRun cannot check them
            if editor is not None:
                editor.write(code)
            else:
                with obj.open_editor(corrnr=corrnr) as new_editor:
                    new_editor.write(code)

            return

        if check_before_save:
            result = sap.adt.checks.run_object_check(obj, code)
            if result.has_errors:
                raise sap.adt.checks.ObjectCheckFindings(obj, result)

        try:
            if editor is not None:
                editor.write(code)
            else:
                with obj.open_editor(corrnr=corrnr) as new_editor:
                    new_editor.write(code)
        except sap.adt.errors.ExceptionResourceSaveFailure as save_exc:
            # The PUT to source/main rejected the source. Re-run abapCheckRun
            # on the same source to surface a readable diagnostic instead of
            # the cryptic ADT save error. If the check has nothing to say,
            # the original failure carries the real reason (lock, missing
            # inactive version, etc.) - re-raise it.
            result = sap.adt.checks.run_object_check(obj, code)
            if result.has_errors:
                raise sap.adt.checks.ObjectCheckFindings(obj, result) from save_exc
            raise

    def write_object_text(self, connection, args):
        """Replaces the source code of the given object; the change stays
           inactive unless --activate is used
        """

        toactivate = collections.OrderedDict()

        console = args.console_factory()
        console.printout('Writing:')

        flag = getattr(args, 'check', None)
        check_before_save = flag if flag is not None else config_get('check_before_save', False)

        for obj, text in write_args_to_objects(self, connection, args):
            console.printout('*', str(obj))
            code = ''.join(text)

            self._save_object_text(obj, code, check_before_save, args.corrnr)

            toactivate[obj.name] = obj

        if not args.activate:
            return 0

        activated_items = toactivate.items()
        return activate_object_list(self.build_activator(args), activated_items, len(activated_items), console)

    def edit_object(self, connection, args):
        """Opens the object's source code in an interactive editor and writes it
           back if it was modified

           The editor is taken from the environment variables SAPCLI_EDITOR,
           EDITOR, or VISUAL and the default is vi. Use the commands read and
           write in scripts.
        """

        console = args.console_factory()

        obj = self.instance(connection, args.name, args)

        flag = getattr(args, 'check', None)
        check_before_save = flag if flag is not None else config_get('check_before_save', False)

        # Lock the object before reading its source and keep the lock held
        # until the source is written back. This prevents a lost update where
        # somebody else changes the object between the read and the write.
        with obj.open_editor(corrnr=args.corrnr) as editor:
            original = obj.text
            edited = edit_text_in_editor(original)

            if edited == original:
                console.printout(f'No changes to {args.name}')
                return 0

            # Re-check the source under the lock right before writing. If it no
            # longer matches what was opened in the editor, abort instead of
            # silently overwriting the newer version.
            if obj.text != original:
                raise sap.errors.SAPCliError(
                    f'Cannot save {args.name}: its source changed on the server '
                    f'while it was being edited')

            console.printout('Writing:', str(obj))
            self._save_object_text(obj, edited, check_before_save, editor=editor)

        if not args.activate:
            return 0

        return activate_object_list(self.build_activator(args), [(obj.name, obj)], 1, console)

    def activate_objects(self, connection, args):
        """Activates the given objects"""

        console = args.console_factory()
        activated_items = ((name, self.instance(connection, name, args)) for name in args.name)
        return activate_object_list(self.build_activator(args), activated_items, len(args.name), console)

    def find_objects(self, connection, args):
        """Finds objects of this type by name

           Run sapcli abap find to search for objects of all types.
        """

        return find_objects(connection, args, self.object_type)

    def describe_object(self, connection, args):
        """Prints out what you need to use the given object in ABAP code

           Use it instead of reading the whole source code. Run sapcli help describe
           to learn how to read the output.
        """

        return sap.cli.elementinfo.describe(connection, args.console_factory(), self.object_type, args.name,
                                            methods=getattr(args, 'method', None), output=args.output,
                                            resolve_types=getattr(args, 'resolve_types', False))

    def print_properties(self, connection, args):
        """Prints out properties of the given object: package, description, responsible, etc."""

        return print_object_properties(connection, self.instance(connection, args.name, args),
                                       args.console_factory())


# pylint: disable=abstract-method
class CommandGroupObjectMaster(CommandGroupObjectTemplate):
    """Commands for objects that belongs to a package.

       The class CommandGroupObjectTemplate defines the command create without the
       parameter packages because there are objects that belongs to a container
       object (i.e. Function Module).
    """

    def build_new_metadata(self, connection, args):
        """Creates an instance of the ADT Object Metadata class for a new object"""

        return sap.adt.ADTCoreData(language='EN', master_language='EN',
                                   package=args.package.upper(), responsible=sap.adt.responsible_for(connection))

    def define_create(self, commands):
        """Calls the super's define_create and inserts the parameter package
           right behind the parameter description
        """

        create_cmd = super().define_create(commands)

        create_cmd.insert_argument(2, 'package', help='ABAP package the new object will belong to')

        return create_cmd
