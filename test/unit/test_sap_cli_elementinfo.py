#!/usr/bin/env python3

import json
import unittest

import sap.cli.elementinfo
from sap.adt.errors import ElementInfoNotFoundError

from mock import BufferConsole, Connection, Response
from fixtures_adt_elementinfo import (
    ELEMENT_INFO_FUNCTION_XML,
    ELEMENT_INFO_FUNCTION_TABLES_XML,
    ELEMENT_INFO_CLASS_XML,
    ELEMENT_INFO_METHOD_XML,
    ELEMENT_INFO_METHOD_DOC_XML,
    ELEMENT_INFO_INTF_METHOD_XML,
    ELEMENT_INFO_INTF_METHOD_EXC_XML,
    ELEMENT_INFO_INTERFACE_XML,
    ELEMENT_INFO_DTEL_XML,
    ELEMENT_INFO_DTEL_DEC_XML,
    ELEMENT_INFO_DOMAIN_XML,
    ELEMENT_INFO_DOMAIN_TABLE_XML,
    ELEMENT_INFO_TABLE_XML,
    ELEMENT_INFO_STRUCTURE_XML,
    ELEMENT_INFO_TABLETYPE_XML,
    ELEMENT_INFO_TABLETYPE_BUILTIN_XML,
    ELEMENT_INFO_TYPEGROUP_XML,
)


NOT_FOUND_RESPONSE = Response(text='', status_code=200, headers={})


def element_info_response(xml):
    return Response(text=xml, content_type='application/vnd.sap.adt.elementinfo+xml; charset=utf-8')


class DescribeTestCase(unittest.TestCase):

    maxDiff = None

    def describe(self, adt_type, name, *responses, **kwargs):
        self.connection = Connection([element_info_response(xml) if isinstance(xml, str) else xml for xml in responses])
        console = BufferConsole()

        exit_code = sap.cli.elementinfo.describe(self.connection, console, adt_type, name, **kwargs)

        self.stderr = console.caperr
        self.exit_code = exit_code
        return console.capout

    def requested_names(self):
        return [request.params['fullname'] for request in self.connection.execs]


