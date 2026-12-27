# pylint: disable=too-many-lines
"""gCTS methods"""

import os
import sys
import getpass
import warnings
from functools import partial

import sap.cli.core
import sap.cli.helpers
import sap.rest.gcts.simple
from sap.rest.gcts.sugar import (
    abap_modifications_disabled,
    temporary_switched_branch
)
from sap.rest.gcts.remote_repo import (
    Repository,
    RepoMessagesQueryParams,
    RepoActivitiesQueryParams,
)
from sap.rest.gcts.repo_task import (
    RepositoryTask,
)
from sap.rest.gcts.errors import (
    GCTSRequestError,
    SAPCliError,
)
from sap.rest.gcts.activities import (
    is_checkout_activity_success,
    is_clone_activity_success,
)
from sap.errors import OperationTimeoutError
from sap.http import HTTPRequestError
from sap.cli.gcts_task import CommandGroup as TaskCommandGroup
from sap.cli.gcts_utils import (
    dump_gcts_messages,
    gcts_exception_handler,
    gcts_activity_rc_handler,
    print_process_messages,
    parse_object_list,
    parse_object_spec,
    TaskOperationProgress,
    ConsoleSugarOperationProgress,
)


def print_gcts_commit(console, commit_data):
    """Prints out gCTS commit description"""

    console.printout('commit', commit_data['id'])
    console.printout('Author:', commit_data['author'], f'<{commit_data["authorMail"]}>')
    console.printout('Date:  ', commit_data['date'])
    console.printout('\n   ', commit_data['message'])


def get_repository(connection, package):
    """Get repository corresponding to the PACKAGE"""

    if package.startswith(('http://', 'https://')):
        repositories = sap.rest.gcts.simple.fetch_repos(connection)
        normalized_url = package.removesuffix('.git')
        repositories = [repo for repo in repositories if repo.url and repo.url.removesuffix('.git') == normalized_url]

        if not repositories:
            raise SAPCliError(f'No repository found with the URL "{package}".')

        if len(repositories) > 1:
            raise SAPCliError(f'Cannot uniquely identify the package based on the URL "{package}".')

        repo = repositories[0]
        repo.wipe_data()
        return repo

    return Repository(connection, package)


PACKAGE_HELP = 'Repository name (usually the name of its ABAP package) or its URL'
FORMAT_HELP = 'Output format (default: HUMAN)'
HEARTBEAT_HELP = 'Print a dot every given number of seconds while waiting (default: 0 - no dots)'
NO_IMPORT_HELP = ('Only perform git operations on the file system of the SAP server; '
                  'do not import the generated transport, so ABAP objects are not modified')
BUFFER_ONLY_HELP = 'Do not import ABAP objects but add the generated transport to the import buffer'


class UserCommandGroup(sap.cli.core.CommandGroup):
    """Container for user commands."""
    commands_wrapper = gcts_exception_handler

    def __init__(self):
        super().__init__('user', description='Credentials of the logged-on user for remote git servers')


@UserCommandGroup.argument('-e', '--endpoint', default=None,
                           help='Print only valid credentials for the given API URL and fail if there are none')
