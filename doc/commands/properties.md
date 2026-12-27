# Object properties

The command `properties` prints properties of an ABAP object similarly to the
view Properties of ADT in Eclipse. It is available for most of the object types.

```bash
sapcli program properties ZAWESOME_SAPCLI
```

which results in output similar to:
```
Name                  : ZAWESOME_SAPCLI
Type                  : PROG/P
Description           : This project is fantastic.
Version               : active
Package               : ZVICTORIOUS
Application Component : BC-WIN (Calisthenics & Philosophy)
Software Component    : HOME (Customer Developments)
Responsible           : JAKUB
Created               : 2026-11-01 by JAKUB
Changed               : 2026-11-03 18:12:10 by JAKUB
Original Language     : EN
ABAP Language Version : Standard ABAP
API State             : NOT_RELEASED
```

Returned exit code could be interpreted as:
* `0` - object found
* `10` - object not found

**Notes**:
- Properties without a value are not printed.
- Times are printed as returned by ADT (UTC).
- _Application Component_, _Software Component_, and _API State_ come from the
  ADT resource Object Properties. If the system does not provide it, sapcli
  prints a warning to stderr and only the remaining properties.
- ADT provides Object Properties of Function Modules and Function Group
  Includes only for the whole Function Group. Therefore, their component and
  language version are the ones of the group and _API State_ is not printed.
- Function Modules and Function Group Includes also print their _Function Group_.
- Function Modules also print their _Processing Type_ and, if they are
  remote-enabled, _RFC Scope_ and _RFC Interface Contract_ - see
  [functionmodule properties](functionmodule.md#properties).
