#!/usr/bin/env python3

import unittest
from argparse import ArgumentParser
from io import StringIO
from unittest.mock import patch, mock_open

import sap.cli.abap
import sap.platform.abap.run
from sap.adt.textsearch import TextSearchHit, TextSearchResult
from sap.errors import SAPCliError

from mock import BufferConsole, Connection, Response

from fixtures_adt_system import (
    RESPONSE_SYSTEM_INFORMATION,
    RESPONSE_JSON_SYSTEM_INFORMATION,
)
from fixtures_adt_feeds import (
    FEEDS_XML as FIXTURE_FEEDS,
    FEEDS_XML_EMPTY as FIXTURE_FEEDS_EMPTY,
)
from fixtures_adt_shortdumps import (
    DUMPS_FEED_XML as FIXTURE_DUMPS_FEED,
    DUMPS_FEED_XML_NO_AUTHOR as FIXTURE_DUMPS_FEED_NO_AUTHOR,
    DUMP_FORMATTED as FIXTURE_DUMP_FORMATTED,
)

FIXTURE_SEARCH_RESPONSE_TWO_RESULTS = """<?xml version="1.0" encoding="UTF-8"?>
<adtcore:objectReferences xmlns:adtcore="http://www.sap.com/adt/core">
  <adtcore:objectReference
    adtcore:uri="/sap/bc/adt/ddic/tabletypes/bapiret2_t"
    adtcore:type="TTYP/DA"
    adtcore:name="BAPIRET2_T"
    adtcore:packageName="SDFM"
    adtcore:description="Return parameter table"/>
  <adtcore:objectReference
    adtcore:uri="/sap/bc/adt/ddic/structures/bapiret2_t1"
    adtcore:type="TABL/DS"
    adtcore:name="BAPIRET2_T1"
    adtcore:packageName="S_EPM_PI"
    adtcore:description="Proxy Structure (generated)"/>
</adtcore:objectReferences>
"""

FIXTURE_SEARCH_RESPONSE_EMPTY = """<?xml version="1.0" encoding="UTF-8"?>
<adtcore:objectReferences xmlns:adtcore="http://www.sap.com/adt/core">
</adtcore:objectReferences>
"""

parser = ArgumentParser()
sap.cli.abap.CommandGroup().install_parser(parser)


def parse_args(argv):
    args = parser.parse_args(argv)
    return args


def make_console_factory():
    console = BufferConsole()
    return console, lambda: console


