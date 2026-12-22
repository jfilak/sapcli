#!/usr/bin/env python3

import unittest
from argparse import ArgumentParser
from unittest.mock import patch, Mock
from io import StringIO
from types import SimpleNamespace

from sap.errors import SAPCliError
import sap.cli.cts

from mock import Connection, Response, ConsoleOutputTestCase, PatcherTestCase
from fixtures_adt import (
    TASK_NUMBER,
    TRANSPORT_NUMBER,
    TASK_RELEASE_OK_RESPONSE,
    TRASNPORT_RELEASE_OK_RESPONSE,
    SHORTENED_WORKBENCH_XML
)
from fixtures_adt_system import RESPONSE_SYSTEM_INFORMATION, RESPONSE_JSON_SYSTEM_INFORMATION


parser = ArgumentParser()
sap.cli.cts.CommandGroup().install_parser(parser)


def parse_args(*argv):
    return parser.parse_args(argv)


class TestCTSCreate(unittest.TestCase):

    def test_create_invalid_request_type(self):
        with self.assertRaises(SAPCliError) as cm:
            sap.cli.cts.create(None, SimpleNamespace(type='foo', transport_type='workbench'))

        self.assertEqual(str(cm.exception), 'Internal error: unknown request type: foo')

    @patch('sap.cli.cts.WorkbenchTransport')
    def test_create_transport(self, fake_transport):
        def mock_transport(*args, **kwargs):
            ret = Mock()
            ret.create.return_value = SimpleNamespace(number='NPLK000018', data='''<?xml version="1.0" encoding="utf-8"?><tm:root tm:useraction="newrequest" xmlns:tm="http://www.sap.com/cts/adt/tm"><tm:request tm:number="NPLK000018" tm:parent="" tm:desc="spacli transport" tm:type="K" tm:target="LOCAL" tm:target_desc="" tm:cts_project="" tm:cts_project_desc="" tm:uri="/sap/bc/adt/vit/wb/object_type/%20%20%20%20rq/object_name/NPLK000018"><tm:long_desc/><atom:link href="/sap/bc/adt/cts/transportrequests/NPLK000018" rel="http://www.sap.com/cts/relations/adturi" type="application/vnd.sap.adt.transportrequests.v1+xml" title="Transport Organizer ADT URI" xmlns:atom="http://www.w3.org/2005/Atom"/><atom:link href="/sap/bc/adt/vit/wb/object_type/%20%20%20%20rq/object_name/NPLK000018" rel="http://www.sap.com/cts/relations/vituri" type="application/vnd.sap.sapgui" title="Transport Organizer VIT URI" xmlns:atom="http://www.w3.org/2005/Atom"/></tm:request></tm:root>''')

            return ret

        fake_transport.side_effect = mock_transport

        connection = Mock()

        args = parse_args('create', 'transport', '-d', 'my transport')
        with patch('sap.cli.core.printout') as fake_print:
            args.execute(connection, args)

        fake_print.assert_called_once_with('NPLK000018')

    @patch('sap.cli.cts.WorkbenchTransport')
    def test_create_transport_with_transport_type_customizing(self, fake_transport):
        """Test creating transport with --transport-type customizing"""
        def mock_transport(*args, **kwargs):
            ret = Mock()
            ret.create.return_value = SimpleNamespace(number='NPLK000019', data='...')
            return ret

        fake_transport.side_effect = mock_transport

        connection = Mock()

        args = parse_args('create', 'transport', '-d', 'my customizing transport', '--transport-type', 'customizing')
        with patch('sap.cli.core.printout') as fake_print:
            args.execute(connection, args)

        fake_print.assert_called_once_with('NPLK000019')
        # Verify the transport was created with tmtype='W' (customizing)
        fake_transport.assert_called_once()
        call_kwargs = fake_transport.call_args[1]
        self.assertEqual(call_kwargs['tmtype'], 'W')

    @patch('sap.cli.cts.WorkbenchTransport')
    def test_create_transport_with_transport_type_workbench(self, fake_transport):
        """Test creating transport with --transport-type workbench"""
        def mock_transport(*args, **kwargs):
            ret = Mock()
            ret.create.return_value = SimpleNamespace(number='NPLK000020', data='...')
            return ret

        fake_transport.side_effect = mock_transport

        connection = Mock()

        args = parse_args('create', 'transport', '-d', 'my workbench transport', '--transport-type', 'workbench')
        with patch('sap.cli.core.printout') as fake_print:
            args.execute(connection, args)

        fake_print.assert_called_once_with('NPLK000020')
        # Verify the transport was created with tmtype='K' (workbench)
        fake_transport.assert_called_once()
        call_kwargs = fake_transport.call_args[1]
        self.assertEqual(call_kwargs['tmtype'], 'K')

    @patch('sap.cli.cts.WorkbenchTransport')
    def test_create_transport_with_transport_type_transport_of_copies(self, fake_transport):
        """Test creating transport with --transport-type transport-of-copies"""
        def mock_transport(*args, **kwargs):
            ret = Mock()
            ret.create.return_value = SimpleNamespace(number='NPLK000021', data='...')
            return ret

        fake_transport.side_effect = mock_transport

        connection = Mock()

        args = parse_args('create', 'transport', '-d', 'my transport of copies', '--transport-type', 'transport-of-copies')
        with patch('sap.cli.core.printout') as fake_print:
            args.execute(connection, args)

        fake_print.assert_called_once_with('NPLK000021')
        # Verify the transport was created with tmtype='T' (transport-of-copies)
        fake_transport.assert_called_once()
        call_kwargs = fake_transport.call_args[1]
        self.assertEqual(call_kwargs['tmtype'], 'T')

    @patch('sap.cli.cts.WorkbenchTransport')
    def test_create_transport_default_type_is_workbench(self, fake_transport):
        """Test that default transport type is workbench (K)"""
        def mock_transport(*args, **kwargs):
            ret = Mock()
            ret.create.return_value = SimpleNamespace(number='NPLK000022', data='...')
            return ret

        fake_transport.side_effect = mock_transport

        connection = Mock()

        # No --transport-type specified
        args = parse_args('create', 'transport', '-d', 'my transport')
        with patch('sap.cli.core.printout'):
            args.execute(connection, args)

        fake_transport.assert_called_once()
        call_kwargs = fake_transport.call_args[1]
        self.assertEqual(call_kwargs['tmtype'], 'K')

    @patch('sap.cli.cts.WorkbenchTask')
    def test_create_task(self, fake_task):
        fake_task.return_value.create.return_value = SimpleNamespace(number='NPLK000030', data='...')

        connection = Mock()
        connection.authenticated_user = 'developer'

        args = parse_args('create', 'task', '--transport', 'nplk000018')
        with patch('sap.cli.core.printout') as fake_print:
            args.execute(connection, args)

        fake_task.assert_called_once()
        self.assertEqual(fake_task.call_args[0], ('NPLK000018', None, connection, None))
        self.assertEqual(fake_task.call_args[1]['owner'], 'DEVELOPER')
        fake_print.assert_called_once_with('NPLK000030')

    @patch('sap.cli.cts.WorkbenchTask')
    def test_create_task_with_owner(self, fake_task):
        fake_task.return_value.create.return_value = SimpleNamespace(number='NPLK000030', data='...')

        connection = Mock()
        connection.user = 'developer'

        args = parse_args('create', 'task', '--transport', 'NPLK000018', '--owner', 'anzeiger')
        with patch('sap.cli.core.printout') as fake_print:
            args.execute(connection, args)

        self.assertEqual(fake_task.call_args[1]['owner'], 'ANZEIGER')
        fake_task.return_value.create.assert_called_once_with()
        fake_print.assert_called_once_with('NPLK000030')

    def test_create_task_without_transport(self):
        args = parse_args('create', 'task')

        with self.assertRaises(sap.cli.core.InvalidCommandLineError) as cm:
            args.execute(Mock(), args)

        self.assertEqual(str(cm.exception), 'Creating a task requires the parent transport: --transport NUMBER')

    def test_create_task_with_invalid_transport(self):
        connection = Connection()
        args = parse_args('create', 'task', '--transport', '..', '--owner', 'jakub')

        with self.assertRaises(SAPCliError) as cm:
            args.execute(connection, args)

        self.assertEqual(str(cm.exception),
                         "Invalid transport number: '..' - expected format: <SID>K<6 characters>, e.g. NPLK900001")
        self.assertEqual(connection.execs, [])

    def test_create_transport_with_parent_transport(self):
        args = parse_args('create', 'transport', '--transport', 'NPLK000018')

        with self.assertRaises(sap.cli.core.InvalidCommandLineError) as cm:
            args.execute(Mock(), args)

        self.assertEqual(str(cm.exception), '--transport can be used only when creating a task')

    @patch('sap.cli.cts.WorkbenchTransport')
    def test_create_transport_with_owner(self, fake_transport):
        fake_transport.return_value.create.return_value = SimpleNamespace(number='NPLK000031', data='...')

        connection = Mock()
        connection.user = 'developer'

        args = parse_args('create', 'transport', '-d', 'my transport', '--owner', 'anzeiger')
        with patch('sap.cli.core.printout') as fake_print:
            args.execute(connection, args)

        self.assertEqual(fake_transport.call_args[1]['owner'], 'ANZEIGER')
        fake_transport.return_value.create.assert_called_once_with()
        fake_print.assert_called_once_with('NPLK000031')

    @patch('sap.cli.cts.WorkbenchTransport')
    @patch('sap.adt.system.get_information')
    def test_create_transport_owner_from_system_if_user_unknown(self, fake_get_information, fake_transport):
        # SSO logon: the configured user is only a hint
        fake_transport.return_value.create.return_value = SimpleNamespace(number='NPLK000032', data='...')
        fake_get_information.return_value.get.return_value = 'ssouser'

        connection = Mock()
        connection.user = 'jakub_the_great'
        connection.authenticated_user = None

        args = parse_args('create', 'transport', '-d', 'my transport')
        with patch('sap.cli.core.printout'):
            args.execute(connection, args)

        fake_get_information.return_value.get.assert_called_once_with('userName')
        self.assertEqual(fake_transport.call_args[1]['owner'], 'SSOUSER')


