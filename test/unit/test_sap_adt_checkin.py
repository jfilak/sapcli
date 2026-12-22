#!/usr/bin/env python3

import unittest
from unittest.mock import MagicMock, Mock, call, patch

import sap
import sap.adt.checks
from sap.adt.checkin import (check_package, create_in_package, create_class, write_class,
                             write_class_text_symbols)
from sap.adt.errors import ExceptionCheckinFailure, ExceptionResourceAlreadyExists, ExceptionResourceCreationFailure
from sap.adt.textelements import TextSymbol
from sap.platform.abap.localrepository import CheckinContext


CLASS_NAME = 'zcl_awesome_sapcli'
DESCRIPTION = 'Jakub is a handsome genius.'
PACKAGE = '$VICTORIOUS'
CORRNR = 'NPLK900042'

ALL_PART_IDS = ('clas', 'locals_def', 'locals_imp', 'macros', 'testclasses')
ABAPGIT_PART_IDS = ('clas', 'locals_def', 'locals_imp', 'testclasses')

MAIN_PART = ('clas', 'zcl_awesome_sapcli.clas.abap', 'CLASS zcl_awesome_sapcli DEFINITION.')
LOCALS_DEF_PART = ('locals_def', 'zcl_awesome_sapcli.clas.locals_def.abap', 'TYPES ty_will_win TYPE abap_bool.')
LOCALS_IMP_PART = ('locals_imp', 'zcl_awesome_sapcli.clas.locals_imp.abap', 'CLASS lcl_handstand IMPLEMENTATION.')
MACROS_PART = ('macros', 'zcl_awesome_sapcli.clas.macros.abap', 'DEFINE zz_jakub_wins.')
TESTCLASSES_PART = ('testclasses', 'zcl_awesome_sapcli.clas.testclasses.abap', 'CLASS ltcl_victory DEFINITION.')


class TestCheckPackage(unittest.TestCase):

    def setUp(self):
        self.adt_object = Mock()
        self.adt_object.name = 'ZIF_UTIL'
        self.adt_object.reference.name = 'ZPROD'

    def test_same_package(self):
        check_package(self.adt_object, 'ZPROD', 'interface')

        self.adt_object.fetch.assert_called_once_with()

    def test_same_package_other_case(self):
        check_package(self.adt_object, 'zprod', 'interface')

        self.adt_object.fetch.assert_called_once_with()

    def test_other_package(self):
        with self.assertRaises(ExceptionCheckinFailure) as caught:
            check_package(self.adt_object, '$ZFOO', 'interface')

        self.assertEqual(str(caught.exception),
                         'Cannot checkin interface ZIF_UTIL into package $ZFOO. It already exists in package ZPROD.')


class TestCreateInPackage(unittest.TestCase):

    def setUp(self):
        self.adt_object = Mock()
        self.adt_object.name = 'ZIF_UTIL'
        self.adt_object.reference.name = 'ZPROD'

    def test_created(self):
        created = create_in_package(self.adt_object, '420', 'ZPROD', 'interface')

        self.assertTrue(created)
        self.adt_object.create.assert_called_once_with('420')
        self.adt_object.fetch.assert_not_called()

    def test_exists_in_package(self):
        self.adt_object.create.side_effect = ExceptionResourceAlreadyExists('Interface ZIF_UTIL already exists')

        with self.assertLogs(sap.get_logger(), 'INFO') as logs:
            created = create_in_package(self.adt_object, '420', 'ZPROD', 'interface')

        self.assertFalse(created)
        self.adt_object.create.assert_called_once_with('420')
        self.adt_object.fetch.assert_called_once_with()
        self.assertEqual([record.getMessage() for record in logs.records], ['Interface ZIF_UTIL already exists'])

    def test_exists_in_other_package(self):
        already_exists = ExceptionResourceAlreadyExists('Interface ZIF_UTIL already exists')
        self.adt_object.create.side_effect = already_exists

        with self.assertRaises(ExceptionCheckinFailure) as caught:
            create_in_package(self.adt_object, None, '$ZFOO', 'interface')

        self.assertEqual(str(caught.exception),
                         'Cannot checkin interface ZIF_UTIL into package $ZFOO. It already exists in package ZPROD.')
        self.assertIs(caught.exception.__context__, already_exists)

    def test_creation_error(self):
        self.adt_object.create.side_effect = ExceptionResourceCreationFailure('No authorization')

        with self.assertRaises(ExceptionResourceCreationFailure):
            create_in_package(self.adt_object, None, 'ZPROD', 'interface')

        self.adt_object.fetch.assert_not_called()