@UserCommandGroup.argument('-f', '--format', choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@UserCommandGroup.command('get-credentials')
def get_user_credentials(connection, args):
    """Print out endpoints with stored credentials of the logged-on user"""

    user_credentials = sap.rest.gcts.simple.get_user_credentials(connection)
    console = args.console_factory()

    if args.endpoint is not None:
        user_credentials = _filter_credentials_by_endpoint(user_credentials, args.endpoint)

    if args.format == 'JSON':
        console.printout(user_credentials)
    else:
        columns = (
            sap.cli.helpers.TableWriter.Columns()
            ('endpoint', 'Endpoint')
            ('type', 'Type')
            ('state', 'State')
            .done()
        )

        sap.cli.helpers.TableWriter(user_credentials, columns).printout(console)


def _canonicalize_endpoint(endpoint):
    """Canonicalize endpoint URL for consistent matching"""

    return endpoint.strip().rstrip('/').lower()


def _filter_credentials_by_endpoint(user_credentials, endpoint):
    """Filter credentials by endpoint and validate state"""

    canonical_endpoint = _canonicalize_endpoint(endpoint)

    matching = [cred for cred in user_credentials
                if _canonicalize_endpoint(cred['endpoint']) == canonical_endpoint]

    if not matching:
        raise SAPCliError(f'No credentials found for endpoint: {endpoint}')

    valid = [cred for cred in matching if cred.get('state', '') != 'false']

    if not valid:
        raise SAPCliError(f'Credentials for endpoint {endpoint} are not valid: {matching[0]["state"]}')

    return valid


@UserCommandGroup.argument('-t', '--token', help='Authentication token for the API of the git server')
@UserCommandGroup.argument('-a', '--api-url', help='API URL of the git server')
@UserCommandGroup.command('set-credentials')
def set_user_credentials(connection, args):
    """Store the API token of the logged-on user for the given git server"""

    sap.rest.gcts.simple.set_user_api_token(connection, args.api_url, args.token)


@UserCommandGroup.argument('-a', '--api-url', help='API URL of the git server')
@UserCommandGroup.command('delete-credentials')
def delete_user_credentials(connection, args):
    """Delete credentials of the logged-on user for the given git server"""

    sap.rest.gcts.simple.delete_user_credentials(connection, args.api_url)


class PropertyCommandGroup(sap.cli.core.CommandGroup):
    """Container for property commands."""
    commands_wrapper = gcts_exception_handler

    def __init__(self):
        super().__init__('property', description='Repository properties')


@PropertyCommandGroup.argument('property', nargs="?", default=None,
                               help='Name, RID, Branch, Commit, Status, vSID, Role, or URL (default: print all)')
@PropertyCommandGroup.argument('package', help=PACKAGE_HELP)
@PropertyCommandGroup.command('get')
def get_properties(connection, args):
    """Print out all repository properties or the value of the given one"""

    properties = [
        ('Name', 'name'),
        ('RID', 'rid'),
        ('Branch', 'branch'),
        ('Commit', 'head'),
        ('Status', 'status'),
        ('vSID', 'vsid'),
        ('Role', 'role'),
        ('URL', 'url'),
    ]

    console = args.console_factory()
    repo = get_repository(connection, args.package)

    if args.property:
        try:
            prop = next(iter((prop for prop in properties if prop[0] == args.property)))
        except StopIteration:
            console.printerr('The property was not found:', args.property)
            return 1

        console.printout(getattr(repo, prop[1]))
    else:
        for prop in properties:
            console.printout(f'{prop[0]}: {getattr(repo, prop[1])}')

    return 0


@PropertyCommandGroup.argument('value', help='New value of the property')
@PropertyCommandGroup.argument('property_name', help=f'One of: {", ".join(sorted(Repository.EDITABLE_PROPERTIES))}')
@PropertyCommandGroup.argument('package', help=PACKAGE_HELP)
@PropertyCommandGroup.command('set')
def set_properties(connection, args):
    """Set the property of the repository"""

    repo = get_repository(connection, args.package)
    repo.set_item(args.property_name.lower(), args.value)

    return 0


class BranchCommandGroup(sap.cli.core.CommandGroup):
    """Container for branch commands"""
    commands_wrapper = gcts_exception_handler

    def __init__(self):
        super().__init__('branch', description='Repository branches')


@BranchCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@BranchCommandGroup.argument('--local-only', default=False, action='store_true',
                             help='Create only the local branch, not the remote one')
@BranchCommandGroup.argument('--peeled', default=False, action='store_true', help='Create a peeled branch')
@BranchCommandGroup.argument('--symbolic', default=False, action='store_true', help='Create a symbolic branch')
@BranchCommandGroup.argument('name', help='Name of the new branch')
@BranchCommandGroup.argument('package', help=PACKAGE_HELP)
@BranchCommandGroup.command('create')
def create_branch(connection, args):
    """Create a new branch and switch the repository to it"""

    console = args.console_factory()
    repo = get_repository(connection, args.package)
    response = repo.create_branch(args.name, symbolic=args.symbolic, peeled=args.peeled, local_only=args.local_only)

    if args.format.upper() == 'JSON':
        console.printout(sap.cli.core.json_dumps(response))
    else:
        console.printout(f'Branch "{response["name"]}" was created and now is active branch.')

    return 0


@BranchCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@BranchCommandGroup.argument('name', type=str, help='Name of the deleted branch; it cannot be the active one')
@BranchCommandGroup.argument('package', help=PACKAGE_HELP)
@BranchCommandGroup.command('delete')
def delete_branch(connection, args):
    """Delete the branch of the repository"""

    console = args.console_factory()
    repo = get_repository(connection, args.package)
    response = repo.delete_branch(args.name)

    if args.format.upper() == 'JSON':
        console.printout(sap.cli.core.json_dumps(response))
    else:
        console.printout(f'Branch "{args.name}" was deleted.')

    return 0


def _mark_active_branch(branches, active_branch_name):
    """Mark corresponding local branch as active branch. Remove active branch from list."""

    branches = [branch for branch in branches if branch['type'] != 'active']

    for branch in branches:
        if branch['type'] == 'local' and branch['name'] == active_branch_name:
            branch['name'] += '*'

    return branches


@BranchCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@BranchCommandGroup.argument('-r', '--remote', default=False, action='store_true', help='List only remote branches')
@BranchCommandGroup.argument('-a', '--all', default=False, action='store_true',
                             help='List local and remote branches (default: only local branches)')
@BranchCommandGroup.argument('package', help=PACKAGE_HELP)
@BranchCommandGroup.command('list')
def list_branches(connection, args):
    """List branches of the repository; the active one is marked with *"""

    console = args.console_factory()
    repo = get_repository(connection, args.package)
    branches = repo.list_branches()

    filtered_branches = branches.copy()
    if args.remote:
        filtered_branches = [branch for branch in filtered_branches if branch['type'] == 'remote']
    elif not args.all:
        filtered_branches = [branch for branch in filtered_branches if branch['type'] == 'local']

    if args.format.upper() == 'JSON':
        console.printout(sap.cli.core.json_dumps(filtered_branches))
    else:
        active_branch = next(branch for branch in branches if branch['type'] == 'active')
        filtered_branches = _mark_active_branch(filtered_branches, active_branch['name'])

        columns = (
            sap.cli.helpers.TableWriter.Columns()
            ('name', 'Name')
            ('type', 'Type')
            ('isSymbolic', 'Symbolic')
            ('isPeeled', 'Peeled')
            ('ref', 'Reference')
            .done()
        )
        tw = sap.cli.helpers.TableWriter(filtered_branches, columns)
        tw.printout(console)

    return 0


class RepoCommandGroup(sap.cli.core.CommandGroup):
    """Container for repository commands."""
    commands_wrapper = gcts_exception_handler

    def __init__(self):
        super().__init__('repo', description='Details, properties, and branches of a repository')

        self.property_grp = PropertyCommandGroup()
        self.branch_grp = BranchCommandGroup()

    def install_parser(self, arg_parser):
        repo_group = super().install_parser(arg_parser)

        self.install_sub_group(repo_group, self.property_grp)

        self.install_sub_group(repo_group, self.branch_grp)


@RepoCommandGroup.argument('url', help='New URL of the remote repository')
@RepoCommandGroup.argument('package', help='Repository name')
@RepoCommandGroup.command('set-url')
def set_url(connection, args):
    """Deprecated - use the command repo property set"""

    warnings.warn(message='Command "set-url" is no longer supported and will be deleted.'
                          ' Use "property set" instead.', category=DeprecationWarning)

    repo = Repository(connection, args.package)
    repo.set_url(args.url)

    return 0


@RepoCommandGroup.argument('package', help=PACKAGE_HELP)
@RepoCommandGroup.command('set-role-target')
def set_role_target(connection, args):
    """Set the role of the repository to TARGET (Provided)"""

    repo = get_repository(connection, args.package)
    repo.set_role('TARGET')

    return 0


@RepoCommandGroup.argument('package', help=PACKAGE_HELP)
@RepoCommandGroup.command('set-role-source')
def set_role_source(connection, args):
    """Set the role of the repository to SOURCE (Development)"""

    repo = get_repository(connection, args.package)
    repo.set_role('SOURCE')

    return 0


@RepoCommandGroup.argument('package', help=PACKAGE_HELP)
@RepoCommandGroup.command()
def layout(connection, args):
    """Print out the repository layout, e.g. the starting folder"""

    console = args.console_factory()

    repo = get_repository(connection, args.package)
    for k, v in repo.get_layout().items():
        console.printout(f'{k}: {v}')

    return 0


REPO_ACTIVITIES_COLUMNS = (
    sap.cli.helpers.TableWriter.Columns()
    ('checkoutTime', 'Date', formatter=sap.cli.helpers.abapstamp_to_isodate)
    ('caller', 'Caller')
    ('type', 'Operation')
    ('request', 'Transport', default='')
    ('fromCommit', 'From Commit', default='')
    ('toCommit', 'To Commit', default='')
    ('state', 'State', default='')
    ('rc', 'Code', default='----')
    .done()
)


@RepoCommandGroup.argument('--columns', type=str, default=None,
                           help=sap.cli.helpers.columns_help(REPO_ACTIVITIES_COLUMNS))
@RepoCommandGroup.argument('--noheadings', action='store_true', default=False, help='Do not print the header')
@RepoCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@RepoCommandGroup.argument('--operation', type=str, choices=RepoActivitiesQueryParams.allowed_operations(),
                           default=None, help='Print only activities of the given type')
@RepoCommandGroup.argument('--pid', type=str, default=None,
                           help='Filter history items by Process ID (client-side filter)')
@RepoCommandGroup.argument('--tocommit', type=str, default=None, help='Print only activities to the given commit')
@RepoCommandGroup.argument('--fromcommit', type=str, default=None, help='Print only activities from the given commit')
@RepoCommandGroup.argument('--offset', type=int, default=0, help='Number of skipped activities (default: 0)')
@RepoCommandGroup.argument('--limit', type=int, default=10, help='Maximum number of activities (default: 10)')
@RepoCommandGroup.argument('package', help=PACKAGE_HELP)
@RepoCommandGroup.command()
def activities(connection, args):
    """Print out the history of repository activities: clones, pulls, commits, etc."""

    console = args.console_factory()

    params = RepoActivitiesQueryParams().set_limit(args.limit).set_offset(args.offset)
    params.set_tocommit(args.tocommit).set_fromcommit(args.fromcommit).set_operation(args.operation)
    params.set_pid(args.pid)

    repo = get_repository(connection, args.package)
    repo_activities = repo.activities(params)

    if args.format == 'JSON':
        console.printout(repo_activities)
    else:
        tw = sap.cli.helpers.TableWriter(
            repo_activities,
            REPO_ACTIVITIES_COLUMNS,
            display_header=not args.noheadings,
            visible_columns=None if not args.columns else args.columns.split(',')
        )
        tw.printout(console)

    return 0


@RepoCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@RepoCommandGroup.argument('--process', type=str, default=None,
                           help='Print details of the given Process ID (default: list all processes)')
@RepoCommandGroup.argument('package', help=PACKAGE_HELP)
@RepoCommandGroup.command()
def messages(connection, args):
    """Print out the log of repository activities; use it to investigate failures"""

    console = args.console_factory()

    repo = get_repository(connection, args.package)
    repo_messages = repo.messages(RepoMessagesQueryParams().set_process(args.process))

    if args.format == 'JSON':
        if args.process is None:
            console.printout(sap.cli.core.json_dumps([msg.json_object for msg in repo_messages]))
        else:
            console.printout(sap.cli.core.json_dumps([pm.json_object for pm in repo_messages[0].process_messages]))
    elif args.process is not None:
        print_process_messages(console, repo_messages[0].process_messages)
    else:
        columns = (
            sap.cli.helpers.TableWriter.Columns()
            ('time', 'Date', formatter=sap.cli.helpers.abapstamp_to_isodate)
            ('caller', 'Caller')
            ('processName', 'Operation')
            ('status', 'Status')
            ('processId', 'Process')
            .done()
        )

        tw = sap.cli.helpers.TableWriter(repo_messages, columns)
        tw.printout(console)

    return 0


@RepoCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@RepoCommandGroup.argument('--tid', type=str, default=None, help='Print only the task with the given ID')
@RepoCommandGroup.argument('package', help=PACKAGE_HELP)
@RepoCommandGroup.command()
def tasks(connection, args):
    """List background tasks of the repository"""

    console = sap.cli.core.get_console()

    repo = get_repository(connection, args.package)
    repo_task = RepositoryTask(connection, repo.rid)

    if args.tid is not None:
        task = repo_task.get_by_id(args.tid)
        if args.format == 'JSON':
            console.printout(sap.cli.core.json_dumps(task.to_dict()))
            return 0

        repo_tasks = [task.to_dict()]
    else:
        repo_tasks = repo_task.get_list()

        if args.format == 'JSON':
            console.printout(sap.cli.core.json_dumps(repo_tasks))
            return 0

    columns = (
        sap.cli.helpers.TableWriter.Columns()
        ('name', 'Name')
        ('type', 'Type')
        ('status', 'Status')
        ('log', 'Process')
        .done()
    )

    tw = sap.cli.helpers.TableWriter(repo_tasks, columns)
    tw.printout(console)

    return 0


REPO_OBJECTS_COLUMNS = (
    sap.cli.helpers.TableWriter.Columns()
    ('pgmid', 'Program',)
    ('type', 'Type')
    ('object', 'Name')
    .done()
)


@RepoCommandGroup.argument('--columns', type=str, default=None,
                           help=sap.cli.helpers.columns_help(REPO_OBJECTS_COLUMNS))
@RepoCommandGroup.argument('--noheadings', action='store_true', default=False, help='Do not print the header')
@RepoCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON', 'TRANSPORT'], default='HUMAN',
                           help='Output format; TRANSPORT prints the format of "gcts commit --objects-from" (default: HUMAN)')
