# Description of objects for use in ABAP code

The command `describe` prints what you need to know to use an object in ABAP
code: parameters and exceptions of function modules and methods, public
components of classes and interfaces, fields of tables and structures, and
technical types of data elements and domains.

It is meant for developers and coding agents who want to call something without
reading its whole source code.

```bash
sapcli functionmodule describe NAME [--resolve-types] [-o human|json]
sapcli class describe NAME [METHOD ...] [--resolve-types] [-o human|json]
sapcli interface describe NAME [METHOD ...] [--resolve-types] [-o human|json]
sapcli dataelement describe NAME [-o human|json]
sapcli domain describe NAME [-o human|json]
sapcli table describe NAME [-o human|json]
sapcli structure describe NAME [-o human|json]
sapcli tabletype describe NAME [-o human|json]
```

* _NAME_ name of the object; the function group of function modules is neither needed nor accepted
* _METHOD_ name of a method of the class or interface; use _INTERFACE~METHOD_ for interface methods of a class; put it right behind _NAME_
* _--resolve-types_ print also the [technical types](#technical-types) of parameters and attributes
* _-o, --output_ [output format](#json) **(default: human)**

Returned exit code could be interpreted as:
* `0` - everything was found
* `10` - the object, or one of the methods, was not found, or the object is of a different type; nothing but the error message is printed

## Classes and interfaces

The command prints the public components without parameters of methods if you do
not give any method:

```bash
sapcli class describe ZCL_AWESOME_SAPCLI
```

```
CLASS ZCL_AWESOME_SAPCLI (final)
This project is fantastic.
Package: ZVICTORIOUS

INTERFACES
  ZIF_ATHLETE  Everybody can do a handstand
METHODS
  CREATE        STATIC  Creates the best tool
  DO_HANDSTAND          Jakub holds a perfect handstand
ATTRIBUTES
  THE_BEST  TYPE ABAP_BOOL  CONSTANT VALUE ABAP_TRUE
```

Give names of methods to get their parameters. Protected and private methods are
found too:

```bash
sapcli class describe ZCL_AWESOME_SAPCLI DO_HANDSTAND ZIF_ATHLETE~TRAIN
```

```
METHOD ZCL_AWESOME_SAPCLI->DO_HANDSTAND (public)
Jakub holds a perfect handstand

IMPORTING
  IV_SECONDS   TYPE I
  IV_WILL_WIN  TYPE ABAP_BOOL  OPTIONAL DEFAULT ABAP_TRUE
RETURNING
  RV_VICTORIOUS  TYPE ABAP_BOOL
EXCEPTIONS
  ZCX_NOT_WARMED_UP

METHOD ZCL_AWESOME_SAPCLI->ZIF_ATHLETE~TRAIN (public)
```

`=>` in the header stands for static methods and `->` for the others.

## Technical types

The option _--resolve-types_ appends the technical type to every type which is
not a built-in ABAP type or a reference:

```bash
sapcli functionmodule describe TMS_CFG_READ_LOCAL_CONFIG --resolve-types
```

```
FUNCTION TMS_CFG_READ_LOCAL_CONFIG

IMPORTING
  IV_WITH_TEXT  TYPE STMS_FLAG  -> C LENGTH 1 (type group)  OPTIONAL
  IV_NO_BUFFER  TYPE STMS_FLAG  -> C LENGTH 1 (type group)  OPTIONAL
EXPORTING
  EV_SYSTEM_NAME      TYPE TMSSYSNAM  -> CHAR(10)
  ES_CONF             TYPE TMSMCONF   -> structure
...
```

* `-> structure`, `-> table` - use the command `structure describe` or `table describe` to get the fields
* `-> row: ...` - the type of rows of the internal table
* `-> not resolved` - the type is defined in a class or interface, but ADT does
  not tell in which one: `TYPE ZIF_ATHLETE=>T_LEVEL` is returned as
  `TYPE T_LEVEL`. The same applies to the types printed without the option. You
  have to look up the definition in the source code.

sapcli sends one more request for every distinct type.

## JSON

The JSON output contains everything provided by ADT including ABAP Doc. Values of
_properties_ are printed as returned by ADT.

```json
{
  "type": "DTEL/DE",
  "name": "zhandstand",
  "uri": "/sap/bc/adt/ddic/dataelements/zhandstand",
  "shortText": "Seconds in a handstand",
  "properties": {
    "ddicDataType": "int4",
    "ddicLength": "000010"
  },
  "components": [
    {
      "type": "DOMA/DD",
      "name": "zvictorious"
    }
  ]
}
```

* _components_ - parameters, methods, fields, etc.; the member is omitted if there are none
* _resolvedType_ - only with _--resolve-types_: an object with the members _type_, _name_, and _description_, or `null` if the type was not resolved
* the output is a list of methods if a _METHOD_ was given, also if there was only one

**Notes**:
- The list of components of a class comes from its active version. Methods given
  by their names are found also in the inactive version.
- ADT does not name built-in row types of table types.
- The command needs a system where the ADT resource _elementinfo_ supports the
  parameter _fullname_ (probably SAP\_BASIS 7.52 and newer).
