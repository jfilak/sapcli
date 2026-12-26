# pylint: disable=too-many-lines
"""ADT proxy for ABAP Unit"""

import os
import sys
from collections import defaultdict
from enum import Enum
from functools import partial
from xml.sax.saxutils import escape, quoteattr
from itertools import islice
from dataclasses import dataclass
from typing import List

import sap
import sap.adt
import sap.adt.uri
import sap.adt.object_factory
import sap.adt.aunit
import sap.adt.api.aunit
import sap.adt.objects
import sap.adt.cts
import sap.cli.core
from sap.cli.core import (
    ConsoleErrorDecorator
)
import sap.adt.acoverage
from sap.adt.acoverage_statements import (
    ACoverageStatements,
    StatementsBulkRequest,
    StatementRequest,
    parse_statements_response
)
from sap.adt.errors import InvalidURIError
from sap.errors import SAPCliError
from sap.cli.localrepo import load_local_objects, locate_source


OBJECT_TYPES = ['program', 'program-include', 'class', 'package', 'function-group', 'function-module', 'transport']
NAME_HELP = r'Object name; transport number for transport; INCLUDE or MAIN\INCLUDE for program-include'

# Unix systems keep only the lowest 8 bits of exit codes and 256 would become 0
MAX_EXIT_CODE = 255


def mod_log():
    """AUnit module logger"""

    return sap.get_logger()


def create_aunit_runner(connection, compat=False):
    """Factory that returns an AUnit executor.

    Returns AUnitAPI (async, new protocol) by default.
    Returns AUnit (sync, legacy protocol) when compat=True.
    """

    if compat:
        return sap.adt.AUnit(connection)

    return sap.adt.api.aunit.AUnit(connection)


class CommandGroup(sap.cli.core.CommandGroup):
    """Adapter converting command line parameters to sap.adt.Class methods
       calls.
    """

    def __init__(self):
        super().__init__('aunit', description='ABAP Unit: run or list tests and measure code coverage')


def print_aunit_human_alerts(console, alerts):
    """A helper method printing out alerts not linked to any test case
       and returning number of critical errors.
    """

    errors = 0

    for alert in alerts:
        console.printout(f'* [{alert.severity}] [{alert.kind}] - {alert.title}')
        if alert.is_error:
            errors += 1

    return errors


def print_aunit_human(run_results, console):
    """Print AUnit results in the human readable format"""

    errors = print_aunit_human_alerts(ConsoleErrorDecorator(console),
                                      run_results.alerts)

    successful = 0
    tolerable = 0
    critical = []
    for program in run_results.programs:
        console.printout(f'{program.name}')

        errors += print_aunit_human_alerts(console, program.alerts)

        for test_class in program.test_classes:
            console.printout(f'  {test_class.name}')

            errors += print_aunit_human_alerts(console, test_class.alerts)

            for test_method in test_class.test_methods:
                result = None
                if any((alert.is_error for alert in test_method.alerts)):
                    result = 'ERR'
                    critical.append((program, test_class, test_method))
                elif any((alert.is_warning for alert in test_method.alerts)):
                    result = 'SKIP'
                    tolerable += 1
                else:
                    result = 'OK'
                    successful += 1
                console.printout(f'    {test_method.name} [{result}]')

    if run_results.programs:
        console.printout('')

    for program, test_class, test_method in critical:
        console.printout(f'{program.name}=>{test_class.name}=>{test_method.name}')
        print_aunit_human_alerts(console, test_method.alerts)

    if critical:
        console.printout('')

    errors = errors + len(critical)

    console.printout(f'Successful: {successful}')
    console.printout(f'Warnings:   {tolerable}')
    console.printout(f'Errors:     {errors}')

    return errors


def _is_fully_covered(node):
    """Check if a node and all its descendants have 100% coverage"""

    for coverage in node.coverages:
        if not coverage.total or coverage.executed < coverage.total:
            return False

    return all(_is_fully_covered(child) for child in node.nodes)


def print_acoverage_human(node, console, _indent_level=0, skip_covered=False):
    """Print ACoverage results in the human readable format"""

    ident = '  ' * _indent_level

    # pylint: disable=redefined-argument-from-local
    for node in node.nodes:
        if skip_covered and _is_fully_covered(node):
            continue

        statement_coverage = 0.0
        branch_coverage = 0.0
        procedure_coverage = 0.0
        for coverage in node.coverages:
            if coverage.type == 'statement':
                statement_coverage = (
                    coverage.executed / coverage.total * 100 if coverage.total else 0
                )
            elif coverage.type == 'branch':
                branch_coverage = (
                    coverage.executed / coverage.total * 100 if coverage.total else 0
                )
            elif coverage.type == 'procedure':
                procedure_coverage = (
                    coverage.executed / coverage.total * 100 if coverage.total else 0
                )

        console.printout(f'{ident}{node.name} : {statement_coverage:.2f}% : {branch_coverage:.2f}% : {procedure_coverage:.2f}%')

        print_acoverage_human(node, console, _indent_level + 1, skip_covered=skip_covered)


