#!/usr/bin/env python3

import unittest

from sap.adt.proxyuri import resolve_proxy_uris
from sap.errors import SAPCliError

from mock import Connection, Request, Response
from fixtures_sap_adt_proxyuri import (
    FAILED_MAPPING,
    MESSAGE_MAPPING,
    MESSAGE_PROXY_URI,
    MESSAGE_URI,
    METHOD_MAPPING,
    METHOD_PROXY_URI,
    METHOD_URI,
    PROXY_URIS_REQUEST,
    proxy_uri_mappings,
)

MAPPINGS_MIME_TYPE = 'application/vnd.sap.adt.repository.proxyurimappings.mappings.v1+xml'
PROXY_URIS_MIME_TYPE = 'application/vnd.sap.adt.repository.proxyurimappings.proxyuris.v1+xml'


def mappings_response(*mappings):
    return Response(status_code=200, text=proxy_uri_mappings(*mappings), content_type=MAPPINGS_MIME_TYPE)


class TestResolveProxyURIs(unittest.TestCase):

    def test_all_resolved_by_single_request(self):
        connection = Connection([mappings_response(METHOD_MAPPING, MESSAGE_MAPPING)])

        uris = resolve_proxy_uris(connection, [METHOD_PROXY_URI, MESSAGE_PROXY_URI])

        self.assertEqual(uris, [METHOD_URI, MESSAGE_URI])
        self.assertEqual(len(connection.execs), 1)
        connection.execs[0].assertEqual(Request.post(
            uri='/sap/bc/adt/repository/proxyurimappings',
            accept=MAPPINGS_MIME_TYPE,
            content_type=PROXY_URIS_MIME_TYPE,
            body=PROXY_URIS_REQUEST,
        ), self)

    def test_unresolved_is_none(self):
        connection = Connection([mappings_response(FAILED_MAPPING, METHOD_MAPPING)])

        uris = resolve_proxy_uris(connection, [MESSAGE_PROXY_URI, METHOD_PROXY_URI])

        self.assertEqual(uris, [None, METHOD_URI])

    def test_no_uris_no_request(self):
        connection = Connection()

        self.assertEqual(resolve_proxy_uris(connection, []), [])
        self.assertEqual(connection.execs, [])

    def test_incomplete_response(self):
        connection = Connection([mappings_response(METHOD_MAPPING)])

        with self.assertRaises(SAPCliError) as caught:
            resolve_proxy_uris(connection, [METHOD_PROXY_URI, MESSAGE_PROXY_URI])

        self.assertEqual(str(caught.exception), 'ADT resolved 1 of 2 proxy URIs')


if __name__ == '__main__':
    unittest.main()
