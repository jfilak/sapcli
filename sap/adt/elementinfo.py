"""ADT Element Info

Read-only model of the information ADT shows for an element of ABAP source code:
parameters of a function module or method, components of a class, fields of
a structure, the technical type of a data element, etc.

    info = sap.adt.elementinfo.get_object_element_info(connection, 'CLAS/OC', 'ZCL_FOO', method='BAR')

    for parameter in info.children:
        print(parameter.get('paramType'), parameter.name, parameter.get('abapType'))

The elements are identified by their ABAP full names (e.g. \\TY:ZCL_FOO\\ME:BAR),
so neither the source code nor the position of the element is needed.

Behavior of ADT to be aware of:

- the components of a class are only the public ones and they come without
  parameters; a method, also a private one, must be requested by its name
- the components of a class are the ones of the active version but a method is
  found also in the inactive version
- the owner of a type is not returned: TYPE ZIF_FOO=>T_BAR becomes TYPE T_BAR,
  only the types from ABAP Dictionary are marked by the property globalType


Fallback for systems without the parameter fullname (not implemented)
---------------------------------------------------------------------

The parameter was probably added in SAP_BASIS 7.52. The systems supporting it
have it in the template link of the collection
/sap/bc/adt/abapsource/codecompletion/elementinfo in the ADT discovery document:

    template="/sap/bc/adt/abapsource/codecompletion/elementinfo{?uri,fullname}"

The older ones know only the parameter uri: the client sends source code and the
position of the element in it. The response is the same, so only the function
get_element_info() needs to be changed: turn the full name into an ABAP statement
and use the way of Eclipse, which sends the statement as the source code of the
standard program SAPMSEU4 (the program is not modified):

    POST /sap/bc/adt/abapsource/codecompletion/elementinfo
         ?uri=/sap/bc/adt/programs/programs/sapmseu4/source/main#start=LINE,COLUMN

    REPORT sapmseu4.
     data a type tmsdomnam.

Lines are counted from 1, columns from 0, and the position is the one of any
character of the name (2,13 - 2,21 in the example above). If there is nothing at
the position, the response is either empty or an element without type and name.
These statements returned the same data as the full names on SAP_BASIS 816
(^ marks the name):

    \\TY:TYPE               data a type ^TYPE.
    \\TY:CLASS              data a type ref to ^CLASS.         (interfaces too)
    \\TY:CLASS\\ME:METH      data a type ref to CLASS. a->^METH( ).   (static too)
    \\TY:CLASS\\IN:IF\\ME:METH  data a type ref to CLASS. a->IF~^METH( ).
    \\FU:FUNCTION           call function '^FUNCTION'.

The caller of get_element_info() knows the ADT type of the object, which is needed
to choose between the first two statements.

These do not work with SAPMSEU4:

- private and protected methods and constructors: send the source code of the
  class with the position of the method name in its definition. The parameter uri
  is then <class URI>/source/main#start=LINE,COLUMN and the positions are in
  sap.adt.objectstructure (definition_identifier).
- domains (\\DO:NAME): there is no ABAP statement with a domain; fetch
  sap.adt.Domain instead.
"""

import re
from typing import Dict, NamedTuple, Optional

from sap.adt.annotations import OrderedClassMembers, XmlContainer, XmlListNodeProperty, XmlNodeAttributeProperty, \
    XmlNodeProperty, xml_text
from sap.adt.common_types import AtomLink
from sap.adt.core import Connection
from sap.adt.errors import ElementInfoNotFoundError
from sap.adt.marshalling import Marshal
from sap.adt.objects import ADTObjectType
from sap.adt.objectstructure import XMLNS_ABAPSOURCE
from sap.errors import SAPCliError


ELEMENT_INFO_MIME_TYPE = 'application/vnd.sap.adt.elementinfo+xml'

