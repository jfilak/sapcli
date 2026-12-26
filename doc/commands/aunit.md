# ABAP Unit

1. [run](#run)
2. [list](#list)

## run

Execute `sapcli` with the parameters `aunit run OBJECT_TYPE OBJECT_NAME [OBJECT_NAME | ...]`.

**Supported object types (OBJECT_TYPE)**:
- package
- class
- program
- program-include
- function-group
- function-module
- transport

The exit code will be determined based on test results where exit code is the
number of failed and errored tests if _unit_ included in the result. The exit code
is 255 if there are more of them because Unix systems do not support higher
numbers. If only _coverage_ is requested, the exit code is 0 even if some tests
failed.

```bash
sapcli aunit run {package,class,program,program-include,function-group,function-module,transport} NAME [--output {raw,human,junit4}] [--as4user NAME] [--result {unit,coverage,all}] [--coverage-output {raw, human, jacoco}] [--coverage-filepath PATH] [--report-missed-lines] [--skip-covered] [--compat] [--test TESTCLASS[:TESTMETHOD] ...]
```

- _transport_ : if you use transport, NAME is Transport Number
- _program-include_: sapcli will try to automatically determine the corresponding main program. If it cannot be done, it is possible to define the main program by prepending the main program's name to the parameter NAME the following way: "MAIN\_PROGRAM\_NAME\\NAME" (concatenate the main program's name with the include's name and use back slash as separator).
- _--as4user_ : used only for transports to be able to select the transport
- _--result_: desired result to be displayed
- _--test_: run only the given local test class (`TESTCLASS`) or one of its test methods (`TESTCLASS:TESTMETHOD`) of the global class; the option can be repeated to select more tests. Valid only for one object of the type _class_ and the result _unit_; it cannot be combined with _--compat_ or coverage results. ADT silently runs all tests when a selected test class or method does not exist, therefore sapcli first lists the own tests of the class (see [list](#list)) and, if any selected test class or method is missing, it fails with the exit code 1 and runs nothing. Example:

```bash
sapcli aunit run class ZCL_FOO --test LTCL_BAR:SOME_TEST_METHOD --test LTCL_BAR:ANOTHER_TEST_METHOD --test LTCL_OTHER
```
- _--coverage-output_: output format for coverage results; one of _raw_, _human_, _jacoco_
- _--coverage-filepath_: path where coverage output will be stored if one of _coverage_ or _all_ is selected as _result_
- _--report-missed-lines_: when using `--coverage-output=human`, append a _Missed statements_ section that lists unexecuted lines grouped by object, with consecutive lines collapsed into ranges (e.g. `183-185`), similar to `python -m coverage report -m`

```
Missed statements:
zcx_abapgit_exception (source/main)
- 183-185
zcx_abapgit_exception (includes/implementations)
- 50, 55, 60-62
```
- _--skip-covered_: when using `--coverage-output=human`, hide objects and their children where statement, branch, and procedure coverage are all 100%. If a parent node and all its descendants are fully covered, the entire subtree is omitted. This is useful to focus on code that still needs test coverage. Example:

```bash
sapcli aunit run package ZPACKAGE --result coverage --coverage-output human --skip-covered
```

Without `--skip-covered`:
```
ZPACKAGE : 75.00% : 60.00% : 80.00%
  ZCL_FULLY_TESTED : 100.00% : 100.00% : 100.00%
    METHOD_A : 100.00% : 100.00% : 100.00%
    METHOD_B : 100.00% : 100.00% : 100.00%
  ZCL_NEEDS_WORK : 50.00% : 30.00% : 60.00%
    METHOD_C : 50.00% : 30.00% : 60.00%
```

With `--skip-covered`:
```
ZPACKAGE : 75.00% : 60.00% : 80.00%
  ZCL_NEEDS_WORK : 50.00% : 30.00% : 60.00%
    METHOD_C : 50.00% : 30.00% : 60.00%
```
- _--compat_: execute AUnit via the deprecated non-public ADT HTTP endpoints

If you struggle to get Transport User, you can use [datapreview](datapreview.md):

```bash
sapcli datapreview osql --noheadings "SELECT as4user FROM e070 WHERE trkorr EQ '$CORRNR'"
```

### Output format

#### Raw

Tests results are printed in the form as they were returned from ADT.

#### Human

This format attempts to provide nice human readable form of the test results.

```
GLOBAL PUBLIC CLASS FOO
  LOCAL TEST CLASS A
    TEST METHOD1 [SUCCESS]
  LOCAL TEST CLASS B
    TEST METHOD1 [ERROR]
GLOBAL PUBLIC CLASS FOO
  LOCAL TEST CLASS A
    TEST METHOD1 [SKIPPED]
  LOCAL TEST CLASS B
    TEST METHOD1 [SUCCESS]

GLOBAL PUBLIC CLASS FOO=>LOCAL TEST CLASS A=>TEST METHOD1
* [critical] [failedAssertion] Assertion failed

Succeeded: 2
Skipped:   1
Failed:    1
```

#### JUnit

The JUnit format was assembled from:
- https://github.com/windyroad/JUnit-Schema/blob/master/JUnit.xsd
- https://github.com/junit-team/junit5/blob/master/platform-tests/src/test/resources/jenkins-junit.xsd
- http://svn.apache.org/repos/asf/ant/core/trunk/src/main/org/apache/tools/ant/taskdefs/optional/junit/

* testsuites
  - name: CLASS NAME | PROGRAM NAME | PACKAGE NAME

* testsuite
  - name: testClass[name]
  - package: CLASS NAME | PROGRAM NAME

* testcase
  - name: testMethod[name]
  - skipped: alert[kind]
  - system-err: alert/details

* error: alert
  - message: title
  - type: kind
  - text = alert/stack

#### Sonar

Test results are printed in the Sonar "Generic Execution" format as defined in:
- https://docs.sonarqube.org/latest/analysis/generic-test/

If the code was previously checked, an attempt is made to match up the test classes with their corresponding files:

```bash
sapcli checkout package {packagename}
sapcli aunit run package {packagename} --output sonar
```

If the command is run without checking out the code, or if no matching test class can be found, a synthentic path
is used with the format `PACKAGE-NAME/CLASS-NAME=>TEST-CLASS-NAME`.

Alerts generated for the test class are represented as a `testCase` with the `name` property set to the name of the
test class.

### Coverage output format

#### Raw

Coverage results are printed in the form as they were returned from ADT.

#### Human

This format attempts to provide nice human readable form of the coverage results.
Each line displays statement, branch, and procedure coverage percentages:

```
PACKAGE FOO : 31.19% : 21.64% : 19.23%
  CLASS BAR : 95.52% : 75.86% : 100.00%
    METHOD A : 100.00% : 60.00% : 100.00%
    METHOD B : 75.00% : 50.00% : 100.00%
    METHOD C : 100.00% : 100.00% : 100.00%
```

The three percentages are:
- **Statement coverage** — percentage of executed statements
- **Branch coverage** — percentage of executed branches (e.g. IF/ELSE paths)
- **Procedure coverage** — percentage of executed procedures (methods/functions)

#### JaCoCo

Coverage results are printed in the JaCoCo format as defined in:
- https://www.jacoco.org/jacoco/trunk/coverage/report.dtd

## list

Lists the test methods of the given objects without running them. Foreign tests
(tests of other classes that are related to the object) are marked the same way
as in ADT in Eclipse.

```bash
sapcli aunit list {package,class,program,program-include,function-group,function-module,transport} NAME [NAME ...] [--as4user NAME]
```

- _--as4user_ : used only for transports to be able to select the transport; only one transport can be listed at a time

The output has one line per test method with four tab separated columns:

1. _own_ or _foreign_
2. the global class (or program) which owns the test
3. the local test class
4. the test method

```
$ sapcli aunit list class ZCL_FOO
own	ZCL_FOO	LTCL_BAR	FIRST_TEST
own	ZCL_FOO	LTCL_BAR	SECOND_TEST
own	ZCL_FOO	LTCL_BAZ	THIRD_TEST
foreign	ZCL_OTHER	LTCL_OTHER	OTHER_TEST
```

If there are no tests, nothing is printed to the standard output and the message
_No tests found_ is printed to the standard error output. Alerts reported by ADT
for the whole result or for a listed class (for example a syntax error in the
test classes) are printed to the standard error output too, so the usual reason
why no tests are listed is visible. A transport which does not contain any object
which can have tests is reported the same way (_aunit run_ fails in such a case).

The output is easy to process with standard tools, e.g. to list the local test
classes of the class:

```bash
sapcli aunit list class ZCL_FOO | awk '$1 == "own" { print $3 }' | sort -u
```

A foreign test is run by naming the class which owns it (column 2):

```bash
sapcli aunit run class ZCL_OTHER --test LTCL_OTHER
```
