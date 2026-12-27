"""CLI basic functionality"""

import inspect
import sys
import json
import typing

from argparse import HelpFormatter, RawDescriptionHelpFormatter
from contextlib import contextmanager

from sap.errors import SAPCliError

EXIT_CODE_OK = 0
EXIT_CODE_NOT_FOUND = 10

CORRNR_HELP = ('Transport request number to record the change in; '
               'not needed for local packages such as $TMP. Env: SAP_CORRNR')


class InvalidCommandLineError(SAPCliError):
    """Exception type for wrong command line parameters"""

    # pylint: disable=unnecessary-pass
    pass


class ParagraphHelpFormatter(HelpFormatter):
    """Wraps every paragraph of the description on its own and keeps paragraphs
       starting with an indented line, e.g. examples, as they are.

       The default formatter merges everything to a single paragraph and
       RawDescriptionHelpFormatter does not wrap long lines.
    """

    def _fill_text(self, text, width, indent):
        paragraphs = []

        for paragraph in text.split('\n\n'):
            if not paragraph.startswith(' '):
                paragraph = super()._fill_text(paragraph, width, indent)

            paragraphs.append(paragraph)

        return '\n\n'.join(paragraphs)


class DescriptionMixin:
    """Texts for help made of the attribute description"""

    description = None

    @property
    def details(self):
        """The whole description without the indentation of Python docstrings"""

        return inspect.cleandoc(self.description or '')

    @property
    def summary(self):
        """The first paragraph of the description on a single line"""

        return ' '.join(self.details.split('\n\n', 1)[0].split())


class CommandDeclaration(DescriptionMixin):
    """Command forward declaration"""

    def __init__(self, handler, name, description=None):
        self.handler = handler
        self.name = name
        self.description = description
        self.arguments = []
        self.examples = []

    @property
    def epilog(self):
        """The section with examples printed at the end of the command's help"""

        if not self.examples:
            return None

        return '\n  '.join(['Examples:'] + self.examples)

    def append_examples(self, *examples):
        """Adds examples of the command usage which are printed in its help"""

        self.examples.extend(examples)

    def append_argument(self, *args, **kwargs):
        """Declares a new ArgParser argument at the end of the list"""

        self.insert_argument(len(self.arguments), *args, **kwargs)

    def insert_argument(self, position, *args, **kwargs):
        """Declares a new ArgParser argument at the specified position"""

        self.arguments.insert(position, (args, kwargs))

    def declare_corrnr(self, position=None):
        """Declares a new ArgParser argument"""

        if position is None:
            position = len(self.arguments)

        self.insert_argument(position, '--corrnr', nargs='?', default=None, help=CORRNR_HELP)

    def install_arguments(self, parser):
        """Installs declared arguments to a ArgParser"""

        for args, kwargs in self.arguments:
            parser.add_argument(*args, **kwargs)


class CommandsList:
    """List of Command Declarations"""

    def __init__(self):
        self.declarations = {}

    def add_command(self, handler, name=None, handler_wrapper=None, description=None):
        """Adds a new command"""

        fname = handler.__name__

        if fname in self.declarations:
            raise SAPCliError(f'Handler already registered: {fname}')

        handler_wrapper = handler_wrapper if handler_wrapper is not None else lambda func: func
        cmd = CommandDeclaration(
            handler_wrapper(handler),
            name if name is not None else fname,
            description=description or handler.__doc__)
        self.declarations[fname] = cmd

        return cmd

    def get_declaration(self, handler):
        """Returns the command declaration for the handler"""

        try:
            return self.declarations[handler.__name__]
        except KeyError as ex:
            raise SAPCliError(f'No such Command Declaration: {handler.__name__}') from ex

    def values(self):
        """Returns the list of declared values"""

        return self.declarations.values()


