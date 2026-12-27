"""ADT proxy for ABAP Package (Developmen Class)"""

from collections import OrderedDict

from sap import get_logger

import sap.adt
import sap.adt.checks
import sap.adt.objects
import sap.adt.system
import sap.adt.wb
import sap.cli.wb
import sap.http
from sap.adt.errors import ExceptionResourceAlreadyExists, ExceptionResourceNotFound
from sap.adt.objects import ADTObjectReference, ADTObjectReferences

import sap.cli.core
import sap.cli.object


def mod_log():
    """ADT Module logger"""

    return get_logger()


class CommandGroup(sap.cli.core.CommandGroup):
    """Adapter converting command line parameters to sap.adt.Package methods
       calls.
    """

    def __init__(self):
        super().__init__('package', description='ABAP packages: create, list, check, activate, and delete them or print their '
                                                'attributes and properties')


@CommandGroup.argument_corrnr()
@CommandGroup.argument('--no-error-existing', action='store_true', default=False,
                       help='Do not fail if already exists')
@CommandGroup.argument('--record-changes', action='store_true', default=False,
                       help='Record changes via transport requests '
                            '(required by some structure packages)')
@CommandGroup.argument('--transport-layer', default=None, help='Transport layer')
@CommandGroup.argument('--software-component', default='LOCAL', help='Software component')
@CommandGroup.argument('--app-component', default=None, help='Application component')
@CommandGroup.argument('--super-package', default=None, help='Parent package name')
@CommandGroup.argument('--package-type', default='development',
                       choices=['development', 'structure', 'main'],
                       help='Package type (default: development)')
@CommandGroup.argument('description', help='Short description of the new package')
@CommandGroup.argument('name', help='Package name')
@CommandGroup.command()
def create(connection, args):
    """Creates a new ABAP package"""

    # The backend rejects packages without the responsible person.
    metadata = sap.adt.ADTCoreData(language='EN', master_language='EN',
                                   responsible=sap.adt.system.get_user_name(connection))

    package = sap.adt.Package(connection, args.name.upper(), metadata=metadata)
    package.description = args.description
    package.set_package_type(args.package_type)

    if args.record_changes:
        package.set_record_changes(True)

    package.set_software_component(args.software_component)

    if args.app_component is not None:
        package.set_app_component(args.app_component.upper())

    if args.super_package is not None:
        package.super_package.name = args.super_package.upper()

    if args.transport_layer is not None:
        package.set_transport_layer(args.transport_layer.upper())

    try:
        package.create(corrnr=args.corrnr)
    except ExceptionResourceAlreadyExists as err:
        if not args.no_error_existing:
            raise err

        mod_log().info(err.message)


def _get_function_modules(connection, group_name, withdescr):
    """Returns list items of Function Modules of the given Function Group"""

    # Handled here and not in sap.adt.package.walk because the commands delete,
    # activate, check, and checkout process function groups as a whole.
    _, _, objects = sap.adt.FunctionGroup(connection, group_name).walk(withdescr=withdescr)[0]

    # Names of function modules are unique in the system and so there is no need
    # to print the group name.
    return [(obj.typ, obj.name, obj.description)
            for obj in objects if obj.typ == sap.adt.FunctionModule.OBJTYPE.code]


def _get_package_items(connection, subpackages, objects, withdescr):
    """Returns list items of the direct contents of a package"""

    if withdescr:
        items = [(subpkg.typ, subpkg.name, subpkg.description) for subpkg in subpackages]
    else:
        items = [(None, subpkg, None) for subpkg in subpackages]

    for obj in objects:
        items.append((obj.typ, obj.name, obj.description))

        if obj.typ == sap.adt.FunctionGroup.OBJTYPE.code:
            items.extend(_get_function_modules(connection, obj.name, withdescr))

    return items


@CommandGroup.argument('-l', '--long', default=False, action='store_true', help='Print object details')
@CommandGroup.argument('-r', '--recursive', default=False, action='store_true',
                       help='List sub-packages recursively in the style of ls -R')
@CommandGroup.argument('name', help='Package name')
@CommandGroup.command('list')
def list_package(connection, args):
    """List objects and sub-packages of the package"""

    console = args.console_factory()
    package = sap.adt.Package(connection, args.name)

    for path, subpackages, objects in sap.adt.package.walk(package, withdescr=args.long):
        if args.recursive:
            # The walk path is relative to the listed package
            if path:
                console.printout()

            # Names of packages are unique in the system and may contain slashes
            # (namespaces), so print only the name instead of the path.
            console.printout(f'{path[-1] if path else args.name}:')

        items = _get_package_items(connection, subpackages, objects, args.long)
        sap.cli.object.print_object_list(console, items, args.long)

        if not args.recursive:
            break

    return 0