class TestCTSRelease(ConsoleOutputTestCase, PatcherTestCase):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        PatcherTestCase.__init__(self)

    def tearDown(self):
        try:
            PatcherTestCase.unpatch_all(self)
        finally:
            super().tearDown()

    def setUp(self):
        ConsoleOutputTestCase.setUp(self)
        self.patch_console(console=self.console)

        self.connection = Connection()

    def test_release_invalid_request_type(self):
        with self.assertRaises(SAPCliError) as cm:
            sap.cli.cts.release(None, SimpleNamespace(type='foo', number='WHATEVER', recursive=False))

        self.assertEqual(str(cm.exception), 'Internal error: unknown request type: foo')

    def release(self, **kwargs):
        sap.cli.cts.release(self.connection, SimpleNamespace(**kwargs))

    def do_check_command_release(self, request_type, number, response):
        self.connection.set_responses(
            Response(response, 200, {})
        )

        self.release(type=request_type, number=number, recursive=False)

        self.assertEqual(
            [request.adt_uri for request in self.connection.execs],
            [f'/sap/bc/adt/cts/transportrequests/{number}/newreleasejobs']
        )

        self.assertConsoleContents(self.console, stdout=f'''Releasing {number}
Transport request/task {number} was successfully released
''')

    def test_release_transport(self):
        self.do_check_command_release('transport', TRANSPORT_NUMBER, TRASNPORT_RELEASE_OK_RESPONSE)

    def test_release_task(self):
        self.do_check_command_release('task', TASK_NUMBER, TASK_RELEASE_OK_RESPONSE)

    def test_release_lowercase_number(self):
        self.connection.set_responses(
            Response(TRASNPORT_RELEASE_OK_RESPONSE, 200, {})
        )

        self.release(type='transport', number=TRANSPORT_NUMBER.lower(), recursive=False)

        self.assertEqual(
            [(request.method, request.adt_uri) for request in self.connection.execs],
            [('POST', f'/sap/bc/adt/cts/transportrequests/{TRANSPORT_NUMBER}/newreleasejobs')]
        )

    @patch('sap.adt.cts.AbstractWorkbenchRequest.fetch')
    def test_recursive_release(self, fake_fetch):
        self.connection.set_responses(
            Response(TRASNPORT_RELEASE_OK_RESPONSE, 200, {})
        )

        self.release(type='transport', number=TRANSPORT_NUMBER, recursive=True)
        self.assertConsoleContents(self.console, stdout=f'''Fetching details of {TRANSPORT_NUMBER} because of recursive execution
Releasing {TRANSPORT_NUMBER}
Transport request/task {TRANSPORT_NUMBER} was successfully released
''')
        fake_fetch.assert_called_once()


