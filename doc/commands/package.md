# Package

1. [create](#create)
2. [list](#list)
3. [delete](#delete)
4. [activate](#activate)
5. [check](#check)
6. [stat](#stat)
7. [properties](#properties)
8. [find](#find)

## create

Creates non-transportable packages

```bash
sapcli package create [--super-package SUPER_PKG] [--app-component APP_COMP] [--software-component SW_COMP] [--transport-layer TR_LAYER] [--package-type {development,structure,main}] [--record-changes] [--no-error-existing] NAME DESCRIPTION
```

**Parameters**:
- `--super-package SUPER_PKG`: Name of the parent package. **(optional)**
- `--app-component APP_COMP`: Name of assigned Application Component. **(optional)**
- `--software-component SW_COMP`: Name of assigned Software Component. **(optional)**
- `--transport-layer TR_LAYER`: Name of assigned Transport Layer. **(optional)**
- `--package-type {development,structure,main}`: Package type. Defaults to `development`. **(optional)**
- `--record-changes`: Record changes via transport requests. Required by some structure packages whose `pak:recordChanges` attribute is not editable after creation. **(optional)**
- `--no-error-existing`: Do not exit with non-0 exit code if the package already exists. **(optional)**
- `NAME`: Name of the newly created package. Do not forget to escape $ in shell to avoid ENV variable evaluation.
- `DESCRIPTION`: Description of the newly created package. Do not forget to use " if you need more words.

## list

List sub-packages and objects of the given package

Function groups are followed by their function modules. To see all objects of a function group, use
[functiongroup list](functiongroup.md#list).

```bash
sapcli package list \$tests [-r|--recursive] [-l|--long]
```

**Parameters**:
- `-r, --recursive`: List contents of sub-packages recursively in the style of `ls -R`: every package has its own section headed by `<package-name>:` and sections are separated by an empty line. **(optional)**
- `-l, --long`: Print details (type, name, description) for sub-packages and objects in column-aligned format. **(optional)**

**Examples**:

Basic listing:
```bash
sapcli package list \$tests
```

Output:
```
$TESTS_SUB
ZIF_HELLO_WORLD
ZCL_HELLO_WORLD
Z_HELLO_WORLD
ZFG_HELLO_WORLD
Z_FN_HELLO_WORLD
```

Long format with details:
```bash
sapcli package list \$tests --long
```

Output:
```
DEVC/K   $TESTS_SUB        Test Subpackage
INTF/OI  ZIF_HELLO_WORLD   Test interface
CLAS/OC  ZCL_HELLO_WORLD   Test class
PROG/P   Z_HELLO_WORLD     Test program
FUGR/F   ZFG_HELLO_WORLD   Test function group
FUGR/FF  Z_FN_HELLO_WORLD  Test function module
```

Recursive listing:
```bash
sapcli package list \$tests --recursive
```

Output:
```
$tests:
$TESTS_SUB
ZIF_HELLO_WORLD
ZCL_HELLO_WORLD
Z_HELLO_WORLD
ZFG_HELLO_WORLD
Z_FN_HELLO_WORLD

$TESTS_SUB:
ZCL_TESTS
```

## delete

Delete a package. With `--recursive`, deletes all objects and sub-packages first.

```bash
sapcli package delete \$tests [--corrnr TRANSPORT] [-r|--recursive]
```

**Parameters**:
- `--corrnr TRANSPORT`: CTS Transport Request Number. **(optional)**
- `-r, --recursive`: Recursively delete all objects and sub-packages before deleting the package. **(optional)**

## activate

Activate a package or all objects in its package tree. One or more
package names can be given.

Without `--recursive`, activates the package objects themselves. With
`--recursive`, walks sub-packages and activates all their objects.

```bash
sapcli package activate NAME [NAME ...] [-r|--recursive]
```

**Parameters**:
- `NAME`: One or more package names to activate.
- `-r, --recursive`: Walk sub-packages and activate all their objects. **(optional)**

**Examples**:

Activate a single package:
```bash
sapcli package activate ZMY_PACKAGE
```

Activate multiple packages:
```bash
sapcli package activate ZPKG_A ZPKG_B
```

Recursively activate all objects in the package tree:
```bash
sapcli package activate -r ZMY_PACKAGE
```

## check

Run all available standard ADT checks for all objects of the give package.

```bash
sapcli package check \$productive_code
```

## stat

Prints basic set of package attributes. Returned exit could be interpreted as:
* `0` - package found
* `10` - package not found

```bash
sapcli package stat \$productive_code
```

which results in output similar to:
```
Name                   :PROD_BSP_APS
Active                 :active
Application Component  :APP-COMP-XY
Software Component     :SW-COMP-XY
Transport Layer        :
Package Type           :development
```

## properties

Prints [properties](properties.md) of the given package including the package
specific properties: Super Package, Transport Layer, and Package Type.

```bash
sapcli package properties \$productive_code
```

Prefer this command to [stat](#stat) which is kept for backward compatibility.

## find

Find packages by name - see [abap find](abap.md#find), which searches for objects of all types

```bash
sapcli package find [--max-results MAX_RESULTS] PATTERN
```
