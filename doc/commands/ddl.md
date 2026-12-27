# DataDefinition (CDS)

1. [read](#read)
2. [activate](#activate)
3. [delete](#delete)
4. [whereused](#whereused)
5. [properties](#properties)
6. [find](#find)
7. [apistate list](#apistate-list)
8. [apistate set](#apistate-set)
9. [create](#create)
10. [write](#write)
11. [edit](#edit)

## activate

Activates the given CDS views in the given order

```bash
sapcli ddl activate ZCDS1 ZCDS2 ZCDS3 ...
```

## read

Download main source codes of the given public CDS view

```bash
sapcli ddl read ZCDS1
```

## delete

Delete CDS view

```bash
sapcli ddl delete NAME [NAME ...] [--corrnr TRANSPORT]
```

## whereused

Find objects that reference the given CDS view

```bash
sapcli ddl whereused ZCDS1
```

## properties

Print [properties](properties.md) of the given object

```bash
sapcli ddl properties ZCDS1
```

## find

Find CDS views by name - see [abap find](abap.md#find), which searches for objects of all types

```bash
sapcli ddl find [--max-results MAX_RESULTS] PATTERN
```

## apistate list

List API release states for the given CDS view. Displays the release state,
description, and authorization default value for each contract level (C0-C4).

```bash
sapcli ddl apistate list ZCDS1
```

Sample output:

```
Extended (Contract C0): not set
Use System-Internally (Contract C1):
  Release State: Released
  Local Comment: 
  Use in Cloud Development: No
  Use in Key User Apps: Yes
  Authorization Default Value: disabled
Use as Remote API (Contract C2): not set
Contract C3: not set
Contract C4: not set
```

## apistate set

Set API release state for a specific contract level. The command validates the
change with the server before applying it. If validation returns warnings, the
user is prompted for confirmation unless `--force` is specified.
If the standard input is not a terminal, the command does not prompt and aborts,
so `--force` is necessary to proceed in scripts.

```bash
sapcli ddl apistate set CONTRACT NAME [--state STATE] [--comment COMMENT] [--cloud-dev YES|NO] [--key-user-apps YES|NO] [--auth-values YES|NO] [--corrnr TRANSPORT] [--force]
```

- **CONTRACT** - contract level: c0, c1, c2, c3, c4
- **NAME** - CDS view name
- **--state** - release state value (e.g. RELEASED, DEPRECATED, NOT_RELEASED)
- **--comment** - free-text comment
- **--cloud-dev** - use in Cloud Development: Yes or No
- **--key-user-apps** - use in Key User Apps: Yes or No
- **--auth-values** - authorization Default Value: Yes or No
- **--corrnr** - transport request number
- **--force** - skip confirmation on validation warnings

## create

Creates a CDS view of the given name with the given description in the given
package.

```bash
sapcli ddl create ZCDS1 "CDS view description" '$PACKAGE' [--corrnr TRANSPORT]
```

* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed

## write

Changes the source code of the given CDS view without activation

```bash
sapcli ddl write [OBJECT_NAME|-] [FILE_PATH+|-] [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check|--no-check]
```

* _OBJECT\_NAME_ either CDS view name or - when it should be deduced from FILE\_PATH
* _FILE\_PATH_ if OBJECT\_NAME is not -, single file path or - for reading _stdin_; otherwise space separated list of file paths
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed
* _--activate_ activate after finishing the write operation
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run the ADT `abapCheckRun` before the source is written and abort with readable findings on errors (off by default)
* _--no-check_ skip the ADT `abapCheckRun` even when `SAPCLI_CHECK_BEFORE_SAVE=true` enables it globally

Failed writes (with or without the flag) are always re-run through `abapCheckRun` so the user gets a readable diagnostic instead of the cryptic ADT save error. Set `SAPCLI_CHECK_BEFORE_SAVE=true` once to make every `write`/`checkin` invocation run the check up front - this is the agentic-workflow opt-in.

## edit

Fetch the source code of the given CDS view, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli ddl edit ZCDS1 [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.