class TestCTSDelete(ConsoleOutputTestCase, PatcherTestCase):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        PatcherTestCase.__init__(self)

    def tearDown(self):
        try:
            PatcherTestCase.unpatch_all(self)
        finally:
            super().tearDown()

    def setUp(self):
        ConsoleOutputTestCase.setUp(self)
        self.patch_console(console=self.console)

        self.connection = Connection()

    def test_delete_invalid_request_type(self):
        with self.assertRaises(SAPCliError) as cm:
            sap.cli.cts.delete(None, SimpleNamespace(type='foo', number='WHATEVER', recursive=False))

        self.assertEqual(str(cm.exception), 'Internal error: unknown request type: foo')

    def delete(self, **kwargs):
        sap.cli.cts.delete(self.connection, SimpleNamespace(**kwargs))

    def do_check_command_delete(self, request_type, number):
        self.delete(type=request_type, number=number, recursive=False)

        self.assertEqual(
            [(request.method, request.adt_uri) for request in self.connection.execs],
            [('DELETE', f'/sap/bc/adt/cts/transportrequests/{number}')]
        )

        self.assertConsoleContents(self.console, stdout=f'''Deleting {number}
Deleted {number}
''')

    def test_delete_transport(self):
        self.do_check_command_delete('transport', TRANSPORT_NUMBER)

    def test_delete_task(self):
        self.do_check_command_delete('task', TASK_NUMBER)

    def test_delete_lowercase_number(self):
        self.delete(type='transport', number=TRANSPORT_NUMBER.lower(), recursive=False)

        self.assertEqual(
            [(request.method, request.adt_uri) for request in self.connection.execs],
            [('DELETE', f'/sap/bc/adt/cts/transportrequests/{TRANSPORT_NUMBER}')]
        )

    @patch('sap.adt.cts.AbstractWorkbenchRequest.fetch')
    def test_recursive_delete(self, fake_fetch):
        self.delete(type='transport', number=TRANSPORT_NUMBER, recursive=True)
        self.assertConsoleContents(self.console, stdout=f'''Fetching details of {TRANSPORT_NUMBER} because of recursive execution
Deleting {TRANSPORT_NUMBER}
Deleted {TRANSPORT_NUMBER}
''')
        fake_fetch.assert_called_once()


