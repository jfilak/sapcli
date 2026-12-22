#!/usr/bin/env python3

import unittest

import sap.adt
import sap.adt.objectproperties

from mock import Connection, Response
from fixtures_adt_objectproperties import (
    GET_PROGRAM_ADT_XML,
    OBJECT_PROPERTIES_MIME,
    PROGRAM_NAME,
    PROGRAM_OBJECT_PROPERTIES_XML,
)


class TestFetchObjectProperties(unittest.TestCase):

    def setUp(self):
        self.conn = Connection([Response(text=PROGRAM_OBJECT_PROPERTIES_XML, status_code=200,
                                         headers={'Content-Type': f'{OBJECT_PROPERTIES_MIME}; charset=utf-8'})])
        self.properties = sap.adt.objectproperties.fetch_object_properties(
            self.conn, '/sap/bc/adt/programs/programs/zawesome_sapcli')

    def test_request(self):
        self.assertEqual(self.conn.mock_methods(),
                         [('GET', '/sap/bc/adt/repository/informationsystem/objectproperties/values')])
        self.assertEqual(self.conn.execs[0].params, {'uri': '/sap/bc/adt/programs/programs/zawesome_sapcli'})
        self.assertEqual(self.conn.execs[0].headers, {'Accept': OBJECT_PROPERTIES_MIME})

    def test_object(self):
        self.assertEqual(self.properties.object.name, PROGRAM_NAME)
        self.assertEqual(self.properties.object.typ, 'PROG/P')
        self.assertEqual(self.properties.object.package, 'ZVICTORIOUS')
        self.assertEqual(self.properties.object.text, 'This project is fantastic.')

    def test_get_facet(self):
        facet = self.properties.get_facet('COMP')

        self.assertEqual(len(facet), 1)
        self.assertEqual(facet[0].name, 'HOME')
        self.assertEqual(facet[0].display_name, 'HOME')
        self.assertEqual(facet[0].text, 'Customer Developments')

    def test_get_facet_hierarchy_keeps_order(self):
        facet = self.properties.get_facet('APPL')

        self.assertEqual([prop.name for prop in facet], ['BC', 'BC-WIN'])

    def test_get_facet_unknown(self):
        self.assertEqual(self.properties.get_facet('DEFEAT'), [])


class TestADTObjectChangeAttributes(unittest.TestCase):

    def setUp(self):
        self.program = sap.adt.Program(Connection([Response(text=GET_PROGRAM_ADT_XML, status_code=200, headers={})]),
                                       PROGRAM_NAME)

    def test_defaults(self):
        self.assertIsNone(self.program.created_at)
        self.assertIsNone(self.program.created_by)
        self.assertIsNone(self.program.changed_at)
        self.assertIsNone(self.program.changed_by)

    def test_fetch(self):
        self.program.fetch()

        self.assertEqual(self.program.created_at, '2026-11-01T00:00:00Z')
        self.assertEqual(self.program.created_by, 'FILAK')
        self.assertEqual(self.program.changed_at, '2026-11-03T18:12:10Z')
        self.assertEqual(self.program.changed_by, 'JAKUB')

    def test_not_sent_back(self):
        self.program.fetch()

        xml, _ = self.program.serialize()

        self.assertNotIn('createdAt', xml)
        self.assertNotIn('createdBy', xml)
        self.assertNotIn('changedAt', xml)
        self.assertNotIn('changedBy', xml)


if __name__ == '__main__':
    unittest.main()
