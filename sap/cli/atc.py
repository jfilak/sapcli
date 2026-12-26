"""ATC proxy for ABAP Unit"""
import json
import os
import re
import sys

from xml.sax.saxutils import escape, quoteattr

import sap.adt
import sap.adt.object_factory
import sap.adt.atc
import sap.cli.core
from sap.cli.core import printout
from sap.cli.helpers import raise_if_object_name_is_not_supported
from sap.errors import SAPCliError

CHECKSTYLE_VERSION = '8.36'
ERROR = 'error'
WARNING = 'warning'
INFO = 'info'
SEVERITY_MAPPING = {
    '1': ERROR,
    '2': ERROR,
    '3': WARNING,
    '4': WARNING,
    '5': INFO
}


class ProfileCommandGroup(sap.cli.core.CommandGroup):
    """ATC profile commands
    """

    def __init__(self):
        super().__init__('profile', description='ATC check profiles')


class CommandGroup(sap.cli.core.CommandGroup):
    """Adapter converting command line parameters to sap.adt.Class methods
       calls.
    """

    def __init__(self):
        super().__init__('atc', description='ABAP Test Cockpit: run static code checks and print its customizing and check profiles')

        self.profile_grp = ProfileCommandGroup()

    def install_parser(self, arg_parser):
        atc_group = super().install_parser(arg_parser)

        self.install_sub_group(atc_group, self.profile_grp)


def _format_human_location(location):
    """Format finding location for human output"""

    line, column = get_line_and_column(location)

    if line == '0':
        return 'entire object'
    if column == '0':
        return f'line={line}'
    return f'line={line}, column={column}'


def _collect_findings(all_results, error_level, priority_filter):
    """Walk all worklists and yield ``(obj, findings)`` pairs where findings
       have a priority within ``priority_filter``.

       Objects left without any finding after filtering are skipped so that
       formatters never emit empty output for them. The returned ``stats``
       dict carries the ``exit_code`` (1 if any surviving finding is at or
       below ``error_level``, otherwise 0), updated as the generator is
       consumed.
    """

    stats = {'exit_code': 0}

    def generate():
        for run_results in all_results:
            for obj in run_results.objects:
                findings = [finding for finding in obj.findings
                            if int(finding.priority) <= priority_filter]
                if not findings:
                    continue

                if any(int(finding.priority) <= error_level for finding in findings):
                    stats['exit_code'] = 1

                yield obj, findings

    return generate(), stats


def print_worklists_to_stream(all_results, stream, error_level=99, priority_filter=5):
    """Print results to stream"""

    objects, stats = _collect_findings(all_results, error_level, priority_filter)
    for obj, findings in objects:
        stream.write(f'{obj.object_type_id}/{obj.name}\n')

        for finding in findings:
            location_suffix = _format_human_location(finding.location)
            prio = finding.priority
            title = finding.check_title
            msg = finding.message_title
            stream.write(f'* {prio} :: {title} :: {msg} :: {location_suffix}\n')

    return stats['exit_code']


# pylint: disable=invalid-name
def print_worklists_as_html_to_stream(all_results, stream, error_level=99, priority_filter=5):
    """Print results as html table to stream"""

    stream.write('<table>\n')
    objects, stats = _collect_findings(all_results, error_level, priority_filter)
    for obj, findings in objects:
        stream.write('<tr><th>Object type ID</th>\n'
                     '<th>Name</th></tr>\n')
        stream.write(f'<tr><td>{escape(obj.object_type_id)}</td>\n'
                     f'<td>{escape(obj.name)}</td></tr>\n')
        stream.write('<tr><th>Priority</th>\n'
                     '<th>Check title</th>\n'
                     '<th>Message title</th></tr>\n')
        for finding in findings:
            stream.write(f'<tr><td>{escape(str(finding.priority))}</td>\n'
                         f'<td>{escape(finding.check_title)}</td>\n'
                         f'<td>{escape(finding.message_title)}</td></tr>\n')

    stream.write('</table>\n')
    return stats['exit_code']


def replace_slash(name):
    """Replaces slash with division slash symbol for CheckStyle Jenkins plugin"""

    DIVISION_SLASH = '\u2215'

    return (name or '').replace('/', DIVISION_SLASH)