class TestCreateClass(unittest.TestCase):

    def setUp(self):
        self.observer = Mock()
        self.connection = Mock()
        self.connection.authenticated_user = 'jakub'
        self.context = CheckinContext(self.connection, PACKAGE, CORRNR, False, self.observer)

        self.clas = Mock()
        self.clas.name = 'ZCL_AWESOME_SAPCLI'
        self.clas.reference.name = PACKAGE

        class_patcher = patch('sap.adt.Class', return_value=self.clas)
        self.fake_class = class_patcher.start()
        self.addCleanup(class_patcher.stop)

        self.metadata = Mock()
        core_data_patcher = patch('sap.adt.ADTCoreData', return_value=self.metadata)
        self.fake_core_data = core_data_patcher.start()
        self.addCleanup(core_data_patcher.stop)

    def test_new_class(self):
        clas, created = create_class(self.context, CLASS_NAME, DESCRIPTION)

        self.assertIs(clas, self.clas)
        self.assertTrue(created)
        self.fake_core_data.assert_called_once_with(language='EN', master_language='EN', responsible='JAKUB',
                                                    description=DESCRIPTION)
        self.fake_class.assert_called_once_with(self.connection, 'ZCL_AWESOME_SAPCLI', package=PACKAGE,
                                                metadata=self.metadata)
        self.clas.create.assert_called_once_with(CORRNR)
        self.clas.fetch.assert_not_called()
        self.assertEqual(self.observer.mock_calls, [call.creating('Class', CLASS_NAME)])

    def test_existing_class(self):
        self.clas.create.side_effect = ExceptionResourceAlreadyExists('Class ZCL_AWESOME_SAPCLI already exists')

        clas, created = create_class(self.context, CLASS_NAME, DESCRIPTION)

        self.assertIs(clas, self.clas)
        self.assertFalse(created)
        self.clas.fetch.assert_called_once_with()
        self.assertEqual(self.observer.mock_calls, [call.creating('Class', CLASS_NAME)])

    def test_existing_class_in_other_package(self):
        self.clas.create.side_effect = ExceptionResourceAlreadyExists('Class ZCL_AWESOME_SAPCLI already exists')
        self.clas.reference.name = 'ZCALISTHENICS'

        with self.assertRaises(ExceptionCheckinFailure) as caught:
            create_class(self.context, CLASS_NAME, DESCRIPTION)

        self.assertEqual(str(caught.exception),
                         'Cannot checkin class ZCL_AWESOME_SAPCLI into package $VICTORIOUS.'
                         ' It already exists in package ZCALISTHENICS.')


