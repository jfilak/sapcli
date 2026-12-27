# Includes

1. [create](#create)
2. [write](#write)
3. [activate](#activate)
4. [read](#read)
5. [delete](#delete)
6. [whereused](#whereused)
7. [properties](#properties)
8. [find](#find)
9. [attributes](#attributes)
10. [edit](#edit)

## create

Create executable program

```bash
sapcli include create "ZHELLOWORLD_INC" "Just a description" '$TMP'
```

## write

Change code of an executable program without activation.

```
sapcli include write [OBJECT_NAME|-] [FILE_PATH+|-] [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check|--no-check]
```

* _OBJECT\_NAME_ either include name or - when it should be deduced from FILE\_PATH
* _FILE\_PATH_ if OBJECT\_NAME is not -, single file path or - for reading _stdin_; otherwise space separated list of file paths
* _--corrnr TRANSPORT_ specifies CTS Transport Request Number if needed
* _--activate_ activate after finishing the write operation
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run the ADT `abapCheckRun` before the source is written and abort with readable findings on errors (off by default)
* _--no-check_ skip the ADT `abapCheckRun` even when `SAPCLI_CHECK_BEFORE_SAVE=true` enables it globally

Failed writes (with or without the flag) are always re-run through `abapCheckRun` so the user gets a readable diagnostic instead of the cryptic ADT save error. Set `SAPCLI_CHECK_BEFORE_SAVE=true` once to make every `write`/`checkin` invocation run the check up front - this is the agentic-workflow opt-in.

## activate

Activate an executable program.

```bash
sapcli include activate [--ignore-errors] [--warning-errors] [--master ZHELLOWORLD] NAME NAME ...
```

* _--master PROGRAM_ sets the master program for include activation
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors

## read

Download source codes

```bash
sapcli include read ZHELLOWORLD_INC
```

## delete

Delete include

```bash
sapcli include delete NAME [NAME ...] [--corrnr TRANSPORT]
```

## whereused

Find objects that reference the given include

```bash
sapcli include whereused ZHELLOWORLD_INC
```

## properties

Print [properties](properties.md) of the given object

```bash
sapcli include properties ZHELLOWORLD_INC
```

## find

Find program includes by name - see [abap find](abap.md#find), which searches for objects of all types

ADT does not provide descriptions of includes, hence they are not printed.

Includes of function groups are not found. Use [abap find](abap.md#find) to search for them.

```bash
sapcli include find [--max-results MAX_RESULTS] PATTERN
```

## attributes

Prints out some attributes of the given include

```bash
sapcli include attributes ZHELLOWORLD_INC
```

Supported attributes:
* Name
* Description
* Responsible
* Package
* Main - name and type of the main program

## edit

Fetch the source code of the given include, open it in the
user's editor, and write it back if it was modified.

```bash
sapcli include edit ZHELLOWORLD_INC [--corrnr TRANSPORT] [--activate] [--ignore-errors] [--warning-errors] [--check] [--no-check]
```

* _--corrnr TRANSPORT_ specifies the CTS Transport Request Number if needed
* _--activate_ activate after the modified source code is written; nothing is activated if there are no changes - use the command `activate` in that case
* _--ignore-errors_ continue activating objects ignoring errors
* _--warning-errors_ treat activation warnings as errors
* _--check_ run abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)
* _--no-check_ skip abapCheckRun before writing source code (overrides SAPCLI\_CHECK\_BEFORE\_SAVE)

The editor is taken from the environment variables `SAPCLI_EDITOR`, `EDITOR`, or
`VISUAL` and the default is `vi`. Use the commands `read` and `write` in scripts.