class TestCTSReassign(ConsoleOutputTestCase, PatcherTestCase):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        PatcherTestCase.__init__(self)

    def tearDown(self):
        try:
            PatcherTestCase.unpatch_all(self)
        finally:
            super().tearDown()

    def setUp(self):
        ConsoleOutputTestCase.setUp(self)
        self.patch_console(console=self.console)

        self.connection = Connection()

    def test_reassign_invalid_request_type(self):
        with self.assertRaises(SAPCliError) as cm:
            sap.cli.cts.reassign(None, SimpleNamespace(owner='someone', type='foo', number='WHATEVER', recursive=False))

        self.assertEqual(str(cm.exception), 'Internal error: unknown request type: foo')

    def reassign(self, **kwargs):
        sap.cli.cts.reassign(self.connection, SimpleNamespace(**kwargs))

    def do_check_command_reassign(self, request_type, number):
        self.reassign(owner='someone', type=request_type, number=number, recursive=False)

        self.assertEqual(
            [(request.method, request.adt_uri) for request in self.connection.execs],
            [('PUT', f'/sap/bc/adt/cts/transportrequests/{number}')]
        )

        self.assertConsoleContents(self.console, stdout=f'''Re-assigning {number}
Re-assigned {number}
''')

    def test_reassign_transport(self):
        self.do_check_command_reassign('transport', TRANSPORT_NUMBER)

    def test_reassign_task(self):
        self.do_check_command_reassign('task', TASK_NUMBER)

    def test_reassign_lowercase_number(self):
        self.reassign(owner='someone', type='transport', number=TRANSPORT_NUMBER.lower(), recursive=False)

        self.assertEqual(
            [(request.method, request.adt_uri) for request in self.connection.execs],
            [('PUT', f'/sap/bc/adt/cts/transportrequests/{TRANSPORT_NUMBER}')]
        )

    @patch('sap.adt.cts.AbstractWorkbenchRequest.fetch')
    def test_recursive_reassign(self, fake_fetch):
        self.reassign(owner='someone', type='transport', number=TRANSPORT_NUMBER, recursive=True)
        self.assertConsoleContents(self.console, stdout=f'''Fetching details of {TRANSPORT_NUMBER} because of recursive execution
Re-assigning {TRANSPORT_NUMBER}
Re-assigned {TRANSPORT_NUMBER}
''')
        fake_fetch.assert_called_once()