class TestAbapRun(unittest.TestCase):

    def _run_with_mock(self, argv, execute_abap_retval='output', stdin_content=None):
        args = parse_args(argv)
        console, factory = make_console_factory()
        args.console_factory = factory

        with patch('sap.platform.abap.run.execute_abap', return_value=execute_abap_retval) as mock_exec:
            if stdin_content is not None:
                with patch('sys.stdin', StringIO(stdin_content)):
                    args.execute('mock_connection', args)
            else:
                args.execute('mock_connection', args)

        return mock_exec, console

    def test_run_from_file(self):
        file_content = 'WRITE "hello".\n'

        with patch('builtins.open', mock_open(read_data=file_content)):
            mock_exec, console = self._run_with_mock(
                ['run', 'my_script.abap'],
                execute_abap_retval='hello'
            )

        mock_exec.assert_called_once_with(
            'mock_connection',
            file_content,
            prefix=sap.platform.abap.run.DEFAULT_PREFIX,
            package=sap.platform.abap.run.DEFAULT_PACKAGE
        )
        self.assertEqual(console.capout, 'hello\n')

    def test_run_from_stdin(self):
        stdin_content = 'WRITE "from stdin".\n'

        mock_exec, console = self._run_with_mock(
            ['run', '-'],
            execute_abap_retval='from stdin',
            stdin_content=stdin_content
        )

        mock_exec.assert_called_once_with(
            'mock_connection',
            stdin_content,
            prefix=sap.platform.abap.run.DEFAULT_PREFIX,
            package=sap.platform.abap.run.DEFAULT_PACKAGE
        )
        self.assertEqual(console.capout, 'from stdin\n')

    def test_run_custom_prefix(self):
        file_content = 'WRITE.'

        with patch('builtins.open', mock_open(read_data=file_content)):
            mock_exec, _ = self._run_with_mock(
                ['run', '--prefix', 'zcl_myrun', 'script.abap']
            )

        mock_exec.assert_called_once_with(
            'mock_connection',
            file_content,
            prefix='zcl_myrun',
            package=sap.platform.abap.run.DEFAULT_PACKAGE
        )

    def test_run_custom_package(self):
        file_content = 'WRITE.'

        with patch('builtins.open', mock_open(read_data=file_content)):
            mock_exec, _ = self._run_with_mock(
                ['run', '--package', '$mypackage', 'script.abap']
            )

        mock_exec.assert_called_once_with(
            'mock_connection',
            file_content,
            prefix=sap.platform.abap.run.DEFAULT_PREFIX,
            package='$mypackage'
        )

    def test_run_with_define_substitutes_token(self):
        file_content = 'WRITE {{VALUE}}.'

        with patch('builtins.open', mock_open(read_data=file_content)):
            mock_exec, _ = self._run_with_mock(
                ['run', '--define', 'VALUE=42', 'script.abap']
            )

        mock_exec.assert_called_once_with(
            'mock_connection',
            'WRITE 42.',
            prefix=sap.platform.abap.run.DEFAULT_PREFIX,
            package=sap.platform.abap.run.DEFAULT_PACKAGE
        )

    def test_run_with_define_short_flag(self):
        file_content = 'WRITE {{VALUE}}.'

        with patch('builtins.open', mock_open(read_data=file_content)):
            mock_exec, _ = self._run_with_mock(
                ['run', '-D', 'VALUE=42', 'script.abap']
            )

        mock_exec.assert_called_once_with(
            'mock_connection',
            'WRITE 42.',
            prefix=sap.platform.abap.run.DEFAULT_PREFIX,
            package=sap.platform.abap.run.DEFAULT_PACKAGE
        )

    def test_run_with_multiple_defines(self):
        file_content = '{{A}} {{B}}'

        with patch('builtins.open', mock_open(read_data=file_content)):
            mock_exec, _ = self._run_with_mock(
                ['run', '--define', 'A=foo', '--define', 'B=bar', 'script.abap']
            )

        mock_exec.assert_called_once_with(
            'mock_connection',
            'foo bar',
            prefix=sap.platform.abap.run.DEFAULT_PREFIX,
            package=sap.platform.abap.run.DEFAULT_PACKAGE
        )

    def test_run_without_define_token_in_source_raises(self):
        file_content = 'WRITE {{VALUE}}.'

        with patch('builtins.open', mock_open(read_data=file_content)):
            args = parse_args(['run', 'script.abap'])
            _, factory = make_console_factory()
            args.console_factory = factory

            with patch('sap.platform.abap.run.execute_abap') as mock_exec:
                with self.assertRaises(SAPCliError) as caught:
                    args.execute('mock_connection', args)

            mock_exec.assert_not_called()

        self.assertIn('VALUE', str(caught.exception))

    def test_run_define_value_may_contain_equals(self):
        file_content = 'cond = {{EXPR}}.'

        with patch('builtins.open', mock_open(read_data=file_content)):
            mock_exec, _ = self._run_with_mock(
                ['run', '--define', 'EXPR=a = b', 'script.abap']
            )

        mock_exec.assert_called_once_with(
            'mock_connection',
            'cond = a = b.',
            prefix=sap.platform.abap.run.DEFAULT_PREFIX,
            package=sap.platform.abap.run.DEFAULT_PACKAGE
        )

    def test_run_undefined_token_raises_and_skips_execution(self):
        file_content = 'WRITE {{MISSING}}.'

        with patch('builtins.open', mock_open(read_data=file_content)):
            args = parse_args(['run', '--define', 'OTHER=1', 'script.abap'])
            _, factory = make_console_factory()
            args.console_factory = factory

            with patch('sap.platform.abap.run.execute_abap') as mock_exec:
                with self.assertRaises(SAPCliError) as caught:
                    args.execute('mock_connection', args)

            mock_exec.assert_not_called()

        self.assertIn('MISSING', str(caught.exception))

    def test_run_reserved_delimiter_raises_and_skips_execution(self):
        file_content = '{% if x %}WRITE.{% endif %}'

        with patch('builtins.open', mock_open(read_data=file_content)):
            args = parse_args(['run', 'script.abap'])
            _, factory = make_console_factory()
            args.console_factory = factory

            with patch('sap.platform.abap.run.execute_abap') as mock_exec:
                with self.assertRaises(SAPCliError) as caught:
                    args.execute('mock_connection', args)

            mock_exec.assert_not_called()

        self.assertIn('{%', str(caught.exception))

    def test_run_define_invalid_format_raises(self):
        file_content = 'WRITE.'

        with patch('builtins.open', mock_open(read_data=file_content)):
            args = parse_args(['run', '--define', 'NOEQUALS', 'script.abap'])
            _, factory = make_console_factory()
            args.console_factory = factory

            with self.assertRaises(SAPCliError) as caught:
                args.execute('mock_connection', args)

        self.assertIn('NOEQUALS', str(caught.exception))

    def test_run_prints_output(self):
        file_content = 'WRITE.'
        expected_output = 'execution result'

        with patch('builtins.open', mock_open(read_data=file_content)):
            _, console = self._run_with_mock(
                ['run', 'script.abap'],
                execute_abap_retval=expected_output
            )

        self.assertEqual(console.capout, expected_output + '\n')


