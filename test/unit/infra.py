from argparse import ArgumentParser

import sap.cli.core

from fixtures_adt_search import SEARCH_RESPONSE_EMPTY_XML
from mock import BufferConsole, Connection, Response


def execute_find(args):
    """Executes the parsed command find and returns the parameters of its ADT request"""

    connection = Connection([Response(text=SEARCH_RESPONSE_EMPTY_XML, status_code=200)])
    args.console_factory = BufferConsole
    args.execute(connection, args)

    return connection.execs[0].params


def generate_parse_args(command_group):

    def parse_args_impl(*argv):
        parser = ArgumentParser()
        parser.add_argument('--client', type=int, default=100, help='Client number')
        parser.add_argument('--user', type=str, default='TESTER', help='User name')
        parser.set_defaults(console_factory=sap.cli.core.get_console)

        command_group.install_parser(parser)
        return parser.parse_args(argv)

    return parse_args_impl