class TestWriteClass(unittest.TestCase):

    def setUp(self):
        # One parent mock records the order of checks, messages and writes
        self.steps = Mock()
        self.steps.check.return_value = Mock(has_errors=False)

        check_patcher = patch('sap.adt.checks.run_object_parts_check', self.steps.check)
        check_patcher.start()
        self.addCleanup(check_patcher.stop)

        write_patcher = patch('sap.adt.checks.write_source', self.steps.write_source)
        write_patcher.start()
        self.addCleanup(write_patcher.stop)

        self.clas = Mock()
        self.clas.description = DESCRIPTION
        self.clas.include_types = ['definitions', 'implementations', 'macros', 'testclasses', 'main']
        self.clas.write_description = self.steps.write_description

    def write(self, parts, created=False, part_ids=ALL_PART_IDS, description=DESCRIPTION, check_before_save=False):
        context = CheckinContext(Mock(), PACKAGE, CORRNR, check_before_save, self.steps.observer)
        return write_class(context, CLASS_NAME, self.clas, created, description, parts, part_ids)

    def written(self, source, part, source_label, check_after_failed_save=True):
        return call.write_source(source, part, corrnr=CORRNR, source_label=source_label, check_before_save=False,
                                 check_after_failed_save=check_after_failed_save)

    def set_up_part_uris(self):
        self.clas.full_adt_uri = '/sap/bc/adt/oo/classes/zcl_awesome_sapcli'
        self.clas.objtype.get_uri_for_type.return_value = '/source/main'
        self.clas.definitions.full_adt_uri = '/sap/bc/adt/oo/classes/zcl_awesome_sapcli'
        self.clas.definitions.objtype.get_uri_for_type.return_value = '/includes/definitions'
        self.clas.implementations.full_adt_uri = '/sap/bc/adt/oo/classes/zcl_awesome_sapcli'
        self.clas.implementations.objtype.get_uri_for_type.return_value = '/includes/implementations'
        self.clas.macros.full_adt_uri = '/sap/bc/adt/oo/classes/zcl_awesome_sapcli'
        self.clas.macros.objtype.get_uri_for_type.return_value = '/includes/macros'
        self.clas.test_classes.full_adt_uri = '/sap/bc/adt/oo/classes/zcl_awesome_sapcli'
        self.clas.test_classes.objtype.get_uri_for_type.return_value = '/includes/testclasses'

    def test_new_class_writes_parts_in_order(self):
        used = self.write([TESTCLASSES_PART, MACROS_PART, MAIN_PART, LOCALS_IMP_PART, LOCALS_DEF_PART], created=True)

        self.assertEqual(self.steps.mock_calls, [
            call.observer.writing('Clas', CLASS_NAME, 'clas'),
            self.written('CLASS zcl_awesome_sapcli DEFINITION.', self.clas, 'zcl_awesome_sapcli.clas.abap'),
            call.observer.writing('Clas', CLASS_NAME, 'locals_def'),
            self.written('TYPES ty_will_win TYPE abap_bool.', self.clas.definitions,
                         'zcl_awesome_sapcli.clas.locals_def.abap'),
            call.observer.writing('Clas', CLASS_NAME, 'locals_imp'),
            self.written('CLASS lcl_handstand IMPLEMENTATION.', self.clas.implementations,
                         'zcl_awesome_sapcli.clas.locals_imp.abap'),
            call.observer.writing('Clas', CLASS_NAME, 'macros'),
            self.written('DEFINE zz_jakub_wins.', self.clas.macros, 'zcl_awesome_sapcli.clas.macros.abap'),
            call.observer.writing('Clas', CLASS_NAME, 'testclasses'),
            self.written('CLASS ltcl_victory DEFINITION.', self.clas.test_classes,
                         'zcl_awesome_sapcli.clas.testclasses.abap'),
        ])
        self.assertEqual(used, ['zcl_awesome_sapcli.clas.abap', 'zcl_awesome_sapcli.clas.locals_def.abap',
                                'zcl_awesome_sapcli.clas.locals_imp.abap', 'zcl_awesome_sapcli.clas.macros.abap',
                                'zcl_awesome_sapcli.clas.testclasses.abap'])

    def test_new_class_empties_nothing(self):
        used = self.write([MAIN_PART], created=True)

        self.assertEqual(self.steps.write_source.mock_calls, [
            self.written('CLASS zcl_awesome_sapcli DEFINITION.', self.clas, 'zcl_awesome_sapcli.clas.abap'),
        ])
        self.assertEqual(used, ['zcl_awesome_sapcli.clas.abap'])

    def test_existing_class_empties_includes_without_part(self):
        used = self.write([MAIN_PART])

        self.assertEqual(self.steps.mock_calls, [
            call.observer.writing('Clas', CLASS_NAME, 'clas'),
            self.written('CLASS zcl_awesome_sapcli DEFINITION.', self.clas, 'zcl_awesome_sapcli.clas.abap'),
            call.observer.writing('Clas', CLASS_NAME, 'locals_def (empty)'),
            self.written('', self.clas.definitions, None),
            call.observer.writing('Clas', CLASS_NAME, 'locals_imp (empty)'),
            self.written('', self.clas.implementations, None),
            call.observer.writing('Clas', CLASS_NAME, 'macros (empty)'),
            self.written('', self.clas.macros, None),
            call.observer.writing('Clas', CLASS_NAME, 'testclasses (empty)'),
            self.written('', self.clas.test_classes, None),
        ])
        self.assertEqual(used, ['zcl_awesome_sapcli.clas.abap'])

    def test_existing_class_keeps_include_unknown_to_format(self):
        self.write([MAIN_PART], part_ids=ABAPGIT_PART_IDS)

        self.assertEqual(self.steps.write_source.mock_calls, [
            self.written('CLASS zcl_awesome_sapcli DEFINITION.', self.clas, 'zcl_awesome_sapcli.clas.abap'),
            self.written('', self.clas.definitions, None),
            self.written('', self.clas.implementations, None),
            self.written('', self.clas.test_classes, None),
        ])

    def test_existing_class_does_not_create_missing_include(self):
        self.clas.include_types = ['definitions', 'implementations', 'macros', 'main']

        self.write([MAIN_PART])

        self.assertEqual(self.steps.write_source.mock_calls, [
            self.written('CLASS zcl_awesome_sapcli DEFINITION.', self.clas, 'zcl_awesome_sapcli.clas.abap'),
            self.written('', self.clas.definitions, None),
            self.written('', self.clas.implementations, None),
            self.written('', self.clas.macros, None),
        ])

    def test_existing_class_never_empties_main_source(self):
        used = self.write([LOCALS_DEF_PART, LOCALS_IMP_PART, MACROS_PART, TESTCLASSES_PART])

        self.assertEqual(self.steps.write_source.mock_calls, [
            self.written('TYPES ty_will_win TYPE abap_bool.', self.clas.definitions,
                         'zcl_awesome_sapcli.clas.locals_def.abap'),
            self.written('CLASS lcl_handstand IMPLEMENTATION.', self.clas.implementations,
                         'zcl_awesome_sapcli.clas.locals_imp.abap'),
            self.written('DEFINE zz_jakub_wins.', self.clas.macros, 'zcl_awesome_sapcli.clas.macros.abap'),
            self.written('CLASS ltcl_victory DEFINITION.', self.clas.test_classes,
                         'zcl_awesome_sapcli.clas.testclasses.abap'),
        ])
        self.assertEqual(used, ['zcl_awesome_sapcli.clas.locals_def.abap', 'zcl_awesome_sapcli.clas.locals_imp.abap',
                                'zcl_awesome_sapcli.clas.macros.abap', 'zcl_awesome_sapcli.clas.testclasses.abap'])

    def test_part_without_source_label(self):
        used = self.write([('clas', None, 'CLASS zcl_awesome_sapcli DEFINITION.'), MACROS_PART], created=True)

        self.assertEqual(self.steps.mock_calls, [
            call.observer.writing('Clas', CLASS_NAME, 'clas'),
            self.written('CLASS zcl_awesome_sapcli DEFINITION.', self.clas, None),
            call.observer.writing('Clas', CLASS_NAME, 'macros'),
            self.written('DEFINE zz_jakub_wins.', self.clas.macros, 'zcl_awesome_sapcli.clas.macros.abap'),
        ])
        self.assertEqual(used, ['zcl_awesome_sapcli.clas.macros.abap'])

    def test_existing_class_changed_description(self):
        self.clas.description = 'Jakub was a handsome genius already.'

        self.write([MAIN_PART], part_ids=('clas',))

        self.assertEqual(self.steps.mock_calls, [
            call.observer.writing('Clas', CLASS_NAME, 'description'),
            call.write_description(DESCRIPTION, corrnr=CORRNR),
            call.observer.writing('Clas', CLASS_NAME, 'clas'),
            self.written('CLASS zcl_awesome_sapcli DEFINITION.', self.clas, 'zcl_awesome_sapcli.clas.abap'),
        ])

    def test_existing_class_same_description(self):
        self.write([MAIN_PART], part_ids=('clas',))

        self.assertEqual(self.steps.mock_calls, [
            call.observer.writing('Clas', CLASS_NAME, 'clas'),
            self.written('CLASS zcl_awesome_sapcli DEFINITION.', self.clas, 'zcl_awesome_sapcli.clas.abap'),
        ])

    def test_existing_class_without_description(self):
        self.write([MAIN_PART], part_ids=('clas',), description=None)

        self.steps.write_description.assert_called_once_with('', corrnr=CORRNR)

    def test_existing_class_without_description_in_files_and_system(self):
        self.clas.description = None

        self.write([MAIN_PART], part_ids=('clas',), description=None)

        self.steps.write_description.assert_not_called()

    def test_new_class_description_not_written(self):
        self.clas.description = 'Jakub was a handsome genius already.'

        self.write([MAIN_PART], created=True)

        self.steps.write_description.assert_not_called()

    def test_check_before_save(self):
        self.clas.description = 'Jakub was a handsome genius already.'
        self.clas.include_types = ['definitions', 'main']

        self.write([MAIN_PART, MACROS_PART], check_before_save=True)

        self.assertEqual(self.steps.mock_calls, [
            call.check(self.clas, [(self.clas, 'CLASS zcl_awesome_sapcli DEFINITION.'),
                                   (self.clas.definitions, ''),
                                   (self.clas.macros, 'DEFINE zz_jakub_wins.')]),
            call.observer.writing('Clas', CLASS_NAME, 'description'),
            call.write_description(DESCRIPTION, corrnr=CORRNR),
            call.observer.writing('Clas', CLASS_NAME, 'clas'),
            self.written('CLASS zcl_awesome_sapcli DEFINITION.', self.clas, 'zcl_awesome_sapcli.clas.abap',
                         check_after_failed_save=False),
            call.observer.writing('Clas', CLASS_NAME, 'locals_def (empty)'),
            self.written('', self.clas.definitions, None, check_after_failed_save=False),
            call.observer.writing('Clas', CLASS_NAME, 'macros'),
            self.written('DEFINE zz_jakub_wins.', self.clas.macros, 'zcl_awesome_sapcli.clas.macros.abap',
                         check_after_failed_save=False),
        ])

    def test_check_before_save_errors_write_nothing(self):
        self.set_up_part_uris()
        self.clas.description = 'Jakub was a handsome genius already.'
        self.clas.include_types = ['definitions', 'main']
        result = Mock(has_errors=True)
        self.steps.check.return_value = result

        with self.assertRaises(sap.adt.checks.ObjectCheckFindings) as caught:
            self.write([('clas', None, 'CLASS zcl_awesome_sapcli DEFINITION.'), MACROS_PART], check_before_save=True)

        self.assertIs(caught.exception.adt_object, self.clas)
        self.assertIs(caught.exception.result, result)
        self.assertEqual(caught.exception.source_labels, {
            '/sap/bc/adt/oo/classes/zcl_awesome_sapcli/includes/macros': 'zcl_awesome_sapcli.clas.macros.abap',
        })
        self.assertEqual(self.steps.mock_calls, [
            call.check(self.clas, [(self.clas, 'CLASS zcl_awesome_sapcli DEFINITION.'),
                                   (self.clas.definitions, ''),
                                   (self.clas.macros, 'DEFINE zz_jakub_wins.')]),
        ])

    def test_without_check_before_save_runs_no_check(self):
        self.write([MAIN_PART])

        self.steps.check.assert_not_called()


