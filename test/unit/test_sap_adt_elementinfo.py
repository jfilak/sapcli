#!/usr/bin/env python3

import unittest

import sap.adt
from sap.adt.elementinfo import (
    TypeResolver,
    get_element_info,
    get_object_element_info,
    make_fullname,
)
from sap.adt.errors import ElementInfoNotFoundError
from sap.errors import SAPCliError

from mock import Connection, Response, Request
from fixtures_adt_elementinfo import (
    ELEMENT_INFO_FUNCTION_XML,
    ELEMENT_INFO_FUNCTION_TABLES_XML,
    ELEMENT_INFO_METHOD_XML,
    ELEMENT_INFO_METHOD_DOC_XML,
    ELEMENT_INFO_INTF_METHOD_XML,
    ELEMENT_INFO_DTEL_XML,
    ELEMENT_INFO_DOMAIN_XML,
    ELEMENT_INFO_STRUCTURE_XML,
    ELEMENT_INFO_TABLETYPE_XML,
    ELEMENT_INFO_TYPEGROUP_XML,
)


ELEMENT_INFO_MIME_TYPE = 'application/vnd.sap.adt.elementinfo+xml'
ELEMENT_INFO_URI = 'abapsource/codecompletion/elementinfo'

# ADT sends neither the body nor the header Content-Type for unknown objects
NOT_FOUND_RESPONSE = Response(text='', status_code=200, headers={})


def element_info_response(xml):
    return Response(text=xml, content_type=f'{ELEMENT_INFO_MIME_TYPE}; charset=utf-8')


def element_info_request(fullname):
    return Request.post_text(uri=ELEMENT_INFO_URI, accept=ELEMENT_INFO_MIME_TYPE, body='', params={'fullname': fullname})


def child_by_name(element, name):
    return next(child for child in element.children if child.name == name)


class TestMakeFullname(unittest.TestCase):

    def test_function_module(self):
        self.assertEqual(make_fullname('FUGR/FF', 'Z_PRAISE_JAKUB'), r'\FU:Z_PRAISE_JAKUB')

    def test_class(self):
        self.assertEqual(make_fullname('CLAS/OC', 'ZCL_AWESOME_SAPCLI'), r'\TY:ZCL_AWESOME_SAPCLI')

    def test_interface(self):
        self.assertEqual(make_fullname('INTF/OI', 'ZIF_AWESOME_SAPCLI'), r'\TY:ZIF_AWESOME_SAPCLI')

    def test_data_element(self):
        self.assertEqual(make_fullname('DTEL/DE', 'ZHANDSTAND'), r'\TY:ZHANDSTAND')

    def test_table(self):
        self.assertEqual(make_fullname('TABL/DT', 'ZHANDSTANDS'), r'\TY:ZHANDSTANDS')

    def test_structure(self):
        self.assertEqual(make_fullname('TABL/DS', 'ZHANDSTAND_S'), r'\TY:ZHANDSTAND_S')

    def test_table_type(self):
        self.assertEqual(make_fullname('TTYP/DA', 'ZHANDSTAND_T'), r'\TY:ZHANDSTAND_T')

    def test_domain(self):
        self.assertEqual(make_fullname('DOMA/DD', 'ZVICTORIOUS'), r'\DO:ZVICTORIOUS')

    def test_lower_case_and_namespace(self):
        self.assertEqual(make_fullname('CLAS/OC', '/jakub/cl_genius'), r'\TY:/JAKUB/CL_GENIUS')

    def test_method(self):
        self.assertEqual(make_fullname('CLAS/OC', 'zcl_awesome_sapcli', method='do_handstand'),
                         r'\TY:ZCL_AWESOME_SAPCLI\ME:DO_HANDSTAND')

    def test_interface_method_of_class(self):
        self.assertEqual(make_fullname('CLAS/OC', 'zcl_awesome_sapcli', method='zif_athlete~do_handstand'),
                         r'\TY:ZCL_AWESOME_SAPCLI\IN:ZIF_ATHLETE\ME:DO_HANDSTAND')

    def test_unsupported_type(self):
        with self.assertRaises(SAPCliError) as caught:
            make_fullname('PROG/P', 'ZAWESOME_SAPCLI')

        self.assertEqual(str(caught.exception), 'Element info is not supported for the ADT type PROG/P')