class TestDescribeHuman(DescribeTestCase):

    def test_function_module(self):
        self.assertEqual(self.describe('FUGR/FF', 'tms_cfg_read_local_config', ELEMENT_INFO_FUNCTION_XML),
'''FUNCTION TMS_CFG_READ_LOCAL_CONFIG

IMPORTING
  IV_WITH_TEXT  TYPE STMS_FLAG  OPTIONAL
  IV_NO_BUFFER  TYPE STMS_FLAG  OPTIONAL
EXPORTING
  EV_SYSTEM_NAME      TYPE TMSSYSNAM
  EV_DOMAIN_NAME      TYPE TMSDOMNAM
  EV_IS_A_CLIENT      TYPE STMS_FLAG
  EV_IS_A_CONTROLLER  TYPE STMS_FLAG
  ES_CONF             TYPE TMSMCONF
EXCEPTIONS
  TMS_IS_NOT_CONFIGURED
  TMS_IS_NOT_ACTIVE
''')
        self.assertEqual(self.exit_code, 0)

    def test_function_module_with_tables(self):
        self.assertEqual(self.describe('FUGR/FF', 'RFC_READ_TABLE', ELEMENT_INFO_FUNCTION_TABLES_XML),
'''FUNCTION RFC_READ_TABLE

IMPORTING
  QUERY_TABLE  TYPE TABNAME                             Table read
  DELIMITER    TYPE SO_TEXT001  OPTIONAL DEFAULT SPACE  Sign for indicating field limits in DATA
EXPORTING
  ET_DATA  TYPE SDTI_RESULT_TAB
TABLES
  OPTIONS  TYPE STANDARD TABLE OF RFC_DB_OPT WITH HEADER LINE  OPTIONAL  Selection entries, "WHERE clauses" (in)
EXCEPTIONS
  TABLE_NOT_AVAILABLE  QUERY_TABLE not active in Dictionary
''')

    def test_class(self):
        self.assertEqual(self.describe('CLAS/OC', 'cl_message', ELEMENT_INFO_CLASS_XML),
'''CLASS CL_MESSAGE
Abstract Superclasses for Messages
Package: SOOL

INTERFACES
  IF_MESSAGE  Part of Interface for Accessing Message Texts
METHODS
  CONSTRUCTOR                     Constructor
  CREATE_FOR_EXCEPTION    STATIC  Generates a message for the exception entered
  GET_CLASS_NAME                  returns the class name of this instance
  GET_LONGTEXT                    Returns message long text
  GET_LONGTEXT_INSTANCE           returns the object representing the long text
  GET_RAW_TEXT                    Returns output text of long text (contains placeholder)
  GET_TEXT                        Returns message short text
  GET_TEXT_FOR_EXCEPTION  STATIC  Returns text of an exception (service routine for CX_ROOT)
  SET_LANGUAGE                    sets the message language
  SET_SUBSTITUTION_TABLE          Sets the table of placeholder replacements
  SPEAK_ABOUT                     Attributes of object entered will be added to the message
ATTRIBUTES
  LANGUAGE            TYPE SYLANGU           READ-ONLY  Raw Text Language
  SUBSTITUTION_TABLE  TYPE NAME2VALUE_TABLE  READ-ONLY  Table of placeholder replacements for messages
''')
        self.assertEqual(self.requested_names(), [r'\TY:CL_MESSAGE'])

    def test_interface(self):
        self.assertEqual(self.describe('INTF/OI', 'if_message', ELEMENT_INFO_INTERFACE_XML),
'''INTERFACE IF_MESSAGE
Part of Interface for Accessing Message Texts
Package: S_ABAP_EXCEPTIONS

METHODS
  GET_LONGTEXT  Returns message long text
  GET_TEXT      Returns message short text
''')

    def test_method(self):
        self.assertEqual(self.describe('CLAS/OC', '/dmo/cl_flight_legacy', ELEMENT_INFO_METHOD_XML,
                                       methods=['create_travel']),
'''METHOD /DMO/CL_FLIGHT_LEGACY->CREATE_TRAVEL (public)

IMPORTING
  IS_TRAVEL          TYPE /DMO/S_TRAVEL_IN
  IT_BOOKING         TYPE /DMO/T_BOOKING_IN  OPTIONAL
  IV_NUMBERING_MODE  TYPE T_NUMBERING_MODE   OPTIONAL DEFAULT /DMO/IF_FLIGHT_LEGACY=>NUMBERING_MODE-EARLY
EXPORTING
  ES_TRAVEL    TYPE /DMO/TRAVEL
  ET_MESSAGES  TYPE TT_IF_T100_MESSAGE
''')
        self.assertEqual(self.requested_names(), [r'\TY:/DMO/CL_FLIGHT_LEGACY\ME:CREATE_TRAVEL'])

    def test_static_method(self):
        self.assertEqual(self.describe('CLAS/OC', 'cl_abap_typedescr', ELEMENT_INFO_METHOD_DOC_XML,
                                       methods=['describe_by_name']),
'''METHOD CL_ABAP_TYPEDESCR=>DESCRIBE_BY_NAME (public)
Description of the type using relative/absolute name

IMPORTING
  P_NAME  TYPE ANY  Type name
RETURNING
  P_DESCR_REF  TYPE REF TO CL_ABAP_TYPEDESCR  Reference to description object
EXCEPTIONS
  TYPE_NOT_FOUND  Type with name p_name could not be found
''')

    def test_placeholder_of_missing_short_text(self):
        self.assertEqual(self.describe('CLAS/OC', 'cl_message', ELEMENT_INFO_INTF_METHOD_XML,
                                       methods=['if_message~get_text']),
'''METHOD CL_MESSAGE->IF_MESSAGE~GET_TEXT (public)
Returns message short text

RETURNING
  RESULT  TYPE STRING
''')

    def test_interface_method_with_exceptions(self):
        output = self.describe('INTF/OI', 'if_http_client', ELEMENT_INFO_INTF_METHOD_EXC_XML, methods=['send'])

        self.assertIn('METHOD IF_HTTP_CLIENT->SEND (public)\nStructure of HTTP connection and dispatch of data\n', output)
        self.assertIn('  REQUEST_SSE  TYPE ABAP_BOOL  OPTIONAL DEFAULT ABAP_FALSE\n', output)
        self.assertIn('\nEXCEPTIONS\n', output)

    def test_more_methods(self):
        output = self.describe('CLAS/OC', 'cl_message', ELEMENT_INFO_INTF_METHOD_XML, ELEMENT_INFO_METHOD_DOC_XML,
                               methods=['if_message~get_text', 'describe_by_name'])

        self.assertTrue(output.startswith('METHOD CL_MESSAGE->IF_MESSAGE~GET_TEXT (public)\n'))
        self.assertIn('\n\nMETHOD CL_MESSAGE=>DESCRIBE_BY_NAME (public)\n', output)
        self.assertEqual(self.requested_names(),
                         [r'\TY:CL_MESSAGE\IN:IF_MESSAGE\ME:GET_TEXT', r'\TY:CL_MESSAGE\ME:DESCRIBE_BY_NAME'])

    def test_method_additions(self):
        xml = ELEMENT_INFO_INTF_METHOD_XML.replace(
            '<abapsource:entry abapsource:key="visibility">public</abapsource:entry>',
            '<abapsource:entry abapsource:key="visibility">public</abapsource:entry>'
            '<abapsource:entry abapsource:key="final">true</abapsource:entry>'
            '<abapsource:entry abapsource:key="redefinition">true</abapsource:entry>', 1)

        output = self.describe('CLAS/OC', 'cl_message', xml, methods=['if_message~get_text'])

        self.assertEqual(output.splitlines()[0],
                         'METHOD CL_MESSAGE->IF_MESSAGE~GET_TEXT (public, final, redefinition)')

    def test_private_instantiation(self):
        xml = ELEMENT_INFO_CLASS_XML.replace('"instantiation">public<', '"instantiation">private<', 1)

        output = self.describe('CLAS/OC', 'cl_message', xml)

        self.assertEqual(output.splitlines()[0], 'CLASS CL_MESSAGE (create private)')

    def test_abstract_method_in_class(self):
        xml = ELEMENT_INFO_CLASS_XML.replace('"constructor">true<', '"abstract">true<', 1)

        output = self.describe('CLAS/OC', 'cl_message', xml)

        self.assertIn('  CONSTRUCTOR             ABSTRACT  Constructor\n', output)

    def test_constant(self):
        xml = ELEMENT_INFO_CLASS_XML.replace(
            '<abapsource:entry abapsource:key="readOnly">true</abapsource:entry>',
            '<abapsource:entry abapsource:key="constant">true</abapsource:entry>'
            '<abapsource:entry abapsource:key="paramDefaultValue">\'E\'</abapsource:entry>', 1)

        output = self.describe('CLAS/OC', 'cl_message', xml)

        self.assertIn("  CONSTANT VALUE 'E'", output)

    def test_resumable_exception(self):
        xml = ELEMENT_INFO_INTF_METHOD_EXC_XML.replace('"resumable">false<', '"resumable">true<')

        output = self.describe('INTF/OI', 'if_message', xml, methods=['send'])

        self.assertIn('  RESUMABLE', output)

    def test_type_without_length(self):
        xml = ELEMENT_INFO_DTEL_XML.replace('"ddicDataType">char<', '"ddicDataType">string<')
        xml = xml.replace('"ddicLength">000010<', '"ddicLength">000000<')

        self.assertIn('\nType: STRING\n', self.describe('DTEL/DE', 'tmsdomnam', xml))

    def test_data_element(self):
        self.assertEqual(self.describe('DTEL/DE', 'tmsdomnam', ELEMENT_INFO_DTEL_XML),
'''DATA ELEMENT TMSDOMNAM
TMS: Transport Domain
Type: CHAR(10)
Domain: TMSDOMNAM
Package: STMA
''')

    def test_data_element_with_decimals(self):
        self.assertIn('\nType: DEC(21,7)\n', self.describe('DTEL/DE', 'timestampl', ELEMENT_INFO_DTEL_DEC_XML))

    def test_type_from_type_group(self):
        self.assertEqual(self.describe('DTEL/DE', 'abap_bool', ELEMENT_INFO_TYPEGROUP_XML),
'''TYPE ABAP_BOOL (type group)
Type: C LENGTH 1
''')

    def test_domain(self):
        self.assertEqual(self.describe('DOMA/DD', 'xfeld', ELEMENT_INFO_DOMAIN_XML),
'''DOMAIN XFELD
Yes/No field
Type: CHAR(1)
Package: SUTI

FIXED VALUES
  'X'  Yes
  ' '  No
''')

    def test_domain_with_value_table(self):
        self.assertIn('\nValue Table: SCARR\n', self.describe('DOMA/DD', 's_carr_id', ELEMENT_INFO_DOMAIN_TABLE_XML))

    def test_table(self):
        self.assertEqual(self.describe('TABL/DT', '/dmo/travel', ELEMENT_INFO_TABLE_XML),
'''TABLE /DMO/TRAVEL
Flight Reference Scenario: Managing Travels
Package: /DMO/FLIGHT_LEGACY

FIELDS
  CLIENT       CLNT(3)                        KEY
  TRAVEL_ID    NUMC(8)     /DMO/TRAVEL_ID     KEY  Flight Reference Scenario: Travel ID
  .INCLUDE                 /DMO/TRAVEL_DATA        Flight Reference Scenario: Managing Travels - Data Include
  AGENCY_ID    NUMC(6)     /DMO/AGENCY_ID          Flight Reference Scenario: Agency ID
  BOOKING_FEE  CURR(16,2)  /DMO/BOOKING_FEE        Flight Reference Scenario: Booking Fee
  .INCLUDE                 /DMO/TRAVEL_ADMIN       Flight Reference Scenario: Managing Travels - Admin Include
''')

    def test_structure(self):
        self.assertEqual(self.describe('TABL/DS', 'bapiret2', ELEMENT_INFO_STRUCTURE_XML),
'''STRUCTURE BAPIRET2
Return Parameter
Package: SBF_BAPI

FIELDS
  TYPE     CHAR(1)    BAPI_MTYPE  Message type: S Success, E Error, W Warning, I Info, A Abort
  ID       CHAR(20)   SYMSGID     Message Class
  MESSAGE  CHAR(220)  BAPI_MSG    Message Text
''')

    def test_table_type(self):
        self.assertEqual(self.describe('TTYP/DA', 'bapiret2_t', ELEMENT_INFO_TABLETYPE_XML),
'''TABLE TYPE BAPIRET2_T
Return table
Type: Standard Table of BAPIRET2
Package: SDFM
''')

    def test_table_type_of_built_in_type(self):
        self.assertIn('\nType: Standard Table of a built-in type\n',
                      self.describe('TTYP/DA', 'stringtab', ELEMENT_INFO_TABLETYPE_BUILTIN_XML))


