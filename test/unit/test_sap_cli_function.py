#!/usr/bin/env python3

from argparse import ArgumentParser
import unittest
from unittest.mock import call, patch, Mock, PropertyMock, MagicMock, mock_open
from io import StringIO

import sap.cli._entry
import sap.cli.function
from sap.config import ConfigFile
from sap.http.errors import HTTPRequestError

from infra import execute_find
from mock import ConsoleOutputTestCase, Connection, Response, Request, patch_get_print_console_with_buffer
from fixtures_adt import EMPTY_RESPONSE_OK, LOCK_RESPONSE_OK
from fixtures_adt_wb import RESPONSE_ACTIVATION_OK
from fixtures_adt_function import (
        CLI_CREATE_FUNCTION_GROUP_ADT_XML,
        CREATE_FUNCTION_MODULE_ADT_XML,
        GET_FUNCTION_INCLUDE_ADT_XML,
        GET_FUNCTION_MODULE_ADT_XML,
        GET_FUNCTION_MODULE_RFC_ADT_XML,
        PUT_FUNCITON_MODULE_ADT_XML,
        FAKE_LOCK_HANDLE,
        CREATE_FUNCTION_GROUP_INCLUDE_ADT_XML,
        WRITE_FUNCTION_GROUP_INCLUDE_BODY,
        READ_FUNCTION_GROUP_INCLUDE_BODY,
        FUNCTION_GROUP_INCLUDE_ADT_XML,
        ACTIVATE_FUNCTION_GROUP_INCLUDE_BODY,
        SEARCH_FUNCTION_MODULE_NOT_FOUND_RESPONSE_XML,
        SEARCH_FUNCTION_MODULE_RESPONSE_XML,
        )
from fixtures_adt_objectproperties import FUNCTION_GROUP_OBJECT_PROPERTIES_XML, OBJECT_PROPERTIES_MIME
from fixtures_adt_repository import (
        FUNCTION_GROUP_ROOT_NODESTRUCTURE_OK_RESPONSE,
        FUNCTION_GROUP_OBJECTS_NODESTRUCTURE_OK_RESPONSE,
        PACKAGE_EMPTY_NODESTRUCTURE_OK_RESPONSE,
        )
from fixtures_adt_elementinfo import (
        ELEMENT_INFO_FUNCTION_XML,
        ELEMENT_INFO_TYPEGROUP_XML,
        ELEMENT_INFO_DTEL_XML,
        ELEMENT_INFO_STRUCTURE_XML,
        )

fugr_parser = ArgumentParser()
sap.cli.function.CommandGroupFunctionGroup().install_parser(fugr_parser)

fm_parser = ArgumentParser()
sap.cli.function.CommandGroupFunctionModule().install_parser(fm_parser)

fugri_parser = ArgumentParser()
sap.cli.function.CommandGroupFunctionGroupInclude().install_parser(fugri_parser)


def fugr_parse_args(*argv):
    global fugr_parser
    return fugr_parser.parse_args(argv)


def fm_parse_args(*argv):
    global fm_parser
    return fm_parser.parse_args(argv)


def fugri_parse_args(*argv):
    global fugri_parser
    return fugri_parser.parse_args(argv)


class TestFunctionGroupCreate(unittest.TestCase):

    def test_create_fugr_defaults(self):
        connection = Connection([EMPTY_RESPONSE_OK], user='FILAK')

        args = fugr_parse_args('create', 'ZFG_HELLO_WORLD', 'Hello FUGR!', '$TEST')
        args.execute(connection, args)

        self.assertEqual([(e.method, e.adt_uri) for e in connection.execs], [('POST', '/sap/bc/adt/functions/groups')])

        post_req = connection.execs[0]

        self.assertEqual(sorted(post_req.headers.keys()), ['Content-Type'])
        self.assertEqual(post_req.headers['Content-Type'], 'application/vnd.sap.adt.functions.groups.v3+xml; charset=utf-8')

        self.assertIsNone(post_req.params)

        self.maxDiff = None
        self.assertEqual(post_req.body.decode('utf-8'), CLI_CREATE_FUNCTION_GROUP_ADT_XML)