# pylint: disable=too-few-public-methods
@dataclass
class XMLElementContext:
    """XML Element context for a naive XML recursive writer"""

    tag: str
    indent: str
    empty: bool


class XMLWriter:
    """A naive implementation of a recursive XML writer
       which quickly and efficiently writes JUnit XML to a console.

       The class abuses ContextMangers the following way:

         with xml_writer.root('parent', bar='grc'):
            with xml_writer.element('child', attr='value'):
                with xml_writer.element('sub-child'):
                    xml_writer.text('first line', end='\n')
                    xml_writer.text('second line')

                xml_writer.element('another-sub-child', attr='empty-elem').close()

       Result:
         <?xml version="1.0" encoding="UTF-8" ?>
         <parent bar="grc">
           <child attr="value">
             <sub-child>first line
second-line</sub-child>
           </child>
         </parent>
    """

    def __init__(self, console, root_tag, **attrs):
        self._console = console

        # New line to simplify generation of text where
        # the closing tag must be on the same line.
        # We cannot print new line after the opening tag
        # because of text too - text must start on the same line.
        self._indent = '  '
        self._stack = []
        self._top = None

        self._console.printout('<?xml version="1.0" encoding="UTF-8" ?>', end='')
        self.element(root_tag, **attrs)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def _terminate_opening_tag(self):
        if self._top.empty:
            self._console.printout('>', end='')

    def close(self):
        """Closes open element - i.e. adds closing tag"""

        if self._top.empty:
            self._console.printout('/>', end='')
        else:
            self._console.printout(f'{self._top.indent}</{self._top.tag}>', end='')

        try:
            self._top = self._stack.pop()
        except IndexError:
            # We are closing the XML document
            self._top = None
            # so print new line at the end
            self._console.printout('')

    def element(self, tag: str, **attrs):
        """Starts new element - i.e. adds opening tag"""

        if self._top is not None:
            indent = self._top.indent + self._indent
            self._terminate_opening_tag()
            self._top.empty = False
            self._stack.append(self._top)
        else:
            indent = '\n'

        self._console.printout(f'{indent}<{tag}', end='')

        for key, value in attrs.items():
            self._console.printout(f' {key}={quoteattr(value)}', end='')

        self._top = XMLElementContext(tag, indent, True)

        return self

    def text(self, lines, end=''):
        """Adds text data to the currently written element"""

        self._terminate_opening_tag()
        self._top.empty = False
        self._top.indent = ''
        self._console.printout(escape(lines), end=end)


def print_junit4_system_err(xml_writer, details):
    """Print AUnit Alert.Details in testcase/system-err"""

    if not details:
        return

    with xml_writer.element('system-err'):
        for detail in islice(details, len(details) - 1):
            xml_writer.text(detail, end='\n')

        xml_writer.text(details[-1])


def print_junit4_testcase_error(xml_writer, alert):
    """Print AUnit Alert as JUnit4 testcase/error"""

    with xml_writer.element('error', type=alert.kind, message=alert.title):
        if not alert.stack:
            return

        for frame in islice(alert.stack, len(alert.stack) - 1):
            xml_writer.text(frame, end='\n')

        xml_writer.text(alert.stack[-1])


def print_junit4_testcase_skipped(xml_writer, alert):
    """Print AUnit Alert as JUnit4 testcase/skipped"""

    xml_writer.element('skipped', message=alert.title).close()

    if not alert.stack:
        return

    with xml_writer.element('system-out'):
        for frame in islice(alert.stack, len(alert.stack) - 1):
            xml_writer.text(frame, end='\n')

        xml_writer.text(alert.stack[-1])


def print_junit4_testcase(xml_writer, test_class, method_name, alerts):
    """Prints XML content for the give alerts and returns number of errors."""

    status = 'OK'

    if any((alert.is_error for alert in alerts)):
        status = 'ERR'
    elif any((alert.is_warning for alert in alerts)):
        status = 'SKIP'

    with xml_writer.element('testcase', name=method_name, classname=test_class, status=status):
        for alert in alerts:
            print_junit4_system_err(xml_writer, alert.details)

            if alert.is_skip:
                print_junit4_testcase_skipped(xml_writer, alert)
            else:
                print_junit4_testcase_error(xml_writer, alert)

    if status == 'ERR':
        return 1

    return 0