class TestGetElementInfo(unittest.TestCase):

    def test_function_module(self):
        fullname = r'\FU:TMS_CFG_READ_LOCAL_CONFIG'
        connection = Connection([(element_info_response(ELEMENT_INFO_FUNCTION_XML), element_info_request(fullname))],
                                asserter=self)

        info = get_element_info(connection, fullname)

        self.assertEqual(len(connection.execs), 1)
        self.assertEqual(info.adt_type, 'FUGR/FF')
        self.assertEqual(info.name, 'TMS_CFG_READ_LOCAL_CONFIG')
        self.assertIsNone(info.uri)
        self.assertEqual(info.properties, {})
        self.assertIsNone(info.short_text)
        self.assertIsNone(info.abap_doc)
        self.assertEqual([(child.adt_type, child.name) for child in info.children],
                         [('FUGR/FFP', 'IV_WITH_TEXT'),
                          ('FUGR/FFP', 'IV_NO_BUFFER'),
                          ('FUGR/FFP', 'EV_SYSTEM_NAME'),
                          ('FUGR/FFP', 'EV_DOMAIN_NAME'),
                          ('FUGR/FFP', 'EV_IS_A_CLIENT'),
                          ('FUGR/FFP', 'EV_IS_A_CONTROLLER'),
                          ('FUGR/FFP', 'ES_CONF'),
                          ('FUGR/FEX', 'TMS_IS_NOT_CONFIGURED'),
                          ('FUGR/FEX', 'TMS_IS_NOT_ACTIVE')])

        parameter = child_by_name(info, 'EV_SYSTEM_NAME')
        self.assertEqual(parameter.properties, {
            'paramType': 'exporting',
            'optional': 'true',
            'byValue': 'false',
            'preferred': 'false',
            'abapType': 'TYPE TMSSYSNAM',
            'globalType': 'true',
        })
        self.assertEqual(parameter.get('abapType'), 'TYPE TMSSYSNAM')
        self.assertIsNone(parameter.get('paramDefaultValue'))

    def test_method_with_abap_doc(self):
        connection = Connection([element_info_response(ELEMENT_INFO_METHOD_DOC_XML)])

        info = get_element_info(connection, r'\TY:CL_ABAP_TYPEDESCR\ME:DESCRIBE_BY_NAME')

        self.assertEqual(info.adt_type, 'CLAS/OM')
        self.assertEqual(info.properties, {'level': 'static', 'visibility': 'public'})
        self.assertEqual(info.short_text, 'Description of the type using relative/absolute name')
        self.assertTrue(info.abap_doc.startswith('<p class="shorttext synchronized">Description of the type'))

    def test_data_element(self):
        connection = Connection([element_info_response(ELEMENT_INFO_DTEL_XML)])

        info = get_element_info(connection, r'\TY:TMSDOMNAM')

        self.assertEqual(info.adt_type, 'DTEL/DE')
        self.assertEqual(info.uri, '/sap/bc/adt/ddic/dataelements/tmsdomnam')
        self.assertEqual(info.get('ddicDataType'), 'char')
        self.assertEqual(info.get('ddicLength'), '000010')
        self.assertFalse(info.from_type_group)

    def test_nested_children(self):
        connection = Connection([element_info_response(ELEMENT_INFO_DOMAIN_XML)])

        info = get_element_info(connection, r'\DO:XFELD')

        self.assertEqual([child.properties for child in info.children],
                         [{'ddicDomaValue': "'X'", 'ddicDomaValueText': 'Yes'},
                          {'ddicDomaValue': "' '", 'ddicDomaValueText': 'No'},
                          {'parentName': 'SUTI'}])

    def test_type_group(self):
        connection = Connection([element_info_response(ELEMENT_INFO_TYPEGROUP_XML)])

        info = get_element_info(connection, r'\TY:ABAP_BOOL')

        self.assertEqual(info.adt_type, 'DTEL/DE')
        self.assertTrue(info.from_type_group)

    def test_not_found(self):
        connection = Connection([NOT_FOUND_RESPONSE])

        with self.assertRaises(ElementInfoNotFoundError) as caught:
            get_element_info(connection, r'\TY:ZCL_NO_PAIN_NO_GAIN')

        self.assertEqual(str(caught.exception), r'No element info found for \TY:ZCL_NO_PAIN_NO_GAIN')


