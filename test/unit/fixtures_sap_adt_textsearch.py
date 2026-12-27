"""Responses of the ADT resource textsearch"""

METHOD_PROXY_URI = '/sap/bc/adt/repository/proxyurimappings?id=sedi.include&content=ZCL_FABULOUS_JAKUB%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3dCM001%23start%3d3%2c0'

ERROR_NOT_SUPPORTED_SEARCH = '''<?xml version="1.0" encoding="utf-8"?><exc:exception xmlns:exc="http://www.sap.com/abapxml/types/communicationframework"><namespace id="com.sap.adt.ris"/><type id="ABAP Text Search Resource Error"/><message lang="EN">Source Search is not supported.</message><localizedMessage lang="EN">Source Search is not supported.</localizedMessage><properties><entry key="T100KEY-ID">SRIS_SEARCH</entry><entry key="T100KEY-NO">006</entry></properties></exc:exception>'''

ERROR_NOT_SUPPORTED_CHECK = '''<?xml version="1.0" encoding="utf-8"?><exc:exception xmlns:exc="http://www.sap.com/abapxml/types/communicationframework"><namespace id="com.sap.adt"/><type id="ExceptionActionNotSupported"/><message lang="EN">The action is not supported</message><localizedMessage lang="EN">The action is not supported</localizedMessage><properties><entry key="T100KEY-ID">SADT_REST</entry><entry key="T100KEY-NO">020</entry></properties></exc:exception>'''

ERROR_PACKAGE_NOT_FOUND = '''<?xml version="1.0" encoding="utf-8"?><exc:exception xmlns:exc="http://www.sap.com/abapxml/types/communicationframework"><namespace id="com.sap.adt"/><type id="ExceptionInvalidData"/><message lang="EN">Package ZVICTORIOUS could not be found.</message><localizedMessage lang="EN">Package ZVICTORIOUS could not be found.</localizedMessage><properties/></exc:exception>'''

RESPONSE_EMPTY = '''<?xml version="1.0" encoding="utf-8"?><textsearch:textSearchResult numberOfResults="0" totalNumberOfResults="0" queryTimeMillis="0" xmlns:textsearch="http://www.sap.com/adt/ris/textsearch"><textsearch:textSearchObjects/></textsearch:textSearchResult>'''

# The format of the results was captured on SAP_BASIS 816. The packages are
# only parents of the found objects and hence they do not have any text lines.
RESPONSE_HITS = '''<?xml version="1.0" encoding="utf-8"?><textsearch:textSearchResult numberOfResults="3" totalNumberOfResults="3" queryTimeMillis="0" xmlns:textsearch="http://www.sap.com/adt/ris/textsearch"><textsearch:textSearchObjects>\
<textsearch:textSearchObject uri="/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&amp;content=objectType%3aCLASOM%2cobjectName%3aWIN%2cenclosingObjectName%3aZCL_FABULOUS_JAKUB" parentUri="/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&amp;content=objectType%3aCLASOC%2cobjectName%3aZCL_FABULOUS_JAKUB" isResult="false"><textsearch:adtMainObject adtcore:responsible="DEVELOPER" adtcore:name="WIN" adtcore:type="CLAS/OM" adtcore:changedBy="DEVELOPER" adtcore:description="Method" xmlns:adtcore="http://www.sap.com/adt/core"/><textsearch:textLines>\
<textsearch:textLine uri="/sap/bc/adt/repository/proxyurimappings?id=sedi.include&amp;content=ZCL_FABULOUS_JAKUB%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3dCM001%23start%3d3%2c0"><textsearch:content>... ASSIGN the_best TO &lt;b&gt;. DATA(&lt;b&gt;victorious&lt;/b&gt;) = |&lt;b&gt;Victorious&lt;/b&gt;|....</textsearch:content></textsearch:textLine>\
<textsearch:textLine uri="/sap/bc/adt/repository/proxyurimappings?id=sedi.include&amp;content=ZCL_FABULOUS_JAKUB%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3dCM001%23start%3d5%2c0"><textsearch:content>... out-&gt;write( &lt;b&gt;victorious&lt;/b&gt; ).
...</textsearch:content></textsearch:textLine>\
<textsearch:textLine uri="/sap/bc/adt/repository/proxyurimappings?id=sedi.include&amp;content=ZCL_FABULOUS_JAKUB%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3d%3dCM001%23start%3d6%2c0"><textsearch:content>... &lt;more matches exist&gt;...</textsearch:content></textsearch:textLine></textsearch:textLines></textsearch:textSearchObject>\
<textsearch:textSearchObject uri="/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&amp;content=objectType%3aDEVCK%2cobjectName%3a$AWESOME_SAPCLI" isResult="false"><textsearch:adtMainObject adtcore:name="$AWESOME_SAPCLI" adtcore:type="DEVC/K" adtcore:description="Package" xmlns:adtcore="http://www.sap.com/adt/core"/></textsearch:textSearchObject>\
<textsearch:textSearchObject uri="/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&amp;content=objectType%3aMSAGNN%2cobjectName%3a006%2cenclosingObjectName%3aZAWESOME_SAPCLI" isResult="false"><textsearch:adtMainObject adtcore:name="006" adtcore:type="MSAG/NN" adtcore:description="Message" xmlns:adtcore="http://www.sap.com/adt/core"/><textsearch:textLines>\
<textsearch:textLine uri="/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&amp;content=objectType%3aMSAGNN%2cobjectName%3a006%2cenclosingObjectName%3aZAWESOME_SAPCLI"><textsearch:content>Jakub is &lt;b&gt;victorious&lt;/b&gt; </textsearch:content></textsearch:textLine></textsearch:textLines></textsearch:textSearchObject>\
</textsearch:textSearchObjects></textsearch:textSearchResult>'''