def print_aunit_junit4(run_results, args, console):
    """Print results to console in the form of JUnit"""

    testsuite_name = "|".join(args.name)

    # We must print alerts to STDERR because STDOUT is supposed
    # to be the JUnit XML contents.
    critical = print_aunit_human_alerts(ConsoleErrorDecorator(console),
                                        run_results.alerts)

    with XMLWriter(console, 'testsuites', name=testsuite_name) as xml_writer:
        for program in run_results.programs:
            if program.alerts:
                critical += print_junit4_testcase(xml_writer,
                                                  program.name,
                                                  program.name,
                                                  program.alerts)

            for test_class in program.test_classes:
                with xml_writer.element('testsuite',
                                        name=test_class.name,
                                        package=program.name,
                                        tests=str(len(test_class.test_methods))):

                    if test_class.alerts:
                        critical += print_junit4_testcase(xml_writer,
                                                          test_class.name,
                                                          test_class.name,
                                                          test_class.alerts)

                    if not test_class.test_methods:
                        continue

                    tc_class_name = test_class.name
                    if program.name != test_class.name:
                        tc_class_name = f'{program.name}=>{test_class.name}'

                    for test_method in test_class.test_methods:
                        critical += print_junit4_testcase(xml_writer,
                                                          tc_class_name,
                                                          test_method.name,
                                                          test_method.alerts)

    return critical


def _walk_for_testclass(program):
    """Returns the path of the test-class file found anywhere below
       the current directory or None.
    """

    name = f'{program.lower()}.clas.testclasses.abap'
    for root, _, files in os.walk('.'):
        if name in files:
            return os.path.join(root, name)[2:]

    return None


def find_testclass(package, program, testclass, file_required=False, local_objects=None):
    """Find the relative path of the test-class file"""

    if local_objects is None:
        filename = _walk_for_testclass(program)
    else:
        located = locate_source(local_objects, 'CLAS/OC', program, 'includes/testclasses', 1)
        filename = located[0] if located is not None else None

    if filename is not None:
        return filename

    if file_required:
        return None

    return package + '/' + program + '=>' + testclass


def print_sonar_alert(alert, console):
    """Print AUnit Alert as sonar message"""

    def print_alert():
        for line in alert.details:
            console.printout(escape(line))

        if alert.details and alert.stack:
            console.printout('')

        for frame in alert.stack:
            console.printout(escape(frame))

    if alert.is_error:
        console.printout(f'      <error message={quoteattr(alert.title)}>')
        print_alert()
        console.printout('      </error>')
    elif alert.is_warning:
        console.printout(f'      <skipped message={quoteattr(alert.title)}>')
        print_alert()
        console.printout('      </skipped>')


# pylint: disable=too-many-branches
def print_aunit_sonar(run_results, args, console, local_objects=None):
    """Print results to console in the form of Sonar Generic Execution"""

    # We must print alerts to STDERR because STDOUT is supposed
    # to be the Sonar XML contents.
    critical = print_aunit_human_alerts(ConsoleErrorDecorator(console),
                                        run_results.alerts)

    console.printout('<?xml version="1.0" encoding="UTF-8" ?>')
    console.printout('<testExecutions version="1">')

    for program in run_results.programs:
        if program.alerts:
            console.printout(f'    <testCase name={quoteattr(program.name)} duration="0">')

            for alert in program.alerts:
                if alert.is_error:
                    critical += 1

                print_sonar_alert(alert, console)

            console.printout('    </testCase>')

        for test_class in program.test_classes:
            for requested_name in args.name:
                filename = find_testclass(requested_name, program.name, test_class.name, file_required=True,
                                          local_objects=local_objects)
                if filename is not None:
                    break
            else:
                package = args.name[0] if len(args.name) == 1 else 'UNKNOWN_PACKAGE'
                filename = find_testclass(package, program.name, test_class.name, file_required=False,
                                          local_objects=local_objects)

            console.printout(f'  <file path={quoteattr(filename)}>')

            for test_method in test_class.test_methods:
                console.printout(f'    <testCase name={quoteattr(test_method.name)} duration="{test_method.duration}"',
                                 end='')
                if not test_method.alerts:
                    console.printout('/>')
                    continue

                console.printout('>')

                if any((alert.is_error for alert in test_method.alerts)):
                    critical += 1

                for alert in test_method.alerts:
                    print_sonar_alert(alert, console)

                console.printout('    </testCase>')

            if test_class.alerts:
                console.printout(f'    <testCase name={quoteattr(test_class.name)} duration="0">')

                for alert in test_class.alerts:
                    if alert.is_error:
                        critical += 1

                    print_sonar_alert(alert, console)

                console.printout('    </testCase>')

            console.printout('  </file>')

    console.printout('</testExecutions>')

    return critical


