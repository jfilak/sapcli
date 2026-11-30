#!/usr/bin/env python3

import unittest
from unittest.mock import Mock

from sap.adt.objectstructure import parse_object_structure
from sap.errors import SAPCliError
from sap.platform.abap.localrepository import RepositoryObserver
from sap.platform.abap.gcts.transport.clas_source import (
    ClassLayoutError,
    build_main_source,
    definition_lines,
    merge_main_source,
    method_lines,
    standard_main_source,
)

from fixtures_sap_platform_abap_gcts_transport_clas_source import (
    SPLENDID_CHANGED_METH_CLASS_CONSTRUCTOR,
    SPLENDID_CHANGED_METH_PLANCHE,
    SPLENDID_COMMENTED_CPRO,
    SPLENDID_COMMENTED_METH_HANDSTAND,
    SPLENDID_COMMENTED_REBUILT_SOURCE_MAIN,
    SPLENDID_CPRI,
    SPLENDID_CPRO,
    SPLENDID_CPUB,
    SPLENDID_EDITED_CPUB,
    SPLENDID_EDITED_METH_BACK_LEVER,
    SPLENDID_EDITED_METH_DO,
    SPLENDID_EDITED_METH_FRONT_LEVER,
    SPLENDID_EDITED_SOURCE_MAIN,
    SPLENDID_GLUED_ENDCLASS_OBJECT_STRUCTURE_XML,
    SPLENDID_GLUED_ENDCLASS_SOURCE_MAIN,
    SPLENDID_GLUED_METHODS_OBJECT_STRUCTURE_XML,
    SPLENDID_GLUED_METHODS_SOURCE_MAIN,
    SPLENDID_HEADER_WITHOUT_PERIOD_OBJECT_STRUCTURE_XML,
    SPLENDID_HEADER_WITHOUT_PERIOD_SOURCE_MAIN,
    SPLENDID_MERGED_CHANGED_CLASS_CONSTRUCTOR_SOURCE_MAIN,
    SPLENDID_MERGED_CHANGED_DO_SOURCE_MAIN,
    SPLENDID_MERGED_CHANGED_PLANCHE_SOURCE_MAIN,
    SPLENDID_MERGED_WITH_LEVERS_SOURCE_MAIN,
    SPLENDID_MERGED_WITHOUT_HANDSTAND_SOURCE_MAIN,
    SPLENDID_METH_CLASS_CONSTRUCTOR,
    SPLENDID_METH_DO,
    SPLENDID_METH_HANDSTAND,
    SPLENDID_METH_IF_OO_ADT_CLASSRUN_MAIN,
    SPLENDID_METH_IF_OO_ADT_CLASSRUN_VICTORY,
    SPLENDID_METH_MUSCLE_UP,
    SPLENDID_METH_ON_AWESOME_PROGRESS,
    SPLENDID_METH_PLANCHE,
    SPLENDID_NO_METHOD_CPUB,
    SPLENDID_NO_METHOD_MERGED_WITH_PLANCHE_SOURCE_MAIN,
    SPLENDID_NO_METHOD_OBJECT_STRUCTURE_XML,
    SPLENDID_NO_METHOD_SOURCE_MAIN,
    SPLENDID_OBJECT_STRUCTURE_XML,
    SPLENDID_ONE_METHOD_CPRI,
    SPLENDID_ONE_METHOD_CPUB,
    SPLENDID_ONE_METHOD_MERGED_WITH_FRONT_LEVER_SOURCE_MAIN,
    SPLENDID_ONE_METHOD_METH_PLANCHE,
    SPLENDID_ONE_METHOD_OBJECT_STRUCTURE_XML,
    SPLENDID_ONE_METHOD_REBUILT_SOURCE_MAIN,
    SPLENDID_ONE_METHOD_SOURCE_MAIN,
    SPLENDID_REBUILT_SOURCE_MAIN,
    SPLENDID_SOURCE_MAIN,
    SPLENDID_SPLIT_HEADER_NO_METHOD_OBJECT_STRUCTURE_XML,
    SPLENDID_SPLIT_HEADER_NO_METHOD_SOURCE_MAIN,
    SPLENDID_SPLIT_HEADER_OBJECT_STRUCTURE_XML,
    SPLENDID_SPLIT_HEADER_SOURCE_MAIN,
    SPLENDID_SPLIT_HEADER_WITH_PLANCHE_SOURCE_MAIN,
    SPLENDID_SPLIT_HEADER_WITHOUT_PLANCHE_SOURCE_MAIN,
    SPLENDID_WITHOUT_BLOCKS_XML,
)