class TestCTSList(unittest.TestCase):

    def do_workbench_list_output(self, request_type, recursive):
        connection = Connection([Response(SHORTENED_WORKBENCH_XML, 200, {})])

        with patch('sys.stdout', new_callable=StringIO) as fake_output:
            sap.cli.cts.print_list(connection, SimpleNamespace(type=request_type, recursive=recursive, owner='FILAK', number=None))

        self.assertEqual(
            [(request.adt_uri, request.params['user']) for request in connection.execs],
            [('/sap/bc/adt/cts/transportrequests', 'FILAK')]
        )

        return fake_output.getvalue()

    def test_workbench_list_transport_0(self):
        output = self.do_workbench_list_output('transport', 0)
        self.assertEqual(output, f'{TRANSPORT_NUMBER} D FILAK Transport Description\n')

    def test_workbench_list_transport_1(self):
        output = self.do_workbench_list_output('transport', 1)
        self.assertEqual(output, f'{TRANSPORT_NUMBER} D FILAK Transport Description\n  {TASK_NUMBER} D FILAK\n')

    def test_workbench_list_transport_2(self):
        output = self.do_workbench_list_output('transport', 2)
        self.assertEqual(output, f'{TRANSPORT_NUMBER} D FILAK Transport Description\n  {TASK_NUMBER} D FILAK\n    TABD FOO\n')

    def test_workbench_list_transport_3(self):
        output = self.do_workbench_list_output('transport', 3)
        self.assertEqual(output, f'{TRANSPORT_NUMBER} D FILAK Transport Description\n  {TASK_NUMBER} D FILAK\n    TABD FOO\n')

    def test_workbench_list_task_0(self):
        output = self.do_workbench_list_output('task', 0)
        self.assertEqual(output, f'{TASK_NUMBER} D FILAK Task Description\n')

    def test_workbench_list_task_1(self):
        output = self.do_workbench_list_output('task', 1)
        self.assertEqual(output, f'{TASK_NUMBER} D FILAK Task Description\n  TABD FOO\n')

    def test_workbench_list_task_2(self):
        output = self.do_workbench_list_output('task', 2)
        self.assertEqual(output, f'{TASK_NUMBER} D FILAK Task Description\n  TABD FOO\n')

    def test_workbench_list_transport(self):
        connection = Connection([Response(SHORTENED_WORKBENCH_XML, 200, {})], user='ANZEIGER')

        with patch('sys.stdout', new_callable=StringIO) as fake_output:
            sap.cli.cts.print_list(connection, SimpleNamespace(type='transport', recursive=0, owner=None, number=None))

        self.assertEqual(
            [(request.adt_uri, request.params['user']) for request in connection.execs],
            [('/sap/bc/adt/cts/transportrequests', 'ANZEIGER')]
        )

        self.assertEqual(fake_output.getvalue(), f'{TRANSPORT_NUMBER} D FILAK Transport Description\n')

    @patch('sap.cli.core.printerr')
    @patch('sap.adt.cts.Workbench.fetch_transport_request')
    def test_workbench_display_transport(self, fake_fetch_transport_request, fake_err):
        err_output = []

        def add_err(msg, transport, sep=' ', end='\n'):
           err_output.append(sep.join((msg, transport)) + end)

        fake_err.side_effect = add_err

        def return_transport(corr_nr, user=None):
            if corr_nr == 'NPLK654321':
                return None

            return sap.adt.cts.WorkbenchTransport('connection', [], corr_nr, 'FILAK', 'TR')

        fake_fetch_transport_request.side_effect = return_transport

        connection = Mock()
        connection.authenticated_user = 'developer'
        args = parse_args('list', 'transport', 'NPLK654321', 'NPLK654322', 'NPLK654323')

        with patch('sys.stdout', new_callable=StringIO) as fake_output:
            args.execute(connection, args)

        self.assertEqual(''.join(err_output), 'The transport was not found: NPLK654321\n')
        self.assertEqual(fake_output.getvalue(), f'NPLK654322 ? FILAK TR\nNPLK654323 ? FILAK TR\n')

    def test_list_more_transports_reads_logged_on_user_once(self):
        connection = Connection([RESPONSE_SYSTEM_INFORMATION, RESPONSE_JSON_SYSTEM_INFORMATION,
                                 Response(SHORTENED_WORKBENCH_XML, 200, {}),
                                 Response(SHORTENED_WORKBENCH_XML, 200, {})],
                                user='jakub_the_great', session_initializer=Mock())

        args = parse_args('list', 'transport', TRANSPORT_NUMBER, TRANSPORT_NUMBER)
        with patch('sys.stdout', new_callable=StringIO) as fake_output:
            args.execute(connection, args)

        self.assertEqual([request.adt_uri for request in connection.execs],
                         ['/sap/bc/adt/system/information',
                          '/sap/bc/adt/core/http/systeminformation',
                          '/sap/bc/adt/cts/transportrequests',
                          '/sap/bc/adt/cts/transportrequests'])
        self.assertEqual(connection.execs[2].params['user'], 'DEVELOPER')
        self.assertEqual(connection.execs[3].params['user'], 'DEVELOPER')
        self.assertEqual(fake_output.getvalue(),
                         f'{TRANSPORT_NUMBER} D FILAK Transport Description\n'
                         f'{TRANSPORT_NUMBER} D FILAK Transport Description\n')


if __name__ == '__main__':
    unittest.main()
