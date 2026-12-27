# Service Definition (SRVD)

CRUD commands for the ABAP RAP **Service Definition** object (`SRVD/SRV`).
The source body is plain CDS service definition syntax
(`define service ... { expose ... }`).

1. [create](#create)
2. [read](#read)
3. [write](#write)
4. [activate](#activate)
5. [delete](#delete)
6. [whereused](#whereused)
7. [properties](#properties)
8. [find](#find)
9. [edit](#edit)
10. [apistate list](#apistate-list)
11. [apistate set](#apistate-set)

## create

Creates a new (inactive) Service Definition in the given package.

```bash
sapcli srvd create NAME DESCRIPTION PACKAGE [--type {definition,extension}] [--corrnr TRANSPORT]
```

- **--type** - source type of the Service Definition (default: `definition`):
  - **definition** - a regular Service Definition
  - **extension** - a Service Definition extension

## read

Download the source of the given Service Definition.

```bash
sapcli srvd read NAME
```

## write

Upload source code into an existing Service Definition. The name argument
can be either an explicit object name, or `-` to deduce the name from the
file name (in which case multiple file paths are allowed).

```bash
sapcli srvd write NAME FILEPATH [-a] [--ignore-errors] [--warning-errors] [--check|--no-check] [--corrnr TRANSPORT]
sapcli srvd write -    FILEPATH [FILEPATH ...] [-a] [--ignore-errors] [--warning-errors] [--check|--no-check] [--corrnr TRANSPORT]
```

Pass `-` as the file name to read source from standard input.

- **-a, --activate** - activate after write.
- **--ignore-errors** - do not stop activation on errors.
- **--warning-errors** - treat activation warnings as errors.
- **--check / --no-check** - run abapCheckRun before write
  (overrides `SAPCLI_CHECK_BEFORE_SAVE`).

## activate

Activates the given Service Definitions in the listed order.

```bash
sapcli srvd activate NAME [NAME ...] [--ignore-errors] [--warning-errors]
```

- **--ignore-errors** - do not stop activation on errors.
- **--warning-errors** - treat activation warnings as errors.

## delete

Deletes the given Service Definitions.

```bash
sapcli srvd delete NAME [NAME ...] [--corrnr TRANSPORT]
```

## whereused

Find objects that reference the given Service Definition.

```bash
sapcli srvd whereused NAME
```

## properties

Print [properties](properties.md) of the given object

```bash
sapcli srvd properties NAME
```

## find

Find Service Definitions by name - see [abap find](abap.md#find), which searches for objects of all types

```bash
sapcli srvd find [--max-results MAX_RESULTS] PATTERN
```

## edit

Fetch the source code of the given Service Definition, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli srvd edit NAME [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.

## apistate list

List API release states of the given Service Definition for each contract level
(C0-C4). See [ddl apistate list](ddl.md#apistate-list) for a sample output.

```bash
sapcli srvd apistate list NAME
```

## apistate set

Set API release state for a specific contract level. The command validates the
change with the server before applying it. If validation returns warnings, the
user is prompted for confirmation unless `--force` is specified.
If the standard input is not a terminal, the command does not prompt and aborts,
so `--force` is necessary to proceed in scripts.

```bash
sapcli srvd apistate set CONTRACT NAME [--state STATE] [--comment COMMENT] [--cloud-dev YES|NO] [--key-user-apps YES|NO] [--auth-values YES|NO] [--corrnr TRANSPORT] [--force]
```

The parameters are described in [ddl apistate set](ddl.md#apistate-set).
