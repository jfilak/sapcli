# ABAP

1. [find](#find)
2. [textsearch](#textsearch)
3. [run](#run)
4. [systeminfo](#systeminfo)
5. [feeds](#feeds)
6. [shortdumps](#shortdumps)

## find

Find ABAP objects of all types by name using ADT quick search. A trailing `*` wildcard is
appended automatically so that prefix matching works out of the box. To search in sources,
use the command [textsearch](#textsearch).

To search only for objects of a single type, use the command `find` of its command
group, e.g. [class find](class.md#find). It accepts the same parameters and prints the
same table, but without the column Description for programs, includes, tables, structures,
and function modules. The maximum number of results applies to all types together and other
types can push the objects you are looking for out of the results.

```bash
sapcli abap find [--max-results MAX_RESULTS] PATTERN
```

* _PATTERN_ object name pattern: `*` matches any text and `?` a single character
  (e.g. `"*FLIGHT*"`); do not forget to quote it in shell
* _--max-results MAX\_RESULTS_ maximum number of results to return (default: `51`)

### Find objects matching a prefix

```bash
sapcli abap find BAPIRET2_T
```

Example output:

```
Object type | Name        | Description
------------------------------------------------------
TTYP/DA     | BAPIRET2_T  | Return parameter table
TABL/DS     | BAPIRET2_T1 | Proxy Structure (generated)
```

### Find objects of a single type

```bash
sapcli class find "*FLIGHT*"
```

### Limit the number of results

```bash
sapcli abap find --max-results 10 Z_MY_OBJECT
```

## textsearch

Search for a text in ABAP sources, text elements, messages, CDS views, and other
sources. It is the function known as _ABAP Source Search_ in ADT for Eclipse.

The search uses a full-text index of the database which is not active by default. See
[Activate the full-text index](#activate-the-full-text-index).

```bash
sapcli abap textsearch [--package PACKAGE] [--type TYPE] [--name NAME] [--responsible USER]
                       [--max-results MAX_RESULTS] TEXT
```

* _TEXT_ the searched text; upper and lower case are not distinguished
  * only whole words are found: `typedescr` does not find `cl_abap_typedescr`,
    but `*typedescr` does; `*` matches any text and `?` a single character
  * most special characters (e.g. `.`, `,`, `(`, `/`) only separate words and a source
    must contain all the words, but not necessarily on the same line
  * to search for an exact phrase, enclose it in double quotes and protect them from
    the shell: `'"select single"'`
* _--package PACKAGE_ search only in this package and its subpackages
* _--type TYPE_ search only in objects of this type: `BDEF`, `CLAS`, `DCLS`, `DDLS`,
  `DDLX`, `FUGR`, `FUNC`, `INTF`, `MSAG`, `PROG`, `SRVD`, `XSLT`, ...
* _--name NAME_ search only in the object of this name; wildcards are not supported
* _--responsible USER_ search only in objects this user is responsible for
* _--max-results MAX\_RESULTS_ maximum number of sources with the text (default: `50`);
  every method of a class counts as one source and one source can have several lines

All the filters are repeatable; objects matching at least one value of every used filter
are searched.

Every line with the text is printed as `NAME:LINE: TEXT`. The name is followed by the part
of the object if it is not the main source. Places without lines (e.g. messages) are
printed as their ADT path. White space of the source lines is condensed.

If there are more results than requested, a note is printed to the standard error output.
The line `<more matches exist>` means that the object contains more matches than ADT
returned.

Lines found in CDS views can be out of the source printed by the command `ddl read`
because the index also contains the metadata comment which ADT hides.

### Search in a package

```bash
sapcli abap textsearch victorious --package '$AWESOME_SAPCLI'
```

Example output:

```
ZCL_FABULOUS_JAKUB/includes/testclasses:12: assert_true( victorious ).
ZCL_FABULOUS_JAKUB:46: out->write( victorious ).
messageclass/zawesome_sapcli/messages/006: Jakub is victorious
```

### Search for a phrase in classes and programs

```bash
sapcli abap textsearch '"select single"' --type CLAS --type PROG
```

### Activate the full-text index

The error _The system cannot search in ABAP sources because the full-text index is not
active_ means that an administrator must activate the index first. It needs to be done
once in every system.

**Before you start:**

* The database must be SAP HANA (or IBM Db2 LUW).
* The index takes several GB of HANA memory; have at least 10 GB free. The table
  `REPOSRC` can grow considerably.
* Building the index takes from minutes to several hours. Writing ABAP objects can be
  blocked for several minutes at the beginning, so do not start it during working hours.
* The authorization object `S_SWITCH` with the activity `07` is needed.
* Read the SAP Note 1918229, and the SAP Notes 2263866 and 3599485 about the known problems.

**1. Activate the index.** The way depends on the release. Look for the report first:

```bash
sapcli program find SRIS_CODE_SEARCH
```

* If the report `SRIS_CODE_SEARCH` exists, run it in the transaction `SE38` and click
  _Activate_. Ignore the reports `SRIS_CODE_SEARCH_PREPARATION` and
  `SRIS_CODE_SEARCH_DEACTIVATION`.
* Otherwise, switch on the business function `SRIS_SOURCE_SEARCH`:
  1. run the transaction `SFW5`
  2. open _ENTERPRISE\_BUSINESS\_FUNCTIONS_ and find `SRIS_SOURCE_SEARCH`
  3. tick the checkbox in the column _Planned Status_
  4. press _Check_ and make sure that no other business function is going to be changed
  5. press _Activate Changes_

**2. Wait for the background job.** Its name starts with `SFW_ACTIVATE` if you used
`SFW5`; see the transaction `SM37`.

**3. Wait for the index.** The database fills it in the background after the job
finishes. The search already works at that time, but **it silently finds only what has
been indexed so far**. The status is printed by the report `SRIS_CODE_SEARCH` or, on the
releases with the business function, by the report `SRIS_CODE_SEARCH_PREPARATION`. On the
latter releases, you can also save this script as `progress.abap`:

```abap
DATA: BEGIN OF queue, table_name TYPE string, remaining TYPE i, total TYPE i, END OF queue.

DATA(result) = cl_sql_connection=>get_connection( )->create_statement( )->execute_query(
  `SELECT TABLE_NAME, QUEUE_DOCUMENT_COUNT, TOTAL_DOCUMENT_COUNT FROM SYS.M_FULLTEXT_QUEUES ` &&
  `WHERE SCHEMA_NAME = CURRENT_SCHEMA AND TABLE_NAME IN ('REPOSRC', 'REPOTEXT', 'T100', 'DDDDLSRC')` ).
result->set_param_struct( REF #( queue ) ).
WHILE result->next( ) > 0.
  out->write( |{ queue-table_name }: { queue-remaining } of { queue-total } remaining| ).
ENDWHILE.
```

and repeat this command until nothing remains:

```bash
sapcli abap run progress.abap
```

**4. Try it:**

```bash
sapcli abap textsearch cl_abap_typedescr --max-results 5
```

To deactivate the index on the releases with the business function, run the report
`SRIS_CODE_SEARCH_DEACTIVATION`.

#### Activate the index without SAP GUI

The business function can be also switched on by the following script, which does the same
as the transaction `SFW5`. It was tried on SAP_BASIS 816. Use it in sandbox systems only.

```abap
DATA errors TYPE swbme_error_tab.
DATA(settings) = cl_sfw_factory=>get_system_settings( ).
DATA(bfunc) = CONV sfw_bfunction( 'SRIS_SOURCE_SEARCH' ).
IF settings->is_bfunc_switched_on( bfunc ) = abap_true.
  out->write( |{ bfunc } is already switched on| ).
  RETURN.
ENDIF.
TRY.
    settings->lock( ).
  CATCH cx_sfw_message INTO DATA(lock_error).
    out->write( |The settings cannot be locked, close SFW5: { lock_error->get_text( ) }| ).
    RETURN.
ENDTRY.
TRY.
    settings->switch_bfunc( bfunc = bfunc on = abap_true ).
    DATA(checklist) = settings->check( ).
    IF checklist IS BOUND.
      checklist->get_error_messages( IMPORTING p_error_tab = errors ).
    ENDIF.
    DELETE errors WHERE mtype = 'W'.
    IF errors IS INITIAL.
      settings->activate( synchronously = abap_false ).
      out->write( |Activation of { bfunc } was scheduled, see the job SFW_ACTIVATE_SF0* in SM37| ).
    ELSE.
      settings->revert_to_current_bf_states( ).
      out->write( |Check errors exist, run SFW5 and press Check| ).
    ENDIF.
  CATCH cx_sfw_message INTO DATA(failure).
    settings->revert_to_current_bf_states( ).
    out->write( |Failed: { failure->get_text( ) }| ).
ENDTRY.
settings->unlock( ).
```

```bash
sapcli abap run activate.abap
```

## run

Executes ABAP code from a file or stdin by creating a temporary class that implements
`if_oo_adt_classrun`, running it, and unconditionally deleting it afterwards.

Find more about the options you have when writing your ABAP snippet at:
[help.sap.com/adt-class-execution](https://help.sap.com/docs/btp/sap-business-technology-platform/adt-class-execution)

```bash
sapcli abap run [--prefix PREFIX] [--package PACKAGE] [-D NAME=VALUE] SOURCE
```

* _SOURCE_ path to a file containing ABAP statements, or `-` to read from _stdin_
* _--prefix PREFIX_ class name prefix (default: `zcl_sapcli_run`)
* _--package PACKAGE_ package for the temporary class (default: `$tmp`)
* _-D NAME=VALUE, --define NAME=VALUE_ replace `{{NAME}}` tokens in the source
  with `VALUE` (repeatable; case sensitive; the last definition of the same
  name wins)

The temporary class name follows the pattern `<prefix>_<username>_<random>` and is
exactly 30 characters long.

Before the source is written, the ADT `abapCheckRun` reporter is run on the
generated class so that obvious syntax errors are reported to the user with a
human-readable location instead of the cryptic ADT save error. The check can
be disabled globally via the environment variable
`SAPCLI_CHECK_BEFORE_SAVE=false`. There is no per-invocation flag here on
purpose - `abap run` is internal orchestration; if the check itself misfires
the global env-var is the right knob.

### Preprocessor

The source is treated as a template: every `{{NAME}}` token is replaced with
the value given via `--define NAME=VALUE` before the code is sent to the
system. Whitespace inside the braces is allowed (`{{ NAME }}`), the token must
not span lines, and names follow the C identifier grammar
(`[A-Za-z_][A-Za-z0-9_]*`, ASCII only). The value may contain `=` - only the
first `=` separates the name from the value. Values are inserted literally;
they are not re-scanned for tokens. Substitution happens everywhere in the
source, including character literals and comments.

The preprocessor fails with an error instead of sending questionable code to
the system when the source contains:

* a token without a matching `--define` (a forgotten substitution),
* anything but a plain name between `{{` and `}}` - the content is reserved
  for future template features (e.g. Jinja2 style filters),
* the Jinja2 delimiters `{%` or `{#` anywhere in the code - reserved for
  future template statements and comments.

Because the reservation errors are based on the raw text, ABAP code with a
literal `{{`, `{%` or `{#` inside a character literal or a comment is
rejected too; there is no escape syntax yet.

### Run ABAP from a file

```bash
sapcli abap run my_script.abap
```

### Run ABAP from stdin

```bash
echo -n "out->write( 'Hello World!' )." | sapcli abap run -
```

### Use a custom prefix and package

```bash
sapcli abap run --prefix zcl_myrun --package '$mypackage' my_script.abap
```

### Substitute values in the source

```bash
echo -n "out->write( '{{GREETING}}, {{WHO}}!' )." | sapcli abap run --define GREETING=Hello --define WHO=World -
```

## systeminfo

Prints system information (system ID, client, user, database, operating system,
application server, ...) gathered from ADT.

```bash
sapcli abap systeminfo [--key KEY]
```

* _--key KEY_ print only the value of the given entry instead of the whole list

### Print all system information

```bash
sapcli abap systeminfo
```

### Print a single value

```bash
sapcli abap systeminfo --key OSName
```

## feeds

Work with the ADT feeds (ATOM feeds published by the system, e.g. runtime
dumps or the system log).

### list

Lists the feeds available on the system.

```bash
sapcli abap feeds list
```

Example output:

```
Title               | Id
--------------------|---------------------------
ABAP Runtime Errors | /sap/bc/adt/runtime/dumps
System Log          | /sap/bc/adt/runtime/syslog
```

### read

Reads a single feed identified by its URL (the `Id` value shown by
`feeds list`) and prints its entries as a table.

```bash
sapcli abap feeds read FEED_URL
```

* _FEED\_URL_ the ADT feed URL (e.g. `/sap/bc/adt/runtime/syslog`)

```bash
sapcli abap feeds read /sap/bc/adt/runtime/syslog
```

As a convenience, reading the runtime dumps feed
(`/sap/bc/adt/runtime/dumps`) is redirected to
[`shortdumps list`](#shortdumps) so that the richer dump columns (author,
timestamp) are shown.

## shortdumps

Work with ABAP runtime short dumps.

### list

Lists the runtime short dumps available on the system.

```bash
sapcli abap shortdumps list
```

Example output:

```
Author    | Title                                  | Updated              | Id
----------|----------------------------------------|----------------------|-------
DEVELOPER | CX_SY_ZERODIVIDE Division by zero      | 2024-01-15T10:30:00Z | ABC123
TESTER    | CX_SY_ITAB_LINE_NOT_FOUND              | 2024-01-16T11:00:00Z | DEF456
```

### show

Prints a single short dump, formatted by the system, identified by its ID (the
`Id` value shown by `shortdumps list`).

```bash
sapcli abap shortdumps show DUMP_ID
```

* _DUMP\_ID_ the short dump ID (e.g. `ABC123`)

```bash
sapcli abap shortdumps show ABC123
```