class TestDescribeResolveTypes(DescribeTestCase):

    def test_function_module(self):
        output = self.describe('FUGR/FF', 'tms_cfg_read_local_config', ELEMENT_INFO_FUNCTION_XML,
                               ELEMENT_INFO_TYPEGROUP_XML, ELEMENT_INFO_DTEL_XML, ELEMENT_INFO_DTEL_XML,
                               ELEMENT_INFO_STRUCTURE_XML, resolve_types=True)

        self.assertEqual(output,
'''FUNCTION TMS_CFG_READ_LOCAL_CONFIG

IMPORTING
  IV_WITH_TEXT  TYPE STMS_FLAG  -> C LENGTH 1 (type group)  OPTIONAL
  IV_NO_BUFFER  TYPE STMS_FLAG  -> C LENGTH 1 (type group)  OPTIONAL
EXPORTING
  EV_SYSTEM_NAME      TYPE TMSSYSNAM  -> CHAR(10)
  EV_DOMAIN_NAME      TYPE TMSDOMNAM  -> CHAR(10)
  EV_IS_A_CLIENT      TYPE STMS_FLAG  -> C LENGTH 1 (type group)
  EV_IS_A_CONTROLLER  TYPE STMS_FLAG  -> C LENGTH 1 (type group)
  ES_CONF             TYPE TMSMCONF   -> structure
EXCEPTIONS
  TMS_IS_NOT_CONFIGURED
  TMS_IS_NOT_ACTIVE
''')
        self.assertEqual(self.requested_names(), [r'\FU:TMS_CFG_READ_LOCAL_CONFIG', r'\TY:STMS_FLAG', r'\TY:TMSSYSNAM',
                                                  r'\TY:TMSDOMNAM', r'\TY:TMSMCONF'])

    def test_tables(self):
        output = self.describe('FUGR/FF', 'RFC_READ_TABLE', ELEMENT_INFO_FUNCTION_TABLES_XML,
                               ELEMENT_INFO_DTEL_XML, ELEMENT_INFO_DTEL_XML, ELEMENT_INFO_TABLETYPE_XML,
                               ELEMENT_INFO_STRUCTURE_XML, resolve_types=True)

        self.assertIn('  ET_DATA  TYPE SDTI_RESULT_TAB  -> Standard Table of BAPIRET2\n', output)
        self.assertIn('  OPTIONS  TYPE STANDARD TABLE OF RFC_DB_OPT WITH HEADER LINE  -> row: structure  OPTIONAL', output)

    def test_not_resolved(self):
        output = self.describe('CLAS/OC', '/dmo/cl_flight_legacy', ELEMENT_INFO_METHOD_XML, ELEMENT_INFO_STRUCTURE_XML,
                               ELEMENT_INFO_TABLETYPE_XML, NOT_FOUND_RESPONSE, ELEMENT_INFO_TABLE_XML, NOT_FOUND_RESPONSE,
                               methods=['create_travel'], resolve_types=True)

        self.assertIn('  IV_NUMBERING_MODE  TYPE T_NUMBERING_MODE   -> not resolved                OPTIONAL DEFAULT ', output)
        self.assertIn('  ES_TRAVEL    TYPE /DMO/TRAVEL         -> table\n', output)