class TestGetObjectElementInfo(unittest.TestCase):

    def test_object(self):
        connection = Connection([(element_info_response(ELEMENT_INFO_DTEL_XML), element_info_request(r'\TY:TMSDOMNAM'))],
                                asserter=self)

        info = get_object_element_info(connection, sap.adt.DataElement.OBJTYPE.code, 'tmsdomnam')

        self.assertEqual(info.name, 'tmsdomnam')

    def test_method_returned_as_interface_method(self):
        connection = Connection([(element_info_response(ELEMENT_INFO_INTF_METHOD_XML),
                                  element_info_request(r'\TY:CL_MESSAGE\IN:IF_MESSAGE\ME:GET_TEXT'))],
                                asserter=self)

        info = get_object_element_info(connection, sap.adt.Class.OBJTYPE.code, 'cl_message', method='if_message~get_text')

        self.assertEqual(info.adt_type, 'INTF/IO')

    def test_object_of_another_type(self):
        connection = Connection([element_info_response(ELEMENT_INFO_STRUCTURE_XML)])

        with self.assertRaises(ElementInfoNotFoundError) as caught:
            get_object_element_info(connection, sap.adt.DataElement.OBJTYPE.code, 'bapiret2')

        self.assertEqual(str(caught.exception), 'BAPIRET2 is not DTEL/DE but TABL/DS')