class TestParseDefinitions(unittest.TestCase):

    def test_single_definition(self):
        self.assertEqual(sap.cli.abap._parse_definitions(['A=1']), {'A': '1'})

    def test_multiple_definitions(self):
        self.assertEqual(
            sap.cli.abap._parse_definitions(['A=1', 'B=2']),
            {'A': '1', 'B': '2'}
        )

    def test_value_may_contain_equals(self):
        self.assertEqual(sap.cli.abap._parse_definitions(['A=1=2']), {'A': '1=2'})

    def test_empty_value_allowed(self):
        self.assertEqual(sap.cli.abap._parse_definitions(['A=']), {'A': ''})

    def test_later_definition_overrides_earlier(self):
        self.assertEqual(sap.cli.abap._parse_definitions(['A=1', 'A=2']), {'A': '2'})

    def test_missing_equals_raises(self):
        with self.assertRaises(SAPCliError):
            sap.cli.abap._parse_definitions(['NOEQ'])

    def test_empty_name_raises(self):
        with self.assertRaises(SAPCliError):
            sap.cli.abap._parse_definitions(['=value'])

    def test_name_with_underscore_allowed(self):
        self.assertEqual(sap.cli.abap._parse_definitions(['MY_NAME=1']), {'MY_NAME': '1'})

    def test_name_with_space_raises(self):
        with self.assertRaises(SAPCliError):
            sap.cli.abap._parse_definitions(['A B=1'])

    def test_name_with_colon_dash_raises(self):
        with self.assertRaises(SAPCliError):
            sap.cli.abap._parse_definitions(['A:-B=1'])

    def test_name_with_pipe_raises(self):
        with self.assertRaises(SAPCliError):
            sap.cli.abap._parse_definitions(['A|B=1'])

    def test_name_starting_with_digit_raises(self):
        with self.assertRaises(SAPCliError):
            sap.cli.abap._parse_definitions(['1A=2'])


