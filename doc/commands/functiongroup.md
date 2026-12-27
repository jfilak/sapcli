# Function Group

- [Function Group](#function-group)
	- [list](#list)
	- [create](#create)
	- [write](#write)
	- [activate](#activate)
	- [read group](#read-group)
	- [delete](#delete)
	- [whereused](#whereused)
	- [properties](#properties)
	- [find](#find)
	- [edit](#edit)
	- [Function Group Include](#function-group-include)
		- [create](#create-1)
		- [write](#write-1)
		- [activate](#activate-1)
		- [read group](#read-group-1)
		- [properties](#properties-1)
		- [delete](#delete-1)
		- [whereused](#whereused-1)
		- [edit](#edit-1)

## list

List objects of the given function group: function modules, includes, text
elements, screens, GUI statuses, etc.

```bash
sapcli functiongroup list NAME [-l|--long]
```

**Parameters**:
- `-l, --long`: Print details (type, name, description) in column-aligned format. **(optional)**

Symbols defined inside of source codes (global variables, types, macros, forms,
etc.) are not listed.

## create

Creates a function group of the given name with the given description in the
given package.

```bash
sapcli functiongroup create ZFG_PARENT "Class description" '$PACKAGE'
```

## write

Changes main source code of the given function group.

```
sapcli functiongroup write [FUNCTION_GROUP_NAME|-] [FILE_PATH+|-] [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check|--no-check]
```

* _FUNCITON\_GROUP\_NAME_ either function group name or - when it should be deduced from FILE\_PATH
* _FILE\_PATH_ if FUNCTION\_GROUP\_NAME is not -, a single file path or - for reading _stdin_; otherwise space separated list of file paths
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed
* _--activate_ activate after finishing the write operation
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run the ADT `abapCheckRun` before the source is written and abort with readable findings on errors (off by default)
* _--no-check_ skip the ADT `abapCheckRun` even when `SAPCLI_CHECK_BEFORE_SAVE=true` enables it globally

Failed writes (with or without the flag) are always re-run through `abapCheckRun` so the user gets a readable diagnostic instead of the cryptic ADT save error. Set `SAPCLI_CHECK_BEFORE_SAVE=true` once to make every `write`/`checkin` invocation run the check up front - this is the agentic-workflow opt-in.

## activate

Activates the given function group.

```bash
sapcli functiongroup activate ZFG_PARENT
```

## read group

Download main source codes of the given function group

```bash
sapcli functiongroup read ZFG_PARENT
```

## delete

Delete function group

```bash
sapcli functiongroup delete NAME [NAME ...] [--corrnr TRANSPORT]
```

## whereused

Find objects that reference the given function group

```bash
sapcli functiongroup whereused ZFG_PARENT
```

## properties

Print [properties](properties.md) of the given object

```bash
sapcli functiongroup properties ZFG_PARENT
```

## find

Find function groups by name - see [abap find](abap.md#find), which searches for objects of all types

```bash
sapcli functiongroup find [--max-results MAX_RESULTS] PATTERN
```

## edit

Fetch the source code of the given function group, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli functiongroup edit ZFG_PARENT [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.

## Function Group Include

### create

Creates a function group of the given name with the given description in the
given package.

```bash
sapcli functiongroup include create ZFG_PARENT ZFGI_HELLO_WORLD "Function Group Include description"
```

### write

Changes main source code of the given function group.

```
sapcli functiongroup include write [FUNCTION_GROUP_NAME] [FUNCTION_GROUP_INCLUDE_NAME] [FILE_PATH|-] [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check|--no-check]
```

* _FUNCITON\_GROUP\_NAME_ function group name
* _FUNCITON\_GROUP\_INCLUDE\_NAME_ function group include name
* _FILE\_PATH_ a single file path or - for reading _stdin_
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed
* _--activate_ activate after finishing the write operation
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run the ADT `abapCheckRun` before the source is written and abort with readable findings on errors (off by default)
* _--no-check_ skip the ADT `abapCheckRun` even when `SAPCLI_CHECK_BEFORE_SAVE=true` enables it globally

Failed writes (with or without the flag) are always re-run through `abapCheckRun` so the user gets a readable diagnostic instead of the cryptic ADT save error. Set `SAPCLI_CHECK_BEFORE_SAVE=true` once to make every `write`/`checkin` invocation run the check up front - this is the agentic-workflow opt-in.

### activate

Activates the given function group.

```bash
sapcli functiongroup include activate ZFG_PARENT ZFGI_HELLO_WORLD
```

### read group

Download main source codes of the given function group

```bash
sapcli functiongroup include read ZFG_PARENT ZFGI_HELLO_WORLD
```

### properties

Print [properties](properties.md) of the given object

```bash
sapcli functiongroup include properties ZFG_PARENT ZFGI_HELLO_WORLD
```

### delete

Delete function group include

```bash
sapcli --group ZFG_PARENT functiongroup include delete NAME [NAME ...] [--corrnr TRANSPORT]
```

The command does not have a parameter for the function group and it must be given by
the global option `--group` or the environment variable `SAP_GROUP`.

### whereused

Find objects that reference the given function group include

```bash
sapcli --group ZFG_PARENT functiongroup include whereused ZFGI_HELLO_WORLD
```

The command does not have a parameter for the function group and it must be given by
the global option `--group` or the environment variable `SAP_GROUP`.

### edit

Fetch the source code of the given function group include, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli --group ZFG_PARENT functiongroup include edit ZFGI_HELLO_WORLD [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.

The command does not have a parameter for the function group and it must be given by
the global option `--group` or the environment variable `SAP_GROUP`.