class TestDescribeJson(DescribeTestCase):

    def test_object(self):
        output = self.describe('DTEL/DE', 'tmsdomnam', ELEMENT_INFO_DTEL_XML, output='json')

        described = json.loads(output)
        self.assertEqual(described['type'], 'DTEL/DE')
        self.assertEqual(described['name'], 'tmsdomnam')
        self.assertEqual(described['uri'], '/sap/bc/adt/ddic/dataelements/tmsdomnam')
        self.assertEqual(described['shortText'], 'TMS: Transport Domain')
        self.assertEqual(described['properties']['ddicLength'], '000010')
        self.assertEqual(described['components'], [
            {'type': 'DOMA/DD', 'name': 'tmsdomnam'},
            {'type': 'DEVC/K', 'name': 'STMA', 'uri': '/sap/bc/adt/packages/stma', 'properties': {'parentName': 'STMA'}},
        ])
        self.assertNotIn('abapDoc', described)

    def test_methods_are_always_a_list(self):
        output = self.describe('CLAS/OC', 'cl_abap_typedescr', ELEMENT_INFO_METHOD_DOC_XML, output='json',
                               methods=['describe_by_name'])

        described = json.loads(output)
        self.assertEqual([method['name'] for method in described], ['DESCRIBE_BY_NAME'])
        self.assertTrue(described[0]['abapDoc'].startswith('<p class="shorttext synchronized">'))
        self.assertNotIn('resolvedType', described[0]['components'][0])

    def test_short_text_is_not_modified(self):
        output = json.loads(self.describe('CLAS/OC', 'cl_message', ELEMENT_INFO_INTF_METHOD_XML,
                                          methods=['if_message~get_text'], output='json'))

        self.assertEqual(output[0]['components'][0]['shortText'], '---')

    def test_resolved_types(self):
        output = self.describe('CLAS/OC', '/dmo/cl_flight_legacy', ELEMENT_INFO_METHOD_XML, ELEMENT_INFO_STRUCTURE_XML,
                               ELEMENT_INFO_TABLETYPE_XML, NOT_FOUND_RESPONSE, ELEMENT_INFO_TABLE_XML, NOT_FOUND_RESPONSE,
                               methods=['create_travel'], resolve_types=True, output='json')

        parameters = {parameter['name']: parameter for parameter in json.loads(output)[0]['components']}
        self.assertEqual(parameters['IT_BOOKING']['resolvedType'],
                         {'type': 'TTYP/DA', 'name': '/DMO/T_BOOKING_IN', 'description': 'Standard Table of BAPIRET2'})
        self.assertEqual(parameters['IV_NUMBERING_MODE']['resolvedType'], None)


class TestDescribeNotFound(DescribeTestCase):

    def test_object(self):
        output = self.describe('CLAS/OC', 'zcl_no_pain_no_gain', NOT_FOUND_RESPONSE)

        self.assertEqual(output, '')
        self.assertEqual(self.stderr, 'No element info found for \\TY:ZCL_NO_PAIN_NO_GAIN\n')
        self.assertEqual(self.exit_code, 10)

    def test_nothing_is_printed_if_a_method_is_missing(self):
        output = self.describe('CLAS/OC', 'cl_message', ELEMENT_INFO_INTF_METHOD_XML, NOT_FOUND_RESPONSE,
                               methods=['if_message~get_text', 'do_handstand'])

        self.assertEqual(output, '')
        self.assertEqual(self.stderr, 'No element info found for \\TY:CL_MESSAGE\\ME:DO_HANDSTAND\n')
        self.assertEqual(self.exit_code, 10)


if __name__ == '__main__':
    unittest.main()
