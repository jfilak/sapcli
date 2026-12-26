"""gCTS task methods"""


import sap.cli.core
import sap.cli.helpers


from sap.rest.gcts.repo_task import (
    RepositoryTask,
)
from sap.rest.gcts.errors import (
    GCTSRequestError,
    GCTSRepoNotExistsError,
)
from sap.cli.gcts_utils import gcts_exception_handler


PACKAGE_HELP = 'Repository name (URL is not supported)'
TID_HELP = 'Task ID; the command task list prints them'


class CommandGroup(sap.cli.core.CommandGroup):
    """Adapter converting command line parameters to sap.rest.gcts
       methods calls.
    """
    commands_wrapper = gcts_exception_handler

    def __init__(self):
        super().__init__('task', description='Background tasks of a repository')


@CommandGroup.argument('--tid', type=str, help=TID_HELP)
@CommandGroup.argument('package', help=PACKAGE_HELP)
@CommandGroup.command('info')
def info(connection, args):
    """Print out the status and type of the task"""

    console = args.console_factory()

    if not args.tid or not args.tid.strip() or not args.package or not args.package.strip():
        console.printerr('Invalid command line options\nRun: sapcli gcts task info --help')
        return 1

    try:
        task = RepositoryTask(connection, args.package).get_by_id(args.tid)
        console.printout('Task ID:', task.tid)
        console.printout('Task Status:', task.status)
        console.printout('Task Type:', task.type)

        return 0
    except GCTSRequestError as exc:
        console.printerr(f'Task retrieval failed: {exc}')
        return 1


@CommandGroup.argument('package', help=PACKAGE_HELP)  # rid
@CommandGroup.command('list')
def print_list(connection, args):
    """List background tasks of the repository"""

    console = args.console_factory()

    if not args.package or not args.package.strip():
        console.printerr('Invalid command line options\nRun: sapcli gcts task list --help')
        return 1

    try:
        tasks = RepositoryTask(connection, args.package).get_list()
        if tasks and len(tasks) > 0:
            columns = (
                sap.cli.helpers.TableWriter.Columns()
                ('tid', 'Task ID')
                ('status', 'Status')
                ('type', 'Type')
                .done()
            )
            sap.cli.helpers.TableWriter(tasks, columns).printout(console)
        else:
            console.printout(f'No tasks found for repository: {args.package}')
    except GCTSRequestError as exc:
        console.printerr(f'Tasks retrieval failed for repository: {args.package}: {exc}')
        return 1

    return 0


@CommandGroup.argument('--tid', type=str, help=TID_HELP)
@CommandGroup.argument('package', help=PACKAGE_HELP)
@CommandGroup.command('delete')
def delete(connection, args):
    """Delete the background task"""

    console = args.console_factory()
    try:
        RepositoryTask(connection, args.package, data={'tid': args.tid}).delete()
    except GCTSRepoNotExistsError as exc:
        console.printerr(f'Repository {args.package} does not exist: {exc}')
        return 1
    except GCTSRequestError as exc:
        console.printerr(f'Task delete request failed: {exc}')
        return 1

    console.printout('Task deleted successfully')
    return 0
