'''Enhancement Spot CLI tests.'''
# !/usr/bin/env python3

# pylint: disable=protected-access,missing-function-docstring

import unittest
from argparse import ArgumentParser
from unittest.mock import patch, MagicMock

import sap.cli.enhs

from mock import (
    BufferConsole,
    Connection,
    Response,
)

from infra import execute_find, generate_parse_args

from fixtures_sap_adt_enhancement_spot import (
    ENHANCEMENT_SPOT_NAME,
    FIXTURE_ADT_ENHANCEMENT_SPOT,
    FIXTURE_ADT_ENHS_REPOSITORY_ROOT,
    FIXTURE_ADT_ENHS_REPOSITORY_BADI_DEFINITIONS,
    FIXTURE_ADT_ENHS_REPOSITORY_EHNO,
)


parse_args = generate_parse_args(sap.cli.enhs.CommandGroup())


def repository_response(text):
    """Builds a response of the repository node structure request"""

    return Response(text=text, status_code=200, headers={})


class TestEnhancementSpotListImplementations(unittest.TestCase):

    def list_implementations_cmd(self, *args, **kwargs):
        return parse_args('list-implementations', *args, **kwargs)

    def execute(self, connection, *args):
        console = BufferConsole()
        the_cmd = self.list_implementations_cmd(*args)
        the_cmd.console_factory = lambda: console
        the_cmd.execute(connection, the_cmd)

        return console

    def test_list_implementations(self):
        connection = Connection([
            repository_response(FIXTURE_ADT_ENHS_REPOSITORY_ROOT),
            repository_response(FIXTURE_ADT_ENHS_REPOSITORY_EHNO),
        ])

        console = self.execute(connection, ENHANCEMENT_SPOT_NAME)

        self.assertEqual(console.capout, 'MY_FABULOUS_ENHS_ONE\nOPEN_SOURCE_IS_BEST\n')
        self.assertEqual(console.caperr, '')

    def test_list_implementations_requests(self):
        connection = Connection([
            repository_response(FIXTURE_ADT_ENHS_REPOSITORY_ROOT),
            repository_response(FIXTURE_ADT_ENHS_REPOSITORY_EHNO),
        ])

        self.execute(connection, ENHANCEMENT_SPOT_NAME)

        self.assertEqual(connection.mock_methods(), [
            ('POST', '/sap/bc/adt/repository/nodestructure'),
            ('POST', '/sap/bc/adt/repository/nodestructure'),
        ])

        self.assertEqual(connection.execs[0].params['parent_name'], ENHANCEMENT_SPOT_NAME)
        self.assertEqual(connection.execs[0].params['parent_type'], 'ENHS/XSB')

    def test_list_implementations_none(self):
        connection = Connection([
            repository_response(FIXTURE_ADT_ENHS_REPOSITORY_BADI_DEFINITIONS),
        ])

        console = self.execute(connection, ENHANCEMENT_SPOT_NAME)

        self.assertEqual(console.capout, '')
        self.assertEqual(console.caperr, '')


class TestEnhancementSpotFind(unittest.TestCase):

    def test_find_searches_only_own_type(self):
        params = execute_find(parse_args('find', 'awesome'))

        self.assertEqual(params['objectType'], 'ENHS')
        self.assertEqual(params['query'], 'awesome*')


if __name__ == '__main__':
    unittest.main()


class TestEnhancementSpotListBadiDefinitions(unittest.TestCase):

    def execute(self, connection, *args):
        console = BufferConsole()
        the_cmd = parse_args('list-badi-definitions', *args)
        the_cmd.console_factory = lambda: console
        the_cmd.execute(connection, the_cmd)

        return console

    def test_list_badi_definitions(self):
        connection = Connection([repository_response(FIXTURE_ADT_ENHANCEMENT_SPOT)])

        console = self.execute(connection, ENHANCEMENT_SPOT_NAME.lower())

        self.assertEqual(connection.execs[0].adt_uri, '/sap/bc/adt/enhancements/enhsxsb/ssample_enhs')
        self.assertEqual(
            console.capout,
            'Name        | Interface      | Single Use | Fallback Class | Short Text      \n'
            '-----------------------------------------------------------------------------\n'
            'SAMPLE_ENHS | IF_SAMPLE_ENHS | false      | false          | BAdI for awesome\n')
        self.assertEqual(console.caperr, '')

    def test_list_badi_definitions_columns_noheadings(self):
        connection = Connection([repository_response(FIXTURE_ADT_ENHANCEMENT_SPOT)])

        console = self.execute(connection, ENHANCEMENT_SPOT_NAME, '--columns', 'interface.name,name', '--noheadings')

        self.assertEqual(console.capout, 'SAMPLE_ENHS | IF_SAMPLE_ENHS\n')
        self.assertEqual(console.caperr, '')


class TestEnhancementSpotWhereUsed(unittest.TestCase):

    def setUp(self):
        self.parser = ArgumentParser()
        group = sap.cli.enhs.CommandGroup()
        group.install_parser(self.parser)

    def parse_args(self, *argv):
        return self.parser.parse_args(argv)

    @patch('sap.adt.whereused.where_used')
    def test_whereused_zero_results(self, fake_where_used):
        mock_result = MagicMock()
        mock_result.referenced_objects = []
        fake_where_used.return_value = mock_result

        args = self.parse_args('whereused', ENHANCEMENT_SPOT_NAME)
        console = BufferConsole()
        args.console_factory = lambda: console
        args.execute(Connection([]), args)

        self.assertEqual(console.capout, '')
        self.assertEqual(console.caperr, '')

    @patch('sap.adt.whereused.where_used')
    def test_whereused_uses_enhs_uri(self, fake_where_used):
        mock_result = MagicMock()
        mock_result.referenced_objects = []
        fake_where_used.return_value = mock_result

        args = self.parse_args('whereused', ENHANCEMENT_SPOT_NAME)
        console = BufferConsole()
        args.console_factory = lambda: console
        args.execute(Connection([]), args)

        called_uri = fake_where_used.call_args[0][1]
        self.assertIn('enhancements/enhsxsb', called_uri)
        self.assertIn(ENHANCEMENT_SPOT_NAME.lower(), called_uri)
