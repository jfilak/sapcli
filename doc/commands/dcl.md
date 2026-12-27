# AccessControl (DCL)

1. [create](#create)
2. [read](#read)
3. [write](#write)
4. [activate](#activate)
5. [delete](#delete)
6. [whereused](#whereused)
7. [properties](#properties)
8. [find](#find)
9. [edit](#edit)

## create

Creates a CDS access control (DCL) of the given name with the given
description in the given package.

```bash
sapcli dcl create ZMYACL "Access control description" '$PACKAGE'
```

## read

Download source code of the given access control.

```bash
sapcli dcl read ZMYACL
```

## write

Change source code of an access control without activation.

```
sapcli dcl write [OBJECT_NAME|-] [FILE_PATH+|-] [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors]
```

* _OBJECT\_NAME_ either access control name or - when it should be deduced from FILE\_PATH
* _FILE\_PATH_ if OBJECT\_NAME is not -, single file path or - for reading _stdin_; otherwise space separated list of file paths
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed
* _--activate_ activate after finishing the write operation
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors

### Examples

Write from a file:

```bash
sapcli dcl write ZMYACL zmyacl.dcls
```

Write from stdin:

```bash
cat zmyacl.dcls | sapcli dcl write ZMYACL -
```

Write and activate:

```bash
sapcli dcl write ZMYACL zmyacl.dcls --activate
```

Write multiple files (object name deduced from filename):

```bash
sapcli dcl write - zmyacl.dcls zmyacl2.dcls zmyacl3.dcls
```

## activate

Activates the given access controls in the given order.

```bash
sapcli dcl activate [--ignore-errors] [--warning-errors] NAME NAME ...
```

* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors

### Examples

Activate single object:

```bash
sapcli dcl activate ZMYACL
```

Activate multiple objects:

```bash
sapcli dcl activate ZMYACL ZMYACL2 ZMYACL3
```

## delete

Delete access control

```bash
sapcli dcl delete NAME [NAME ...] [--corrnr TRANSPORT]
```

## whereused

Find objects that reference the given access control

```bash
sapcli dcl whereused ZMYACL
```

## properties

Print [properties](properties.md) of the given object

```bash
sapcli dcl properties ZMYACL
```

## find

Find CDS access controls by name - see [abap find](abap.md#find), which searches for objects of all types

```bash
sapcli dcl find [--max-results MAX_RESULTS] PATTERN
```

## edit

Fetch the source code of the given access control, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli dcl edit ZMYACL [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.
