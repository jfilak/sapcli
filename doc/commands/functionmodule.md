# Function Module

- [Function Module](#function-module)
	- [create](#create)
	- [write](#write)
	- [chattr](#chattr)
	- [activate](#activate)
	- [read](#read)
	- [delete](#delete)
	- [whereused](#whereused)
	- [properties](#properties)
	- [describe](#describe)
	- [find](#find)
	- [edit](#edit)

## Group name resolution

Function modules always belong to a function group. If you do not know the group
name, omit it or pass `-` instead and sapcli will resolve it automatically by
searching for the function module in the system.

```bash
# Auto-resolve group name:
sapcli functionmodule read Z_FUNCTION_MODULE
sapcli functionmodule read - Z_FUNCTION_MODULE

# Explicit group name:
sapcli functionmodule read ZFG_PARENT Z_FUNCTION_MODULE
```

The group name must be given, at least as `-`, in these cases:
* the command `create` requires a real group name because the function module does not exist yet
* the commands `activate` and `delete` with several function modules - otherwise the first one would be taken for the group name
* the command `write` with several files

The commands [describe](#describe) and [find](#find) do not need the group name and do not accept it.

To avoid ambiguity with the optional group, put write options before all positional
arguments or after them. An option between an explicit group and function module
name, e.g. `ZFG_PARENT --activate Z_FUNCTION_MODULE`, is parsed as an omitted
group: `ZFG_PARENT` becomes the function module name and `Z_FUNCTION_MODULE` the
source file.

To find out the function group of a function module, use the command
[properties](#properties):

```bash
sapcli functionmodule properties Z_FUNCTION_MODULE
```

## create

Creates a function module in the given function group of the given name with
the given description.

```bash
sapcli functionmodule create GROUP_NAME Z_FUNCTION_MODULE "Function module description"
```

* _GROUP\_NAME_ function group name; - is not supported because the function module does not exist yet and cannot be searched for

## write

Changes main source code of the given function module.

```
sapcli functionmodule write [GROUP_NAME|-] [OBJECT_NAME|-] [FILE_PATH+|-] [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check|--no-check]
```

* _GROUP\_NAME_ function group name; if omitted or -, it is resolved automatically via search; when OBJECT\_NAME is -, the group is deduced from FILE\_PATH; it cannot be omitted if more files are given
* _OBJECT\_NAME_ either function module name or - when it should be deduced from FILE\_PATH
* _FILE\_PATH_ if OBJECT\_NAME is not -, single file path or - for reading _stdin_; otherwise space separated list of file paths
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed
* _--activate_ activate after finishing the write operation
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run the ADT `abapCheckRun` before the source is written and abort with readable findings on errors (off by default)
* _--no-check_ skip the ADT `abapCheckRun` even when `SAPCLI_CHECK_BEFORE_SAVE=true` enables it globally

Failed writes (with or without the flag) are always re-run through `abapCheckRun` so the user gets a readable diagnostic instead of the cryptic ADT save error. Set `SAPCLI_CHECK_BEFORE_SAVE=true` once to make every `write`/`checkin` invocation run the check up front - this is the agentic-workflow opt-in.

## chattr

Changes attributes of the given function module.

```bash
sapcli functionmodule chattr [GROUP_NAME|-] Z_FUNCTION_MODULE [--processing_type normal|rfc] [--corrnr TRANSPORT]
```

* _GROUP\_NAME_ function group name; if omitted or -, it is resolved automatically via search
* _--processing_type [normal|rfc]_ could be used to make RFC enabled
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed

## activate

Activates the given function modules.

```bash
sapcli functionmodule activate [GROUP_NAME|-] NAME [NAME ...] [--ignore-errors] [--warning-errors]
```

* _GROUP\_NAME_ function group name; if omitted or -, it is resolved automatically via search; it cannot be omitted if more names are given
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors

## read

Download main source codes of the given function module.

```bash
sapcli functionmodule read [GROUP_NAME|-] Z_FUNCTION_MODULE
```

* _GROUP\_NAME_ function group name; if omitted or -, it is resolved automatically via search

## delete

Delete function module

```bash
sapcli functionmodule delete [GROUP_NAME|-] NAME [NAME ...] [--corrnr TRANSPORT]
```

* _GROUP\_NAME_ function group name; if omitted or -, it is resolved automatically via search; it cannot be omitted if more names are given

## whereused

Find objects that reference the given function module

```bash
sapcli functionmodule whereused [GROUP_NAME|-] Z_FUNCTION_MODULE
```

* _GROUP\_NAME_ function group name; if omitted or -, it is resolved automatically via search

## properties

Print [properties](properties.md) of the given function module including the name
of its function group, its processing type, and its RFC attributes

```bash
sapcli functionmodule properties [GROUP_NAME|-] Z_FUNCTION_MODULE
```

* _GROUP\_NAME_ function group name; if omitted or -, it is resolved automatically via search

The properties specific for function modules are printed as returned by ADT:

* _Processing Type_ - e.g. `normal` or `rfc` (remote-enabled)
* _RFC Scope_ - who can call the function module remotely:
  * `notClassified` - unrestricted scope
  * `fromSameClientAndUser` - from the same system, client, and user
  * `fromSameSystem` - from the same system
  * `fromAnySystem` - from any system
* _RFC Interface Contract_ - `any` or `fastSerializationRequired`

_RFC Scope_ and _RFC Interface Contract_ are printed only for remote-enabled function modules.

## describe

Print parameters and exceptions of the given function module - see
[describe](describe.md). The function group is not needed.

```bash
sapcli functionmodule describe Z_FUNCTION_MODULE [--resolve-types] [-o human|json]
```

## find

Find function modules by name - see [abap find](abap.md#find), which searches for objects of all types

ADT does not provide descriptions of function modules, hence they are not printed.

The function group is neither needed nor accepted.

```bash
sapcli functionmodule find [--max-results MAX_RESULTS] PATTERN
```

## edit

Fetch the source code of the given function module, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli functionmodule edit [GROUP_NAME|-] Z_FUNCTION_MODULE [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _GROUP\_NAME_ function group name; if omitted or -, it is resolved automatically via search
* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.
