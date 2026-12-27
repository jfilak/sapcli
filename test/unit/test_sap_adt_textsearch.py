#!/usr/bin/env python3

import unittest
from unittest.mock import Mock, patch

from sap.adt.errors import ADTError
from sap.adt.textsearch import (
    TextSearchHit,
    TextSearchNotSupportedError,
    text_search,
)
from sap.http.errors import HTTPRequestError

from mock import Connection, Request, Response
from fixtures_sap_adt_textsearch import (
    ERROR_NOT_SUPPORTED_CHECK,
    ERROR_NOT_SUPPORTED_SEARCH,
    ERROR_PACKAGE_NOT_FOUND,
    METHOD_PROXY_URI,
    RESPONSE_ACCESS_CONTROL,
    RESPONSE_EMPTY,
    RESPONSE_HITS,
    RESPONSE_MORE_RESULTS,
)

RESOLVE_FUNCTION = 'sap.adt.textsearch.resolve_proxy_uris'
SEARCH_URI = '/sap/bc/adt/repository/informationsystem/textsearch'
METHOD_SOURCE_URI = '/sap/bc/adt/oo/classes/zcl_fabulous_jakub/source/main'
MESSAGE_URI = '/sap/bc/adt/messageclass/zawesome_sapcli/messages/006'


def xml_response(text, status_code=200):
    return Response(status_code=status_code, text=text, content_type='application/xml; charset=utf-8')


class TestTextSearchRequest(unittest.TestCase):

    def test_text_only(self):
        connection = Connection([xml_response(RESPONSE_EMPTY)])

        result = text_search(connection, 'victorious')

        self.assertEqual(result.hits, [])
        self.assertFalse(result.has_more)
        self.assertEqual(len(connection.execs), 1)
        connection.execs[0].assertEqual(Request.get(
            adt_uri=SEARCH_URI,
            accept='application/xml',
            params={'searchString': 'victorious', 'searchFromIndex': 1, 'searchToIndex': 51}
        ), self)

    def test_all_filters(self):
        connection = Connection([xml_response(RESPONSE_EMPTY)])

        text_search(connection, 'Victorious', max_results=10,
                    packages=['$awesome_sapcli', 'ZGREAT'],
                    object_types=['clas', 'PROG/P'],
                    object_names=['zcl_fabulous_jakub'],
                    responsibles=['developer'])

        self.assertEqual(connection.execs[0].params, {
            'searchString': 'Victorious',
            'searchFromIndex': 1,
            'searchToIndex': 11,
            'packageName': ['$AWESOME_SAPCLI', 'ZGREAT'],
            'objectType': ['CLAS', 'PROG/P'],
            'objectName': ['ZCL_FABULOUS_JAKUB'],
            'userName': ['DEVELOPER'],
        })


