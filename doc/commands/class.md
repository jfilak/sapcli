# Class

1. [create](#create-1)
2. [write](#write-1)
3. [activate](#activate-1)
4. [read](#read-1)
5. [delete](#delete)
6. [whereused](#whereused)
7. [properties](#properties)
8. [describe](#describe)
9. [find](#find)
10. [attributes](#attributes)
11. [execute](#execute)
12. [edit](#edit)

## create

Creates a public final global class of the given name with the given
description in the given package.

```bash
sapcli class create ZCL_HELLOWORLD "Class description" '$PACKAGE'
```

## write

Changes main source code of the given class without activation

```
sapcli class write [OBJECT_NAME|-] [FILE_PATH+|-] [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check|--no-check]
```

* _OBJECT\_NAME_ either class name or - when it should be deduced from FILE\_PATH
* _FILE\_PATH_ if OBJECT\_NAME is not -, single file path or - for reading _stdin_; otherwise space separated list of file paths
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed
* _--activate_ activate after finishing the write operation
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run the ADT `abapCheckRun` before the source is written and abort with readable findings on errors (off by default)
* _--no-check_ skip the ADT `abapCheckRun` even when `SAPCLI_CHECK_BEFORE_SAVE=true` enables it globally

Failed writes (with or without the flag) are always re-run through `abapCheckRun` so the user gets a readable diagnostic instead of the cryptic ADT save error. Set `SAPCLI_CHECK_BEFORE_SAVE=true` once to make every `write`/`checkin` invocation run the check up front - this is the agentic-workflow opt-in.

Changes definitions source code of the given class without activation

```bash
sapcli class write "ZCL_HELLOWORLD" --type definitions zcl_helloworld.definitions.abap
```

Changes implementations source code of the given class without activation

```bash
sapcli class write "ZCL_HELLOWORLD" --type implementations zcl_helloworld.implementations.abap
```

Changes macros source code of the given class without activation

```bash
sapcli class write "ZCL_HELLOWORLD" --type macros zcl_helloworld.macros.abap
```

ADT writes only an existing macros include. Classes created by ADT or SE24 have
it, but old form-based classes may not, and ADT cannot create it.

Changes test classes source code of the given class without activation

```bash
sapcli class write "ZCL_HELLOWORLD" --type testclasses zcl_helloworld.testclasses.abap
```

Replaces text symbols (the class text pool) of the given class without
activation - see [Text elements](#text-elements) for the file format

```bash
sapcli class write "ZCL_HELLOWORLD" --type textelements zcl_helloworld.textelements.txt
```

The options _--check_ and _--no-check_ have no effect for text elements because
`abapCheckRun` checks only ABAP source code.

## activate

Activates the given class.

```
sapcli class activate [--ignore-errors] [--warning-errors] NAME NAME ...
```

## read

Download main source codes of the given public class

```bash
sapcli class read ZCL_HELLOWORLD
```

Downloads definitions source codes of the given public class

```bash
sapcli class read ZCL_HELLOWORLD --type definitions
```

Downloads implementations source codes of the given public class

```bash
sapcli class read ZCL_HELLOWORLD --type implementations
```

Downloads macros source codes of the given public class

```bash
sapcli class read ZCL_HELLOWORLD --type macros
```

Downloads test classes source codes of the given public class

```bash
sapcli class read ZCL_HELLOWORLD --type testclasses
```

Downloads text symbols (the class text pool) of the given public class in the
logon language

```bash
sapcli class read ZCL_HELLOWORLD --type textelements
```

### Text elements

Text symbols are what ABAP code references as `TEXT-001` or `'literal'(001)`.
The command `write --type textelements` replaces the whole text pool of the
class, so symbols missing in the file are removed. Text symbols are
language dependent and sapcli reads and writes them in the logon language.

The file is line based and every symbol is defined by two lines:
the line `@MaxLength:<n>` with the maximum length of the text,
followed by the line `<ID>=<text>`. Empty lines are ignored and the text
can contain the character `=`.

```
@MaxLength:20
001=Hello, world!
@MaxLength:25
002=Second symbol
```

The written text symbols are inactive until they are activated:

* `write --type textelements --activate` activates only the text elements and
  leaves inactive class source code untouched
* `sapcli class activate` activates the inactive class source code together with
  the inactive text elements; if the source code activation fails, the text
  elements remain inactive too

Use
`read --type textelements` to get a file in the right format to start
with:

```bash
sapcli class read ZCL_HELLOWORLD --type textelements > zcl_helloworld.textelements.txt
# edit the file
sapcli class write ZCL_HELLOWORLD --type textelements zcl_helloworld.textelements.txt --activate
```

## delete

Delete class

```bash
sapcli class delete NAME [NAME ...] [--corrnr TRANSPORT]
```

## whereused

Find objects that reference the given class

```bash
sapcli class whereused ZCL_HELLOWORLD
```

## properties

Print [properties](properties.md) of the given object

```bash
sapcli class properties ZCL_HELLOWORLD
```

## describe

Print public components of the given class or parameters and exceptions of its
methods - see [describe](describe.md)

```bash
sapcli class describe ZCL_HELLOWORLD [METHOD ...] [--resolve-types] [-o human|json]
```

## find

Find classes by name - see [abap find](abap.md#find), which searches for objects of all types

```bash
sapcli class find [--max-results MAX_RESULTS] PATTERN
```

## attributes

Prints out some attributes of the given class

```bash
sapcli class attributes ZCL_HELLOWORLD
```

Supported attributes:
* Name
* Description
* Responsible
* Package

## execute

Executes the class if it implements the `if_oo_adt_classrun~main` method and prints the raw output

```bash
sapcli class execute ZCL_HELLOWORLD
```

## edit

Fetch the source code of the given class, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli class edit ZCL_HELLOWORLD [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.