class TestWriteClassTextSymbols(unittest.TestCase):

    def setUp(self):
        self.observer = Mock()
        self.connection = Mock()
        self.context = CheckinContext(self.connection, PACKAGE, CORRNR, False, self.observer)

        self.editor = MagicMock()
        self.editor.__enter__.return_value = self.editor
        self.text_elements = Mock()
        self.text_elements.open_editor.return_value = self.editor

        text_elements_patcher = patch('sap.adt.textelements.ClassTextElements', return_value=self.text_elements)
        self.fake_text_elements = text_elements_patcher.start()
        self.addCleanup(text_elements_patcher.stop)

    def test_no_text_symbols(self):
        text_elements = write_class_text_symbols(self.context, CLASS_NAME, [])

        self.assertIsNone(text_elements)
        self.fake_text_elements.assert_not_called()
        self.assertEqual(self.observer.mock_calls, [])

    def test_text_symbols(self):
        text_elements = write_class_text_symbols(self.context, CLASS_NAME, [TextSymbol('001', 'Jakub wins!', 20)])

        self.assertIs(text_elements, self.text_elements)
        self.fake_text_elements.assert_called_once_with(self.connection, 'ZCL_AWESOME_SAPCLI')
        self.text_elements.open_editor.assert_called_once_with(corrnr=CORRNR)
        self.editor.write.assert_called_once_with('@MaxLength:20\r\n001=Jakub wins!\r\n')
        self.assertEqual(self.observer.mock_calls, [call.writing('Clas', CLASS_NAME, 'text elements')])


if __name__ == '__main__':
    unittest.main()
