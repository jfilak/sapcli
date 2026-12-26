"""ADT proxy for CTS Workbench (Transport organizer) """

import sys
from functools import partial

from sap.errors import SAPCliError

from sap.adt.cts import Workbench, WorkbenchTask, WorkbenchTransport, TransportTypes
import sap.adt.system
import sap.cli.core
from sap.cli.core import InvalidCommandLineError


EXIT_INERNAL_ERROR = 4
REQUEST_TYPES = ['transport', 'task']
TYPE_HELP = 'Type of the request: the whole transport or one of its tasks'
NUMBER_HELP = 'Number of the transport or task'


class CommandGroup(sap.cli.core.CommandGroup):
    """Adapter converting command line parameters to sap.adt.cts.*
       methods calls.
    """

    def __init__(self):
        super().__init__('cts', description='Transport requests and tasks (Change and Transport System)')


@CommandGroup.argument('--owner', type=str, default=None,
                       help='Owner of the new request or task (default: the logged-on user)')
@CommandGroup.argument('--transport', type=str, default=None,
                       help='Number of the transport request the new task belongs to (task only)')
@CommandGroup.argument('--transport-type', type=str,
                       default=TransportTypes.Workbench,
                       choices=TransportTypes.list_types(),
                       help='Type of transport: ' + TransportTypes.list_types_help())
@CommandGroup.argument('-t', '--target', type=str, default='LOCAL', help='Transport target (default: LOCAL)')
@CommandGroup.argument('-d', '--description', type=str, help='Request description')
@CommandGroup.argument('type', choices=REQUEST_TYPES, help=TYPE_HELP)
@CommandGroup.examples('sapcli cts create transport -d "Jakub is handsome genius"',
                       'sapcli cts create task --transport C50K000042')
@CommandGroup.command()
def create(connection, args):
    """Creates a new transport or a new task of a transport and prints out its number"""

    try:
        factory = {'transport': partial(WorkbenchTransport, None, tmtype=TransportTypes.from_human_readable(args.transport_type)),
                   'task': partial(WorkbenchTask, None, None)}[args.type]
    except KeyError as ex:
        raise SAPCliError(f'Internal error: unknown request type: {args.type}') from ex

    if args.type == 'task':
        if not args.transport:
            raise InvalidCommandLineError('Creating a task requires the parent transport: --transport NUMBER')

        factory = partial(WorkbenchTask, args.transport.upper(), None)
    elif args.transport:
        raise InvalidCommandLineError('--transport can be used only when creating a task')

    owner = args.owner.upper() if args.owner else sap.adt.system.get_user_name(connection)

    request = factory(connection, None, owner=owner,
                      description=args.description, target=args.target)

    response = request.create()
    sap.cli.core.printout(response.number)

    return 0


@CommandGroup.argument('--recursive', action='store_true', default=False,
                       help='Release unreleased tasks of the transport first; no effect for tasks')
@CommandGroup.argument('number', help=NUMBER_HELP)
@CommandGroup.argument('type', choices=REQUEST_TYPES, help=TYPE_HELP)
@CommandGroup.command()
def release(connection, args):
    """Releases the given transport or task which cannot be undone

       WARNING: A released request can be neither changed nor re-opened and
       releasing a transport exports its changes for other systems. Release
       requests only if you were explicitly asked to do so.
    """

    try:
        factory = {'transport': partial(WorkbenchTransport, None),
                   'task': partial(WorkbenchTask, None, None)}[args.type]
    except KeyError as ex:
        raise SAPCliError(f'Internal error: unknown request type: {args.type}') from ex

    request = factory(connection, args.number.upper())

    if args.recursive:
        sap.cli.core.printout(f'Fetching details of {args.number} because of recursive execution')
        request.fetch()

    sap.cli.core.printout(f'Releasing {args.number}')
    report = request.release(recursive=args.recursive)
    sap.cli.core.printout(str(report))

    return 0


@CommandGroup.argument('--recursive', action='store_true', default=False,
                       help='For transports: delete unreleased tasks including their object entries first; '
                            'for tasks: remove their object entries first')
