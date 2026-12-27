# Interfaces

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

Creates a public interface of the given name with the given
description in the given package.

```bash
sapcli interface create ZIF_GREETER "Interface description" '$PACKAGE'
```

## write

Changes source code of the given interfaces without activation

```bash
sapcli interface write [OBJECT_NAME|-] [FILE_PATH+|-] [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check|--no-check]
```

* _OBJECT\_NAME_ either interface name or - when it should be deduced from FILE\_PATH
* _FILE\_PATH_ if OBJECT\_NAME is not -, single file path or - for reading _stdin_; otherwise space separated list of file paths
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed
* _--activate_ activate after finishing the write operation
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run the ADT `abapCheckRun` before the source is written and abort with readable findings on errors (off by default)
* _--no-check_ skip the ADT `abapCheckRun` even when `SAPCLI_CHECK_BEFORE_SAVE=true` enables it globally

Failed writes (with or without the flag) are always re-run through `abapCheckRun` so the user gets a readable diagnostic instead of the cryptic ADT save error. Set `SAPCLI_CHECK_BEFORE_SAVE=true` once to make every `write`/`checkin` invocation run the check up front - this is the agentic-workflow opt-in.

## activate

Activates the given interface

```bash
sapcli interface activate [--ignore-errors] [--warning-errors] NAME NAME ...
```

* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors

## read

Download main source codes of the given public interface

```bash
sapcli interface read ZIF_GREETER
```

## delete

Delete interface

```bash
sapcli interface delete NAME [NAME ...] [--corrnr TRANSPORT]
```

## whereused

Find objects that reference the given interface

```bash
sapcli interface whereused ZIF_GREETER
```

## properties

Print [properties](properties.md) of the given object

```bash
sapcli interface properties ZIF_GREETER
```

## describe

Print components of the given interface or parameters and exceptions of its
methods - see [describe](describe.md)

```bash
sapcli interface describe ZIF_GREETER [METHOD ...] [--resolve-types] [-o human|json]
```

## find

Find interfaces by name - see [abap find](abap.md#find), which searches for objects of all types

```bash
sapcli interface find [--max-results MAX_RESULTS] PATTERN
```

## edit

Fetch the source code of the given interface, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli interface edit ZIF_GREETER [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.