def print_aunit_raw(aunit_xml, run_results, console):
    """Prints out raw AUnit XML results"""

    console.printout(aunit_xml)

    critical = sum((alert.is_error for alert in run_results.alerts))
    for program in run_results.programs:
        critical += sum((alert.is_error for alert in program.alerts))

        for test_class in program.test_classes:
            critical += sum((alert.is_error for alert in test_class.alerts))

            for test_method in test_class.test_methods:
                if any((alert.is_error for alert in test_method.alerts)):
                    critical += 1

    return critical


def print_acoverage_raw(acoverage_xml, console):
    """Prints out raw ACoverage XML results"""

    console.printout(acoverage_xml)


def _format_line_ranges(lines):
    """Format a sorted list of line numbers as a coverage-style range string.

    Consecutive lines are collapsed into ranges:
      [55, 224, 225] -> '55, 224-225'
      [183, 184, 185] -> '183-185'
    """

    parts = []
    start = prev = lines[0]
    for line in lines[1:]:
        if line == prev + 1:
            prev = line
        else:
            parts.append(str(start) if start == prev else f'{start}-{prev}')
            start = prev = line
    parts.append(str(start) if start == prev else f'{start}-{prev}')
    return ', '.join(parts)


def print_missed_statements(statement_responses, console, local_objects=None):
    """Print statements with executed=0, grouped by local file or, if
       the statement is not found in local files, by object and part.
    """

    console.printout('Missed statements:')
    groups = {}
    for response in statement_responses:
        for statement in response.statements:
            if statement.executed == '0':
                try:
                    position = statement.get_position()
                except InvalidURIError:
                    continue
                for line in range(position.start_line, position.end_line + 1):
                    located = locate_source(local_objects, position.adt_type, position.object_name,
                                            position.object_part, line)
                    if located is None:
                        located = (f'{position.object_name} ({position.object_part})', line)

                    groups.setdefault(located[0], []).append(located[1])

    for label, lines in groups.items():
        console.printout(label)
        console.printout(f'- {_format_line_ranges(sorted(set(lines)))}')


def get_method_lines_mapping(statement_responses):
    """
    Build mapping using statement_responses
    Mapping structure: {(class_name, method_name):[(line_number, is_covered)]}
    """

    result = defaultdict(list)
    for statement_response in statement_responses:
        split_results = statement_response.name.rsplit('.', 2)
        class_name = split_results[-2]
        method_name = split_results[-1]
        for statement in statement_response.statements:
            try:
                position = statement.get_position()
            except InvalidURIError:
                continue
            is_covered = bool(int(statement.executed or 0))
            # TODO: shall we expand the range?
            result[(class_name, method_name)].append((position.start_line, is_covered))

    return result


def _print_counters_jacoco(node, console, indent, indent_level):
    # pylint: disable=invalid-name
    COVERAGE_COUNTER_TYPE_MAPPING = {
        'branch': 'BRANCH',
        'procedure': 'METHOD',
        'statement': 'INSTRUCTION',
    }

    for coverage in node.coverages:
        coverage_type = COVERAGE_COUNTER_TYPE_MAPPING[coverage.type]
        missed = coverage.total - coverage.executed
        console.printout(f'{indent * indent_level}<counter type="{coverage_type}" missed="{missed}" '
                         f'covered="{coverage.executed}"/>')


def _print_source_file_jacoco(file_name, lines_data, console, indent, indent_level):
    file_level_indent = indent * indent_level
    line_level_indent = indent * (indent_level + 1)

    console.printout(f'{file_level_indent}<sourcefile name={quoteattr(file_name)}>')
    for line_number, is_covered in lines_data:
        covered_instructions = '1' if is_covered else '0'
        missed_instructions = '0' if is_covered else '1'

        console.printout(f'{line_level_indent}<line nr="{line_number}" mi="{missed_instructions}" '
                         f'ci="{covered_instructions}" mb="" cb=""/>')

    console.printout(f'{file_level_indent}</sourcefile>')