class TestFunctionGroupList(ConsoleOutputTestCase):

    def list_group(self, responses, *argv):
        connection = Connection(responses)

        args = fugr_parse_args('list', *argv)
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 0)

        return connection

    def test_list(self):
        connection = self.list_group([FUNCTION_GROUP_ROOT_NODESTRUCTURE_OK_RESPONSE,
                                      FUNCTION_GROUP_OBJECTS_NODESTRUCTURE_OK_RESPONSE],
                                     'zfg_awesome_sapcli')

        self.assertEqual(connection.mock_methods(), [('POST', '/sap/bc/adt/repository/nodestructure'),
                                                     ('POST', '/sap/bc/adt/repository/nodestructure')])
        self.assertEqual(connection.execs[0].params, {'parent_name': 'ZFG_AWESOME_SAPCLI',
                                                      'parent_tech_name': 'ZFG_AWESOME_SAPCLI',
                                                      'parent_type': 'FUGR/F',
                                                      'withShortDescriptions': 'false'})

        # The global variable GV_WILL_WIN is only a symbol in the source code
        self.assertConsoleContents(self.console, stdout='''Z_FN_FABULOUS_JAKUB
LZFG_AWESOME_SAPCLITOP
SAPLZFG_AWESOME_SAPCLI
''')

    def test_list_long(self):
        connection = self.list_group([FUNCTION_GROUP_ROOT_NODESTRUCTURE_OK_RESPONSE,
                                      FUNCTION_GROUP_OBJECTS_NODESTRUCTURE_OK_RESPONSE],
                                     'ZFG_AWESOME_SAPCLI', '--long')

        self.assertEqual(connection.execs[0].params['withShortDescriptions'], 'true')
        self.assertEqual(connection.execs[1].params['withShortDescriptions'], 'true')

        self.assertConsoleContents(self.console, stdout='''FUGR/FF  Z_FN_FABULOUS_JAKUB     Jakub is handsome genius
FUGR/I   LZFG_AWESOME_SAPCLITOP  Fantastic declarations
FUGR/PX  SAPLZFG_AWESOME_SAPCLI  
''')

    def test_list_empty(self):
        self.list_group([PACKAGE_EMPTY_NODESTRUCTURE_OK_RESPONSE], 'ZFG_AWESOME_SAPCLI', '--long')

        self.assertConsoleContents(self.console)


