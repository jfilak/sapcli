"""ADT proxy URIs

ADT returns proxy URIs where finding out the real URIs would be too expensive.
For example, a line of an include of a class pool:

    /sap/bc/adt/repository/proxyurimappings?id=sedi.include&content=ZCL_AWESOME===CM001%23start%3d3%2c0

which is resolved to the line of the class source code:

    /sap/bc/adt/oo/classes/zcl_awesome/source/main#start=46,0
"""

from typing import List, Optional
from xml.etree import ElementTree
from xml.sax.saxutils import quoteattr

from sap.adt.core import Connection
from sap.errors import SAPCliError


PROXY_URI_MAPPINGS_URI = 'repository/proxyurimappings'

PROXY_URIS_MIME_TYPE = 'application/vnd.sap.adt.repository.proxyurimappings.proxyuris.v1+xml'
MAPPINGS_MIME_TYPE = 'application/vnd.sap.adt.repository.proxyurimappings.mappings.v1+xml'

XMLNS_PROXY = 'http://www.sap.com/adt/repository/proxyuri'
XMLNS_ATOM = 'http://www.w3.org/2005/Atom'

RELATION_PROXY_URI = 'http://www.sap.com/adt/categories/repository/proxyuris'
RELATION_URI = 'http://www.sap.com/adt/categories/uri'


def _build_request(proxy_uris: List[str]) -> str:
    items = '\n'.join(
        f'<proxy:proxyUri><atom:link href={quoteattr(uri)} rel="{RELATION_PROXY_URI}"/></proxy:proxyUri>'
        for uri in proxy_uris
    )

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<proxy:proxyUris xmlns:proxy="{XMLNS_PROXY}" xmlns:atom="{XMLNS_ATOM}">
{items}
</proxy:proxyUris>'''


def _get_resolved_uri(mapping: ElementTree.Element) -> Optional[str]:
    for link in mapping.findall(f'{{{XMLNS_ATOM}}}link'):
        if link.get('rel') == RELATION_URI:
            return link.get('href')

    return None


def resolve_proxy_uris(connection: Connection, proxy_uris: List[str]) -> List[Optional[str]]:
    """Returns the real URIs of the given proxy URIs in the same order;
       None stands for the proxies which ADT failed to resolve.
    """

    if not proxy_uris:
        return []

    resp = connection.execute(
        'POST',
        PROXY_URI_MAPPINGS_URI,
        accept=MAPPINGS_MIME_TYPE,
        content_type=PROXY_URIS_MIME_TYPE,
        body=_build_request(proxy_uris)
    )

    mappings = ElementTree.fromstring(resp.text).findall(f'{{{XMLNS_PROXY}}}proxyUriMapping')

    # The results must be paired by position because ADT is free to return
    # the proxy URI with different percent-encoding.
    if len(mappings) != len(proxy_uris):
        raise SAPCliError(f'ADT resolved {len(mappings)} of {len(proxy_uris)} proxy URIs')

    return [_get_resolved_uri(mapping) for mapping in mappings]
