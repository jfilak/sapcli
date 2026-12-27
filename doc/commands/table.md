# Table

1. [create](#create)
2. [write](#write)
3. [activate](#activate)
4. [read](#read)
5. [delete](#delete)
6. [whereused](#whereused)
7. [properties](#properties)
8. [describe](#describe)
9. [find](#find)
10. [edit](#edit)

## create

Create ABAP DDIC transparent table.

```bash
sapcli table create [--corrnr TRANSPORT] "TABLE_NAME" "Description" "PACKAGE_NAME"
```

* _--corrnr TRANSPORT_ specifies CTS Transport Request Number **(optional)**

## write

Change the definition of ABAP DDIC transparent table.

```bash
sapcli table write [TABLE_NAME|-] [FILE_PATH+|-] [--corrnr TRANSPORT] [-a|--activate] [--ignore-errors] [--warning-errors] [--check|--no-check]
```

* _TABLE\_NAME_ specifying the name of the table or `-` to deduce it from the file name specified by FILE\_PATH
* _FILE\_PATH_ if TABLE\_NAME is not `-`, single file path or `-` for reading _stdin_; otherwise space separated list of file paths
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number **(optional)**
* _--ignore-errors_ continue activating objects ignoring errors **(optional)**
* _--warning-errors_ treat activation warnings as errors **(optional)**
* _--check_ run the ADT `abapCheckRun` before the source is written and abort with readable findings on errors **(optional, off by default)**
* _--no-check_ skip the ADT `abapCheckRun` even when `SAPCLI_CHECK_BEFORE_SAVE=true` enables it globally **(optional)**

Failed writes (with or without the flag) are always re-run through `abapCheckRun` so the user gets a readable diagnostic instead of the cryptic ADT save error. Set `SAPCLI_CHECK_BEFORE_SAVE=true` once to make every `write`/`checkin` invocation run the check up front - this is the agentic-workflow opt-in.

## activate

Activate ABAP DDIC transparent table.

```bash
sapcli table activate [--ignore-errors] [--warning-errors] TABLE_NAME ...
```

* _--ignore-errors_ continue activating objects ignoring errors **(optional)**
* _--warning-errors_ treat activation warnings as errors **(optional)**

## read

Get the definition of ABAP DDIC transparent table.

```bash
sapcli table read TABLE_NAME
```

## delete

Delete table

```bash
sapcli table delete NAME [NAME ...] [--corrnr TRANSPORT]
```

## whereused

Find objects that reference the given table

```bash
sapcli table whereused TABLE_NAME
```

## properties

Print [properties](properties.md) of the given object

```bash
sapcli table properties TABLE_NAME
```

## describe

Print fields of the given table - see [describe](describe.md)

```bash
sapcli table describe NAME [-o human|json]
```

## find

Find transparent tables by name - see [abap find](abap.md#find), which searches for objects of all types

ADT does not provide descriptions of tables, hence they are not printed.

```bash
sapcli table find [--max-results MAX_RESULTS] PATTERN
```

## edit

Fetch the source code of the given table, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli table edit TABLE_NAME [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.