@CommandGroup.argument('name', help='Package name')
@CommandGroup.command('stat')
def stat(connection, args):
    """Prints out basic attributes of the package; exits with the code 10 if the package does not exist"""

    package = sap.adt.Package(connection, args.name)

    console = args.console_factory()

    try:
        package.fetch()
    except ExceptionResourceNotFound:
        console.printerr(f'Package {args.name} not found')
        return sap.cli.core.EXIT_CODE_NOT_FOUND

    console.printout(f'Name                   :{package.name}')
    console.printout(f'Active                 :{package.active}')
    # pylint: disable=no-member
    console.printout(f'Application Component  :{package.app_component.name}')
    console.printout(f'Software Component     :{package.transport.software_component.name}')
    console.printout(f'Transport Layer        :{package.transport.transport_layer.name}')
    console.printout(f'Package Type           :{package.attributes.package_type}')

    return sap.cli.core.EXIT_CODE_OK


def _get_package_properties(package):
    """Returns pairs (label, value) of the properties specific for packages"""

    # pylint: disable=no-member
    return [
        ('Super Package', package.super_package.name),
        ('Transport Layer', package.transport.transport_layer.name),
        ('Package Type', package.attributes.package_type),
    ]


@CommandGroup.argument('name', help='Package name')
@CommandGroup.command('properties')
def print_properties(connection, args):
    """Prints out properties of the given package"""

    package = sap.adt.Package(connection, args.name.upper())

    return sap.cli.object.print_object_properties(connection, package, args.console_factory(),
                                                  get_type_properties=_get_package_properties)


@CommandGroup.argument_corrnr()
@CommandGroup.argument('-r', '--recursive', default=False, action='store_true',
                       help='Delete also all objects and sub-packages of the package')
@CommandGroup.argument('name', help='Package name')
@CommandGroup.command()
def delete(connection, args):
    """Deletes the given ABAP package"""

    console = args.console_factory()

    if not args.recursive:
        console.printout(f'Deleting package {args.name} ...')
        sap.adt.Package(connection, args.name).delete(corrnr=args.corrnr)
        console.printout(f'Deleted package {args.name}')
        return 0

    package = sap.adt.Package(connection, args.name)

    all_objects = []
    sub_packages = []

    for path, subpackages, objects in sap.adt.package.walk(package, withdescr=True):
        depth = len(path)

        for subpkg in subpackages:
            sub_packages.append((depth + 1, subpkg.name, subpkg.uri))

        for obj in objects:
            all_objects.append(obj)

    for obj in all_objects:
        console.printout(f'Deleting object {obj.name} ...')
        sap.adt.objects.adt_object_delete(connection, obj.uri, corrnr=args.corrnr)
        console.printout(f'Deleted object {obj.name}')

    sub_packages.sort(key=lambda x: x[0], reverse=True)
    for _, pkg_name, pkg_uri in sub_packages:
        console.printout(f'Deleting package {pkg_name} ...')
        sap.adt.objects.adt_object_delete(connection, pkg_uri, corrnr=args.corrnr)
        console.printout(f'Deleted package {pkg_name}')

    console.printout(f'Deleting package {args.name} ...')
    sap.adt.Package(connection, args.name).delete(corrnr=args.corrnr)
    console.printout(f'Deleted package {args.name}')

    return 0


@CommandGroup.argument('-r', '--recursive', default=False, action='store_true',
                       help='Walk sub-packages and activate all their objects')
@CommandGroup.argument('name', nargs='+', help='Package name')
@CommandGroup.command()
def activate(connection, args):
    """Activate the package itself or, with --recursive, all objects in the package tree"""

    console = args.console_factory()

    if not args.recursive:
        for name in args.name:
            console.printout(f'Activating package {name} ...')
            sap.adt.wb.activate(sap.adt.Package(connection, name))
            console.printout(f'Activated package {name}')
        return

    package_objects = ADTObjectReferences()

    for name in args.name:
        console.printout(f'Resolving objects of the package {name} ...')

        package = sap.adt.Package(connection, name)
        for _, _, objects in sap.adt.package.walk(package):
            for obj in objects:
                package_objects.add_reference(ADTObjectReference(name=obj.name.upper(), uri=obj.uri))

    if not package_objects.references:
        console.printout('No objects found in the package')
        return

    count = len(package_objects.references)
    console.printout(f'Activating {count} object(s) ...')

    sap.cli.wb.activate(connection, package_objects, console)

    console.printout('Activation completed successfully')