def get_line_and_column(location):
    """Finds line and column in location"""

    START_PATTERN = r'(start=)(?P<line>\d+)(,(?P<column>\d+))?'

    search_result = re.search(START_PATTERN, location or '')

    line = column = '0'
    if search_result:
        line = search_result.group('line')
        column = search_result.group('column') or '0'

    return line, column


# pylint: disable=invalid-name
def print_worklists_as_checkstyle_xml_to_stream(all_results, stream, error_level=99, severity_mapping=None,
                                                priority_filter=5):
    """Print results as checkstyle xml to stream for all worklists"""

    if not severity_mapping:
        severity_mapping = SEVERITY_MAPPING

    stream.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    stream.write(f'<checkstyle version="{CHECKSTYLE_VERSION}">\n')
    objects, stats = _collect_findings(all_results, error_level, priority_filter)
    for obj, findings in objects:
        filename = f'{replace_slash(obj.typ)}/{replace_slash(f"{obj.package_name}/{obj.name}")}'

        stream.write(f'<file name={quoteattr(filename)}>\n')

        for finding in findings:
            severity = severity_mapping.get(str(finding.priority), INFO)
            line, column = get_line_and_column(finding.location)
            stream.write(f'<error '
                         f'line={quoteattr(line)} '
                         f'column={quoteattr(column)} '
                         f'severity={quoteattr(severity)} '
                         f'message={quoteattr(finding.message_title)} '
                         f'source={quoteattr(finding.check_title)}'
                         f'/>\n')

        stream.write('</file>\n')

    stream.write('</checkstyle>\n')
    return stats['exit_code']


@CommandGroup.command()
def customizing(connection, _):
    """Prints out ATC customizing: the system check variant"""

    settings = sap.adt.atc.fetch_customizing(connection)

    printout('System Check Variant:', settings.system_check_variant)


@CommandGroup.argument('-m', '--max-verdicts', default=100, type=int,
                       help='Maximum number of findings; default == 100')
@CommandGroup.argument('-r', '--variant', default=None, type=str,
                       help='Executed Check Variant; default: the system variant')
@CommandGroup.argument('-e', '--error-level', default=2, type=int,
                       help='Exit with non zero if a finding with this or higher priority is returned; '
                            '1 is the highest (default: 2)')
@CommandGroup.argument('name', nargs='+', type=str, help='Object name')
@CommandGroup.argument('type', type=str,
                       help='Object type: program, include, class, interface, function-group, function-module, '
                            'package, table, cds-view, etc.; an unknown type prints out all supported types')
@CommandGroup.argument('-o', '--output', default='human', choices=['human', 'html', 'checkstyle'],
                       help='Output format in which checks will be printed')
@CommandGroup.argument('-s', '--severity-mapping', default=None, type=str,
                       help='JSON object mapping ATC priorities to Checkstyle severities, '
                            'e.g. \'{"1":"error","3":"info"}\' (checkstyle only). Env: SEVERITY_MAPPING')
@CommandGroup.argument('-f', '--priority-filter', default=5, type=int,
                       help='Consider only findings with this or higher priority; 1 is the highest (default: 5)')
@CommandGroup.examples('sapcli atc run class ZCL_AWESOME_SAPCLI',
                       "sapcli atc run package '$AWESOME_SAPCLI' --error-level 1 --max-verdicts 1000")
@CommandGroup.command()
def run(connection, args):
    """Runs ATC checks of the given objects and prints out the findings

       Exits with non-zero code if there are findings of the priority given by
       --error-level or higher.
    """

    printer_format_mapping = {
        'human': print_worklists_to_stream,
        'html': print_worklists_as_html_to_stream,
        'checkstyle': print_worklists_as_checkstyle_xml_to_stream
    }
    try:
        printer = printer_format_mapping[args.output]
    except KeyError as ex:
        raise SAPCliError(f'Unknown format: {args.output}') from ex

    obj_factory = sap.adt.object_factory.human_names_factory(connection)
    raise_if_object_name_is_not_supported(args.type, obj_factory.get_supported_names())

    severity_mapping = None
    if args.output == 'checkstyle':
        severity_mapping = args.severity_mapping or os.environ.get('SEVERITY_MAPPING')
        if severity_mapping:
            try:
                severity_mapping = dict(json.loads(severity_mapping))
            except (json.decoder.JSONDecodeError, TypeError) as ex:
                raise SAPCliError('Severity mapping has incorrect format') from ex

    if args.variant is None:
        settings = sap.adt.atc.fetch_customizing(connection)
        args.variant = settings.system_check_variant

    results = []
    for objname in args.name:
        checks = sap.adt.atc.ChecksRunner(connection, args.variant)
        objects = sap.adt.objects.ADTObjectSets()
        obj = obj_factory.make(args.type, objname)
        objects.include_object(obj)
        atcResult = checks.run_for(objects, max_verdicts=args.max_verdicts)
        results.append(atcResult.worklist)

    if args.output == 'checkstyle':
        result = printer(results, sys.stdout, error_level=args.error_level, severity_mapping=severity_mapping,
                         priority_filter=args.priority_filter)
    else:
        result = printer(results, sys.stdout, error_level=args.error_level, priority_filter=args.priority_filter)

    return result