class TestAbapSystemInfo(unittest.TestCase):

    def test_systeminfo_prints_all_entries(self):
        """Test that systeminfo prints key: value lines for all entries"""
        connection = Connection([RESPONSE_SYSTEM_INFORMATION, RESPONSE_JSON_SYSTEM_INFORMATION])
        args = parse_args(['systeminfo'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        output = console.capout
        lines = output.strip().split('\n')

        # 24 XML entries + 5 JSON entries
        self.assertEqual(len(lines), 29)

    def test_systeminfo_output_format(self):
        """Test that systeminfo prints entries in key: value format"""
        connection = Connection([RESPONSE_SYSTEM_INFORMATION, RESPONSE_JSON_SYSTEM_INFORMATION])
        args = parse_args(['systeminfo'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        output = console.capout
        self.assertIn('ApplicationServerName: C50_ddci\n', output)
        self.assertIn('DBName: C50/02\n', output)
        self.assertIn('OSName: Linux\n', output)
        self.assertIn('SID: C50\n', output)
        self.assertIn('userName: DEVELOPER\n', output)
        self.assertIn('client: 100\n', output)
        self.assertIn('language: EN\n', output)

    def test_systeminfo_sends_requests(self):
        """Test that systeminfo sends GET requests to both endpoints"""
        connection = Connection([RESPONSE_SYSTEM_INFORMATION, RESPONSE_JSON_SYSTEM_INFORMATION])
        args = parse_args(['systeminfo'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(len(connection.execs), 2)
        self.assertEqual(connection.execs[0].method, 'GET')
        self.assertEqual(connection.execs[0].adt_uri, '/sap/bc/adt/system/information')
        self.assertEqual(connection.execs[1].method, 'GET')
        self.assertEqual(connection.execs[1].adt_uri, '/sap/bc/adt/core/http/systeminformation')

    def test_systeminfo_key_prints_value_only(self):
        """Test that --key prints only the matching value"""
        connection = Connection([RESPONSE_SYSTEM_INFORMATION, RESPONSE_JSON_SYSTEM_INFORMATION])
        args = parse_args(['systeminfo', '--key', 'OSName'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(console.capout, 'Linux\n')

    def test_systeminfo_key_json_entry(self):
        """Test that --key works for entries from the JSON endpoint"""
        connection = Connection([RESPONSE_SYSTEM_INFORMATION, RESPONSE_JSON_SYSTEM_INFORMATION])
        args = parse_args(['systeminfo', '--key', 'userName'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(console.capout, 'DEVELOPER\n')

    def test_systeminfo_key_not_found(self):
        """Test that --key with unknown key prints nothing"""
        connection = Connection([RESPONSE_SYSTEM_INFORMATION, RESPONSE_JSON_SYSTEM_INFORMATION])
        args = parse_args(['systeminfo', '--key', 'NonExistent'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(console.capout, '')


class TestAbapFind(unittest.TestCase):

    def test_find_prints_table_with_results(self):
        connection = Connection([
            Response(text=FIXTURE_SEARCH_RESPONSE_TWO_RESULTS, status_code=200),
        ])
        args = parse_args(['find', 'BAPIRET2_T'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        output = console.capout
        lines = output.strip().split('\n')
        self.assertEqual(len(lines), 4)  # header + separator + 2 results

        self.assertIn('Object type', lines[0])
        self.assertIn('Name', lines[0])
        self.assertIn('Description', lines[0])

        self.assertIn('TTYP/DA', lines[2])
        self.assertIn('BAPIRET2_T', lines[2])
        self.assertIn('Return parameter table', lines[2])

        self.assertIn('TABL/DS', lines[3])
        self.assertIn('BAPIRET2_T1', lines[3])
        self.assertIn('Proxy Structure (generated)', lines[3])

    def test_find_empty_results(self):
        connection = Connection([
            Response(text=FIXTURE_SEARCH_RESPONSE_EMPTY, status_code=200),
        ])
        args = parse_args(['find', 'NONEXISTENT'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        output = console.capout
        lines = output.strip().split('\n')
        # header + separator only
        self.assertEqual(len(lines), 2)
        self.assertIn('Object type', lines[0])

    def test_find_appends_wildcard(self):
        connection = Connection([
            Response(text=FIXTURE_SEARCH_RESPONSE_EMPTY, status_code=200),
        ])
        args = parse_args(['find', 'BAPIRET2_T'])
        _, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(connection.execs[0].params['query'], 'BAPIRET2_T*')

    def test_find_does_not_double_wildcard(self):
        connection = Connection([
            Response(text=FIXTURE_SEARCH_RESPONSE_EMPTY, status_code=200),
        ])
        args = parse_args(['find', 'BAPIRET2_T*'])
        _, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(connection.execs[0].params['query'], 'BAPIRET2_T*')

    def test_find_sends_correct_request(self):
        connection = Connection([
            Response(text=FIXTURE_SEARCH_RESPONSE_EMPTY, status_code=200),
        ])
        args = parse_args(['find', 'BAPIRET2_T'])
        _, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(len(connection.execs), 1)
        self.assertEqual(connection.execs[0].method, 'GET')
        self.assertIn('repository/informationsystem/search', connection.execs[0].adt_uri)
        self.assertEqual(connection.execs[0].params['operation'], 'quickSearch')
        self.assertEqual(connection.execs[0].params['query'], 'BAPIRET2_T*')
        self.assertEqual(connection.execs[0].params['maxResults'], 51)

    def test_find_custom_max_results(self):
        connection = Connection([
            Response(text=FIXTURE_SEARCH_RESPONSE_EMPTY, status_code=200),
        ])
        args = parse_args(['find', '--max-results', '10', 'BAPIRET2_T'])
        _, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(connection.execs[0].params['maxResults'], 10)

    def test_find_empty_pattern_raises(self):
        args = parse_args(['find', '   '])
        _, factory = make_console_factory()
        args.console_factory = factory

        with self.assertRaises(SAPCliError) as caught:
            args.execute(Connection(), args)

        self.assertIn('No search pattern provided', str(caught.exception))

    def test_find_zero_max_results_raises(self):
        args = parse_args(['find', '--max-results', '0', 'BAPIRET2_T'])
        _, factory = make_console_factory()
        args.console_factory = factory

        with self.assertRaises(SAPCliError) as caught:
            args.execute(Connection(), args)

        self.assertIn('must be positive', str(caught.exception))

    def test_find_negative_max_results_raises(self):
        args = parse_args(['find', '--max-results', '-5', 'BAPIRET2_T'])
        _, factory = make_console_factory()
        args.console_factory = factory

        with self.assertRaises(SAPCliError) as caught:
            args.execute(Connection(), args)

        self.assertIn('must be positive', str(caught.exception))


class TestAbapTextSearch(unittest.TestCase):

    CLASS_URI = '/sap/bc/adt/oo/classes/zcl_fabulous_jakub'

    def execute(self, *argv, hits=None, has_more=False):
        args = parse_args(['textsearch', *argv])
        self.console, args.console_factory = make_console_factory()
        self.connection = Connection()

        with patch('sap.adt.textsearch.text_search') as self.fake_search:
            self.fake_search.return_value = TextSearchResult(hits or [], has_more)
            return args.execute(self.connection, args)

    def test_textsearch_prints_hits(self):
        self.execute('victorious', hits=[
            TextSearchHit('/sap/bc/adt/messageclass/zawesome_sapcli/messages/006', None, 'Jakub is victorious'),
            TextSearchHit(f'{self.CLASS_URI}/includes/testclasses', 12, 'assert_true( victorious ).'),
            TextSearchHit(f'{self.CLASS_URI}/source/main', 46, 'out->write( victorious ).'),
            TextSearchHit(f'{self.CLASS_URI}/source/main', None, '<more matches exist>'),
        ])

        self.assertEqual(self.console.capout, '''\
messageclass/zawesome_sapcli/messages/006: Jakub is victorious
ZCL_FABULOUS_JAKUB/includes/testclasses:12: assert_true( victorious ).
ZCL_FABULOUS_JAKUB:46: out->write( victorious ).
ZCL_FABULOUS_JAKUB: <more matches exist>
''')
        self.assertEqual(self.console.caperr, '')

    def test_textsearch_default_parameters(self):
        self.execute('"select single"')

        self.fake_search.assert_called_once_with(
            self.connection, '"select single"', packages=None, object_types=None, object_names=None,
            responsibles=None, max_results=50)

    def test_textsearch_all_parameters(self):
        self.execute('victorious', '--package', '$awesome_sapcli', '--package', 'zgreat',
                     '--type', 'clas', '--type', 'PROG', '--name', 'zcl_fabulous_jakub', '--name', 'z_will_win',
                     '--responsible', 'developer', '--responsible', 'jakub', '--max-results', '10')

        self.fake_search.assert_called_once_with(
            self.connection, 'victorious', packages=['$awesome_sapcli', 'zgreat'], object_types=['clas', 'PROG'],
            object_names=['zcl_fabulous_jakub', 'z_will_win'], responsibles=['developer', 'jakub'], max_results=10)

    def test_textsearch_no_results(self):
        self.execute('victorious')

        self.assertEqual(self.console.capout, '')
        self.assertEqual(self.console.caperr, '')

    def test_textsearch_more_results(self):
        self.execute('victorious', hits=[TextSearchHit(f'{self.CLASS_URI}/source/main', 46, 'victorious = abap_true.')],
                     has_more=True)

        self.assertEqual(self.console.capout, 'ZCL_FABULOUS_JAKUB:46: victorious = abap_true.\n')
        self.assertEqual(self.console.caperr,
                         'More results exist: use filters or increase --max-results\n')

    def test_textsearch_empty_text(self):
        with self.assertRaises(SAPCliError) as caught:
            self.execute('  ')

        self.assertEqual(str(caught.exception), 'No text to search for provided')
        self.fake_search.assert_not_called()

    def test_textsearch_zero_max_results(self):
        with self.assertRaises(SAPCliError) as caught:
            self.execute('victorious', '--max-results', '0')

        self.assertEqual(str(caught.exception), 'Maximum number of results must be positive, got: 0')
        self.fake_search.assert_not_called()

    def test_textsearch_name_with_wildcard(self):
        with self.assertRaises(SAPCliError) as caught:
            self.execute('victorious', '--name', 'zcl_fabulous_jakub', '--name', 'zcl_*')

        self.assertEqual(str(caught.exception), 'Object names must not contain wildcards, got: zcl_*')
        self.fake_search.assert_not_called()

    def test_textsearch_name_with_single_character_wildcard(self):
        with self.assertRaises(SAPCliError) as caught:
            self.execute('victorious', '--name', 'z_will_wi?')

        self.assertEqual(str(caught.exception), 'Object names must not contain wildcards, got: z_will_wi?')


class TestAbapShortDumpList(unittest.TestCase):

    def test_list_sends_request(self):
        connection = Connection([Response(text=FIXTURE_DUMPS_FEED, status_code=200)])
        args = parse_args(['shortdumps', 'list'])
        _, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(len(connection.execs), 1)
        self.assertEqual(connection.execs[0].method, 'GET')
        self.assertEqual(connection.execs[0].adt_uri, '/sap/bc/adt/runtime/dumps')

    def test_list_prints_table_with_entries(self):
        connection = Connection([Response(text=FIXTURE_DUMPS_FEED, status_code=200)])
        args = parse_args(['shortdumps', 'list'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        lines = console.capout.strip().split('\n')
        # header + separator + 2 entries
        self.assertEqual(len(lines), 4)
        self.assertIn('Author', lines[0])
        self.assertIn('Title', lines[0])
        self.assertIn('Updated', lines[0])
        self.assertIn('Id', lines[0])

        self.assertIn('DEVELOPER', lines[2])
        # The newline inside the title is replaced with a space
        self.assertIn('CX_SY_ZERODIVIDE Division by zero', lines[2])
        self.assertIn('2024-01-15T10:30:00Z', lines[2])
        # Only the last URL segment of the id is displayed
        self.assertIn('ABC123', lines[2])

        self.assertIn('TESTER', lines[3])
        self.assertIn('DEF456', lines[3])

    def test_list_entry_without_author_does_not_crash(self):
        connection = Connection([Response(text=FIXTURE_DUMPS_FEED_NO_AUTHOR, status_code=200)])
        args = parse_args(['shortdumps', 'list'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        lines = console.capout.strip().split('\n')
        # header + separator + 1 entry
        self.assertEqual(len(lines), 3)
        self.assertIn('ABC123', lines[2])


class TestAbapShortDumpShow(unittest.TestCase):

    def test_show_sends_request(self):
        connection = Connection([Response(text=FIXTURE_DUMP_FORMATTED, status_code=200)])
        args = parse_args(['shortdumps', 'show', 'ABC123'])
        _, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(len(connection.execs), 1)
        self.assertEqual(connection.execs[0].method, 'GET')
        self.assertEqual(connection.execs[0].adt_uri, '/sap/bc/adt/runtime/dump/ABC123/formatted')

    def test_show_prints_output(self):
        connection = Connection([Response(text=FIXTURE_DUMP_FORMATTED, status_code=200)])
        args = parse_args(['shortdumps', 'show', 'ABC123'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(console.capout, FIXTURE_DUMP_FORMATTED + '\n')

    def test_show_empty_id_raises(self):
        args = parse_args(['shortdumps', 'show', '   '])
        _, factory = make_console_factory()
        args.console_factory = factory

        with self.assertRaises(SAPCliError) as caught:
            args.execute(Connection(), args)

        self.assertIn('No dump ID provided', str(caught.exception))


class TestAbapFeedsList(unittest.TestCase):

    def test_list_sends_request(self):
        connection = Connection([Response(text=FIXTURE_FEEDS, status_code=200)])
        args = parse_args(['feeds', 'list'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(len(connection.execs), 1)
        self.assertEqual(connection.execs[0].method, 'GET')
        self.assertEqual(connection.execs[0].adt_uri, '/sap/bc/adt/feeds')

    def test_list_prints_table_with_entries(self):
        connection = Connection([Response(text=FIXTURE_FEEDS, status_code=200)])
        args = parse_args(['feeds', 'list'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        lines = console.capout.strip().split('\n')
        # header + separator + 2 entries
        self.assertEqual(len(lines), 4)
        self.assertIn('Title', lines[0])
        self.assertIn('Id', lines[0])

        self.assertIn('ABAP Runtime Errors', lines[2])
        self.assertIn('/sap/bc/adt/runtime/dumps', lines[2])

        self.assertIn('System Log', lines[3])
        self.assertIn('/sap/bc/adt/runtime/syslog', lines[3])

    def test_list_empty_prints_header_only(self):
        connection = Connection([Response(text=FIXTURE_FEEDS_EMPTY, status_code=200)])
        args = parse_args(['feeds', 'list'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        lines = console.capout.strip().split('\n')
        # header + separator only
        self.assertEqual(len(lines), 2)
        self.assertIn('Title', lines[0])
        self.assertIn('Id', lines[0])


class TestAbapFeedsRead(unittest.TestCase):

    def test_read_sends_request_to_complete_url(self):
        connection = Connection([Response(text=FIXTURE_FEEDS, status_code=200)])
        args = parse_args(['feeds', 'read', '/sap/bc/adt/runtime/syslog'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        self.assertEqual(len(connection.execs), 1)
        self.assertEqual(connection.execs[0].method, 'GET')
        # complete_url=True means the id is used verbatim as the URL
        self.assertEqual(connection.execs[0].adt_uri, '/sap/bc/adt/runtime/syslog')

    def test_read_prints_table_with_entries(self):
        connection = Connection([Response(text=FIXTURE_FEEDS, status_code=200)])
        args = parse_args(['feeds', 'read', '/sap/bc/adt/runtime/syslog'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        lines = console.capout.strip().split('\n')
        self.assertEqual(len(lines), 4)
        self.assertIn('Title', lines[0])
        self.assertIn('Id', lines[0])
        self.assertIn('ABAP Runtime Errors', lines[2])
        self.assertIn('System Log', lines[3])

    def test_read_dumps_feed_redirects_to_dump_list(self):
        connection = Connection([Response(text=FIXTURE_DUMPS_FEED, status_code=200)])
        args = parse_args(['feeds', 'read', '/sap/bc/adt/runtime/dumps'])
        console, factory = make_console_factory()
        args.console_factory = factory

        args.execute(connection, args)

        # The redirect uses the dumps-specific endpoint and columns
        self.assertEqual(len(connection.execs), 1)
        self.assertEqual(connection.execs[0].adt_uri, '/sap/bc/adt/runtime/dumps')

        lines = console.capout.strip().split('\n')
        self.assertIn('Author', lines[0])
        self.assertIn('Updated', lines[0])
        self.assertIn('DEVELOPER', lines[2])

    def test_read_empty_id_raises(self):
        args = parse_args(['feeds', 'read', '   '])
        _, factory = make_console_factory()
        args.console_factory = factory

        with self.assertRaises(SAPCliError) as caught:
            args.execute(Connection(), args)

        self.assertIn('No feed', str(caught.exception))


if __name__ == '__main__':
    unittest.main()