CLASS_NAME = 'zcl_sapcli_splendid_layout'


def lines(text):
    """The lines of a gCTS file: LF, no trailing newline"""

    return text.split('\n')


def splendid_definition():
    return definition_lines(lines(SPLENDID_CPUB), lines(SPLENDID_CPRO), lines(SPLENDID_CPRI))


def splendid_methods():
    return {
        'CLASS_CONSTRUCTOR': lines(SPLENDID_METH_CLASS_CONSTRUCTOR),
        'DO': lines(SPLENDID_METH_DO),
        'HANDSTAND': lines(SPLENDID_METH_HANDSTAND),
        'IF_OO_ADT_CLASSRUN~MAIN': lines(SPLENDID_METH_IF_OO_ADT_CLASSRUN_MAIN),
        'IF_OO_ADT_CLASSRUN_VICTORY': lines(SPLENDID_METH_IF_OO_ADT_CLASSRUN_VICTORY),
        'MUSCLE_UP': lines(SPLENDID_METH_MUSCLE_UP),
        'ON_AWESOME_PROGRESS': lines(SPLENDID_METH_ON_AWESOME_PROGRESS),
        'PLANCHE': lines(SPLENDID_METH_PLANCHE),
    }


def splendid_structure():
    return parse_object_structure(SPLENDID_OBJECT_STRUCTURE_XML)


def one_method_definition():
    return definition_lines(lines(SPLENDID_ONE_METHOD_CPUB), lines(''), lines(SPLENDID_ONE_METHOD_CPRI))


class TestDefinitionLines(unittest.TestCase):

    def test_sections_without_comments(self):
        self.assertEqual(splendid_definition(),
                         lines(SPLENDID_CPUB) + ['  PROTECTED SECTION.',
                                                 '    METHODS muscle_up.',
                                                 '  PRIVATE SECTION.',
                                                 '    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.'])

    def test_banner_moved_behind_section_line(self):
        definition = definition_lines(lines(SPLENDID_CPUB), lines(SPLENDID_COMMENTED_CPRO), lines(SPLENDID_CPRI))

        self.assertEqual(definition[len(lines(SPLENDID_CPUB)):],
                         ['  PROTECTED SECTION.',
                          '*"* protected components of class ZCL_SAPCLI_SPLENDID_LAYOUT',
                          '*"* do not include other source files here!!!',
                          '',
                          '    METHODS muscle_up.',
                          '  PRIVATE SECTION.',
                          '    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.'])

    def test_empty_section_dropped(self):
        self.assertEqual(one_method_definition(),
                         lines(SPLENDID_ONE_METHOD_CPUB) + ['  PRIVATE SECTION.'])

    def test_section_of_comments_dropped(self):
        definition = definition_lines(lines(SPLENDID_ONE_METHOD_CPUB),
                                      ['*"* protected components of class ZCL_SAPCLI_SPLENDID_LAYOUT', ''],
                                      lines(SPLENDID_ONE_METHOD_CPRI))

        self.assertEqual(definition, lines(SPLENDID_ONE_METHOD_CPUB) + ['  PRIVATE SECTION.'])

    def test_statement_with_comment_is_first_statement(self):
        definition = definition_lines(lines(SPLENDID_ONE_METHOD_CPUB),
                                      ['  "* Jakub keeps secrets',
                                       '  PROTECTED SECTION. " philosophy of calisthenics',
                                       '    METHODS muscle_up.'],
                                      lines(SPLENDID_ONE_METHOD_CPRI))

        self.assertEqual(definition[len(lines(SPLENDID_ONE_METHOD_CPUB)):],
                         ['  PROTECTED SECTION. " philosophy of calisthenics',
                          '  "* Jakub keeps secrets',
                          '    METHODS muscle_up.',
                          '  PRIVATE SECTION.'])

    def test_public_section_unchanged(self):
        definition = definition_lines(['* Jakub is a handsome genius', '', 'CLASS zcl_awesome_sapcli DEFINITION PUBLIC.'],
                                      ['  PROTECTED SECTION.'],
                                      ['  PRIVATE SECTION.'])

        self.assertEqual(definition,
                         ['* Jakub is a handsome genius',
                          '',
                          'CLASS zcl_awesome_sapcli DEFINITION PUBLIC.',
                          '  PROTECTED SECTION.',
                          '  PRIVATE SECTION.'])