def jacoco_source_file(name, local_objects):
    """Returns the path of the local source code file of the class or
       program or the name if there is no such file.
    """

    located = locate_source(local_objects, 'CLAS/OC', name, 'source/main', 1)
    if located is None:
        located = locate_source(local_objects, 'PROG/P', name, 'source/main', 1)

    if located is None:
        return name

    return located[0]


# pylint: disable=too-many-arguments,too-many-positional-arguments
def _print_class_jacoco(node, method_lines_mapping, console, indent, indent_level, local_objects=None):
    class_level_indent = indent * indent_level
    method_level_indent = indent * (indent_level + 1)

    if len(node.name) == 32:
        if node.nodes:
            node = node.nodes[0]
        else:
            class_name = node.name[:30].rstrip('=')
            source_file = jacoco_source_file(class_name, local_objects)
            console.printout(f'{class_level_indent}<class name="{class_name}" sourcefilename={quoteattr(source_file)}>')
            _print_counters_jacoco(node, console, indent, indent_level + 1)
            console.printout(f'{class_level_indent}</class>')
            return

    lines_data = []
    source_file = jacoco_source_file(node.name, local_objects)
    console.printout(f'{class_level_indent}<class name="{node.name}" sourcefilename={quoteattr(source_file)}>')
    for method in node.nodes:
        line, _ = sap.adt.uri.parse_object_implementation_start_uri(method.uri)
        console.printout(f'{method_level_indent}<method name="{method.name}" desc="" line="{line}">')
        _print_counters_jacoco(method, console, indent, indent_level + 2)
        console.printout(f'{method_level_indent}</method>')

        lines_data += method_lines_mapping[(node.name, method.name)]

    _print_counters_jacoco(node, console, indent, indent_level + 1)
    console.printout(f'{class_level_indent}</class>')
    _print_source_file_jacoco(source_file, lines_data, console, indent, indent_level)


def _print_package_jacoco(node, method_lines_mapping, console, indent, indent_level, local_objects=None):
    for package in node.nodes:
        console.printout(f'{indent}<package name="{package.name}">')
        for class_node in package.nodes:
            _print_class_jacoco(class_node, method_lines_mapping, console, indent, indent_level + 1, local_objects)
        _print_counters_jacoco(package, console, indent, indent_level + 1)
        console.printout(f'{indent}</package>')

    _print_counters_jacoco(node, console, indent, indent_level)


def print_acoverage_jacoco(root_node, statement_responses, args, console, local_objects=None):
    """Print results of ACoverage to console in the form of JaCoCo"""

    method_lines_mapping = get_method_lines_mapping(statement_responses)

    # pylint: disable=invalid-name
    INDENT = '   '
    console.printout('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>')
    console.printout('<!DOCTYPE report PUBLIC "-//JACOCO//DTD Report 1.1//EN" "report.dtd">')

    report_name = "|".join(args.name)
    console.printout(f'<report name={quoteattr(report_name)}>')
    _print_package_jacoco(root_node, method_lines_mapping, console, INDENT, 1, local_objects)
    console.printout('</report>')


def get_acoverage_statements(connection, coverage_identifier, statement_uris):
    """Retrieve and parse acoverage statements for specific coverage identifier"""

    acoverage_statements = ACoverageStatements(connection)
    statement_requests = [StatementRequest(uri) for uri in statement_uris]
    bulk_statements = StatementsBulkRequest(coverage_identifier, statement_requests)
    acoverage_statements_response = acoverage_statements.execute(bulk_statements)
    parsed_response = parse_statements_response(acoverage_statements_response.text)

    return parsed_response.statement_responses


class TransportObjectSelector:
    """Select all objects in the transport (task)"""

    def __init__(self, connection, number):
        self._connection = connection
        self._number = number

    def get_testable_objects(self, user=None):
        """Returns the list of all objects which can potentially have Unit tests
           and are included in the give transport.
        """

        types = {'PROG': sap.adt.Program, 'CLAS': sap.adt.Class, 'FUGR': sap.adt.FunctionGroup}

        mod_log().info('Fetching the transport or task %s', self._number)
        workbench = sap.adt.cts.Workbench(self._connection)
        transport = workbench.fetch_transport_request(self._number, user=user)

        if transport is None:
            raise SAPCliError(f'The transport was not found: {self._number}')

        result = []
        for task in transport.tasks:
            for abap_object in task.objects:
                mod_log().debug('? %s %s', abap_object.type, abap_object.name)

                try:
                    # TODO: get rid of the need to create the instances!
                    result.append(types[abap_object.type](self._connection, abap_object.name))
                    mod_log().info('+ %s %s', abap_object.type, abap_object.name)
                except KeyError:
                    pass

        return result