class TestTypeResolver(unittest.TestCase):

    def parameters(self, xml):
        return get_element_info(Connection([element_info_response(xml)]), 'fixture')

    def test_global_type(self):
        parameter = child_by_name(self.parameters(ELEMENT_INFO_FUNCTION_XML), 'EV_DOMAIN_NAME')
        connection = Connection([(element_info_response(ELEMENT_INFO_DTEL_XML), element_info_request(r'\TY:TMSDOMNAM'))],
                                asserter=self)

        resolved = TypeResolver(connection).resolve(parameter)

        self.assertEqual(resolved.name, 'TMSDOMNAM')
        self.assertFalse(resolved.is_row)
        self.assertEqual(resolved.element.get('ddicDataType'), 'char')

    def test_every_type_is_requested_once(self):
        parameter = child_by_name(self.parameters(ELEMENT_INFO_FUNCTION_XML), 'EV_DOMAIN_NAME')
        connection = Connection([element_info_response(ELEMENT_INFO_DTEL_XML)])
        resolver = TypeResolver(connection)

        first = resolver.resolve(parameter)
        second = resolver.resolve(parameter)

        self.assertIs(first.element, second.element)
        self.assertEqual(len(connection.execs), 1)

    def test_unknown_type_is_requested_once(self):
        parameter = child_by_name(self.parameters(ELEMENT_INFO_METHOD_XML), 'IV_NUMBERING_MODE')
        connection = Connection([NOT_FOUND_RESPONSE])
        resolver = TypeResolver(connection)

        resolver.resolve(parameter)
        resolved = resolver.resolve(parameter)

        self.assertEqual(resolved.name, 'T_NUMBERING_MODE')
        self.assertIsNone(resolved.element)
        self.assertEqual(len(connection.execs), 1)

    def test_type_group(self):
        parameter = child_by_name(self.parameters(ELEMENT_INFO_FUNCTION_XML), 'IV_WITH_TEXT')
        connection = Connection([(element_info_response(ELEMENT_INFO_TYPEGROUP_XML), element_info_request(r'\TY:STMS_FLAG'))],
                                asserter=self)

        resolved = TypeResolver(connection).resolve(parameter)

        self.assertEqual(resolved.element.get('abapType'), 'TYPE C LENGTH 1')

    def test_global_type_of_the_same_name_is_not_guessed(self):
        # ADT drops the owner of ZIF_FOO=>TMSDOMNAM and the parameter does not have globalType
        parameter = child_by_name(self.parameters(ELEMENT_INFO_FUNCTION_XML.replace('TYPE STMS_FLAG', 'TYPE TMSDOMNAM')),
                                  'IV_WITH_TEXT')
        connection = Connection([element_info_response(ELEMENT_INFO_DTEL_XML)])

        resolved = TypeResolver(connection).resolve(parameter)

        self.assertEqual(resolved.name, 'TMSDOMNAM')
        self.assertIsNone(resolved.element)

    def test_row_of_tables_parameter(self):
        parameter = child_by_name(self.parameters(ELEMENT_INFO_FUNCTION_TABLES_XML), 'OPTIONS')
        connection = Connection([(element_info_response(ELEMENT_INFO_STRUCTURE_XML), element_info_request(r'\TY:RFC_DB_OPT'))],
                                asserter=self)

        resolved = TypeResolver(connection).resolve(parameter)

        self.assertEqual(resolved.name, 'RFC_DB_OPT')
        self.assertTrue(resolved.is_row)
        self.assertEqual(resolved.element.adt_type, 'TABL/DS')

    def test_table_type(self):
        parameter = child_by_name(self.parameters(ELEMENT_INFO_FUNCTION_TABLES_XML), 'ET_DATA')
        connection = Connection([element_info_response(ELEMENT_INFO_TABLETYPE_XML)])

        resolved = TypeResolver(connection).resolve(parameter)

        self.assertFalse(resolved.is_row)
        self.assertEqual(resolved.element.adt_type, 'TTYP/DA')

    def assert_nothing_to_resolve(self, abap_type):
        # The flag globalType is there on purpose: ADT sends it also for some parameters of TYPE STRING
        xml = ELEMENT_INFO_FUNCTION_XML.replace('TYPE TMSDOMNAM', abap_type)
        parameter = child_by_name(self.parameters(xml), 'EV_DOMAIN_NAME')
        connection = Connection([])

        self.assertIsNone(TypeResolver(connection).resolve(parameter))
        self.assertEqual(connection.execs, [])

    def test_built_in_type(self):
        self.assert_nothing_to_resolve('TYPE STRING')

    def test_built_in_type_with_length(self):
        self.assert_nothing_to_resolve('TYPE P LENGTH 8 DECIMALS 2')

    def test_generic_type(self):
        self.assert_nothing_to_resolve('TYPE ANY')

    def test_generic_table(self):
        self.assert_nothing_to_resolve('TYPE STANDARD TABLE')

    def test_object_reference(self):
        self.assert_nothing_to_resolve('TYPE REF TO CL_MESSAGE')

    def test_table_of_object_references(self):
        self.assert_nothing_to_resolve('TYPE STANDARD TABLE OF REF TO IF_T100_MESSAGE')

    def test_table_of_built_in_type(self):
        self.assert_nothing_to_resolve('TYPE STANDARD TABLE OF STRING')

    def test_element_without_type(self):
        exception = child_by_name(self.parameters(ELEMENT_INFO_FUNCTION_XML), 'TMS_IS_NOT_ACTIVE')
        connection = Connection([])

        self.assertIsNone(TypeResolver(connection).resolve(exception))
        self.assertEqual(connection.execs, [])


if __name__ == '__main__':
    unittest.main()