class TestMethodLines(unittest.TestCase):

    def test_comment_behind_endmethod_kept(self):
        self.assertEqual(method_lines(lines(SPLENDID_METH_DO)),
                         ['  METHOD do.',
                          '    CLEAR p_out.',
                          '  ENDMETHOD.                    "do'])

    def test_multi_line_method_statement_unchanged(self):
        self.assertEqual(method_lines(lines(SPLENDID_METH_PLANCHE)), lines(SPLENDID_METH_PLANCHE))

    def test_comments_moved_into_method(self):
        self.assertEqual(method_lines(lines(SPLENDID_COMMENTED_METH_HANDSTAND)),
                         ['  METHOD handstand.',
                          '* Jakub warms up for the handstand',
                          '',
                          '  "! philosophy first',
                          '  " cool down',
                          '  ENDMETHOD.'])

    def test_comments_around_method_on_one_line(self):
        # the leading comment moves behind the only statement line and back
        # in front of it with the trailing comment, as in normalize_source
        self.assertEqual(method_lines(['* Jakub stretches', '  METHOD handstand. ENDMETHOD.', '  " and smiles']),
                         ['* Jakub stretches', '  " and smiles', '  METHOD handstand. ENDMETHOD.'])

    def test_comments_indented_with_tab_are_statements(self):
        # normalize_source takes a line for a comment only with blanks in front
        # of its double quote (CN space): a tab makes it a statement line, as
        # verified on the live system
        tab_indented = ['\t" Jakub warms up', '  METHOD handstand.', '  ENDMETHOD.', '\t" and smiles']
        self.assertEqual(method_lines(tab_indented), tab_indented)

    def test_trailing_empty_lines_without_comments_kept(self):
        self.assertEqual(method_lines(['  METHOD handstand.', '  ENDMETHOD.', '', '']),
                         ['  METHOD handstand.', '  ENDMETHOD.', '', ''])

    def test_no_statement(self):
        self.assertEqual(method_lines(['* Jakub rests today', '']), [])


class TestStandardMainSource(unittest.TestCase):

    def test_many_methods_as_rebuilt_by_system(self):
        source = standard_main_source(CLASS_NAME, splendid_definition(), splendid_methods())

        self.assertEqual(source, SPLENDID_REBUILT_SOURCE_MAIN)

    def test_one_method_as_rebuilt_by_system(self):
        source = standard_main_source(CLASS_NAME, one_method_definition(),
                                      {'PLANCHE': lines(SPLENDID_ONE_METHOD_METH_PLANCHE)})

        self.assertEqual(source, SPLENDID_ONE_METHOD_REBUILT_SOURCE_MAIN)

    def test_commented_includes_as_rebuilt_by_system(self):
        methods = splendid_methods()
        methods['HANDSTAND'] = method_lines(lines(SPLENDID_COMMENTED_METH_HANDSTAND))
        definition = definition_lines(lines(SPLENDID_CPUB), lines(SPLENDID_COMMENTED_CPRO), lines(SPLENDID_CPRI))

        source = standard_main_source(CLASS_NAME, definition, methods)

        self.assertEqual(source, SPLENDID_COMMENTED_REBUILT_SOURCE_MAIN)

    def test_no_methods(self):
        source = standard_main_source(CLASS_NAME, lines(SPLENDID_NO_METHOD_CPUB), {})

        self.assertEqual(source,
                         SPLENDID_NO_METHOD_CPUB + '''
ENDCLASS.



CLASS ZCL_SAPCLI_SPLENDID_LAYOUT IMPLEMENTATION.
ENDCLASS.''')