class NoTestableObjectsError(SAPCliError):
    """The transport does not contain any object which can have tests"""

    def __init__(self):
        super().__init__('No testable objects found')


def objects_of_transport(as4user: str, connection: sap.adt.core.Connection,
                         corrnr: str) -> List[sap.adt.objects.ADTObject]:
    """Fetches transports by corrnr and the user and returns a list of testable
       objects.
    """

    transport = TransportObjectSelector(connection, corrnr)

    testable = transport.get_testable_objects(as4user)

    if not testable:
        raise NoTestableObjectsError()

    return testable


def print_aunit_output(args, aunit_response, aunit_parsed_response):
    """Prints AUnit output in selected format and console"""

    console = args.console_factory()

    result = None

    run_results = aunit_parsed_response.run_results

    if args.output == 'human':
        result = print_aunit_human(run_results, console)

    elif args.output == 'raw':
        result = print_aunit_raw(aunit_response.text, run_results, console)

    elif args.output == 'junit4':
        result = print_aunit_junit4(run_results, args, console)

    elif args.output == 'sonar':
        result = print_aunit_sonar(run_results, args, console, local_objects=load_local_objects())
    else:
        raise SAPCliError(f'Unsupported output type: {args.output}')

    return result


def print_acoverage_output(args, acoverage_response, root_node, statement_responses):
    """Prints ACoverage output in selected format and console"""

    if args.coverage_output not in ('raw', 'human', 'jacoco'):
        raise SAPCliError(f'Unsupported output type: {args.coverage_output}')

    coverage_file = None
    if args.coverage_filepath:
        # pylint: disable=consider-using-with
        coverage_file = open(args.coverage_filepath, 'w+', encoding='utf8')
        console = sap.cli.core.PrintConsole(
            out_file=coverage_file,
            err_file=coverage_file
        )
    else:
        console = args.console_factory()

    if args.coverage_output == 'raw':
        print_acoverage_raw(acoverage_response.text, console)
    elif args.coverage_output == 'human':
        print_acoverage_human(root_node, console, skip_covered=args.skip_covered)
    elif args.coverage_output == 'jacoco':
        print_acoverage_jacoco(root_node, statement_responses, args, console, local_objects=load_local_objects())

    if args.coverage_output == 'human' and args.report_missed_lines:
        print_missed_statements(statement_responses, console, local_objects=load_local_objects())

    if coverage_file is not None:
        coverage_file.close()


class ResultOptions(Enum):
    """Options of run method results displaying"""

    ONLY_UNIT = 'unit'
    ONLY_COVERAGE = 'coverage'
    ALL = 'all'


# Mapping from ADT object classes to OSL type codes (for transport in API mode)
_ADT_OBJ_TO_OSL_TYPE = {
    sap.adt.Program: 'PROG',
    sap.adt.Class: 'CLAS',
    sap.adt.FunctionGroup: 'FUGR',
}


def _build_adt_object_sets(connection, args):
    """Build ADTObjectSets from CLI args. May raise SAPCliError."""

    objfactory = sap.adt.object_factory.human_names_factory(connection)
    objfactory.register('transport', partial(objects_of_transport, args.as4user))

    sets = sap.adt.objects.ADTObjectSets()
    for objname in args.name:
        sets.include(objfactory.make(args.type, objname))

    return sets


def _build_objects_info_for_transport(connection, args):
    """Resolve transport objects and convert to API protocol objects_info."""

    objects = objects_of_transport(args.as4user, connection, args.name[0])
    objects_info = []
    for obj in objects:
        osl_type = _ADT_OBJ_TO_OSL_TYPE.get(type(obj))
        if osl_type:
            objects_info.append((obj.name, osl_type))

    if not objects_info:
        raise NoTestableObjectsError()

    return objects_info


def _build_objects_info(args):
    """Build API protocol objects_info from CLI args."""

    objects_info = []
    for name in args.name:
        if args.type == 'program-include':
            parts = name.split('\\')
            if len(parts) > 2:
                raise SAPCliError('Program include name can be: INCLUDE or MAIN\\INCLUDE')
            objects_info.append((parts[-1], args.type))
        else:
            objects_info.append((name, args.type))

    return objects_info


