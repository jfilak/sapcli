# git enabled Change Transport System (gCTS)

sapcli's implementation forces use of packages as git repositories.

The sapcli's gCTS command line interface was designed to mimic git command
line interface and resemble abapGit workflows. Both were chose because they are
highly popular and so user should have steep learning curve.

To promote using git in ABAP for defining well organized repositories instead
of boxes of arbitrary objects, sapcli uses the term PACKAGE where the gCTS
documentation mentions repository ID.

To avoid confusion, it is highly recommended to use gCTS the same way as
abapGit - map one git repository to one root package.

1. [repolist](#repolist)
2. [clone](#clone)
3. [checkout](#checkout)
4. [log](#log)
5. [pull](#pull)
6. [push](#push)
7. [commit](#commit)
8. [delete](#delete)
9. [config](#config)
10. [user get-credentials](#user-get-credentials)
11. [user set-credentials](#user-set-credentials)
12. [user delete-credentials](#user-delete-credentials)
13. [repo set-url](#repo-set-url)
14. [repo set-role-source](#repo-set-role-source)
15. [repo set-role-target](#repo-set-role-target)
16. [repo layout](#repo-layout)
17. [repo property get](#repo-property-get)
18. [repo property set](#repo-property-set)
19. [repo branch create](#repo-branch-create)
20. [repo branch delete](#repo-branch-delete)
21. [repo branch list](#repo-branch-list)
22. [repo branch update\_filesystem](#repo-branch-update_filesystem)
23. [repo activities](#repo-activities)
24. [repo messages](#repo-messages)
25. [repo objects](#repo-objects)
26. [repo tasks](#repo-tasks)
27. [system config get](#system-config-get)
28. [system config list](#system-config-list)
29. [system config set](#system-config-set)
30. [system config unset](#system-config-unset)
31. [task info](#task-info)
32. [task list](#task-list)
33. [task delete](#task-delete)


## repolist

Get list of ABAP packages versioned as gCTS repositories

```bash
sapcli gcts repolist
```

## clone

Creates and pulls a new repository. If the argument package is
not given, the name is taken from repository name.

```bash
sapcli gcts clone [--wait-for-ready SECONDS] [--heartbeat SECONDS] [--no-fail-exists] \
                  [--vsid VSID] [--starting-folder FOLDER] [--role ROLE] [--type TYPE] \
                  [--vcs-token TOKEN] [--vcs-auth-user USER] [--vcs-auth-pwd PWD] \
                  [--sync-clone] [--poll-period SECONDS] \
                  [--no-import] [--buffer-only] URL [package]
```

**Parameters**:
- `--wait-for-ready SECONDS`: Wait for the repository to be in status `READY` for the given number of seconds. Default: 600
- `--heartbeat SECONDS`: Console heart beat printing dots
- `--no-fail-exists`: If repository exists do not fail but try to clone
- `--sync-clone`: Perform a synchronous clone (legacy behavior). By default, clone is scheduled as a background task.
- `--poll-period SECONDS`: When clone is scheduled as a task, poll the task status every given seconds. Default: 30
- `--no-import`: Only perform git operations on the file system of the SAP server; do not import the generated transport, so ABAP objects are not modified
- `--buffer-only`: Only buffer objects without importing them
- `--vsid VSID`: Virtual System ID of the repository; default is **6IT**
- `--starting-folder FOLDER`: The directory inside the repository where ABAP files are stored; configured in the repository layout. The layout is only updated if not yet set for the repository. The deprecated `VCS_TARGET_DIR` property is also set for backward compatibility. Default is **src/**.
- `--role ROLE`: Either SOURCE (Development) or TARGET (Provided); default is **SOURCE**
- `--type TYPE`: Either GIT or GITHUB; default is **GITHUB**
- `--vcs-token TOKEN`: Authentication token. Can also be set via the `SAPCLI_GCTS_VCS_TOKEN` environment variable.
- `--vcs-auth-user USER`: Username for VCS (basic) authentication. Can also be set via the `SAPCLI_GCTS_VCS_AUTH_USER` environment variable.
- `--vcs-auth-pwd PWD`: Password for VCS (basic) authentication. Can also be set via the `SAPCLI_GCTS_VCS_AUTH_PWD` environment variable. If a username is provided without a password, you are prompted for it once (an error is raised instead when there is no interactive terminal, e.g. in CI).
- `URL`: Repository HTTP URL
- `package`: gCTS repository name; if no provided, deduced from URL

Token authentication (`--vcs-token`) and basic authentication (`--vcs-auth-user`/`--vcs-auth-pwd`) are mutually exclusive. A password cannot be provided without a username.

When run without `--sync-clone`, the clone is scheduled as a gCTS task. Use `--wait-for-ready` to wait until the repository is ready. If the task doesn't finish within the wait period or if `--wait-for-ready` is set to 0, the command prints a hint; you can check the task status using `gcts task list` to see all tasks for the repository.

## checkout

Checkout branch

```bash
sapcli gcts checkout [--format HUMAN|JSON] [--wait-for-ready SECONDS] [--heartbeat SECONDS] \
                     [--no-import] [--buffer-only] PACKAGE BRANCH
```

**Parameters:**:
- `--wait-for-ready SECONDS`: Wait for the checkout to finish (repository has switched branch). Default: 0
- `--heartbeat SECONDS`: Console heart beat printing dots
- `--no-import`: Only perform git operations on the file system of the SAP server; do not import the generated transport, so ABAP objects are not modified
- `--buffer-only`: Only buffer objects without importing them
- `--format`: Output format. The JSON format is particularly useful for automations because it contains Transport Request number.
- `PACKAGE`: Repository name or URL
- `BRANCH`: Name of the branch to checkout

## log

Print out repository history log

```bash
sapcli gcts log PACKAGE
```

**Parameters:**:
- `PACKAGE`: Repository name or URL

## pull

Pulls the repository on the system

```bash
sapcli gcts pull PACKAGE
```

**Parameters:**:
- `PACKAGE`: Repository name or URL

## push

Pushes all available local commits of the repository to the remote

```bash
sapcli gcts push [-h] [--heartbeat [HEARTBEAT]] package
```

**Parameters:**:
- `PACKAGE`: Repository name or URL
- `--heartbeat SECONDS`: Console heart beat printing dots

## commit

Commits all object of an ABAP package, a released transport or the listed objects to the correspoding repository

```bash
sapcli gcts commit [-m|--message MESSAGE] [--description DESCRIPTION] PACKAGE [CORRNR]
sapcli gcts commit [-m|--message MESSAGE] [--description DESCRIPTION] \
                   [--object [PGMID:]TYPE:NAME[,NAME...]]... [--objects-from FILE]... [--add] [--dry-run] PACKAGE
```

**Parameters:**:

- `PACKAGE`: Repository name or URL
- `CORRNR`: Transport number whose objects will be commited in the give repository (PACKAGE)
- `--heartbeat SECONDS`: Console heart beat printing dots
- `--devc DEVC`:  Name of committed ABAP package if CORRNR is not give. Default: the parameter PACKAGE
- `--object [PGMID:]TYPE:NAME[,NAME...]`: Commit the given objects; repeat the parameter to commit objects of different types; PGMID defaults to R3TR; the value is upper cased
- `--objects-from FILE`: Commit the objects listed in FILE; use `-` to read the list from standard input; repeat the parameter to read more files
- `--add`: Commit also objects which are not part of the repository yet
- `--dry-run`: Check the objects and print them in the format of `--objects-from` but do not commit them
- `--message MESSAGE`: Short commit message; default: _Export PGMID TYPE NAME_ for a single object and _Export N objects_ for more objects
- `--description DESCRIPTION`: Long commit description

Without the positional parameter CORRNR and the parameters `--object` and `--objects-from`,
all change objects belonging to the PACKAGE hierarchy will be committed.

The parameters `--object` and `--objects-from` can be combined together but not with CORRNR nor `--devc`.
Objects listed more than once are committed only once.
ABAP objects are identified by the triple PGMID (Program ID), TYPE (Object Type) and NAME (Object Name) -
i.e. the same way as in transport requests.

```bash
# commit the class ZCL_FOO
sapcli gcts commit my_repo --object CLAS:ZCL_FOO

# commit two classes and the program ZREPORT
sapcli gcts commit my_repo -m "Fix the report" \
    --object CLAS:ZCL_FOO,ZCL_BAR \
    --object R3TR:PROG:ZREPORT
```

The file given by `--objects-from` contains one object per line in the format `PGMID TYPE NAME`
separated by tabs or spaces - the format printed by `sapcli gcts repo objects --format TRANSPORT`.
NAME is the rest of the line because some object names contain spaces (e.g. LIMU METH)
and it is taken as is because some object names are case sensitive (e.g. LIMU WAPP).
Empty lines and lines starting with `#` are ignored.

```
# my objects
R3TR CLAS ZCL_FOO
R3TR PROG ZREPORT
```

```bash
sapcli gcts commit my_repo --objects-from objects.txt

# re-commit all classes of the repository
sapcli gcts repo objects my_repo --format TRANSPORT | awk '$2 == "CLAS"' | sapcli gcts commit my_repo --objects-from -
```

The command refuses to commit objects which are not part of the repository yet,
i.e. objects not listed by `sapcli gcts repo objects`, unless the parameter `--add` is given.
The check also catches misspelled object names because gCTS itself does not check whether
the objects exist and a misspelled object name results in a commit without the object.
The repository lists only R3TR objects. To commit changes of sub-objects (e.g. single methods),
commit your transport request (CORRNR) instead.

The parameter `--dry-run` performs all the checks and prints the objects which would be committed
in the format of `--objects-from` but it does not commit them.

```bash
$ sapcli gcts commit my_repo --dry-run --object CLAS:ZCL_FOO,ZCL_BAR
R3TR	CLAS	ZCL_FOO
R3TR	CLAS	ZCL_BAR
```

## delete

Removes the repository not the package

```bash
sapcli gcts delete PACKAGE
```

**Parameters:**:
- `PACKAGE`: Repository name or URL

## config

Configure the given repository. To set the configuration property, specify `NAME` and `VALUE`.
To unset the property, run the command with `--unset` option and specify `NAME`. To list all
configuration properties, run the command with `--list` option.

```bash
sapcli gcts config [-l|--list] [--unset] PACKAGE [NAME] [VALUE]
```

**Parameters:**:
- `PACKAGE`: Repository name or URL
- `NAME`: Name of configuration property
- `VALUE`: Value that will be assigned to the property
- `--unset`: Unset given configuration property
- `--list`: Lists all configuration options for the specified repository

## user get-credentials

Get credentials of the logged in user

```bash
sapcli gcts user get-credentials [-f|--format] {HUMAN|JSON} [-e|--endpoint ENDPOINT]
```

**Parameters:**
- `--format`: The format of the command's output
- `--endpoint`: Filter credentials by HTTP API endpoint. When specified,
  only credentials matching the given endpoint are returned. The endpoint
  is canonicalized before matching (trailing slashes are stripped and
  comparison is case-insensitive). The command returns a non-zero exit code
  if no credentials are found for the endpoint or if all matching
  credentials have an invalid state.

## user set-credentials

Set credentials of the logged in user

```bash
sapcli gcts user set-credentials --api-url [URL] --token [TOKEN]
```

**Parameters:**:
- `--api-url [URL]`: API URL
- `--token [TOKEN]`: Authentication token for the API of the git server

## user delete-credentials

Delete credentials of the logged in user

```bash
sapcli gcts user delete-credentials --api-url [URL]
```

**Parameters:**
- `--api-url [URL]`: API URL to delete

## repo set-url

Change URL of the given repository identified by package name (sapcli tries to
push users to map packages to repositories).

```bash
sapcli gcts repo set-url PACKAGE URL
```

**Parameters:**:
- `PACKAGE`: The repository name
- `URL`: The new url

## repo set-role-source

Set the role of the given repository to `SOURCE` (Development).

```bash
sapcli gcts repo set-role-source PACKAGE
```

**Parameters:**:
- `PACKAGE`: The repository name or URL

## repo set-role-target

Set the role of the given repository to `TARGET` (Provided).

```bash
sapcli gcts repo set-role-target PACKAGE
```

**Parameters:**:
- `PACKAGE`: The repository name or URL

## repo layout

Display the repository layout configuration (e.g. the starting folder).

```bash
sapcli gcts repo layout PACKAGE
```

**Parameters:**:
- `PACKAGE`: The repository name

## repo property get

Get properties of the given repository.

```bash
sapcli gcts repo property get PACKAGE
```

**Parameters:**:
- `PACKAGE`: The repository name

## repo property set

Set the specified property of the given repository.

```bash
sapcli gcts repo property set PACKAGE PROPERTY_NAME VALUE
```

**Parameters:**:
- `PACKAGE`: The repository name
- `PROPERTY_NAME`: The name of the property that is to be changed
- `VALUE`: New value for the specified property

## repo branch create

Create and switch to the new branch. By default, the command creates `local` and `remote` branch.
This behavior can be overriden by `--local-only` argument.

```bash
sapcli gcts repo branch create PACKAGE NAME [--symbolic] [--peeled] [--local-only] [-f|--format] {HUMAN|JSON}
```

**Parameters**:
- `PACKAGE`: The repository name
- `NAME`: The name of a new branch
- `--symbolic`: The new branch will be symbolic
- `--peeled`: The new branch will be peeled
- `--local-only`: Create only `local` branch.
- `--format`: The format of the command's output

## repo branch delete

Delete the branch. Note, the branch cannot be active.

```bash
sapcli gcts repo branch delete PACKAGE NAME [-f|--format] {HUMAN|JSON}
```

**Parameters**:
- `PACKAGE`: The repository name
- `NAME`: The name of a new branch
- `--format`: The format of the command's output

## repo branch list

List branches of a repository. The active branch is marked by `*` only in `HUMAN` format.

```bash
sapcli gcts repo branch list PACKAGE [-a|--all] [-r|--remote] [-f|--format] {HUMAN|JSON}
```

**Parameters**:
- `PACKAGE`: The repository name
- `--all`: List all branches
- `--remote`: List `remote` branches only
- `--format`: The format of the command's output

## repo branch update\_filesystem

Pull the given branch only on the file system of the SAP server without
importing its ABAP objects. If the branch is not active, the command temporarily
switches the repository to it.

```bash
sapcli gcts repo branch update_filesystem PACKAGE BRANCH [-o|--output FILE]
```

**Parameters**:
- `PACKAGE`: The repository name or URL
- `BRANCH`: The name of the updated branch
- `--output FILE`: Write the JSON response of the pull request to the given file which must not exist

## repo activities

List activities (history) of a repository. 

Note, the `operation` parameter corresponds to the type of activity.

```bash
sapcli gcts repo activities PACKAGE [--limit LIMIT] [--offset OFFSET] [--fromcommit FROMCOMMIT] [--tocommit TOCOMMIT] [--operation] {COMMIT,PULL,CLONE,BRANCH_SW} [--pid PID] [--noheadings] [--columns] [-f|--format] {HUMAN|JSON}
```

**Parameters**:
- `PACKAGE`: The repository name
- `--limit LIMIT`: The maximum number of activities to return
- `--offset OFFSET`: The offset of the first activity to return
- `--fromcommit FROMCOMMIT`: The From Commit hash of activities to return
- `--tocommit TOCOMMIT`: The To Commit hash of activities to return
- `--operation {COMMIT,PULL,CLONE,BRANCH_SW}`: The type of activities to return. Possible values follow domain of `SCTS_ABAP_VCS_COMMIT_TYPE`.
- `--pid PID`: Return only the history item with the given Process ID. The gCTS endpoint does not support filtering by Process ID, so the full history is fetched and filtered on the client side. If no item matches, an empty result is returned.
- `--noheadings`: Do not display a header line
- `--columns`: Comma-separated list of visible columns; available columns:
  checkoutTime, caller, type, request, fromCommit, toCommit, state, rc

## repo messages

List gCTS application action log messages for a repository.

By default, the output is a list of actions. Each row includes a `Process`
column containing an ID that can be used with `--process` to display detailed
information about that activity.

```bash
sapcli gcts repo messages PACKAGE [-f|--format {HUMAN|JSON}] [--process {PROCESS_ID}]
```

**Parameters**:
- `PACKAGE`: The repository name
- `--format {HUMAN|JSON}`: Output format. HUMAN displays only essential data in a readable format; JSON outputs all data with nested JSON strings parsed into objects.
- `--process PROCESS_ID`: Display detailed information about a specific log entry identified by its Process ID.

## repo objects

List objects in a repository. Objects are displayed with their  ID (pgmid), Type, and Name.

```bash
sapcli gcts repo objects PACKAGE [--columns COLUMNS] [--noheadings] [-f|--format] {HUMAN|JSON|TRANSPORT}
```

**Parameters**:
- `PACKAGE`: The repository name
- `--columns COLUMNS`: Comma-separated list of visible columns; available columns: pgmid, type, object
- `--noheadings`: Do not display a header line
- `--format`: The format of the command's output. `HUMAN` displays a formatted table, `JSON` outputs JSON format, and `TRANSPORT` outputs tab-separated values suitable for transport files.

## repo tasks

List tasks for a repository. This is a convenience alias for
[task list](#task-list), accessible under the `repo` subcommand for intuitive
navigation.

```bash
sapcli gcts repo tasks PACKAGE [--tid TID] [-f|--format {HUMAN|JSON}]
```

**Parameters**:
- `PACKAGE`: The repository name
- `--tid TID`: Optional task ID to display a single task
- `--format {HUMAN|JSON}`: Output format. Default is `HUMAN`.

When listing all tasks, displays Name, Type, Status, and Process in a table.
When `--tid` is specified, shows only that task. JSON format outputs the full
task data.

## system config get

Get the specific system configuration property.

```bash
sapcli gcts system config get KEY [-f|--format] {HUMAN|JSON}
```

**Parameters**:
- `KEY`: The identifier of configuration property
- `--format`: The format of the command's output


## system config list

List the system configuration.

```bash
sapcli gcts system config list [-f|--format] {HUMAN|JSON}
```

**Parameters**:
- `--format`: The format of the command's output

## system config set

Create or update the system configuration property.

```bash
sapcli gcts system config set KEY VALUE [-f|--format] {HUMAN|JSON}
```

**Parameters**:
- `KEY`: The identifier of configuration property
- `VALUE`: The value that will be assigned to the property
- `--format`: The format of the command's output


## system config unset

Delete the system configuration property.

```bash
sapcli gcts system config unset KEY [-f|--format] {HUMAN|JSON}
```

**Parameters**:
- `KEY`: The identifier of configuration property
- `--format`: The format of the command's output


## task info

Get information about a specific gCTS task.

```bash
sapcli gcts task info PACKAGE --tid TID
```

**Parameters**:
- `PACKAGE`: Repository name
- `--tid TID`: Task ID

Prints Task ID, Status, and Type.

## task list

List tasks for a repository.

```bash
sapcli gcts task list PACKAGE
```

**Parameters**:
- `PACKAGE`: Repository name

Shows Task ID, Status, and Type in a table. Prints a message when no tasks are found.

## task delete

Delete a specific gCTS task.

```bash
sapcli gcts task delete PACKAGE --tid TID
```

**Parameters**:
- `PACKAGE`: Repository name
- `--tid TID`: Task ID

Deletes the task. If the repository does not exist or the request fails, an error is printed.

# Deprecated
- command [repo set-url](#repo-set-url) is replaced by [repo property set](#TODO) with property
  set to `url`
