# checkin

1. [package](#package)

## package

Writes the files of the current directory to the given package and activates the
created and updated objects. Missing packages and objects are created.

```bash
sapcli checkin package NAME [CORRNR] [--transport-layer TRANSPORT_LAYER] [--app-component APP_COMPONENT] [--software-component SOFTWARE_COMPONENT] [--starting-folder STARTING_FOLDER] [--check|--no-check]
```

* _NAME_ the name of the root ABAP package; the names of its sub-packages are
  derived from the names of the directories according to `FOLDER_LOGIC` in the
  file _.abapgit.xml_

* _CORRNR_ the number of the transport request to record the changes in; not
  needed for local packages; the default value is taken from the environment
  variable `SAP_CORRNR`

* _--transport-layer_ the transport layer of the created packages

* _--app-component_ the application component of the created packages

* _--software-component_ the software component of the created packages;
  by default, `LOCAL`

* _--starting-folder_ the directory with the object files; by default, sapcli
  uses the directory `src`; the value from the file _.abapgit.xml_ takes
  precedence

* _--check_ runs the syntax check of the source codes before writing them to the
  system; it is off by default and can be turned on by the environment variable
  `SAPCLI_CHECK_BEFORE_SAVE`

* _--no-check_ skips the syntax check regardless of the environment variable

The file format is the format of [abapGit](https://github.com/larshp/abapGit)
and of the command `sapcli checkout package`. The supported contents of the
files and the order in which the objects are created are described in the
sections about object types of the page [checkout](checkout.md#text-elements).

Before it sends the first request, it reads and checks all package and object
files and reports all files it cannot check in, e.g. files with unsupported
contents or objects without source code files. In that case, it exits with an
error and the system stays untouched.

```
./src/zzde_criterion.dtel.xml: Unsupported type of data element zzde_criterion: REFKIND=R
./src/zztbac_test.tabl.xml: Unsupported contents of TABL zztbac_test: Got unexpected tag DD08V_TABLE
Checkin failed: Cannot check in 2 files - nothing has been changed
```

Checkin writes into an object which already exists in the system only if the
object is in the package of its directory. An object existing in another
package stops the checkin with the error
`Cannot checkin <type> <name> into package <package>. It already exists in package <other>.`
and the object stays untouched.

An existing class is updated, not deleted and created again: checkin writes
the description of the class and the source code files of the repository and
empties the local definitions, local implementations and test classes which
exist in the system but have no file in the repository.

Errors the system reports while writing the objects, e.g. an object existing
in another package, stop the checkin immediately because the objects using
the failed object would fail later anyway.

Files of unsupported object types are not checked in and are reported as
unused files at the end.