def _build_tests_info(args):
    """Build the list of (class, test class, test method) tuples from --test.

       Returns None if no test methods were selected.
    """

    if not args.test:
        return None

    if args.compat:
        raise SAPCliError('--test cannot be combined with --compat')

    if args.result != ResultOptions.ONLY_UNIT.value:
        raise SAPCliError('--test cannot be combined with coverage results')

    if args.type != 'class':
        raise SAPCliError("--test is only supported for the object type 'class'")

    if len(args.name) != 1:
        raise SAPCliError('--test supports only one class at a time')

    tests = []
    for spec in args.test:
        parts = spec.split(':')
        if len(parts) > 2 or not all(parts):
            raise SAPCliError(f'Invalid --test value: {spec} (expected TESTCLASS or TESTCLASS:TESTMETHOD)')

        tests.append((args.name[0], parts[0], parts[1] if len(parts) == 2 else None))

    return tests


def _preview_run_results(connection, objects_info):
    """Returns the parsed list of tests of the objects without running them"""

    response = sap.adt.api.aunit.AUnit(connection).preview(sap.adt.api.aunit.build_test_run(objects_info))
    return sap.adt.aunit.parse_aunit_response(response.text).run_results


def _verify_selected_tests(tests_info, run_results):
    """Raises SAPCliError if some selected test class or method is not among
       the own tests of the class.

       ADT silently ignores unknown test classes and methods and runs all
       tests instead. Hence, the selection must be checked before the run.
    """

    test_classes = [test_class
                    for program in run_results.programs if not program.is_foreign
                    for test_class in program.test_classes]

    known_classes = {test_class.name.upper() for test_class in test_classes}
    known_methods = {(test_class.name.upper(), test_method.name.upper())
                     for test_class in test_classes
                     for test_method in test_class.test_methods}

    missing = []
    for _, test_class, test_method in tests_info:
        test_class = test_class.upper()
        if test_method is None:
            if test_class not in known_classes:
                missing.append(test_class)
        elif (test_class, test_method.upper()) not in known_methods:
            missing.append(f'{test_class}:{test_method.upper()}')

    if missing:
        raise SAPCliError(f'Tests not found: {", ".join(missing)}')


@CommandGroup.argument('--as4user', nargs='?', help='Owner of the transport (default: the logged-on user; transport only)')
@CommandGroup.argument('--output', choices=['raw', 'human', 'junit4', 'sonar'], default='human',
                       help='Output format of the test results (default: human)')
@CommandGroup.argument('name', nargs='+', type=str, help=NAME_HELP)
@CommandGroup.argument('type', choices=OBJECT_TYPES, help='Type of the tested objects')
@CommandGroup.argument('--result',
                       choices=[
                           ResultOptions.ONLY_UNIT.value,
                           ResultOptions.ONLY_COVERAGE.value,
                           ResultOptions.ALL.value],
                       default=ResultOptions.ONLY_UNIT.value,
                       help='Print test results, code coverage, or both (default: unit)')
@CommandGroup.argument('--coverage-output', choices=['raw', 'human', 'jacoco'], default='human',
                       help='Output format of the code coverage (default: human)')
@CommandGroup.argument('--coverage-filepath', default=None, type=str,
                       help='Write the code coverage to the given file instead of the standard output')
@CommandGroup.argument('--report-missed-lines', action='store_true', default=False,
                       help='Print also line numbers of statements not executed by the tests'
                            ' (--coverage-output human only)')
@CommandGroup.argument('--skip-covered', action='store_true', default=False,
                       help='Do not print completely covered objects (--coverage-output human only)')
@CommandGroup.argument('--test', action='append', metavar='TESTCLASS[:TESTMETHOD]',
                       help='Run only the given local test class or its test method; '
                            'can be repeated (class only)')
@CommandGroup.argument('--compat', action='store_true', default=False,
                       help='Use the deprecated non-public ADT AUnit protocol')
@CommandGroup.examples('sapcli aunit run class ZCL_AWESOME_SAPCLI',
                       'sapcli aunit run class ZCL_AWESOME_SAPCLI --test LTCL_VICTORIOUS:WILL_WIN',
                       "sapcli aunit run package '$AWESOME_SAPCLI' --result all --skip-covered --report-missed-lines")