class CommandGroup(DescriptionMixin):
    """Base class for CLI Commands which should be implemented as methods
       ancestor classes.

       Command objects should be adapters transforming command line parameters
       to functional method calls.

       The first paragraph of the description is printed in the list of commands
       and the whole description is printed in the help of the command group.
    """

    def __init__(self, name, description=None):
        self.name = name
        self.description = description

    def install_parser(self, arg_parser):
        """Add own commands as sub-parser of the given ArgParser.
        """

        command_args = arg_parser.add_subparsers()

        for command in self.__class__.get_commands().values():
            get_args = command_args.add_parser(command.name, help=command.summary,
                                               description=command.details, epilog=command.epilog,
                                               formatter_class=RawDescriptionHelpFormatter)
            get_args.set_defaults(execute=command.handler)
            get_args.set_defaults(console_factory=get_console)
            command.install_arguments(get_args)

        return command_args

    @staticmethod
    def install_sub_group(command_args, group):
        """Add the given command group as a sub-command of this group.

           The parameter command_args is the object returned from
           the method install_parser().
        """

        group_args = command_args.add_parser(group.name, help=group.summary, description=group.details,
                                             formatter_class=ParagraphHelpFormatter)
        group.install_parser(group_args)

    @classmethod
    def get_commands(cls):
        """Get a dictionary of command definitions where the key is an
           arbitrary key (in our case it is the name of the decorated function
           implementing the command functionality) and the value is
           CommandDeclaration
        """

        if not hasattr(cls, 'commands'):
            cls.commands = CommandsList()

        return cls.commands

    @classmethod
    def get_command_declaration(cls, func):
        """Returns command declaration"""

        return cls.get_commands().get_declaration(func)

    @classmethod
    def get_commands_wrapper(cls):
        """Returns the wrapper function defined for this class
        """

        return getattr(cls, 'commands_wrapper', lambda f: f)

    @classmethod
    def command(cls, cmd_name=None):
        """Python Decorator marking a method a CLI command
        """

        def p_command(func):
            """A closure that actually processes the decorated function
            """
            wrapper = cls.get_commands_wrapper()
            cls.get_commands().add_command(func, cmd_name, wrapper)

            return func

        return p_command

    @classmethod
    def argument(cls, *args, **kwargs):
        """Decorator adding argument to a cli command
           The parameters *args and **kwargs will be passed to
           the method add_argument() of ArgPasers
        """

        def p_argument(func):
            """A closure that actually processes the decorated function
            """

            cls.get_command_declaration(func).append_argument(*args, **kwargs)

            return func

        return p_argument

    @classmethod
    def argument_corrnr(cls):
        """Decorator adding the corrnr argument to a cli command"""

        def p_argument(func):
            """A closure that actually processes the decorated function
            """

            cls.get_command_declaration(func).declare_corrnr()

            return func

        return p_argument

    @classmethod
    def examples(cls, *examples):
        """Decorator adding examples of usage to the help of a cli command"""

        def p_examples(func):
            """A closure that actually processes the decorated function
            """

            cls.get_command_declaration(func).append_examples(*examples)

            return func

        return p_examples


class PrintConsole:
    """Standard user output"""

    def __init__(self, out_file=None, err_file=None):
        self._out = out_file if out_file is not None else sys.stdout
        self._err = err_file if err_file is not None else sys.stderr

    def _do_print(self, objects, file, sep=' ', end='\n'):
        print(*objects, sep=sep, end=end, file=file)

    def printout(self, *objects, sep=' ', end='\n'):
        """Prints out using the python's print function"""

        self._do_print(objects, sep=sep, end=end, file=self._out)

    def printerr(self, *objects, sep=' ', end='\n'):
        """Prints out an error message"""

        self._do_print(objects, sep=sep, end=end, file=self._err)

    def flush(self):
        """Flushes all streams"""

        self._out.flush()
        self._err.flush()


class ConsoleErrorDecorator:
    """Redirects Standard Output to Error Output"""

    def __init__(self, decorated):
        self.decorated = decorated

    def printout(self, *objects, sep=' ', end='\n'):
        """Prints out using the python's print function"""

        self.decorated.printerr(*objects, sep=sep, end=end)

    def printerr(self, *objects, sep=' ', end='\n'):
        """Prints out an error message"""

        self.decorated.printerr(*objects, sep=sep, end=end)

    def flush(self):
        """Flushes all streams"""

        self.decorated.flush()


class ConsoleFileDecorator:
    """Redirects Standard Output to File"""

    def __init__(self, decorated, file_object):
        self.decorated = decorated
        self.file_object = file_object

    def printout(self, *objects, sep=' ', end='\n'):
        """Prints out to file"""

        self.file_object.write(sep.join(objects) + end)

    def printerr(self, *objects, sep=' ', end='\n'):
        """Prints out an error message"""

        self.decorated.printerr(*objects, sep=sep, end=end)

    def flush(self):
        """Flushes all streams"""

        self.decorated.flush()
        self.file_object.flush()


@contextmanager
def console_printout_file(console, path):
    """Helper method for printing to file if available."""

    if path is None:
        yield console
    else:
        with open(path, 'w+', encoding='utf-8') as fileout:
            yield ConsoleFileDecorator(console, fileout)


_CONSOLE: typing.Union[PrintConsole, None] = None


def get_console():
    """Standard user output. Don't use for logging!"""

    # pylint: disable=global-statement
    global _CONSOLE

    if _CONSOLE is None:
        _CONSOLE = PrintConsole()

    return _CONSOLE


def set_console(new_console: PrintConsole) -> typing.Union[PrintConsole, None]:
    """Change output destination."""

    # pylint: disable=global-statement
    global _CONSOLE

    old = _CONSOLE
    _CONSOLE = new_console

    return old


def printout(*objects, sep=' ', end='\n'):
    """A shortcut for get_console().printout()"""

    get_console().printout(*objects, sep=sep, end=end)


def printerr(*objects, sep=' ', end='\n'):
    """A shortcut for get_console().printerr()"""

    get_console().printerr(*objects, sep=sep, end=end)


_SAPCLI_STDIN = None


def get_stdin():
    """Returns current standard user input"""

    # pylint: disable=global-statement
    global _SAPCLI_STDIN

    if _SAPCLI_STDIN is None:
        _SAPCLI_STDIN = sys.stdin

    return _SAPCLI_STDIN


def set_stdin(reader):
    """Set standard user input"""

    # pylint: disable=global-statement
    global _SAPCLI_STDIN

    oldvalue = _SAPCLI_STDIN
    _SAPCLI_STDIN = reader

    return oldvalue


def json_dumps(obj) -> str:
    """Returns JSON string representing the object with the default formatting"""

    return json.dumps(obj, indent=2)
