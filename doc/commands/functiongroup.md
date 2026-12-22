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
	- [Function Group Include](#function-group-include)
		- [create](#create-1)
		- [write](#write-1)
		- [activate](#activate-1)
		- [read group](#read-group-1)
		- [properties](#properties-1)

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
