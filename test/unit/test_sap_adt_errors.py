#!/usr/bin/env python3

import unittest

import sap.adt.errors

from fixtures_adt import (
    ERROR_XML_PACKAGE_ALREADY_EXISTS,
    ERROR_XML_PROGRAM_ALREADY_EXISTS,
    ERROR_XML_MADEUP_PROBLEM,
    ERROR_XML_LOCK_CONFLICT,
    ERROR_XML_RESOURCE_NO_ACCESS,
    ERROR_XML_ACTION_NOT_SUPPORTED
)

from fixtures_adt_package import GET_PACKAGE_ADT_XML_NOT_FOUND


class TestADTError(unittest.TestCase):

    def test_returns_none_for_invalid_data(self):
        error = sap.adt.errors.new_adt_error_from_xml('whatever')
        self.assertIsNone(error)

    def test_parse_existing_package(self):
        error = sap.adt.errors.new_adt_error_from_xml(ERROR_XML_PACKAGE_ALREADY_EXISTS)

        self.assertEqual(error.namespace, 'com.sap.adt')
        self.assertEqual(error.type, 'ExceptionResourceAlreadyExists')
        self.assertEqual(error.message, 'Resource Package $SAPCLI_TEST_ROOT does already exist.')

        self.assertEqual(str(error), error.message)
        self.assertEqual(repr(error), 'com.sap.adt.ExceptionResourceAlreadyExists')
        self.assertIsInstance(error, sap.adt.errors.ExceptionResourceAlreadyExists)

    def test_parse_existing_program(self):
        error = sap.adt.errors.new_adt_error_from_xml(ERROR_XML_PROGRAM_ALREADY_EXISTS)

        self.assertEqual(error.namespace, 'com.sap.adt')
        self.assertEqual(error.type, 'ExceptionResourceCreationFailure')
        self.assertEqual(error.message, 'A program or include already exists with the name SAPCLI_TEST_REPORT.')

        self.assertEqual(str(error), error.message)
        self.assertEqual(repr(error), 'com.sap.adt.ExceptionResourceCreationFailure')
        self.assertIsInstance(error, sap.adt.errors.ExceptionResourceCreationFailure)


    def test_parse_not_found_package(self):
        error = sap.adt.errors.new_adt_error_from_xml(GET_PACKAGE_ADT_XML_NOT_FOUND)

        self.assertEqual(error.namespace, 'com.sap.adt')
        self.assertEqual(error.type, 'ExceptionResourceNotFound')
        self.assertEqual(error.message, 'Error while importing object PKG_NAME from the database.')

        self.assertEqual(str(error), error.message)
        self.assertEqual(repr(error), 'com.sap.adt.ExceptionResourceNotFound')
        self.assertIsInstance(error, sap.adt.errors.ExceptionResourceNotFound)

    def test_parse_arbitrary_error(self):
        error = sap.adt.errors.new_adt_error_from_xml(ERROR_XML_MADEUP_PROBLEM)

        self.assertEqual(error.namespace, 'org.example.whatever')
        self.assertEqual(error.type, 'UnitTestSAPCLI')
        self.assertEqual(error.message, 'Made up problem.')

        self.assertEqual(str(error), 'UnitTestSAPCLI: Made up problem.')
        self.assertEqual(repr(error), 'org.example.whatever.UnitTestSAPCLI')
        self.assertIsInstance(error, sap.adt.errors.ADTError)

    def test_parse_lock_conflict(self):
        error = sap.adt.errors.new_adt_error_from_xml(ERROR_XML_LOCK_CONFLICT)

        self.assertEqual(error.namespace, 'com.sap.adt')
        self.assertEqual(error.type, 'ExceptionResourceLockConflict')
        self.assertEqual(error.message, 'No suitable software component is modifiable; cannot create object')

        self.assertEqual(str(error), error.message)
        self.assertEqual(repr(error), 'com.sap.adt.ExceptionResourceLockConflict')
        self.assertIsInstance(error, sap.adt.errors.ExceptionResourceLockConflict)

    def test_parse_resource_no_access(self):
        error = sap.adt.errors.new_adt_error_from_xml(ERROR_XML_RESOURCE_NO_ACCESS)

        self.assertEqual(error.namespace, 'com.sap.adt')
        self.assertEqual(error.type, 'ExceptionResourceNoAccess')
        self.assertEqual(error.message, 'Request DEVK900042 cannot be used since it is not assigned to repository sapcli_test_repo')

        self.assertEqual(str(error), error.message)
        self.assertEqual(repr(error), 'com.sap.adt.ExceptionResourceNoAccess')
        self.assertIsInstance(error, sap.adt.errors.ExceptionResourceNoAccess)

    def test_parse_action_not_supported(self):
        error = sap.adt.errors.new_adt_error_from_xml(ERROR_XML_ACTION_NOT_SUPPORTED)

        self.assertEqual(error.message, 'The action is not supported')

        self.assertEqual(str(error), error.message)
        self.assertEqual(repr(error), 'com.sap.adt.ExceptionActionNotSupported')
        self.assertIsInstance(error, sap.adt.errors.ExceptionActionNotSupported)


if __name__ == '__main__':
    unittest.main()