# Tags of ABAP full names by ADT object type codes
FULLNAME_TAGS = {
    'FUGR/FF': 'FU',
    'CLAS/OC': 'TY',
    'INTF/OI': 'TY',
    'DTEL/DE': 'TY',
    'TABL/DT': 'TY',
    'TABL/DS': 'TY',
    'TTYP/DA': 'TY',
    'DOMA/DD': 'DO',
}

# ADT object type codes of the types defined in type groups
TYPE_GROUP_ADT_TYPES = ('DTEL/DE', 'PROG/PY')

BUILT_IN_TYPES = frozenset((
    'ANY', 'B', 'C', 'CLIKE', 'CSEQUENCE', 'D', 'DATA', 'DECFLOAT', 'DECFLOAT16', 'DECFLOAT34', 'F', 'I', 'INT8', 'N',
    'NUMERIC', 'OBJECT', 'P', 'S', 'SIMPLE', 'STRING', 'T', 'TABLE', 'UTCLONG', 'X', 'XSEQUENCE', 'XSTRING'
))

# e.g. TYPE FOO, TYPE STANDARD TABLE OF FOO WITH HEADER LINE
TYPING_RE = re.compile(r'TYPE (?P<table>(?:\w+ )?TABLE OF )?(?P<name>[^ ]+)(?: WITH .*)?')


class ElementInfoEntry(metaclass=OrderedClassMembers):
    """A single property of the element"""

    key = XmlNodeAttributeProperty('abapsource:key')

    def __init__(self):
        self._value = None

    @xml_text()
    def value(self):
        """The property value (text content of the XML element)"""

        return self._value

    @value.setter
    def value(self, value):
        self._value = value


# pylint: disable=too-few-public-methods
class ElementInfoEntries(XmlContainer):
    """List of the properties of the element"""

    items = XmlListNodeProperty('abapsource:entry', factory=ElementInfoEntry, value=[])


class ElementInfoDocumentation(metaclass=OrderedClassMembers):
    """Documentation of the element"""

    rel = XmlNodeAttributeProperty('abapsource:rel')
    typ = XmlNodeAttributeProperty('abapsource:type')

    def __init__(self):
        self._text = None

    @xml_text()
    def text(self):
        """The documentation text (text content of the XML element)"""

        return self._text

    @text.setter
    def text(self, value):
        self._text = value


def _new_element_info():
    """Returns a new child element - the class ElementInfo is not
       defined yet when its property children is defined.
    """

    return ElementInfo()


class ElementInfo(metaclass=OrderedClassMembers):
    """An element of ABAP source code: an object, its component, a parameter, etc.

       The attributes are None if ADT does not send them.
    """

    objtype = ADTObjectType(None, None, XMLNS_ABAPSOURCE, ELEMENT_INFO_MIME_TYPE, None, 'elementInfo')

    uri = XmlNodeAttributeProperty('adtcore:uri')
    adt_type = XmlNodeAttributeProperty('adtcore:type')
    name = XmlNodeAttributeProperty('adtcore:name')

    entries = XmlNodeProperty('abapsource:properties', factory=ElementInfoEntries)
    documentation = XmlListNodeProperty('abapsource:documentation', value=[], factory=ElementInfoDocumentation)
    links = XmlListNodeProperty('atom:link', value=[], factory=AtomLink)
    children = XmlListNodeProperty('abapsource:elementInfo', value=[], factory=_new_element_info)

    @property
    def properties(self) -> Dict[str, str]:
        """All properties of the element as ADT sends them"""

        return {entry.key: entry.value for entry in self.entries or []}

    def get(self, key: str) -> Optional[str]:
        """Returns the value of the property or None if ADT did not send it"""

        return self.properties.get(key)

    def _documentation_text(self, rel) -> Optional[str]:
        return next((doc.text for doc in self.documentation if doc.rel == rel), None)

    @property
    def short_text(self) -> Optional[str]:
        """The short description"""

        return self._documentation_text('shorttext')

    @property
    def abap_doc(self) -> Optional[str]:
        """The HTML of ABAP Doc"""

        return self._documentation_text('abapdoc')

    @property
    def from_type_group(self) -> bool:
        """True for types defined in type groups (e.g. ABAP_BOOL): unlike types
           from ABAP Dictionary they have neither uri nor the property globalType.
        """

        return self.adt_type in TYPE_GROUP_ADT_TYPES and self.uri is None and self.get('globalType') is None