@CommandGroup.argument('number', help=NUMBER_HELP)
@CommandGroup.argument('type', choices=REQUEST_TYPES, help=TYPE_HELP)
@CommandGroup.command()
def delete(connection, args):
    """Deletes the given transport or task"""

    try:
        factory = {'transport': partial(WorkbenchTransport, None),
                   'task': partial(WorkbenchTask, None, None)}[args.type]
    except KeyError as ex:
        raise SAPCliError(f'Internal error: unknown request type: {args.type}') from ex

    request = factory(connection, args.number.upper())

    if args.recursive:
        sap.cli.core.printout(f'Fetching details of {args.number} because of recursive execution')
        request.fetch()

    sap.cli.core.printout(f'Deleting {args.number}')
    request.delete(recursive=args.recursive)
    sap.cli.core.printout(f'Deleted {args.number}')


@CommandGroup.argument('--recursive', action='store_true', default=False,
                       help='Change also the owner of unreleased tasks of the transport; no effect for tasks')
@CommandGroup.argument('owner', help='User name of the new owner')
@CommandGroup.argument('number', help=NUMBER_HELP)
@CommandGroup.argument('type', choices=REQUEST_TYPES, help=TYPE_HELP)
@CommandGroup.command()
def reassign(connection, args):
    """Changes the owner of the given transport or task"""

    try:
        factory = {'transport': partial(WorkbenchTransport, None),
                   'task': partial(WorkbenchTask, None, None)}[args.type]
    except KeyError as ex:
        raise SAPCliError(f'Internal error: unknown request type: {args.type}') from ex

    request = factory(connection, args.number.upper())

    if args.recursive:
        sap.cli.core.printout(f'Fetching details of {args.number} because of recursive execution')
        request.fetch()

    sap.cli.core.printout(f'Re-assigning {args.number}')
    request.reassign(args.owner, recursive=args.recursive)
    sap.cli.core.printout(f'Re-assigned {args.number}')

    return 0


# pylint: disable=invalid-name
def void_printer(_, __):
    """Prints nothing"""

    # pylint: disable=unnecessary-pass
    pass


def prefixed_printer(prefix, stream, output):
    """Prints with prefix"""

    stream.write(prefix + output + '\n')


def printer(stream, output):
    """Prints the passed output"""

    stream.write(output + '\n')


# pylint: disable=too-many-locals
@CommandGroup.argument('--owner', help='List requests of the given user (default: the logged-on user)')
@CommandGroup.argument('-r', '--recursive', action='count', default=0,
                       help='For transports: print also tasks (-r) and their objects (-rr); for tasks: print also objects (-r)')
@CommandGroup.argument('number', nargs='*', type=str,
                       help='Number of the listed transport or, for tasks, of the transport whose tasks are listed '
                            '(default: all requests of --owner)')
@CommandGroup.argument('type', choices=REQUEST_TYPES, help=TYPE_HELP)
@CommandGroup.command(cmd_name='list')
def print_list(connection, args):
    """Lists transports or tasks: number, status, owner, and description"""

    printers = [
        void_printer,
        printer,
        partial(prefixed_printer, '  '),
        partial(prefixed_printer, '    ')
    ]
    recursion = args.recursive

    depth = 1
    if args.type == 'task':
        recursion += 1
        depth = 0
        task_format = '{} {} {} {}'
    else:
        task_format = '{} {} {}'

    transport_printer = printers[depth]
    depth += 1

    task_printer = printers[depth]
    depth += 1

    object_printer = printers[depth]

    workbench = Workbench(connection)

    transports = []

    if args.number:
        # TODO: handle the case where also the arg owner is provided.
        # Resolved here to avoid reading the name from the system for every number.
        user = sap.adt.system.get_user_name(connection)
        for number in args.number:
            transport = workbench.fetch_transport_request(number, user=user)

            if transport is None:
                sap.cli.core.printerr('The transport was not found:', number)
            else:
                transports.append(transport)
    else:
        transports = workbench.get_transport_requests(user=args.owner)

    for transport in transports:
        transport_printer(
            sys.stdout,
            f'{transport.number} {transport.status} {transport.owner} {transport.description}')
        if recursion - 1 >= 0:
            for task in transport.tasks:
                task_printer(
                    sys.stdout,
                    task_format.format(task.number, task.status, task.owner, task.description))
                if recursion - 2 >= 0:
                    for abap_object in task.objects:
                        object_printer(sys.stdout, f'{abap_object.type} {abap_object.name}')

    return 0