@RepoCommandGroup.argument('package', help=PACKAGE_HELP)
@RepoCommandGroup.command()
def objects(connection, args):
    """List ABAP objects of the repository"""

    console = args.console_factory()

    repo = get_repository(connection, args.package)
    repo_objects = repo.objects()

    if args.format == 'JSON':
        console.printout(sap.cli.core.json_dumps(repo_objects))
    elif args.format == 'HUMAN':
        tw = sap.cli.helpers.TableWriter(
            repo_objects,
            REPO_OBJECTS_COLUMNS,
            display_header=not args.noheadings,
            visible_columns=None if not args.columns else args.columns.split(',')
        )
        tw.printout(console)
    elif args.format == 'TRANSPORT':
        for obj in repo_objects:
            console.printout(f"{obj['pgmid']}\t{obj['type']}\t{obj['object']}")
    else:
        console.printerr('Invalid format:', args.format)
        return 1

    return 0


class ConfigCommandGroup(sap.cli.core.CommandGroup):
    """Container for config commands."""
    commands_wrapper = gcts_exception_handler

    def __init__(self):
        super().__init__('config', description='System configuration properties')


def _print_config_property(console, config_property, output_format):
    """Print system configuration property"""

    if output_format == 'JSON':
        console.printout(sap.cli.core.json_dumps(config_property))
    else:
        console.printout(f'Key: {config_property["key"]}')
        console.printout(f'Value: {config_property["value"]}')


@ConfigCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@ConfigCommandGroup.argument('key', type=str, help='Key of the configuration property')
@ConfigCommandGroup.command('get')
def get_system_config_property(connection, args):
    """Get configuration property value for given key"""

    console = args.console_factory()
    config_property = sap.rest.gcts.simple.get_system_config_property(connection, args.key.upper())

    _print_config_property(console, config_property, args.format.upper())

    return 0


@ConfigCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@ConfigCommandGroup.command('list')
def list_system_config(connection, args):
    """List system configuration"""
    console = args.console_factory()
    config_list = sap.rest.gcts.simple.list_system_config(connection)

    if args.format.upper() == 'JSON':
        console.printout(sap.cli.core.json_dumps(config_list))
    else:
        columns = (
            sap.cli.helpers.TableWriter.Columns()
            ('key', 'Key')
            ('value', 'Value')
            ('category', 'Category')
            ('changedAt', 'Changed At')
            ('changedBy', 'Changed By')
            .done()
        )

        tw = sap.cli.helpers.TableWriter(config_list, columns)
        tw.printout(console)

    return 0


@ConfigCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@ConfigCommandGroup.argument('value', type=str, help='New value of the property')
@ConfigCommandGroup.argument('key', type=str, help='Key of the configuration property')
@ConfigCommandGroup.command('set')
def set_system_config_property(connection, args):
    """Create or update the configuration property"""

    console = args.console_factory()
    config_property = sap.rest.gcts.simple.set_system_config_property(connection, args.key.upper(), args.value)

    _print_config_property(console, config_property, args.format.upper())

    return 0