# The total number -1 stands for more results; the real URI is used if ADT can find it cheaply
RESPONSE_MORE_RESULTS = '''<?xml version="1.0" encoding="utf-8"?><textsearch:textSearchResult numberOfResults="1" totalNumberOfResults="-1" queryTimeMillis="0" xmlns:textsearch="http://www.sap.com/adt/ris/textsearch"><textsearch:textSearchObjects>\
<textsearch:textSearchObject uri="/sap/bc/adt/programs/programs/zawesome_sapcli" isResult="false"><textsearch:adtMainObject adtcore:name="ZAWESOME_SAPCLI" adtcore:type="PROG/P" adtcore:description="Program" xmlns:adtcore="http://www.sap.com/adt/core"/><textsearch:textLines>\
<textsearch:textLine uri="/sap/bc/adt/programs/programs/zawesome_sapcli/source/main#start=12,0"><textsearch:content>12: WRITE &lt;b&gt;victorious&lt;/b&gt;.... (inactive)</textsearch:content></textsearch:textLine></textsearch:textLines></textsearch:textSearchObject>\
</textsearch:textSearchObjects></textsearch:textSearchResult>'''

# Captured: ADT does not return the position in the resolved URIs of access controls.
# The last line ends with two ellipses if the database did not return all matches.
RESPONSE_ACCESS_CONTROL = '''<?xml version="1.0" encoding="utf-8"?><textsearch:textSearchResult numberOfResults="1" totalNumberOfResults="1" queryTimeMillis="0" xmlns:textsearch="http://www.sap.com/adt/ris/textsearch"><textsearch:textSearchObjects>\
<textsearch:textSearchObject uri="/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&amp;content=objectType%3aDCLSDL%2cobjectName%3aZI_VICTORIOUS" isResult="false"><textsearch:adtMainObject adtcore:responsible="DEVELOPER" adtcore:name="ZI_VICTORIOUS" adtcore:type="DCLS/DL" adtcore:changedBy="DEVELOPER" adtcore:description="Access Control" xmlns:adtcore="http://www.sap.com/adt/core"/><textsearch:textLines>\
<textsearch:textLine uri="/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&amp;content=objectType%3aDCLSDL%2cobjectName%3aZI_VICTORIOUS%2cposition%3a5"><textsearch:content>... where ( Winner ) = aspect &lt;b&gt;pfcg_auth&lt;/b&gt;( zwinner, zwinner, ACTVT = '03' );...</textsearch:content></textsearch:textLine>\
<textsearch:textLine uri="/sap/bc/adt/repository/proxyurimappings?id=sris.objectType&amp;content=objectType%3aDCLSDL%2cobjectName%3aZI_VICTORIOUS%2cposition%3a9"><textsearch:content>... or aspect &lt;b&gt;pfcg_auth&lt;/b&gt;( zgenius );
......</textsearch:content></textsearch:textLine></textsearch:textLines></textsearch:textSearchObject>\
</textsearch:textSearchObjects></textsearch:textSearchResult>'''