@CommandGroup.command()
def run(connection, args):
    """Runs unit tests of the given objects and prints out the results

       The exit code is the number of failed tests but not more than 255. Mind
       that it is always 0 with --result coverage.
    """
    # pylint: disable=too-many-locals,too-many-statements

    result = None
    activate_coverage = args.result in (ResultOptions.ONLY_COVERAGE.value, ResultOptions.ALL.value)
    console = args.console_factory()

    try:
        tests_info = _build_tests_info(args)
    except SAPCliError as ex:
        console.printerr(str(ex))
        return 1

    if args.compat:
        # Legacy synchronous protocol
        try:
            sets = _build_adt_object_sets(connection, args)
        except SAPCliError as ex:
            console.printerr(str(ex))
            return 1

        aunit = sap.adt.AUnit(connection)
        aunit_response = aunit.execute(sets, activate_coverage=activate_coverage)
    else:
        # API asynchronous protocol (default)
        try:
            if args.type == 'transport':
                objects_info = _build_objects_info_for_transport(connection, args)
            else:
                objects_info = _build_objects_info(args)

            if tests_info:
                _verify_selected_tests(tests_info, _preview_run_results(connection, objects_info))
        except SAPCliError as ex:
            console.printerr(str(ex))
            return 1

        test_run = sap.adt.api.aunit.build_test_run(objects_info, activate_coverage=activate_coverage, tests=tests_info)
        aunit_api = sap.adt.api.aunit.AUnit(connection)

        if args.output == 'junit4' and not activate_coverage:
            accept = sap.adt.api.aunit.ACCEPT_JUNIT_RESULTS
        else:
            accept = sap.adt.api.aunit.ACCEPT_AUNIT_RESULTS

        aunit_response = aunit_api.execute(test_run, accept=accept)

    if args.output == 'junit4' and not args.compat and not activate_coverage:
        console.printout(aunit_response.text)
        result = sap.adt.api.aunit.count_junit_failed_tests(aunit_response.text)
        aunit_parsed_response = None
    else:
        aunit_parsed_response = sap.adt.aunit.parse_aunit_response(aunit_response.text)

    if aunit_parsed_response is not None \
            and args.result in (ResultOptions.ONLY_UNIT.value, ResultOptions.ALL.value):
        result = print_aunit_output(args, aunit_response, aunit_parsed_response)

    if activate_coverage:
        if not args.compat:
            try:
                sets = _build_adt_object_sets(connection, args)
            except SAPCliError as ex:
                console.printerr(str(ex))
                return 1

        acoverage = sap.adt.ACoverage(connection)
        acoverage_response = acoverage.execute(aunit_parsed_response.coverage_identifier, sets)
        parsed_acoverage_response = acoverage.parse_response(acoverage_response)

        statement_responses = get_acoverage_statements(
            connection,
            aunit_parsed_response.coverage_identifier,
            parsed_acoverage_response.statement_uris
        )

        root_node = parsed_acoverage_response.root_node
        print_acoverage_output(args, acoverage_response, root_node, statement_responses)

    return None if result is None else min(result, MAX_EXIT_CODE)


def _use_unix_newlines():
    """The output of the list command is meant to be processed by scripts,
       hence do not let the text streams produce CRLF on Windows.
    """

    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, 'reconfigure', None)
        if reconfigure is not None:
            reconfigure(newline='\n')


def print_aunit_list(run_results, console):
    """Prints out one tab separated line per previewed test method:
       own|foreign, class, test class, test method
    """

    errors = ConsoleErrorDecorator(console)
    print_aunit_human_alerts(errors, run_results.alerts)

    printed = False
    for program in run_results.programs:
        print_aunit_human_alerts(errors, program.alerts)

        kind = 'foreign' if program.is_foreign else 'own'
        for test_class in program.test_classes:
            for test_method in test_class.test_methods:
                console.printout(f'{kind}\t{program.name}\t{test_class.name}\t{test_method.name}')
                printed = True

    if not printed:
        console.printerr('No tests found')


@CommandGroup.argument('--as4user', nargs='?', help='Owner of the transport (default: the logged-on user; transport only)')
@CommandGroup.argument('name', nargs='+', type=str, help=NAME_HELP)
@CommandGroup.argument('type', choices=OBJECT_TYPES, help='Type of the tested objects')
@CommandGroup.command('list')
def list_tests(connection, args):
    """Lists the test methods (own and foreign) without running them"""

    _use_unix_newlines()
    console = args.console_factory()

    try:
        if args.type == 'transport':
            if len(args.name) != 1:
                raise SAPCliError('Only one transport can be listed at a time')

            objects_info = _build_objects_info_for_transport(connection, args)
        else:
            objects_info = _build_objects_info(args)
    except NoTestableObjectsError:
        console.printerr('No tests found')
        return 0
    except SAPCliError as ex:
        console.printerr(str(ex))
        return 1

    print_aunit_list(_preview_run_results(connection, objects_info), console)

    return 0