def make_fullname(adt_type: str, name: str, method: Optional[str] = None) -> str:
    """Returns the ABAP full name of the object or its method

       Interface methods of classes are given as INTERFACE~METHOD.
    """

    tag = FULLNAME_TAGS.get(adt_type)
    if tag is None:
        raise SAPCliError(f'Element info is not supported for the ADT type {adt_type}')

    fullname = f'\\{tag}:{name.upper()}'

    if method is None:
        return fullname

    interface, _, method_name = method.upper().rpartition('~')
    if interface:
        fullname += f'\\IN:{interface}'

    return f'{fullname}\\ME:{method_name}'


def get_element_info(connection: Connection, fullname: str) -> ElementInfo:
    """Fetches the element of the given ABAP full name

       This is the only function which knows how to ask ADT for an element, see
       the documentation of this module for how to support older systems here.

       :raises ElementInfoNotFoundError: if there is no such element
    """

    # The accepted MIME type is not passed via the parameter accept because
    # the response for an unknown element has no Content-Type to be checked.
    resp = connection.execute('POST', 'abapsource/codecompletion/elementinfo', params={'fullname': fullname},
                              headers={'Accept': ELEMENT_INFO_MIME_TYPE}, content_type='text/plain', body='')

    if not resp.text:
        raise ElementInfoNotFoundError(f'No element info found for {fullname}')

    return Marshal.deserialize(resp.text, ElementInfo())


def get_object_element_info(connection: Connection, adt_type: str, name: str,
                            method: Optional[str] = None) -> ElementInfo:
    """Fetches the element info of the object or its method

       The parameters are not an ADT object because the function group, which is
       not needed here, must be known to create an instance of FunctionModule.

       :raises ElementInfoNotFoundError: if there is no such object of the given type
    """

    info = get_element_info(connection, make_fullname(adt_type, name, method=method))

    # All types share one namespace. Methods are not checked because
    # interface methods of classes have the type of interface methods.
    if method is None and info.adt_type != adt_type:
        raise ElementInfoNotFoundError(f'{name.upper()} is not {adt_type} but {info.adt_type}')

    return info


class ResolvedType(NamedTuple):
    """Type of a parameter or attribute"""

    name: str
    # The type is the type of rows of the internal table
    is_row: bool
    # None if it is not known where the type is defined
    element: Optional[ElementInfo]


class TypeResolver:
    """Finds the definitions of types of parameters and attributes

       Every type is requested only once.
    """

    def __init__(self, connection: Connection):
        self._connection = connection
        self._types: Dict[str, Optional[ElementInfo]] = {}

    def _get_type(self, name: str) -> Optional[ElementInfo]:
        if name not in self._types:
            try:
                self._types[name] = get_element_info(self._connection, f'\\TY:{name}')
            except ElementInfoNotFoundError:
                # Expected: it is a type of a class or interface and ADT does not tell which one.
                self._types[name] = None

        return self._types[name]

    def resolve(self, element: ElementInfo) -> Optional[ResolvedType]:
        """Returns the type of the element or None if there is nothing to resolve:
           the element has no type or its type is a built-in type or a reference.

           ADT drops the owner of types defined in classes and interfaces. Such
           a type is returned without its definition instead of returning a type
           which only happens to have the same name.
        """

        typing = TYPING_RE.fullmatch(element.get('abapType') or '')
        if typing is None or typing['name'] in BUILT_IN_TYPES:
            return None

        definition = self._get_type(typing['name'])

        # The rows of the parameters TABLES do not have the property globalType
        is_global = element.get('globalType') == 'true' or element.get('paramType') == 'tables'
        if definition is not None and not is_global and not definition.from_type_group:
            definition = None

        return ResolvedType(typing['name'], typing['table'] is not None, definition)