class TestMergeMainSource(unittest.TestCase):

    def test_no_change(self):
        source = merge_main_source(splendid_definition(), splendid_methods(), SPLENDID_SOURCE_MAIN, splendid_structure())

        self.assertEqual(source, SPLENDID_SOURCE_MAIN)

    def test_method_changed(self):
        methods = splendid_methods()
        methods['DO'] = lines(SPLENDID_EDITED_METH_DO)

        source = merge_main_source(splendid_definition(), methods, SPLENDID_SOURCE_MAIN, splendid_structure())

        self.assertEqual(source, SPLENDID_MERGED_CHANGED_DO_SOURCE_MAIN)

    def test_method_removed_with_empty_lines_in_front(self):
        methods = splendid_methods()
        del methods['HANDSTAND']

        source = merge_main_source(splendid_definition(), methods, SPLENDID_SOURCE_MAIN, splendid_structure())

        self.assertEqual(source, SPLENDID_MERGED_WITHOUT_HANDSTAND_SOURCE_MAIN)

    def test_methods_added_sorted_after_last_method(self):
        methods = splendid_methods()
        methods['FRONT_LEVER'] = lines(SPLENDID_EDITED_METH_FRONT_LEVER)
        methods['BACK_LEVER'] = lines(SPLENDID_EDITED_METH_BACK_LEVER)

        source = merge_main_source(splendid_definition(), methods, SPLENDID_SOURCE_MAIN, splendid_structure())

        self.assertEqual(source, SPLENDID_MERGED_WITH_LEVERS_SOURCE_MAIN)

    def test_all_edits_as_accepted_by_adt(self):
        definition = definition_lines(lines(SPLENDID_EDITED_CPUB), lines(SPLENDID_CPRO), lines(SPLENDID_CPRI))
        methods = splendid_methods()
        methods['DO'] = lines(SPLENDID_EDITED_METH_DO)
        del methods['HANDSTAND']
        methods['FRONT_LEVER'] = lines(SPLENDID_EDITED_METH_FRONT_LEVER)
        methods['BACK_LEVER'] = lines(SPLENDID_EDITED_METH_BACK_LEVER)

        source = merge_main_source(definition, methods, SPLENDID_SOURCE_MAIN, splendid_structure())

        self.assertEqual(source, SPLENDID_EDITED_SOURCE_MAIN)

    def test_multi_line_method_statement_changed(self):
        methods = splendid_methods()
        methods['PLANCHE'] = lines(SPLENDID_CHANGED_METH_PLANCHE)

        source = merge_main_source(splendid_definition(), methods, SPLENDID_SOURCE_MAIN, splendid_structure())

        self.assertEqual(source, SPLENDID_MERGED_CHANGED_PLANCHE_SOURCE_MAIN)

    def test_method_without_empty_lines_in_front_changed(self):
        methods = splendid_methods()
        methods['CLASS_CONSTRUCTOR'] = lines(SPLENDID_CHANGED_METH_CLASS_CONSTRUCTOR)

        source = merge_main_source(splendid_definition(), methods, SPLENDID_SOURCE_MAIN, splendid_structure())

        self.assertEqual(source, SPLENDID_MERGED_CHANGED_CLASS_CONSTRUCTOR_SOURCE_MAIN)

    def test_one_system_method_no_change(self):
        source = merge_main_source(one_method_definition(),
                                   {'PLANCHE': lines(SPLENDID_ONE_METHOD_METH_PLANCHE)},
                                   SPLENDID_ONE_METHOD_SOURCE_MAIN,
                                   parse_object_structure(SPLENDID_ONE_METHOD_OBJECT_STRUCTURE_XML))

        self.assertEqual(source, SPLENDID_ONE_METHOD_SOURCE_MAIN)

    def test_one_system_method_method_added(self):
        source = merge_main_source(one_method_definition(),
                                   {'PLANCHE': lines(SPLENDID_ONE_METHOD_METH_PLANCHE),
                                    'FRONT_LEVER': lines(SPLENDID_EDITED_METH_FRONT_LEVER)},
                                   SPLENDID_ONE_METHOD_SOURCE_MAIN,
                                   parse_object_structure(SPLENDID_ONE_METHOD_OBJECT_STRUCTURE_XML))

        self.assertEqual(source, SPLENDID_ONE_METHOD_MERGED_WITH_FRONT_LEVER_SOURCE_MAIN)

    def test_no_system_method_no_change(self):
        source = merge_main_source(lines(SPLENDID_NO_METHOD_CPUB),
                                   {},
                                   SPLENDID_NO_METHOD_SOURCE_MAIN,
                                   parse_object_structure(SPLENDID_NO_METHOD_OBJECT_STRUCTURE_XML))

        self.assertEqual(source, SPLENDID_NO_METHOD_SOURCE_MAIN)

    def test_no_system_method_method_added(self):
        source = merge_main_source(lines(SPLENDID_NO_METHOD_CPUB),
                                   {'PLANCHE': lines(SPLENDID_ONE_METHOD_METH_PLANCHE)},
                                   SPLENDID_NO_METHOD_SOURCE_MAIN,
                                   parse_object_structure(SPLENDID_NO_METHOD_OBJECT_STRUCTURE_XML))

        self.assertEqual(source, SPLENDID_NO_METHOD_MERGED_WITH_PLANCHE_SOURCE_MAIN)

    def test_split_implementation_statement_no_change(self):
        source = merge_main_source(lines(SPLENDID_SPLIT_HEADER_SOURCE_MAIN)[:9],
                                   {'PLANCHE': ['  METHOD planche.', '  ENDMETHOD.'],
                                    'HANDSTAND': ['  METHOD handstand.', '  ENDMETHOD.']},
                                   SPLENDID_SPLIT_HEADER_SOURCE_MAIN,
                                   parse_object_structure(SPLENDID_SPLIT_HEADER_OBJECT_STRUCTURE_XML))

        self.assertEqual(source, SPLENDID_SPLIT_HEADER_SOURCE_MAIN)

    def test_split_implementation_statement_first_method_removed(self):
        definition_without_planche = lines(SPLENDID_SPLIT_HEADER_SOURCE_MAIN)[:7] + ['    METHODS handstand.']

        source = merge_main_source(definition_without_planche,
                                   {'HANDSTAND': ['  METHOD handstand.', '  ENDMETHOD.']},
                                   SPLENDID_SPLIT_HEADER_SOURCE_MAIN,
                                   parse_object_structure(SPLENDID_SPLIT_HEADER_OBJECT_STRUCTURE_XML))

        self.assertEqual(source, SPLENDID_SPLIT_HEADER_WITHOUT_PLANCHE_SOURCE_MAIN)

    def test_split_implementation_statement_no_system_method_method_added(self):
        definition_with_planche = lines(SPLENDID_SPLIT_HEADER_NO_METHOD_SOURCE_MAIN)[:8] + ['    METHODS planche.']

        source = merge_main_source(definition_with_planche,
                                   {'PLANCHE': ['  METHOD planche.', '  ENDMETHOD.']},
                                   SPLENDID_SPLIT_HEADER_NO_METHOD_SOURCE_MAIN,
                                   parse_object_structure(SPLENDID_SPLIT_HEADER_NO_METHOD_OBJECT_STRUCTURE_XML))

        self.assertEqual(source, SPLENDID_SPLIT_HEADER_WITH_PLANCHE_SOURCE_MAIN)

    def test_error_implementation_statement_without_period(self):
        with self.assertRaises(ClassLayoutError) as caught:
            merge_main_source(lines(SPLENDID_HEADER_WITHOUT_PERIOD_SOURCE_MAIN)[:2],
                              {},
                              SPLENDID_HEADER_WITHOUT_PERIOD_SOURCE_MAIN,
                              parse_object_structure(SPLENDID_HEADER_WITHOUT_PERIOD_OBJECT_STRUCTURE_XML))

        self.assertEqual(str(caught.exception),
                         'The object structure of ZCL_SAPCLI_SPLENDID_LAYOUT does not fit source/main of 5 lines:'
                         ' CLASS IMPLEMENTATION at the line 4 has no period in front of the line 5')

    def test_error_is_sapcli_error(self):
        self.assertTrue(issubclass(ClassLayoutError, SAPCliError))

    def test_error_without_structure(self):
        with self.assertRaises(ClassLayoutError) as caught:
            merge_main_source(one_method_definition(),
                              {'PLANCHE': lines(SPLENDID_ONE_METHOD_METH_PLANCHE)},
                              SPLENDID_ONE_METHOD_SOURCE_MAIN,
                              None)

        self.assertEqual(str(caught.exception), 'There is no object structure of the class to merge with source/main')

    def test_error_without_blocks(self):
        with self.assertRaises(ClassLayoutError) as caught:
            merge_main_source(one_method_definition(),
                              {'PLANCHE': lines(SPLENDID_ONE_METHOD_METH_PLANCHE)},
                              SPLENDID_ONE_METHOD_SOURCE_MAIN,
                              parse_object_structure(SPLENDID_WITHOUT_BLOCKS_XML))

        self.assertEqual(str(caught.exception),
                         'The object structure of ZCL_SAPCLI_SPLENDID_LAYOUT has no definition and implementation block'
                         ' in source/main')

    def test_error_blocks_outside_source(self):
        source_without_endclass = SPLENDID_SOURCE_MAIN[:SPLENDID_SOURCE_MAIN.rindex('\n')]

        with self.assertRaises(ClassLayoutError) as caught:
            merge_main_source(splendid_definition(), splendid_methods(), source_without_endclass, splendid_structure())

        self.assertEqual(str(caught.exception),
                         'The object structure of ZCL_SAPCLI_SPLENDID_LAYOUT does not fit source/main of 53 lines:'
                         ' ENDCLASS at the line 54')

    def test_error_definition_outside_source(self):
        with self.assertRaises(ClassLayoutError) as caught:
            merge_main_source(splendid_definition(), splendid_methods(), SPLENDID_ONE_METHOD_SOURCE_MAIN,
                              splendid_structure())

        self.assertEqual(str(caught.exception),
                         'The object structure of ZCL_SAPCLI_SPLENDID_LAYOUT does not fit source/main of 18 lines:'
                         ' definition at the lines 2-21')

    def test_error_methods_on_one_line(self):
        with self.assertRaises(ClassLayoutError) as caught:
            merge_main_source(lines(SPLENDID_GLUED_METHODS_SOURCE_MAIN)[:5],
                              {'PLANCHE': ['  METHOD planche.', '  ENDMETHOD.'],
                               'HANDSTAND': ['  METHOD handstand.', '  ENDMETHOD.']},
                              SPLENDID_GLUED_METHODS_SOURCE_MAIN,
                              parse_object_structure(SPLENDID_GLUED_METHODS_OBJECT_STRUCTURE_XML))

        self.assertEqual(str(caught.exception),
                         'The object structure of ZCL_SAPCLI_SPLENDID_LAYOUT does not fit source/main of 9 lines:'
                         ' method HANDSTAND at the lines 7-8')

    def test_error_method_on_line_of_endclass(self):
        with self.assertRaises(ClassLayoutError) as caught:
            merge_main_source(lines(SPLENDID_GLUED_ENDCLASS_SOURCE_MAIN)[:4],
                              {'PLANCHE': ['  METHOD planche.', '  ENDMETHOD.']},
                              SPLENDID_GLUED_ENDCLASS_SOURCE_MAIN,
                              parse_object_structure(SPLENDID_GLUED_ENDCLASS_OBJECT_STRUCTURE_XML))

        self.assertEqual(str(caught.exception),
                         'The object structure of ZCL_SAPCLI_SPLENDID_LAYOUT does not fit source/main of 7 lines:'
                         ' ENDCLASS at the line 7')


