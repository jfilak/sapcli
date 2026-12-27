"""Command printing the documentation"""

from pathlib import Path

import sap
import sap.cli.core
from sap.errors import SAPCliError

# The wheel contains the documentation inside the package sap. The script
# bin/sapcli replaces the path because the documentation is stored outside of
# the package in the git repository.
DOC_DIR = Path(sap.__file__).parent / 'doc'

# The name of the topic is the name of the file without the suffix. The list
# must match the list of packaged files in setup.py.
PAGES = ('commands.md', 'configuration.md', 'commands/*.md')
INDEX_TOPIC = 'commands'


class CommandGroup(sap.cli.core.CommandGroup):
    """Prints pages of the documentation"""

    def __init__(self):
        super().__init__('help', description='Print the complete documentation of a command group or of another topic')

    def install_parser(self, arg_parser):
        """Just use the command group"""

        arg_parser.add_argument('topic', nargs='?', default=INDEX_TOPIC,
                                help='Name of a command group or of another topic, e.g. configuration;'
                                     ' the list of all topics is printed by default')
        arg_parser.set_defaults(execute=print_topic)
        arg_parser.set_defaults(console_factory=sap.cli.core.get_console)

        # Intentionally return None as this command groups does not support
        # sub-parsers.


def print_topic(_, args):
    """Prints the Markdown page of the topic"""

    pages = {path.stem: path for pattern in PAGES for path in DOC_DIR.glob(pattern)}
    if not pages:
        raise SAPCliError(f'Documentation not found in {DOC_DIR} - '
                          'if you use sapcli from its git repository, run the script sapcli in the root directory')

    if args.topic not in pages:
        raise SAPCliError(f'Unknown topic "{args.topic}", the available topics are: {", ".join(sorted(pages))}')

    args.console_factory().printout(pages[args.topic].read_text(encoding='utf-8'), end='')

    return 0