def _run_reporters_for_objects(connection, reporters, package_objects):

    results = []
    checks = 0
    for reporter in reporters:
        check_objects = sap.adt.checks.CheckObjectList()

        has_object = False
        for objref in package_objects:
            if reporter.supports_type(objref.typ):
                has_object = True
                mod_log().debug('Reporter %s supports %s %s', reporter.name, objref.typ, objref.name)
                check_objects.add_uri(objref.uri)

        if not has_object:
            mod_log().debug('No object for Report %s', reporter.name)
            continue

        try:
            reports = sap.adt.checks.run(connection, reporter, check_objects)
            checks += 1
        except sap.http.HTTPRequestError as ex:
            mod_log().info('Reporter %s\n%s', reporter.name, str(ex))
        else:
            results.extend(reports)

    return checks, results


# pylint: disable=too-few-public-methods
class GroupByChoice:
    """Group by options"""

    OBJECT = 'object'
    MESSAGE = 'message'


# pylint: disable=too-many-locals
def _print_out_messages(reports, checks_cntr, index, group_by, console):

    messages_cntr = 0
    warnings_cntr = 0
    errors_cntr = 0

    objects_index = OrderedDict()
    messages_index = OrderedDict()

    for report in reports:
        obj = index[report.triggering_uri]
        mod_log().debug('Processing Report: %s (%s %s %s)', report.triggering_uri, obj.typ, obj.name, obj.uri)

        for message in report.messages:
            mod_log().debug('Processing Message: %s', message.short_text)

            messages_cntr += 1

            if message.typ == 'W':
                warnings_cntr += 1
            elif message.typ == 'E':
                errors_cntr += 1

            if group_by is None:
                console.printout(f'{message.typ} :: {message.category} :: {message.short_text} :: {obj.typ} {obj.name}')
            elif group_by == GroupByChoice.OBJECT:
                items = objects_index.get(obj.uri, [])
                items.append(message)
                objects_index[obj.uri] = items
            elif group_by == GroupByChoice.MESSAGE:
                key = f'{message.typ} :: {message.category} :: {message.short_text}'
                items = messages_index.get(key, [])
                items.append(obj)
                messages_index[key] = items
            else:
                raise RuntimeError(f'Forgotten GroupByChoice {group_by}')

    for obj_uri, obj_messages in objects_index.items():
        obj = index[obj_uri]
        console.printout(f'{obj.typ} {obj.name}')
        for message in obj_messages:
            console.printout(f'* {message.typ} :: {message.category} :: {message.short_text}')

    for message, caught_objects in messages_index.items():
        console.printout(message)
        for obj in caught_objects:
            console.printout(f'* {obj.typ} {obj.name}')

    console.printout(f'Checks:   {checks_cntr}')
    console.printout(f'Messages: {messages_cntr}')
    console.printout(f'Warnings: {warnings_cntr}')
    console.printout(f'Errors:   {errors_cntr}')

    return (messages_cntr, warnings_cntr, errors_cntr)


@CommandGroup.argument('--group-by', nargs='?', choices=[GroupByChoice.OBJECT, GroupByChoice.MESSAGE],
                       help='to group output by')
@CommandGroup.argument('-c', '--checks', nargs='*', help='name of the check reporter; default: all available')
@CommandGroup.argument('name', help='Package name')
@CommandGroup.command()
def check(connection, args):
    """Run ADT checks for all objects in all sub-packages"""

    reporters = sap.adt.checks.fetch_reporters(connection)
    if not reporters:
        sap.cli.core.printerr('No ADT Checks Reporters provided by the system')
        return 1

    package = sap.adt.Package(connection, args.name)

    all_objects = []
    for _, __, objects in sap.adt.package.walk(package):
        all_objects.extend(objects)

    if not all_objects:
        sap.cli.core.printerr('No objects found')
        return 1

    checks = 0
    reports = []
    index = {}
    for obj in all_objects:
        index[obj.uri] = obj

        mod_log().info('Checking object: %s %s %s', obj.typ, obj.uri, obj.name)
        runs, results = _run_reporters_for_objects(connection, reporters, [obj])
        checks += runs
        reports.extend(results)

    _, __, errors = _print_out_messages(reports, checks, index, args.group_by, args.console_factory())

    return 0 if errors == 0 else 1


@CommandGroup.command()
def find(connection, args):
    """Finds ABAP packages by name

       Run sapcli abap find to search for objects of all types.
    """

    return sap.cli.object.find_objects(connection, args, sap.adt.Package.OBJTYPE.code)


sap.cli.object.declare_find_arguments(CommandGroup.get_command_declaration(find))
CommandGroup.get_command_declaration(find).append_examples('sapcli package find "*AWESOME*"')