class TestBuildMainSource(unittest.TestCase):

    def setUp(self):
        self.observer = Mock(spec=RepositoryObserver)

    def test_new_class_standard_layout(self):
        source = build_main_source(self.observer, CLASS_NAME, splendid_definition(), splendid_methods())

        self.assertEqual(source, SPLENDID_REBUILT_SOURCE_MAIN)
        self.observer.warning.assert_not_called()

    def test_existing_class_merged(self):
        methods = splendid_methods()
        methods['DO'] = lines(SPLENDID_EDITED_METH_DO)

        source = build_main_source(self.observer, CLASS_NAME, splendid_definition(), methods,
                                   system_source=SPLENDID_SOURCE_MAIN, structure=splendid_structure())

        self.assertEqual(source, SPLENDID_MERGED_CHANGED_DO_SOURCE_MAIN)
        self.observer.warning.assert_not_called()

    def test_existing_class_fallback_to_standard_layout(self):
        source = build_main_source(self.observer, CLASS_NAME, one_method_definition(),
                                   {'PLANCHE': lines(SPLENDID_ONE_METHOD_METH_PLANCHE)},
                                   system_source=SPLENDID_ONE_METHOD_SOURCE_MAIN,
                                   structure=parse_object_structure(SPLENDID_WITHOUT_BLOCKS_XML))

        self.assertEqual(source, SPLENDID_ONE_METHOD_REBUILT_SOURCE_MAIN)
        self.observer.warning.assert_called_once_with(
            'The object structure of ZCL_SAPCLI_SPLENDID_LAYOUT has no definition and implementation block in source/main:'
            ' the methods of zcl_sapcli_splendid_layout get the standard layout')

    def test_existing_class_without_structure_fallback_to_standard_layout(self):
        source = build_main_source(self.observer, CLASS_NAME, one_method_definition(),
                                   {'PLANCHE': lines(SPLENDID_ONE_METHOD_METH_PLANCHE)},
                                   system_source=SPLENDID_ONE_METHOD_SOURCE_MAIN)

        self.assertEqual(source, SPLENDID_ONE_METHOD_REBUILT_SOURCE_MAIN)
        self.observer.warning.assert_called_once_with(
            'There is no object structure of the class to merge with source/main:'
            ' the methods of zcl_sapcli_splendid_layout get the standard layout')


if __name__ == '__main__':
    unittest.main()
