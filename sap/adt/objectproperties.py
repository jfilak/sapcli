"""ADT Object Properties functionality

The resource provides the repository properties of an ABAP object - e.g.
Application Component, Software Component, or API Release State.

Beware, the properties of parts of an object (e.g. Function Modules or Function
Includes) are the properties of the whole object (e.g. Function Group). Check
ObjectProperties.object to find out what the properties describe.
"""

from sap.adt.objects import OrderedClassMembers, ADTObjectType, XMLNamespace
from sap.adt.annotations import XmlListNodeProperty, XmlNodeAttributeProperty, XmlNodeProperty
from sap.adt.marshalling import Marshal


OBJECT_PROPERTIES_URI = 'repository/informationsystem/objectproperties/values'
OBJECT_PROPERTIES_MIME_TYPE = 'application/vnd.sap.adt.repository.objproperties.result.v1+xml'

FACET_ABAP_LANGUAGE_VERSION = 'ABAPLV'
FACET_API_STATE = 'API'
FACET_APPLICATION_COMPONENT = 'APPL'
FACET_SOFTWARE_COMPONENT = 'COMP'


# pylint: disable=too-few-public-methods
class DescribedObject(metaclass=OrderedClassMembers):
    """The ABAP object described by the properties"""

    name = XmlNodeAttributeProperty('name')
    typ = XmlNodeAttributeProperty('type')
    package = XmlNodeAttributeProperty('package')
    text = XmlNodeAttributeProperty('text')


# pylint: disable=too-few-public-methods
class ObjectProperty(metaclass=OrderedClassMembers):
    """A single value of the given facet"""

    facet = XmlNodeAttributeProperty('facet')
    name = XmlNodeAttributeProperty('name')
    display_name = XmlNodeAttributeProperty('displayName')
    text = XmlNodeAttributeProperty('text')


class ObjectProperties(metaclass=OrderedClassMembers):
    """Properties of an ABAP object"""

    objtype = ADTObjectType(None, None, XMLNamespace('opr', 'http://www.sap.com/adt/ris/objectProperties'),
                            OBJECT_PROPERTIES_MIME_TYPE, None, 'objectProperties')

    object = XmlNodeProperty('opr:object', factory=DescribedObject)
    properties = XmlListNodeProperty('opr:property', value=[], factory=ObjectProperty)

    def get_facet(self, facet):
        """Returns the list of all properties of the given facet.

           Properties of hierarchical facets (e.g. Application Component) are
           ordered from the root to the leaf the object is assigned to.
        """

        return [prop for prop in self.properties if prop.facet == facet]


def fetch_object_properties(connection, object_uri):
    """Fetches properties of the object with the given full ADT URI"""

    resp = connection.execute('GET', OBJECT_PROPERTIES_URI, params={'uri': object_uri},
                              accept=OBJECT_PROPERTIES_MIME_TYPE)

    return Marshal.deserialize(resp.text, ObjectProperties())