class TestFunctionModuleCreate(unittest.TestCase):

    def test_create_func_mod_defaults(self):
        connection = Connection([EMPTY_RESPONSE_OK])

        args = fm_parse_args('create', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD', 'Hello Function!')
        args.execute(connection, args)

        self.assertEqual([(e.method, e.adt_uri) for e in connection.execs], [('POST', '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules')])

        post_req = connection.execs[0]

        self.assertEqual(sorted(post_req.headers.keys()), ['Content-Type'])
        self.assertEqual(post_req.headers['Content-Type'], 'application/vnd.sap.adt.functions.fmodules.v3+xml; charset=utf-8')

        self.assertIsNone(post_req.params)

        self.maxDiff = None
        self.assertEqual(post_req.body.decode('utf-8'), CREATE_FUNCTION_MODULE_ADT_XML)


class TestFunctionModuleWrite(unittest.TestCase):

    def assert_raises_for_invalid_file_name(self, invalid_name, basename=None):
        connection = MagicMock()

        args = fm_parse_args('write', '-', '-', invalid_name)

        with self.assertRaises(sap.cli.core.InvalidCommandLineError) as caught:
            args.execute(connection, args)

        basename = basename if basename is not None else invalid_name

        self.assertEqual(str(caught.exception),
                         f'"{basename}" does not match the pattern FUNCTIONGROUP.fugr.FUNCTIONMODULE.abap')

    def test_write_name_from_invalid_file_name(self):
        self.assert_raises_for_invalid_file_name('')
        self.assert_raises_for_invalid_file_name('.')
        self.assert_raises_for_invalid_file_name('.fugr.module.abap')
        self.assert_raises_for_invalid_file_name('group..module.abap')
        self.assert_raises_for_invalid_file_name('group.fugr.module.txt')
        self.assert_raises_for_invalid_file_name('group.fugr..abap')

    def test_write_name_from_valid_file_name(self):
        connection = Connection([LOCK_RESPONSE_OK, EMPTY_RESPONSE_OK, EMPTY_RESPONSE_OK])

        args = fm_parse_args('write', '-', '-', './src/zfg_hello_world.fugr.z_fn_hello_world.abap')
        with patch('sap.cli.object.open', mock_open(read_data='source code')) as fake_open:
            args.execute(connection, args)

        fake_open.assert_called_once_with('./src/zfg_hello_world.fugr.z_fn_hello_world.abap', 'r', encoding='utf8')

        self.assertEqual([(e.method, e.adt_uri) for e in connection.execs],
                          [('POST', '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world'),
                           ('PUT', '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world/source/main'),
                           ('POST', '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world')])


class TestFunctionModuleChattr(unittest.TestCase):

    def test_fmod_chattr_rfc(self):
        connection = Connection([LOCK_RESPONSE_OK,
                                 Response(text=GET_FUNCTION_MODULE_ADT_XML,
                                          status_code=200,
                                          headers={'Content-Type': 'application/vnd.sap.adt.functions.fmodules.v3+xml; charset=utf-8'}),
                                 EMPTY_RESPONSE_OK,
                                 EMPTY_RESPONSE_OK])

        args = fm_parse_args('chattr', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD', '-t', 'rfc')
        args.execute(connection, args)

        # The attributes must be read under the lock to not overwrite changes made by others in the meantime
        self.assertEqual([(e.method, e.adt_uri, (e.params or {}).get('_action')) for e in connection.execs],
                          [('POST', '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world', 'LOCK'),
                           ('GET', '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world', None),
                           ('PUT', '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world', None),
                           ('POST', '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world', 'UNLOCK')])

        put_req = connection.execs[2]

        self.assertEqual(sorted(put_req.headers.keys()), ['Content-Type'])
        self.assertEqual(put_req.headers['Content-Type'], 'application/vnd.sap.adt.functions.fmodules.v3+xml; charset=utf-8')

        self.assertEqual(sorted(put_req.params.keys()), ['lockHandle'])
        self.assertEqual(put_req.params['lockHandle'], 'win')

        self.maxDiff = None
        self.assertEqual(put_req.body.decode('utf-8'), PUT_FUNCITON_MODULE_ADT_XML)

    def test_fmod_chattr_keeps_rfc_attributes(self):
        connection = Connection([LOCK_RESPONSE_OK,
                                 Response(text=GET_FUNCTION_MODULE_RFC_ADT_XML,
                                          status_code=200,
                                          headers={'Content-Type': 'application/vnd.sap.adt.functions.fmodules.v3+xml; charset=utf-8'}),
                                 EMPTY_RESPONSE_OK,
                                 EMPTY_RESPONSE_OK])

        args = fm_parse_args('chattr', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD', '-t', 'rfc')
        args.execute(connection, args)

        # ADT resets the attributes to their defaults if they are missing in the request
        put_body = connection.execs[2].body.decode('utf-8')
        self.assertIn('fmodule:rfcScope="fromSameSystem"', put_body)
        self.assertIn('fmodule:rfcVersion="fastSerializationRequired"', put_body)

    def test_fmod_chattr_unlocks_if_fetch_fails(self):
        connection = Connection([LOCK_RESPONSE_OK,
                                 Response(text='Server is resting', status_code=500, headers={'Content-Type': 'text/plain'}),
                                 EMPTY_RESPONSE_OK])

        args = fm_parse_args('chattr', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD', '-t', 'rfc')

        with self.assertRaises(HTTPRequestError) as caught:
            args.execute(connection, args)

        self.assertEqual(caught.exception.status_code, 500)
        self.assertEqual([(e.method, (e.params or {}).get('_action')) for e in connection.execs],
                         [('POST', 'LOCK'), ('GET', None), ('POST', 'UNLOCK')])


class TestFunctionGroupIncludeCreate(unittest.TestCase):

    def test_create_fugr_include_defaults(self):
        connection = Connection([EMPTY_RESPONSE_OK], user='FILAK')

        args = fugri_parse_args('create', 'ZFG_HELLO_WORLD', 'ZFG_I_HELLO_WORLD', 'Hello FUGR/I!')
        args.execute(connection, args)

        self.assertEqual([(e.method, e.adt_uri) for e in connection.execs], [('POST', '/sap/bc/adt/functions/groups/zfg_hello_world/includes')])

        post_req = connection.execs[0]

        self.assertEqual(sorted(post_req.headers.keys()), ['Content-Type'])
        self.assertEqual(post_req.headers['Content-Type'], 'application/vnd.sap.adt.functions.fincludes.v2+xml; charset=utf-8')

        self.assertIsNone(post_req.params)

        self.maxDiff = None
        self.assertEqual(post_req.body.decode('utf-8'), CREATE_FUNCTION_GROUP_INCLUDE_ADT_XML)


class TestFunctionGroupIncludeWrite(unittest.TestCase):

    @patch('sap.adt.objects.ADTObject.lock', return_value=FAKE_LOCK_HANDLE)
    @patch('sap.adt.objects.ADTObject.unlock')
    def test_write(self, fake_lock, fake_unlock):
        connection = Connection()

        args = fugri_parse_args('write', 'ZFG_HELLO_WORLD', 'ZFG_I_HELLO_WORLD', '-')
        with patch('sys.stdin', StringIO(WRITE_FUNCTION_GROUP_INCLUDE_BODY)):
            args.execute(connection, args)

        fake_lock.assert_called_once()
        fake_unlock.assert_called_once()

        expected_request = Request(
            adt_uri='/sap/bc/adt/functions/groups/zfg_hello_world/includes/zfg_i_hello_world/source/main',
            method='PUT',
            headers={'Content-Type': 'text/plain; charset=utf-8', 'Accept': 'text/plain'},
            body=bytes(WRITE_FUNCTION_GROUP_INCLUDE_BODY, 'utf-8'),
            params={'lockHandle': FAKE_LOCK_HANDLE}
        )

        self.assertEqual(connection.execs[0], expected_request)


class TestFunctionGroupIncludeRead(unittest.TestCase):

    def test_read(self):
        connection = Connection([
            (
                Response(
                    text=READ_FUNCTION_GROUP_INCLUDE_BODY,
                    status_code=200,
                    headers={'Content-Type': 'text/plain; charset=utf-8'}
                ),
                Request.get(
                    adt_uri='functions/groups/zfg_hello_world/includes/zfg_i_hello_world/source/main',
                    accept='text/plain'
                )
            )
        ], asserter=self)

        args = fugri_parse_args('read', 'ZFG_HELLO_WORLD', 'ZFG_I_HELLO_WORLD')
        with patch('sys.stdin', StringIO(READ_FUNCTION_GROUP_INCLUDE_BODY)) as mock_print:
            args.execute(connection, args)

        expected_stdout = READ_FUNCTION_GROUP_INCLUDE_BODY
        self.assertEqual(mock_print.getvalue(), expected_stdout)


class TestFunctionGroupIncludeActivate(unittest.TestCase):

    def test_activate(self):
        connection = Connection([
            RESPONSE_ACTIVATION_OK,
            Response(text=FUNCTION_GROUP_INCLUDE_ADT_XML, status_code=200, headers={})
        ])

        args = fugri_parse_args('activate', 'ZFG_HELLO_WORLD', 'ZFG_I_HELLO_WORLD')
        args.execute(connection, args)

        expected_request = Request(
            adt_uri='/sap/bc/adt/activation',
            method='POST',
            headers={'Accept': 'application/xml', 'Content-Type': 'application/xml'},
            body=ACTIVATE_FUNCTION_GROUP_INCLUDE_BODY,
            params={'method': 'activate', 'preauditRequested': 'true'}
        )
        self.assertEqual(connection.execs[0], expected_request)


class TestFunctionModuleReadWithDash(unittest.TestCase):

    def test_read_with_dash_group(self):
        connection = Connection([
            Response(text=SEARCH_FUNCTION_MODULE_RESPONSE_XML, status_code=200),
            Response(text='FUNCTION Z_FN_HELLO_WORLD.\nENDFUNCTION.',
                     status_code=200,
                     headers={'Content-Type': 'text/plain; charset=utf-8'})
        ])

        args = fm_parse_args('read', '-', 'Z_FN_HELLO_WORLD')
        with patch('sys.stdin', StringIO('')):
            args.execute(connection, args)

        # First call: search, second call: read source
        self.assertEqual(len(connection.execs), 2)
        self.assertIn('repository/informationsystem/search', connection.execs[0].adt_uri)
        self.assertEqual(connection.execs[1].method, 'GET')
        self.assertIn('/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world', connection.execs[1].adt_uri)


class TestFunctionModuleChattrWithDash(unittest.TestCase):

    def test_fmod_chattr_rfc_with_dash_group(self):
        connection = Connection([
            Response(text=SEARCH_FUNCTION_MODULE_RESPONSE_XML, status_code=200),
            LOCK_RESPONSE_OK,
            Response(text=GET_FUNCTION_MODULE_ADT_XML,
                     status_code=200,
                     headers={'Content-Type': 'application/vnd.sap.adt.functions.fmodules.v3+xml; charset=utf-8'}),
            EMPTY_RESPONSE_OK,
            EMPTY_RESPONSE_OK
        ])

        args = fm_parse_args('chattr', '-', 'Z_FN_HELLO_WORLD', '-t', 'rfc')
        args.execute(connection, args)

        # First call: search, then: POST (lock), GET (fetch), PUT (push), POST (unlock)
        self.assertEqual(len(connection.execs), 5)
        self.assertIn('repository/informationsystem/search', connection.execs[0].adt_uri)
        self.assertEqual(connection.execs[2].method, 'GET')
        self.assertIn('/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world', connection.execs[2].adt_uri)


class TestFunctionModuleActivateWithDash(unittest.TestCase):

    def test_activate_with_dash_group(self):
        connection = Connection([
            Response(text=SEARCH_FUNCTION_MODULE_RESPONSE_XML, status_code=200),
            RESPONSE_ACTIVATION_OK,
            Response(text=GET_FUNCTION_MODULE_ADT_XML, status_code=200, headers={})
        ])

        args = fm_parse_args('activate', '-', 'Z_FN_HELLO_WORLD')
        args.execute(connection, args)

        # First call: search, then activation requests
        self.assertIn('repository/informationsystem/search', connection.execs[0].adt_uri)


class TestFunctionModuleDelete(unittest.TestCase):

    def test_delete_with_group(self):
        connection = Connection([EMPTY_RESPONSE_OK])

        args = fm_parse_args('delete', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD')
        with patch('sap.cli.core.printout'):
            args.execute(connection, args)

        self.assertEqual(len(connection.execs), 1)
        self.assertEqual(connection.execs[0].method, 'POST')
        self.assertIn('deletion/delete', connection.execs[0].adt_uri)
        self.assertIn('/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world',
                      connection.execs[0].body.decode('utf-8'))

    def test_delete_with_dash_group(self):
        connection = Connection([
            Response(text=SEARCH_FUNCTION_MODULE_RESPONSE_XML, status_code=200),
            EMPTY_RESPONSE_OK,
        ])

        args = fm_parse_args('delete', '-', 'Z_FN_HELLO_WORLD')
        with patch('sap.cli.core.printout'):
            args.execute(connection, args)

        self.assertEqual(len(connection.execs), 2)
        self.assertIn('repository/informationsystem/search', connection.execs[0].adt_uri)
        self.assertIn('deletion/delete', connection.execs[1].adt_uri)
        self.assertIn('/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world',
                      connection.execs[1].body.decode('utf-8'))

    def test_delete_more_modules_in_one_group(self):
        connection = Connection([EMPTY_RESPONSE_OK, EMPTY_RESPONSE_OK])

        args = fm_parse_args('delete', 'ZFG_HELLO_WORLD', 'Z_FN_ONE', 'Z_FN_TWO')
        with patch('sap.cli.core.printout'):
            args.execute(connection, args)

        self.assertEqual(len(connection.execs), 2)
        self.assertIn('/fmodules/z_fn_one', connection.execs[0].body.decode('utf-8'))
        self.assertIn('/fmodules/z_fn_two', connection.execs[1].body.decode('utf-8'))


class TestFunctionModuleWhereUsed(unittest.TestCase):

    @patch('sap.adt.whereused.where_used')
    def test_whereused_with_group(self, fake_where_used):
        fake_where_used.return_value = Mock(referenced_objects=[])

        connection = Connection([])
        args = fm_parse_args('whereused', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD')
        with patch_get_print_console_with_buffer():
            args.execute(connection, args)

        fake_where_used.assert_called_once()
        self.assertEqual(fake_where_used.call_args[0][1],
                         '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world')

    @patch('sap.adt.whereused.where_used')
    def test_whereused_with_dash_group(self, fake_where_used):
        fake_where_used.return_value = Mock(referenced_objects=[])

        connection = Connection([Response(text=SEARCH_FUNCTION_MODULE_RESPONSE_XML, status_code=200)])
        args = fm_parse_args('whereused', '-', 'Z_FN_HELLO_WORLD')
        with patch_get_print_console_with_buffer():
            args.execute(connection, args)

        self.assertIn('repository/informationsystem/search', connection.execs[0].adt_uri)
        self.assertEqual(fake_where_used.call_args[0][1],
                         '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world')


class TestFunctionModuleEdit(unittest.TestCase):

    def test_edit_takes_group_and_resolves_function_module(self):
        args = fm_parse_args('edit', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD')
        self.assertEqual(args.group_name, 'ZFG_HELLO_WORLD')
        self.assertEqual(args.name, 'Z_FN_HELLO_WORLD')

        fmodule = sap.cli.function.CommandGroupFunctionModule().instance(Connection([]), args.name, args)
        self.assertEqual(fmodule.full_adt_uri,
                         '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world')

    def test_edit_with_dash_group(self):
        connection = Connection([Response(text=SEARCH_FUNCTION_MODULE_RESPONSE_XML, status_code=200)])

        args = fm_parse_args('edit', '-', 'Z_FN_HELLO_WORLD')
        fmodule = sap.cli.function.CommandGroupFunctionModule().instance(connection, args.name, args)

        self.assertEqual(fmodule.full_adt_uri,
                         '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world')


class TestFunctionModuleOptionalGroup(unittest.TestCase):

    def test_read(self):
        connection = Connection([
            Response(text=SEARCH_FUNCTION_MODULE_RESPONSE_XML, status_code=200),
            Response(text='FUNCTION Z_FN_HELLO_WORLD.\nENDFUNCTION.',
                     status_code=200,
                     headers={'Content-Type': 'text/plain; charset=utf-8'})
        ])

        args = fm_parse_args('read', 'Z_FN_HELLO_WORLD')
        with patch_get_print_console_with_buffer() as fake_console:
            args.execute(connection, args)

        self.assertEqual(connection.mock_methods(),
                         [('GET', '/sap/bc/adt/repository/informationsystem/search'),
                          ('GET', '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world/source/main')])
        self.assertEqual(connection.execs[0].params['query'], 'Z_FN_HELLO_WORLD')
        self.assertEqual(fake_console.capout, 'FUNCTION Z_FN_HELLO_WORLD.\nENDFUNCTION.\n')

    def test_write(self):
        args = fm_parse_args('write', 'Z_FN_HELLO_WORLD', 'jakub.abap', '--activate')

        self.assertEqual((args.group_name, args.name, args.source), ('-', 'Z_FN_HELLO_WORLD', ['jakub.abap']))

    def test_write_name_from_file(self):
        args = fm_parse_args('write', '-', 'zfg_hello_world.fugr.z_fn_hello_world.abap')

        self.assertEqual((args.group_name, args.name, args.source),
                         ('-', '-', ['zfg_hello_world.fugr.z_fn_hello_world.abap']))

    def test_write_with_group(self):
        args = fm_parse_args('write', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD', 'jakub.abap')

        self.assertEqual((args.group_name, args.name, args.source), ('ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD', ['jakub.abap']))

    def test_activate(self):
        args = fm_parse_args('activate', 'Z_FN_HELLO_WORLD')

        self.assertEqual((args.group_name, args.name), ('-', ['Z_FN_HELLO_WORLD']))

    def test_activate_more_names_needs_group(self):
        args = fm_parse_args('activate', '-', 'Z_FN_ONE', 'Z_FN_TWO')

        self.assertEqual((args.group_name, args.name), ('-', ['Z_FN_ONE', 'Z_FN_TWO']))

    def test_delete(self):
        args = fm_parse_args('delete', 'Z_FN_HELLO_WORLD')

        self.assertEqual((args.group_name, args.name), ('-', ['Z_FN_HELLO_WORLD']))

    def test_whereused(self):
        args = fm_parse_args('whereused', 'Z_FN_HELLO_WORLD')

        self.assertEqual((args.group_name, args.name), ('-', 'Z_FN_HELLO_WORLD'))

    def test_edit(self):
        args = fm_parse_args('edit', 'Z_FN_HELLO_WORLD')

        self.assertEqual((args.group_name, args.name), ('-', 'Z_FN_HELLO_WORLD'))

    def test_properties(self):
        args = fm_parse_args('properties', 'Z_FN_HELLO_WORLD')

        self.assertEqual((args.group_name, args.name), ('-', 'Z_FN_HELLO_WORLD'))

    def test_chattr(self):
        args = fm_parse_args('chattr', 'Z_FN_HELLO_WORLD', '-t', 'rfc')

        self.assertEqual((args.group_name, args.name), ('-', 'Z_FN_HELLO_WORLD'))

    def test_create_needs_group(self):
        with patch('sys.stderr', new_callable=StringIO) as fake_stderr, self.assertRaises(SystemExit):
            fm_parse_args('create', 'Z_FN_HELLO_WORLD', 'Hello Function!')

        self.assertIn('the following arguments are required: description', fake_stderr.getvalue())


class TestFunctionModuleLogonGroup(unittest.TestCase):
    """The logon group from the global option --group, the environment variable
       SAP_GROUP, or the configuration file has nothing to do with the function
       group.
    """

    def parse_command_line(self, *argv, config=None):
        argv = ['sapcli', '--ashost', 'victorious', '--client', '001', '--user', 'jakub', '--password', 'best', *argv]

        with patch('sap.cli._entry.ConfigFile.load', return_value=ConfigFile(config or {}, 'config.yml')):
            return sap.cli._entry.parse_command_line(argv)

    @patch.dict('os.environ', {}, clear=True)
    def test_omitted_function_group(self):
        args = self.parse_command_line('--group', 'PUBLIC', 'functionmodule', 'read', 'Z_FN_HELLO_WORLD')

        self.assertEqual((args.group, args.group_name), ('PUBLIC', '-'))

    @patch.dict('os.environ', {}, clear=True)
    def test_explicit_function_group(self):
        args = self.parse_command_line('--group', 'PUBLIC', 'functionmodule', 'read', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD')

        self.assertEqual((args.group, args.group_name), ('PUBLIC', 'ZFG_HELLO_WORLD'))

    @patch.dict('os.environ', {}, clear=True)
    def test_create(self):
        args = self.parse_command_line('--group', 'PUBLIC', 'functionmodule', 'create', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD',
                                       'Hello Function!')

        self.assertEqual((args.group, args.group_name), ('PUBLIC', 'ZFG_HELLO_WORLD'))

    @patch.dict('os.environ', {}, clear=True)
    def test_chattr(self):
        args = self.parse_command_line('--group', 'PUBLIC', 'functionmodule', 'chattr', 'Z_FN_HELLO_WORLD', '-t', 'rfc')

        self.assertEqual((args.group, args.group_name), ('PUBLIC', '-'))

    @patch.dict('os.environ', {'SAP_GROUP': 'PUBLIC'}, clear=True)
    def test_environment_variable(self):
        args = self.parse_command_line('functionmodule', 'read', 'Z_FN_HELLO_WORLD')

        self.assertEqual((args.group, args.group_name), ('PUBLIC', '-'))

    @patch.dict('os.environ', {}, clear=True)
    def test_configuration_file(self):
        args = self.parse_command_line('functionmodule', 'read', 'Z_FN_HELLO_WORLD', config={
            'current-context': 'dev',
            'connections': {'a4h': {'ashost': 'victorious', 'client': '001', 'group': 'PUBLIC'}},
            'users': {'jakub': {'user': 'jakub'}},
            'contexts': {'dev': {'connection': 'a4h', 'user': 'jakub'}}})

        self.assertEqual((args.group, args.group_name), ('PUBLIC', '-'))


class TestFunctionModuleGroupHelp(unittest.TestCase):

    def setUp(self):
        self.group = sap.cli.function.CommandGroupFunctionModule()

    def test_summary(self):
        self.assertEqual(self.group.summary, 'Function modules')

    def test_details_explain_function_group(self):
        self.assertIn('sapcli finds the function group on its own', self.group.details)
        self.assertIn('sapcli functionmodule read Z_FUNCTION_MODULE\n', self.group.details)
        self.assertIn('sapcli functionmodule read - Z_FUNCTION_MODULE\n', self.group.details)

    def test_details_explain_when_group_is_needed(self):
        self.assertIn('Use - if you give several function modules or files.', self.group.details)
        self.assertIn('Only the command create requires the name', self.group.details)

    def test_details_explain_how_to_get_function_group(self):
        self.assertIn('sapcli functionmodule properties Z_FUNCTION_MODULE', self.group.details)

    def test_list_of_commands_mentions_function_group(self):
        self.assertIn('properties Prints out properties of the given function module: function group, package,',
                      ' '.join(fm_parser.format_help().split()))


class TestFunctionModuleArgumentHelp(unittest.TestCase):

    def get_help(self, command):
        with patch('sys.stdout', new_callable=StringIO) as fake_stdout, self.assertRaises(SystemExit):
            fm_parse_args(command, '--help')

        return ' '.join(fake_stdout.getvalue().split())

    def test_create_does_not_offer_group_resolution(self):
        help_text = self.get_help('create')

        self.assertIn('group_name Function Group name name', help_text)
        self.assertNotIn('resolve', help_text)

    def test_read_offers_group_resolution(self):
        help_text = self.get_help('read')

        self.assertIn('[group_name] name', help_text)
        self.assertIn('group_name Function Group name; resolved automatically if omitted or - name', help_text)

    def test_chattr_offers_group_resolution(self):
        help_text = self.get_help('chattr')

        self.assertIn('[group_name] name', help_text)
        self.assertIn('group_name Function Group name; resolved automatically if omitted or - name', help_text)

    def test_activate_requires_group_for_more_names(self):
        self.assertIn('group_name Function Group name; resolved automatically if omitted or -; '
                      'it cannot be omitted if more names are given name', self.get_help('activate'))

    def test_delete_requires_group_for_more_names(self):
        self.assertIn('group_name Function Group name; resolved automatically if omitted or -; '
                      'it cannot be omitted if more names are given name', self.get_help('delete'))

    def test_write_requires_group_for_more_files(self):
        self.assertIn('group_name Function Group name; resolved automatically if omitted or -; '
                      'it cannot be omitted if more files are given name', self.get_help('write'))

    def test_create_describes_name(self):
        self.assertIn('name Function Module name', self.get_help('create'))

    def test_read_describes_name(self):
        self.assertIn('name Function Module name', self.get_help('read'))

    def test_activate_describes_name(self):
        self.assertIn('name Function Module name', self.get_help('activate'))

    def test_delete_describes_name(self):
        self.assertIn('name Function Module name', self.get_help('delete'))

    def test_whereused_describes_name(self):
        self.assertIn('name Function Module name', self.get_help('whereused'))

    def test_edit_describes_name(self):
        self.assertIn('name Function Module name', self.get_help('edit'))

    def test_properties_describes_name(self):
        self.assertIn('name Function Module name', self.get_help('properties'))

    def test_write_describes_name_from_file(self):
        self.assertIn('name Function Module name or - for getting it from the source file name', self.get_help('write'))


class TestFunctionModuleProperties(ConsoleOutputTestCase):

    def test_properties(self):
        connection = Connection([
            Response(text=GET_FUNCTION_MODULE_ADT_XML, status_code=200, headers={}),
            Response(text=FUNCTION_GROUP_OBJECT_PROPERTIES_XML, status_code=200,
                     headers={'Content-Type': OBJECT_PROPERTIES_MIME})])

        args = fm_parse_args('properties', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 0)
        self.assertEqual(connection.execs[1].params,
                         {'uri': '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world'})
        # API State is not printed because it belongs to the Function Group
        self.assertConsoleContents(self.console, stdout='''Name                  : Z_FN_HELLO_WORLD
Type                  : FUGR/FF
Description           : You cannot stop me!
Version               : inactive
Package               : $TEST
Application Component : - (No application component assigned)
Software Component    : LOCAL (Local Development)
Created               : 2019-04-24
Changed               : 2019-04-24 18:19:16 by DEVELOPER
ABAP Language Version : Standard ABAP
Function Group        : ZFG_HELLO_WORLD
Processing Type       : normal
''')

    def test_properties_rfc(self):
        connection = Connection([
            Response(text=GET_FUNCTION_MODULE_RFC_ADT_XML, status_code=200, headers={}),
            Response(text=FUNCTION_GROUP_OBJECT_PROPERTIES_XML, status_code=200,
                     headers={'Content-Type': OBJECT_PROPERTIES_MIME})])

        args = fm_parse_args('properties', 'ZFG_HELLO_WORLD', 'Z_FN_HELLO_WORLD')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 0)
        self.assertConsoleContents(self.console, stdout='''Name                   : Z_FN_HELLO_WORLD
Type                   : FUGR/FF
Description            : You cannot stop me!
Version                : inactive
Package                : $TEST
Application Component  : - (No application component assigned)
Software Component     : LOCAL (Local Development)
Created                : 2019-04-24
Changed                : 2019-04-24 18:19:16 by DEVELOPER
ABAP Language Version  : Standard ABAP
Function Group         : ZFG_HELLO_WORLD
Processing Type        : rfc
RFC Scope              : fromSameSystem
RFC Interface Contract : fastSerializationRequired
''')

    def test_properties_named_as_group(self):
        connection = Connection([
            Response(text=GET_FUNCTION_MODULE_ADT_XML.replace('Z_FN_HELLO_WORLD', 'ZFG_HELLO_WORLD'),
                     status_code=200, headers={}),
            Response(text=FUNCTION_GROUP_OBJECT_PROPERTIES_XML, status_code=200,
                     headers={'Content-Type': OBJECT_PROPERTIES_MIME})])

        args = fm_parse_args('properties', 'ZFG_HELLO_WORLD', 'ZFG_HELLO_WORLD')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 0)
        self.assertIn('Type                  : FUGR/FF\n', self.console.capout)
        self.assertNotIn('API State', self.console.capout)

    def test_properties_resolve_group(self):
        connection = Connection([
            Response(text=SEARCH_FUNCTION_MODULE_RESPONSE_XML, status_code=200),
            Response(text=GET_FUNCTION_MODULE_ADT_XML, status_code=200, headers={}),
            Response(text=FUNCTION_GROUP_OBJECT_PROPERTIES_XML, status_code=200,
                     headers={'Content-Type': OBJECT_PROPERTIES_MIME})])

        args = fm_parse_args('properties', '-', 'Z_FN_HELLO_WORLD')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 0)
        self.assertEqual(connection.execs[2].params,
                         {'uri': '/sap/bc/adt/functions/groups/zfg_hello_world/fmodules/z_fn_hello_world'})

    def test_properties_resolve_group_not_found(self):
        connection = Connection([
            Response(text=SEARCH_FUNCTION_MODULE_NOT_FOUND_RESPONSE_XML, status_code=200)])

        args = fm_parse_args('properties', '-', 'Z_FN_VICTORIOUS')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 10)
        self.assertEqual(len(connection.execs), 1)
        self.assertConsoleContents(self.console, stderr='''Could not find function module "Z_FN_VICTORIOUS" in the system
''')

    def test_properties_resolve_group_search_failure(self):
        connection = Connection([
            Response(text='Search is resting', status_code=500, headers={'Content-Type': 'text/plain'})])

        args = fm_parse_args('properties', '-', 'Z_FN_HELLO_WORLD')
        args.console_factory = lambda: self.console

        with self.assertRaises(HTTPRequestError) as caught:
            args.execute(connection, args)

        self.assertEqual(caught.exception.status_code, 500)
        self.assertConsoleContents(self.console)


class TestFunctionGroupIncludeProperties(ConsoleOutputTestCase):

    def test_properties(self):
        connection = Connection([
            Response(text=GET_FUNCTION_INCLUDE_ADT_XML, status_code=200, headers={}),
            Response(text=FUNCTION_GROUP_OBJECT_PROPERTIES_XML, status_code=200,
                     headers={'Content-Type': OBJECT_PROPERTIES_MIME})])

        args = fugri_parse_args('properties', 'ZFG_HELLO_WORLD', 'ZFI_HELLO_WORLD')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 0)
        self.assertEqual(connection.execs[1].params,
                         {'uri': '/sap/bc/adt/functions/groups/zfg_hello_world/includes/zfi_hello_world'})
        # API State is not printed because it belongs to the Function Group
        self.assertConsoleContents(self.console, stdout='''Name                  : ZFI_HELLO_WORLD
Type                  : FUGR/I
Description           : Hello Include!
Version               : inactive
Package               : $TEST
Application Component : - (No application component assigned)
Software Component    : LOCAL (Local Development)
Created               : 2019-04-24
Changed               : 2019-04-24 18:19:16 by DEVELOPER
ABAP Language Version : Standard ABAP
Function Group        : ZFG_HELLO_WORLD
''')

    def test_properties_named_as_group(self):
        connection = Connection([
            Response(text=GET_FUNCTION_INCLUDE_ADT_XML.replace('ZFI_HELLO_WORLD', 'ZFG_HELLO_WORLD'),
                     status_code=200, headers={}),
            Response(text=FUNCTION_GROUP_OBJECT_PROPERTIES_XML, status_code=200,
                     headers={'Content-Type': OBJECT_PROPERTIES_MIME})])

        args = fugri_parse_args('properties', 'ZFG_HELLO_WORLD', 'ZFG_HELLO_WORLD')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 0)
        self.assertIn('Type                  : FUGR/I\n', self.console.capout)
        self.assertNotIn('API State', self.console.capout)


class TestFunctionModuleDescribe(ConsoleOutputTestCase):

    def test_describe_does_not_need_group(self):
        connection = Connection([Response(text=ELEMENT_INFO_FUNCTION_XML,
                                          content_type='application/vnd.sap.adt.elementinfo+xml')])

        args = fm_parse_args('describe', 'tms_cfg_read_local_config')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 0)
        self.assertEqual([request.params for request in connection.execs],
                         [{'fullname': r'\FU:TMS_CFG_READ_LOCAL_CONFIG'}])
        self.assertTrue(self.console.capout.startswith('FUNCTION TMS_CFG_READ_LOCAL_CONFIG\n'))

    def test_resolve_types(self):
        connection = Connection([Response(text=xml, content_type='application/vnd.sap.adt.elementinfo+xml')
                                 for xml in (ELEMENT_INFO_FUNCTION_XML, ELEMENT_INFO_TYPEGROUP_XML, ELEMENT_INFO_DTEL_XML,
                                             ELEMENT_INFO_DTEL_XML, ELEMENT_INFO_STRUCTURE_XML)])

        args = fm_parse_args('describe', 'TMS_CFG_READ_LOCAL_CONFIG', '--resolve-types')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 0)
        self.assertIn('  EV_DOMAIN_NAME      TYPE TMSDOMNAM  -> CHAR(10)\n', self.console.capout)

    def test_not_found(self):
        connection = Connection([Response(text='', status_code=200, headers={})])

        args = fm_parse_args('describe', 'Z_NO_PAIN_NO_GAIN')
        args.console_factory = lambda: self.console
        exit_code = args.execute(connection, args)

        self.assertEqual(exit_code, 10)
        self.assertConsoleContents(self.console, stderr='No element info found for \\FU:Z_NO_PAIN_NO_GAIN\n')


class TestFunctionGroupFind(unittest.TestCase):

    def test_find_searches_only_own_type(self):
        params = execute_find(fugr_parse_args('find', 'awesome'))

        self.assertEqual(params['objectType'], 'FUGR')
        self.assertEqual(params['query'], 'awesome*')


class TestFunctionModuleFind(unittest.TestCase):

    def test_find_searches_only_own_type(self):
        params = execute_find(fm_parse_args('find', 'awesome'))

        self.assertEqual(params['objectType'], 'FUGR/FF')
        self.assertEqual(params['query'], 'awesome*')


if __name__ == '__main__':
    unittest.main()
