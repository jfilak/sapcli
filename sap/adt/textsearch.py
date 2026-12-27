"""ADT full-text search in ABAP sources

Wraps the functionality known as ABAP Source Search in ADT for Eclipse. The
search needs a database full-text index which is not active by default.
"""

import re
from typing import Dict, List, NamedTuple, Optional

from sap.adt.annotations import OrderedClassMembers, XmlContainer, XmlNodeAttributeProperty, XmlNodeProperty, \
    xml_text_node_property
from sap.adt.core import Connection
from sap.adt.errors import ADTError, ExceptionActionNotSupported
from sap.adt.marshalling import Marshal
from sap.adt.objects import ADTObjectType, XMLNamespace
from sap.adt.proxyuri import PROXY_URI_MAPPINGS_URI, resolve_proxy_uris
from sap.errors import SAPCliError
from sap.http.errors import HTTPRequestError


XMLNS_TEXTSEARCH = XMLNamespace('textsearch', 'http://www.sap.com/adt/ris/textsearch')

TEXT_SEARCH_URI = 'repository/informationsystem/textsearch'

# ADT sends it instead of the total number if it did not return everything
MORE_RESULTS_EXIST = '-1'

# ADT adds this line if it did not return all matches of a source
MORE_MATCHES_EXIST = '<more matches exist>'

# Source lines: '... WRITE victorious....' or '12: WRITE victorious.... (inactive)'
# The last one can also hold \n... added by the database if it did not return all matches of the source.
SOURCE_LINE_RE = re.compile(r'(?:\d+:|\.\.\.)\s*(.*?)(?:\s*\n\.\.\.)?\s*(?:\.\.\.( \(inactive\))?)?', re.DOTALL)

# The innermost pair only because <b> is a valid name of an ABAP field symbol
FOUND_TEXT_MARK_RE = re.compile(r'<b>((?:(?!<b>).)*?)</b>', re.DOTALL)

# Lines in the real URIs (#start=5,0) and in the proxy URIs of other sources than includes
LINE_RE = re.compile(r'(?:[#;]start=|position%3a)(\d+)', re.IGNORECASE)


class TextSearchNotSupportedError(SAPCliError):
    """Raised when the system cannot search in ABAP sources"""


class TextSearchHit(NamedTuple):
    """A place where the searched text was found"""

    # Without the fragment holding the line
    uri: str
    # None if the place does not have lines (e.g. messages) or ADT does not know it
    line: Optional[int]
    text: str


class TextSearchResult(NamedTuple):
    """The found places and the flag that ADT did not return all of them"""

    hits: List[TextSearchHit]
    has_more: bool


# pylint: disable=too-few-public-methods
class TextLine(metaclass=OrderedClassMembers):
    """Single line with the searched text"""

    uri = XmlNodeAttributeProperty('uri')
    content = xml_text_node_property('textsearch:content')


# pylint: disable=invalid-name
TextLineList = XmlContainer.define('textsearch:textLine', TextLine)


# pylint: disable=too-few-public-methods
class TextSearchObject(metaclass=OrderedClassMembers):
    """Object with the searched text or a parent (e.g. package) of such an object"""

    uri = XmlNodeAttributeProperty('uri')
    text_lines = XmlNodeProperty('textsearch:textLines', factory=TextLineList)


# pylint: disable=invalid-name
TextSearchObjectList = XmlContainer.define('textsearch:textSearchObject', TextSearchObject)


# pylint: disable=too-few-public-methods
class TextSearchResponse(metaclass=OrderedClassMembers):
    """Root element of the response"""

    objtype = ADTObjectType(None, None, XMLNS_TEXTSEARCH, 'application/xml', None, 'textSearchResult')

    total_number_of_results = XmlNodeAttributeProperty('totalNumberOfResults')
    objects = XmlNodeProperty('textsearch:textSearchObjects', factory=TextSearchObjectList)


def is_supported(connection: Connection) -> bool:
    """Returns True if the system can search in ABAP sources"""

    try:
        connection.execute('GET', f'{TEXT_SEARCH_URI}/support')
    except ExceptionActionNotSupported:
        return False

    return True


def _execute_search(connection: Connection, params: Dict) -> str:
    try:
        return connection.execute('GET', TEXT_SEARCH_URI, params=params, accept='application/xml').text
    except HTTPRequestError as ex:
        if ex.status_code != 404:
            raise

        raise TextSearchNotSupportedError(
            'The system does not provide the ADT service for searching in ABAP sources') from ex
    except ADTError as ex:
        # The type of the error is the same for all problems and its text is
        # translated, so the only way to find out the reason is to ask ADT.
        if is_supported(connection):
            raise

        raise TextSearchNotSupportedError(
            'The system cannot search in ABAP sources because the full-text index is not active.\n'
            'Run "sapcli help abap" to find out how to activate it.') from ex


def _clean_text(content: str) -> str:
    """Removes the decorations added by ADT to the source line"""

    match = SOURCE_LINE_RE.fullmatch(content)
    text = match[1] + (match[2] or '') if match else content

    return FOUND_TEXT_MARK_RE.sub(r'\1', text).strip()


def _build_hit(text_line: TextLine, resolved_uri: Optional[str]) -> TextSearchHit:
    uri = resolved_uri or text_line.uri
    path = uri.partition('#')[0]
    text = _clean_text(text_line.content)

    # ADT does not resolve lines of some object types (e.g. access controls)
    line = LINE_RE.search(uri) or LINE_RE.search(text_line.uri)

    # ADT makes up the line of this text
    if line is None or text == MORE_MATCHES_EXIST:
        return TextSearchHit(path, None, text)

    return TextSearchHit(path, int(line[1]), text)


# pylint: disable=too-many-arguments
def text_search(connection: Connection, text: str, *, packages: Optional[List[str]] = None,
                object_types: Optional[List[str]] = None, object_names: Optional[List[str]] = None,
                responsibles: Optional[List[str]] = None, max_results: int = 50) -> TextSearchResult:
    """Searches for the text in ABAP sources, text pools, messages, etc.

       :param text: Whole words with wildcards or a phrase enclosed in double quotes; case-insensitive
       :param packages: Search in these packages and their subpackages only
       :param object_types: Search in objects of these types only (e.g. CLAS or CLAS/OC)
       :param object_names: Search in these objects only; wildcards are not supported
       :param responsibles: Search in objects of these users only
       :param max_results: Maximum number of sources (e.g. class methods) with the text, not lines
    """

    params = {
        'searchString': text,
        # HANA ignores the first index but without it ADT ignores the last index too
        'searchFromIndex': 1,
        # HANA leaves out the last requested result if there are more results
        'searchToIndex': max_results + 1,
    }

    # ADT compares the filters with upper case values
    filters = {
        'packageName': packages,
        'objectType': object_types,
        'objectName': object_names,
        'userName': responsibles
    }
    params.update({name: [value.upper() for value in values] for name, values in filters.items() if values})

    response = TextSearchResponse()
    Marshal.deserialize(_execute_search(connection, params), response)

    lines = [line for obj in response.objects for line in obj.text_lines or []]

    proxy_uris = [line.uri for line in lines if PROXY_URI_MAPPINGS_URI in line.uri]
    resolved_uris = dict(zip(proxy_uris, resolve_proxy_uris(connection, proxy_uris)))

    hits = [_build_hit(line, resolved_uris.get(line.uri)) for line in lines]
    # ADT returns methods of different classes mixed; hits without line go last
    hits.sort(key=lambda hit: (hit.uri, hit.line is None, hit.line))

    return TextSearchResult(hits, response.total_number_of_results == MORE_RESULTS_EXIST)
