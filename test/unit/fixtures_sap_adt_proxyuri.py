"""Proxy URI mappings captured on SAP_BASIS 816 with fabulous object names"""

METHOD_PROXY_URI = '/sap/bc/adt/repository/proxyurimappings?id=sedi.include&content=ZCL_FABULOUS_JAKUB%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3dCM001%23start%3d3%2c0'
MESSAGE_PROXY_URI = '/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&content=objectType%3aMSAGNN%2cobjectName%3a006%2cenclosingObjectName%3aZAWESOME_SAPCLI'

METHOD_URI = '/sap/bc/adt/oo/classes/zcl_fabulous_jakub/source/main#start=46,0'
MESSAGE_URI = '/sap/bc/adt/messageclass/zawesome_sapcli/messages/006'

# & of the proxies is escaped
PROXY_URIS_REQUEST = '''<?xml version="1.0" encoding="UTF-8"?>
<proxy:proxyUris xmlns:proxy="http://www.sap.com/adt/repository/proxyuri" xmlns:atom="http://www.w3.org/2005/Atom">
<proxy:proxyUri><atom:link href="/sap/bc/adt/repository/proxyurimappings?id=sedi.include&amp;content=ZCL_FABULOUS_JAKUB%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3dCM001%23start%3d3%2c0" rel="http://www.sap.com/adt/categories/repository/proxyuris"/></proxy:proxyUri>
<proxy:proxyUri><atom:link href="/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&amp;content=objectType%3aMSAGNN%2cobjectName%3a006%2cenclosingObjectName%3aZAWESOME_SAPCLI" rel="http://www.sap.com/adt/categories/repository/proxyuris"/></proxy:proxyUri>
</proxy:proxyUris>'''

METHOD_MAPPING = f'''<proxy:proxyUriMapping><atom:link href="{METHOD_PROXY_URI.replace('&', '&amp;')}" rel="http://www.sap.com/adt/categories/repository/proxyuris" xmlns:atom="http://www.w3.org/2005/Atom"/><atom:link href="{METHOD_URI}" rel="http://www.sap.com/adt/categories/uri" xmlns:atom="http://www.w3.org/2005/Atom"/></proxy:proxyUriMapping>'''
MESSAGE_MAPPING = f'''<proxy:proxyUriMapping><atom:link href="{MESSAGE_PROXY_URI.replace('&', '&amp;')}" rel="http://www.sap.com/adt/categories/repository/proxyuris" xmlns:atom="http://www.w3.org/2005/Atom"/><atom:link href="{MESSAGE_URI}" rel="http://www.sap.com/adt/categories/uri" xmlns:atom="http://www.w3.org/2005/Atom"/></proxy:proxyUriMapping>'''
FAILED_MAPPING = f'''<proxy:proxyUriMapping><atom:link href="{MESSAGE_PROXY_URI.replace('&', '&amp;')}" rel="http://www.sap.com/adt/categories/repository/proxyuris" xmlns:atom="http://www.w3.org/2005/Atom"/><statusMessage severity="error" message="Mapping failed"/></proxy:proxyUriMapping>'''


def proxy_uri_mappings(*mappings):
    """Returns the response with the given mappings"""

    return ('<?xml version="1.0" encoding="utf-8"?>'
            '<proxy:proxyUriMappings xmlns:proxy="http://www.sap.com/adt/repository/proxyuri">'
            + ''.join(mappings) + '</proxy:proxyUriMappings>')