@ConfigCommandGroup.argument('-f', '--format', type=str, choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@ConfigCommandGroup.argument('key', type=str, help='Key of the configuration property')
@ConfigCommandGroup.command('unset')
def delete_system_config_property(connection, args):
    """Delete configuration property"""

    console = args.console_factory()
    response = sap.rest.gcts.simple.delete_system_config_property(connection, args.key.upper())

    if args.format.upper() == 'JSON':
        console.printout(sap.cli.core.json_dumps(response))
    else:
        console.printout(f'Config property "{args.key.upper()}" was unset.')

    return 0


class SystemCommandGroup(sap.cli.core.CommandGroup):
    """Container for system commands."""

    def __init__(self):
        super().__init__('system', description='gCTS settings of the whole system')

        self.config_grp = ConfigCommandGroup()

    def install_parser(self, arg_parser):
        system_group = super().install_parser(arg_parser)

        self.install_sub_group(system_group, self.config_grp)


class CommandGroup(sap.cli.core.CommandGroup):
    """Adapter converting command line parameters to sap.rest.gcts
       methods calls.
    """
    commands_wrapper = gcts_exception_handler

    def __init__(self):
        super().__init__('gcts', description='git-enabled Change and Transport System (gCTS) repositories')

        self.user_grp = UserCommandGroup()
        self.repo_grp = RepoCommandGroup()
        self.system_grp = SystemCommandGroup()
        self.task_grp = TaskCommandGroup()

    def install_parser(self, arg_parser):
        gcts_group = super().install_parser(arg_parser)

        self.install_sub_group(gcts_group, self.user_grp)

        self.install_sub_group(gcts_group, self.repo_grp)

        self.install_sub_group(gcts_group, self.system_grp)

        self.install_sub_group(gcts_group, self.task_grp)


@CommandGroup.command()
# pylint: disable=unused-argument
def repolist(connection, args):
    """List all repositories"""

    console = args.console_factory()

    response = sap.rest.gcts.simple.fetch_repos(connection)

    columns = (
        sap.cli.helpers.TableWriter.Columns()
        ('name', 'Name')
        ('rid', 'RID')
        ('branch', 'Branch', default='')
        ('head', 'Commit', default='')
        ('status', 'Status')
        ('vsid', 'vSID')
        ('url', 'URL')
        .done()
    )

    sap.cli.helpers.TableWriter(response, columns).printout(console)

    return 0


def _resolve_vcs_auth(args):
    """Resolves and validates the VCS authentication parameters from the command
       line arguments and the environment variables.

       Returns a tuple (vcs_token, vcs_auth_user, vcs_auth_pwd).

       Raises:
         SAPCliError
    """

    vcs_token = args.vcs_token or os.environ.get('SAPCLI_GCTS_VCS_TOKEN')
    vcs_auth_user = args.vcs_auth_user or os.environ.get('SAPCLI_GCTS_VCS_AUTH_USER')
    vcs_auth_pwd = args.vcs_auth_pwd or os.environ.get('SAPCLI_GCTS_VCS_AUTH_PWD')

    if vcs_token and (vcs_auth_user or vcs_auth_pwd):
        raise SAPCliError('Cannot combine token authentication (--vcs-token) with basic authentication'
                          ' (--vcs-auth-user/--vcs-auth-pwd).')

    if vcs_auth_pwd and not vcs_auth_user:
        raise SAPCliError('--vcs-auth-pwd (or SAPCLI_GCTS_VCS_AUTH_PWD) requires --vcs-auth-user'
                          ' (or SAPCLI_GCTS_VCS_AUTH_USER).')

    if vcs_auth_user and not vcs_auth_pwd:
        if not sys.stdin.isatty():
            raise SAPCliError('--vcs-auth-user was provided without a password and no terminal is available'
                              ' to prompt; pass --vcs-auth-pwd or set SAPCLI_GCTS_VCS_AUTH_PWD.')

        vcs_auth_pwd = getpass.getpass('VCS password: ')

    return vcs_token, vcs_auth_user, vcs_auth_pwd


@CommandGroup.argument('--no-import', default=False, action='store_true', help=NO_IMPORT_HELP)
@CommandGroup.argument('--buffer-only', default=False, action='store_true', help=BUFFER_ONLY_HELP)
@CommandGroup.argument('--wait-for-ready', type=int, nargs='?', default=600,
                       help='Number of seconds to wait until the repository is cloned (default: 600)')
@CommandGroup.argument('--heartbeat', type=int, nargs='?', default=0, help=HEARTBEAT_HELP)
@CommandGroup.argument('--vsid', type=str, nargs='?', default='6IT',
                       help='Virtual System ID of the repository (default: 6IT)')
@CommandGroup.argument('--starting-folder', type=str, nargs='?', default='src/',
                       help='The directory inside the repository where ABAP files are stored;'
                            ' configured in the repository layout.'
                            ' The layout is only updated if not yet set for the repository.'
                            ' Default: src/')
@CommandGroup.argument('--no-fail-exists', default=False, action='store_true',
                       help='Do not fail if the repository already exists but try to clone it')
@CommandGroup.argument('--sync-clone', default=False, action='store_true',
                       help='Clone in a single request instead of a background task')
@CommandGroup.argument('--poll-period', type=int, nargs='?', default=30,
                       help='Period in seconds to poll the repository clone task status when cloning asynchronously.')
@CommandGroup.argument('--vcs-token', type=str, nargs='?',
                       help='Authentication token for the VCS.'
                            ' Can also be set via the SAPCLI_GCTS_VCS_TOKEN environment variable.')
@CommandGroup.argument('--vcs-auth-user', type=str, nargs='?',
                       help='Username for VCS authentication.'
                            ' Can also be set via the SAPCLI_GCTS_VCS_AUTH_USER environment variable.')
@CommandGroup.argument('--vcs-auth-pwd', type=str, nargs='?',
                       help='Password for VCS authentication.'
                            ' Can also be set via the SAPCLI_GCTS_VCS_AUTH_PWD environment variable.'
                            ' If a username is provided without a password, you will be prompted for it.')
@CommandGroup.argument('-t', '--type', choices=['GITHUB', 'GIT'], default='GITHUB',
                       help='Type of the git server (default: GITHUB)')
@CommandGroup.argument('-r', '--role', choices=['SOURCE', 'TARGET'], default='SOURCE',
                       help='SOURCE=Development, TARGET=Provided')
@CommandGroup.argument('package', nargs='?', help='Name of the new repository (default: deduced from the URL)')
@CommandGroup.argument('url', help='HTTP URL of the remote repository')
@CommandGroup.examples('sapcli gcts clone https://github.com/jfilak/awesome-sapcli.git',
                       'sapcli gcts clone https://github.com/jfilak/awesome-sapcli.git ZAWESOME_SAPCLI --role TARGET')
@CommandGroup.command()
def clone(connection, args):
    """Creates a new repository in the system, clones the remote repository, and
       imports its ABAP objects
    """

    package = args.package or sap.rest.gcts.package_name_from_url(args.url)

    console = args.console_factory()
    check_activities_flag = not args.no_import
    clone_action = None
    delayed_exc = None

    vcs_token, vcs_auth_user, vcs_auth_pwd = _resolve_vcs_auth(args)

    parameters = {
        'vsid': args.vsid,
        'start_dir': args.starting_folder,
        'vcs_token': vcs_token,
        'vcs_auth_user': vcs_auth_user,
        'vcs_auth_pwd': vcs_auth_pwd,
        'error_exists': not args.no_fail_exists,
        'role': args.role,
        'typ': args.type,
        'no_import': args.no_import,
        'buffer_only': args.buffer_only,
    }
    if args.sync_clone:
        clone_action = sap.rest.gcts.simple.clone
        parameters['progress_consumer'] = ConsoleSugarOperationProgress(console) if args.buffer_only or args.no_import else None
    else:
        clone_action = sap.rest.gcts.simple.clone_with_task
        parameters['progress_consumer'] = TaskOperationProgress(console)
        parameters['wait_for_ready'] = args.wait_for_ready
        parameters['poll_period'] = args.poll_period

    repo = None

    try:
        with sap.cli.helpers.ConsoleHeartBeat(console, args.heartbeat):
            repo = clone_action(connection, args.url, package, **parameters)
    except HTTPRequestError as exc:
        if args.wait_for_ready > 0 and args.sync_clone:
            console.printout('Clone request responded with an error. Checking clone process ...')
            repo = get_repository(connection, package)
            delayed_exc = exc
        else:
            console.printout('Clone request responded with an error.')
            if args.sync_clone:
                console.printout('Checkout "--wait-for-ready" parameter!')
            console.printerr(str(exc))
            return 1
    except OperationTimeoutError:
        console.printerr('Clone task did not finish in the period specified by the "--wait-for-ready" parameter.')
        console.printout('You can check the task status using the following command:')
        console.printout(f'  sapcli gcts task list {package}')
        return 1

    if check_activities_flag and not is_clone_activity_success(repo, partial(gcts_activity_rc_handler, console, 'Clone')):
        if delayed_exc:
            console.printerr(str(delayed_exc))
        return 1

    if not args.sync_clone and not check_activities_flag and not repo.is_cloned:
        console.printout('Clone process failed.')
        return 1

    if delayed_exc:
        if check_activities_flag:
            console.printout('Clone process finished successfully.')
        console.printout('Waiting for repository to be ready ...')
        with sap.cli.helpers.ConsoleHeartBeat(console, args.heartbeat):
            def is_clone_done(repo: Repository):
                return repo.is_cloned

            sap.rest.gcts.simple.wait_for_operation(repo, is_clone_done, args.wait_for_ready, delayed_exc)

    console.printout('Cloned repository:')
    console.printout(' URL   :', repo.url)
    console.printout(' branch:', repo.branch)
    console.printout(' HEAD  :', repo.head)

    return 0


@CommandGroup.argument('value', nargs='?', default=None, help='New value of the configuration property')
@CommandGroup.argument('name', nargs='?', default=None, help='Name of the configuration property')
@CommandGroup.argument('package', help=PACKAGE_HELP)
@CommandGroup.argument('--unset', default=False, action='store_true', help='Unset the configuration property')
@CommandGroup.argument('-l', '--list', default=False, action='store_true', help='List all configuration properties')
@CommandGroup.command()
def config(connection, args):
    """Sets, unsets, or lists configuration properties of the repository"""

    def _list():
        """List configuration"""

        configuration = repo.configuration

        for key, value in configuration.items():
            console.printout(f'{key}={value}')

    def _set():
        """Set configuration value"""

        old_value = repo.get_config(args.name) or ''
        if args.value is None:
            raise SAPCliError('Cannot execute the set operation: "VALUE" was not provided.')

        repo.set_config(args.name, args.value)
        console.printout(f'{args.name}={old_value} -> {args.value}')

    def _unset():
        """Unset configuration value"""

        old_value = repo.get_config(args.name) or ''
        repo.delete_config(args.name)
        console.printout(f'unset {args.name}={old_value}')

    console = args.console_factory()
    if args.package is None or not args.list and args.name is None:
        console.printerr('Invalid command line options\nRun: sapcli gcts config --help')
        return 1

    repo = get_repository(connection, args.package)

    if args.list:
        _list()
    elif args.unset:
        _unset()
    else:
        _set()

    return 0


@CommandGroup.argument('package', help=PACKAGE_HELP)
@CommandGroup.command()
def delete(connection, args):
    """Deletes the repository but not the ABAP package and its objects"""

    repo = get_repository(connection, args.package)
    sap.rest.gcts.simple.delete(connection, repo=repo)

    sap.cli.core.printout(f'The repository "{repo.rid}" has been deleted')
    return 0


@CommandGroup.argument('--no-import', default=False, action='store_true', help=NO_IMPORT_HELP)
@CommandGroup.argument('--buffer-only', default=False, action='store_true', help=BUFFER_ONLY_HELP)
@CommandGroup.argument('-f', '--format', choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@CommandGroup.argument('--wait-for-ready', type=int, nargs='?', default=0,
                       help='Number of seconds to wait for the switch of the branch'
                            ' if the request ends with an error, e.g. a timeout (default: 0)')
@CommandGroup.argument('--heartbeat', type=int, nargs='?', default=0, help=HEARTBEAT_HELP)
@CommandGroup.argument('branch', help='Name of the branch')
@CommandGroup.argument('package', help=PACKAGE_HELP)
@CommandGroup.command()
def checkout(connection, args):
    """Switches the repository to the given branch and imports its ABAP objects"""

    console = args.console_factory()
    repo = get_repository(connection, args.package)
    old_branch = repo.branch
    from_commit = repo.head
    need_to_check_activities = not args.no_import
    try:
        with sap.cli.helpers.ConsoleHeartBeat(console, args.heartbeat):
            response = sap.rest.gcts.simple.checkout(
                connection, args.branch, repo=repo,
                no_import=args.no_import, buffer_only=args.buffer_only,
                progress_consumer=ConsoleSugarOperationProgress(console))

    except HTTPRequestError as exc:
        if args.wait_for_ready > 0:
            repo = get_repository(connection, args.package)

            if need_to_check_activities:
                console.printout('Checkout request responded with an error. Checking checkout process ...')

                if not is_checkout_activity_success(repo, partial(gcts_activity_rc_handler, console, 'Checkout')):
                    console.printerr(str(exc))
                    return 1

                console.printout('Checkout process finished successfully. Waiting for repository to be ready ...')
            with sap.cli.helpers.ConsoleHeartBeat(console, args.heartbeat):
                def is_checkout_done(repo: Repository):
                    return repo.branch == args.branch

                sap.rest.gcts.simple.wait_for_operation(repo, is_checkout_done, args.wait_for_ready, exc)

        else:
            console.printout('Checkout request responded with an error. Checkout "--wait-for-ready" parameter!')
            console.printerr(str(exc))
            return 1
    else:
        repo.wipe_data()

    to_commit = repo.head
    if args.format.upper() == 'JSON':
        console.printout(sap.cli.core.json_dumps(response))
    else:
        console.printout(f'The repository "{repo.rid}" has been set to the branch "{args.branch}"')
        console.printout(f'({old_branch}:{from_commit}) -> ({args.branch}:{to_commit})')
    return 0


@CommandGroup.argument('package', help=PACKAGE_HELP)
@CommandGroup.command('log')
def gcts_log(connection, args):
    """Prints out the commit history of the repository"""

    console = args.console_factory()
    repo = get_repository(connection, args.package)
    commits = sap.rest.gcts.simple.log(connection, repo=repo)

    if not commits:
        return 0

    commit_iter = iter(commits)

    commit_item = next(commit_iter)
    print_gcts_commit(console, commit_item)

    for commit_item in commit_iter:
        console.printout('')
        print_gcts_commit(console, commit_item)

    return 0


@CommandGroup.argument('-f', '--format', choices=['HUMAN', 'JSON'], default='HUMAN', help=FORMAT_HELP)
@CommandGroup.argument('--heartbeat', type=int, nargs='?', default=0, help=HEARTBEAT_HELP)
@CommandGroup.argument('package', help=PACKAGE_HELP)
@CommandGroup.examples('sapcli gcts pull ZAWESOME_SAPCLI',
                       'sapcli gcts pull https://github.com/jfilak/awesome-sapcli.git --format JSON')
@CommandGroup.command()
def pull(connection, args):
    """Pulls the active branch from the remote repository and imports its ABAP objects"""

    console = args.console_factory()

    repo = get_repository(connection, args.package)
    with sap.cli.helpers.ConsoleHeartBeat(console, args.heartbeat):
        response = sap.rest.gcts.simple.pull(connection, repo=repo)

    if args.format.upper() == 'JSON':
        console.printout(sap.cli.core.json_dumps(response))
    else:
        console.printout(f'The repository "{repo.rid}" has been pulled')

        from_commit = response.get('fromCommit')
        to_commit = response.get('toCommit')

        if from_commit is not None:
            console.printout(f'{response["fromCommit"]} -> {response["toCommit"]}')
        elif to_commit is not None:
            console.printout(f'New HEAD is {response["toCommit"]}')

    return 0


@CommandGroup.argument('--heartbeat', type=int, nargs='?', default=0, help=HEARTBEAT_HELP)
@CommandGroup.argument('package', help=PACKAGE_HELP)
@CommandGroup.command()
def push(connection, args):
    """Pushes local commits to the remote repository"""

    console = args.console_factory()

    repo = get_repository(connection, args.package)
    with sap.cli.helpers.ConsoleHeartBeat(console, args.heartbeat):
        sap.rest.gcts.simple.push(connection, repo=repo)

    console.printout(f'The repository "{repo.rid}" has been pushed')

    return 0


def _read_object_list(path):
    """Reads the transport object list from the file or from stdin if path is -"""

    source = '<stdin>' if path == '-' else path
    try:
        if path == '-':
            return parse_object_list(sys.stdin, source)

        with open(path, 'r', encoding='utf-8') as objects_file:
            return parse_object_list(objects_file, source)
    except OSError as ex:
        raise SAPCliError(f'Cannot read objects from "{source}": {ex.strerror}') from ex
    except UnicodeDecodeError as ex:
        raise SAPCliError(f'Cannot read objects from "{source}": expected {ex.encoding} encoded text') from ex


def _check_objects_in_repository(repo, abap_objects):
    """Refuses objects which are not part of the repository yet"""

    repo_objects = {(obj['pgmid'], obj['type'], obj['object']) for obj in repo.objects()}
    new_objects = [obj for obj in abap_objects if obj not in repo_objects]
    if new_objects:
        listing = '\n'.join('  ' + ' '.join(obj) for obj in new_objects)
        raise SAPCliError(f'The following objects are not part of the repository "{repo.rid}":\n'
                          f'{listing}\n'
                          'Use --add if you really want to add them to the repository.')


def _commit_objects(connection, args, console):
    """Commits the objects given by the parameters --object and --objects-from"""

    if args.corrnr is not None or args.devc is not None:
        raise SAPCliError('Objects cannot be combined with CORRNR or --devc')

    abap_objects = [obj for spec in args.objects or [] for obj in parse_object_spec(spec)]
    for path in args.objects_from or []:
        abap_objects += _read_object_list(path)

    # remove duplicates but keep the order
    abap_objects = list(dict.fromkeys(abap_objects))
    if not abap_objects:
        raise SAPCliError('No objects to commit')

    repo = get_repository(connection, args.package)
    if not args.add:
        _check_objects_in_repository(repo, abap_objects)

    if args.dry_run:
        for pgmid, objtype, name in abap_objects:
            console.printout(f'{pgmid}\t{objtype}\t{name}')

        return 0

    if len(abap_objects) == 1:
        object_id = ' '.join(abap_objects[0])
        message = f'Export {object_id}'
        report = f'The object "{object_id}" has been committed'
    else:
        message = f'Export {len(abap_objects)} objects'
        report = f'The {len(abap_objects)} objects have been committed'

    with sap.cli.helpers.ConsoleHeartBeat(console, args.heartbeat):
        repo.commit_objects(abap_objects, args.message or message, args.description)
    console.printout(report)

    return 0


@CommandGroup.argument('--heartbeat', type=int, nargs='?', default=0, help=HEARTBEAT_HELP)
@CommandGroup.argument('--description', type=str, default=None, help='Commit message body')
@CommandGroup.argument('-m', '--message', type=str, default=None,
                       help='Commit message summary (default: generated from the committed objects)')
@CommandGroup.argument('--dry-run', action='store_true', default=False,
                       help='Check the objects and print them in the format of --objects-from'
                            ' but do not commit them')
@CommandGroup.argument('--add', action='store_true', default=False,
                       help='Commit also objects which are not part of the repository yet')
@CommandGroup.argument('--objects-from', type=str, action='append', default=None, metavar='FILE',
                       help='Commit objects listed in FILE (- for stdin; repeat for multiple): one object per line'
                            ' in the format "PGMID TYPE NAME" as printed by'
                            ' "gcts repo objects --format TRANSPORT"; names are case sensitive;'
                            ' lines starting with # are ignored')
@CommandGroup.argument('--object', dest='objects', action='append', default=None,
                       metavar='[PGMID:]TYPE:NAME[,NAME...]',
                       help='Commit the objects (repeat for multiple); PGMID defaults to R3TR;'
                            ' the value is upper cased.'
                            ' Example: --object CLAS:ZCL_A,ZCL_B --object PROG:ZREPORT')
@CommandGroup.argument('-d', '--devc', type=str, default=None,
                       help="Name of committed ABAP package if corrnr is not give. "
                            "Default: the repository name aka the parameter package")
@CommandGroup.argument('corrnr', type=str, nargs='?', default=None,
                       help='Commit objects of the given transport instead of the whole package. Env: SAP_CORRNR')
@CommandGroup.argument('package', help=PACKAGE_HELP + '; to commit a whole package, the URL requires also --devc')
@CommandGroup.command()
def commit(connection, args):
    """Commits the whole ABAP package, a transport, or the listed ABAP objects"""

    console = args.console_factory()

    if args.objects is not None or args.objects_from is not None:
        return _commit_objects(connection, args, console)

    if args.add:
        raise SAPCliError('The parameter --add can be used only with --object or --objects-from')

    if args.dry_run:
        raise SAPCliError('The parameter --dry-run can be used only with --object or --objects-from')

    repo = get_repository(connection, args.package)
    if args.corrnr is None:
        devc = args.devc or args.package
        devc = devc.upper()
        with sap.cli.helpers.ConsoleHeartBeat(console, args.heartbeat):
            repo.commit_package(devc, args.message or f'Export package {devc}', args.description)
        console.printout(f'The package "{devc}" has been committed')
    else:
        with sap.cli.helpers.ConsoleHeartBeat(console, args.heartbeat):
            repo.commit_transport(args.corrnr, args.message or f'Transport {args.corrnr}', args.description)
        console.printout(f'The transport "{args.corrnr}" has been committed')

    return 0


@BranchCommandGroup.argument('-o', '--output', default=None,
                             help='Write response in the required format to the given file')
@BranchCommandGroup.argument('branch', help='Name of the branch')
@BranchCommandGroup.argument('package', help=PACKAGE_HELP)
@BranchCommandGroup.command()
def update_filesystem(connection, args):
    """Pulls the branch only on the file system of the SAP server without changing ABAP objects"""
    console = args.console_factory()

    if args.output and os.path.exists(args.output):
        console.printerr(f'Output file must not exist: {args.output}')
        return 1

    repo = get_repository(connection, args.package)
    progress_consumer = ConsoleSugarOperationProgress(console)
    pull_response = None
    errored = True
    try:
        with abap_modifications_disabled(repo, progress=progress_consumer):
            with temporary_switched_branch(repo, args.branch, progress=progress_consumer):
                console.printout(f'Updating the currently active branch {args.branch} ...')
                pull_response = repo.pull()
                from_commit = pull_response.get('fromCommit') or '()'
                to_commit = pull_response.get('toCommit') or '()'
                console.printout(f'The branch "{args.branch}" has been updated: {from_commit} -> {to_commit}')
    except GCTSRequestError as ex:
        dump_gcts_messages(args.console_factory(), ex.messages)
    except SAPCliError as ex:
        console.printerr(str(ex))
    else:
        errored = False

    if pull_response and args.output:
        console.printout(f'Writing gCTS JSON response to {args.output} ...')
        with open(args.output, 'x', encoding='utf-8') as output_file:
            output_file.write(sap.cli.core.json_dumps(pull_response))
        console.printout(f'Successfully wrote gCTS JSON response to {args.output}')

    progress_consumer.process_recover_notification()

    return 1 if errored else 0