class TestTextSearchResult(unittest.TestCase):

    def test_hits(self):
        connection = Connection([xml_response(RESPONSE_HITS)])

        with patch(RESOLVE_FUNCTION) as fake_resolve:
            fake_resolve.return_value = [f'{METHOD_SOURCE_URI}#start=46,0', f'{METHOD_SOURCE_URI}#start=48,0',
                                         f'{METHOD_SOURCE_URI}#start=49,0', MESSAGE_URI]
            result = text_search(connection, 'victorious')

        self.assertEqual(len(fake_resolve.call_args_list), 1)
        self.assertEqual(fake_resolve.call_args.args[0], connection)
        self.assertEqual(len(fake_resolve.call_args.args[1]), 4)
        self.assertEqual(fake_resolve.call_args.args[1][0], METHOD_PROXY_URI)

        self.assertFalse(result.has_more)
        # Sorted by URI and line, although ADT returned them in a different order
        self.assertEqual(result.hits, [
            TextSearchHit(MESSAGE_URI, None, 'Jakub is victorious'),
            # The field symbol <b> is not a mark of the found text
            TextSearchHit(METHOD_SOURCE_URI, 46, 'ASSIGN the_best TO <b>. DATA(victorious) = |Victorious|.'),
            TextSearchHit(METHOD_SOURCE_URI, 48, 'out->write( victorious ).'),
            # ADT made up the line number
            TextSearchHit(METHOD_SOURCE_URI, None, '<more matches exist>'),
        ])

    def test_unresolved_proxy_uri(self):
        connection = Connection([xml_response(RESPONSE_HITS)])

        with patch(RESOLVE_FUNCTION) as fake_resolve:
            fake_resolve.return_value = [None, f'{METHOD_SOURCE_URI}#start=48,0', None, MESSAGE_URI]
            result = text_search(connection, 'victorious')

        self.assertIn(TextSearchHit(METHOD_PROXY_URI, None, 'ASSIGN the_best TO <b>. DATA(victorious) = |Victorious|.'),
                      result.hits)

    def test_line_known_only_to_proxy_uri(self):
        connection = Connection([xml_response(RESPONSE_ACCESS_CONTROL)])

        with patch(RESOLVE_FUNCTION) as fake_resolve:
            fake_resolve.return_value = ['/sap/bc/adt/acm/dcl/sources/zi_victorious/source/main',
                                         '/sap/bc/adt/acm/dcl/sources/zi_victorious/source/main']
            result = text_search(connection, 'pfcg_auth')

        self.assertEqual(result.hits, [
            TextSearchHit('/sap/bc/adt/acm/dcl/sources/zi_victorious/source/main', 5,
                          "where ( Winner ) = aspect pfcg_auth( zwinner, zwinner, ACTVT = '03' );"),
            TextSearchHit('/sap/bc/adt/acm/dcl/sources/zi_victorious/source/main', 9,
                          'or aspect pfcg_auth( zgenius );')])

    def test_more_results_with_real_uri(self):
        connection = Connection([xml_response(RESPONSE_MORE_RESULTS)])

        result = text_search(connection, 'victorious')

        self.assertTrue(result.has_more)
        self.assertEqual(result.hits, [TextSearchHit('/sap/bc/adt/programs/programs/zawesome_sapcli/source/main', 12,
                                                     'WRITE victorious. (inactive)')])
        # There was nothing to resolve
        self.assertEqual(len(connection.execs), 1)


class TestTextSearchErrors(unittest.TestCase):

    def test_index_not_active(self):
        # The HTTP client repeats every request refused with 403 with a new CSRF token
        connection = Connection([xml_response(ERROR_NOT_SUPPORTED_SEARCH, status_code=500),
                                 xml_response(ERROR_NOT_SUPPORTED_CHECK, status_code=403),
                                 Response(status_code=200, text='', headers={'x-csrf-token': 'WILL_WIN'}),
                                 xml_response(ERROR_NOT_SUPPORTED_CHECK, status_code=403)])

        with patch.object(connection, '_get_session', return_value=Mock(headers={})), \
             self.assertRaises(TextSearchNotSupportedError) as caught:
            text_search(connection, 'victorious')

        self.assertEqual(str(caught.exception),
                         'The system cannot search in ABAP sources because the full-text index is not active.\n'
                         'Run "sapcli help abap" to find out how to activate it.')
        self.assertEqual(connection.execs[1].adt_uri, f'{SEARCH_URI}/support')

    def test_resource_does_not_exist(self):
        connection = Connection([Response(status_code=404, text='No suitable resource found')])

        with self.assertRaises(TextSearchNotSupportedError) as caught:
            text_search(connection, 'victorious')

        self.assertEqual(str(caught.exception),
                         'The system does not provide the ADT service for searching in ABAP sources')

    def test_other_adt_error(self):
        connection = Connection([xml_response(ERROR_PACKAGE_NOT_FOUND, status_code=400),
                                 Response(status_code=200, text='')])

        with self.assertRaises(ADTError) as caught:
            text_search(connection, 'victorious', packages=['ZVICTORIOUS'])

        self.assertEqual(caught.exception.message, 'Package ZVICTORIOUS could not be found.')

    def test_other_http_error(self):
        connection = Connection([Response(status_code=500, text='Jakub needs coffee')])

        with self.assertRaises(HTTPRequestError) as caught:
            text_search(connection, 'victorious')

        self.assertEqual(caught.exception.status_code, 500)


if __name__ == '__main__':
    unittest.main()