@ProfileCommandGroup.argument('-n', '--noheadings', action='store_true', default=False,
                              help='suppress column headings (ignored for json output)')
@ProfileCommandGroup.argument('-o', '--output', choices=['human', 'json'], default='human',
                              help='output format')
@ProfileCommandGroup.argument('-l', '--long', action='store_true', default=False,
                              help='long listing (ignored for json output)')
@ProfileCommandGroup.command('list')
def profile_list(connection, args):
    """Lists ATC check profiles"""

    result = sap.adt.atc.fetch_profiles(connection)

    if args.output == 'json':
        printout(json.dumps(result, indent=2))
    else:
        header_printed = args.noheadings
        for (profile_id, profile) in result.items():

            # print header as the first line of the output
            if not header_printed:
                printout('profile_id', end='')
                if args.long:
                    printout(' | ' + ' | '.join(profile.keys()))
                else:
                    printout('')
                header_printed = True

            # print individual profiles
            printout(profile_id, end='')
            if args.long:
                printout(' | ' + ' | '.join(profile.values()))
            else:
                printout('')


# pylint: disable=too-many-nested-blocks,consider-using-dict-items
@ProfileCommandGroup.argument('-p', '--profiles', nargs='*',
                              help='dump specific profiles (space separated list)')
@ProfileCommandGroup.argument('-c', '--checkman', action='store_true', default=False,
                              help='possibility to dump checkman configuration (local priorities etc.)')
@ProfileCommandGroup.argument('-f', '--format', choices=['json', 'ajson'], default='json',
                              help='output format, default is json (ajson is json with arrays, no dictionaries)')
@ProfileCommandGroup.command('dump')
def profile_dump(connection, args):
    """Dumps ATC check profiles including their checks and priorities in JSON"""

    result = sap.adt.atc.dump_profiles(connection, args.profiles, priorities=True, checkman=args.checkman)

    # convert output to json arrays if requested
    if args.format == 'ajson':

        result_new = {}

        for rootkey in result:

            if rootkey == 'profiles':
                profiles = result[rootkey]

                profiles_new = []
                for prfid in profiles:
                    profile_new = dict(profiles[prfid])
                    profile_new['id'] = prfid

                    checks = profile_new['checks']

                    profile_new['checks'] = []

                    for chkid in checks:
                        check_new = dict(checks[chkid])
                        check_new['id'] = chkid

                        if 'priorities' in check_new:
                            prios = check_new['priorities']
                            check_new['priorities'] = []
                            for idmsg in prios:
                                prio_new = dict(prios[idmsg])
                                prio_new['id'] = idmsg
                                if 'check_message_id' in prio_new:
                                    del prio_new['check_message_id']
                                check_new['priorities'].append(prio_new)

                            # sort priorities by MSGID
                            check_new['priorities'].sort(key=lambda x: x['id'])
                        else:
                            check_new['priorities'] = []

                        profile_new['checks'].append(check_new)

                    # sort checks by CHKID
                    profile_new['checks'].sort(key=lambda x: x['id'])

                    profiles_new.append(profile_new)

                # sort profiles by ID
                profiles_new.sort(key=lambda x: x['id'])

                result_new['profiles'] = profiles_new

            else:
                result_new[rootkey] = result[rootkey]

        result = result_new

    # dump json to output, where:
    # - indent: pretty print with indentation
    # - sort_keys: sort keys in all serialized dictionaries
    printout(json.dumps(result, indent=2, sort_keys=True))
