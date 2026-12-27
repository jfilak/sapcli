"""Test fixtures for the ADT element info module

The responses of POST /sap/bc/adt/abapsource/codecompletion/elementinfo?fullname=...
recorded on 2026-12-27 on SAP_BASIS 816, pretty-printed (ADT sends them in one line).
"""

# \FU:TMS_CFG_READ_LOCAL_CONFIG
ELEMENT_INFO_FUNCTION_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:type="FUGR/FF" adtcore:name="TMS_CFG_READ_LOCAL_CONFIG">
  <abapsource:properties/>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CFU%3ATMS_CFG_READ_LOCAL_CONFIG" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="IV_WITH_TEXT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">true</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE STMS_FLAG</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="IV_NO_BUFFER">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">true</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE STMS_FLAG</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="EV_SYSTEM_NAME">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">exporting</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE TMSSYSNAM</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="EV_DOMAIN_NAME">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">exporting</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE TMSDOMNAM</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="EV_IS_A_CLIENT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">exporting</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE STMS_FLAG</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="EV_IS_A_CONTROLLER">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">exporting</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE STMS_FLAG</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="ES_CONF">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">exporting</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE TMSMCONF</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FEX" adtcore:name="TMS_IS_NOT_CONFIGURED">
    <abapsource:properties>
      <abapsource:entry abapsource:key="resumable">false</abapsource:entry>
      <abapsource:entry abapsource:key="classException">false</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FEX" adtcore:name="TMS_IS_NOT_ACTIVE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="resumable">false</abapsource:entry>
      <abapsource:entry abapsource:key="classException">false</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \FU:RFC_READ_TABLE - only some of the components
ELEMENT_INFO_FUNCTION_TABLES_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:type="FUGR/FF" adtcore:name="RFC_READ_TABLE">
  <abapsource:properties/>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CFU%3ARFC_READ_TABLE" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="QUERY_TABLE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">false</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">true</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE TABNAME</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Table read</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="DELIMITER">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">true</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE SO_TEXT001</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
      <abapsource:entry abapsource:key="paramDefaultValue">SPACE</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Sign for indicating field limits in DATA</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="ET_DATA">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">exporting</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">true</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE SDTI_RESULT_TAB</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FFP" adtcore:name="OPTIONS">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">tables</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE STANDARD TABLE OF RFC_DB_OPT WITH HEADER LINE</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Selection entries, &quot;WHERE clauses&quot; (in)</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="FUGR/FEX" adtcore:name="TABLE_NOT_AVAILABLE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="resumable">false</abapsource:entry>
      <abapsource:entry abapsource:key="classException">false</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">QUERY_TABLE not active in Dictionary</abapsource:documentation>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:CL_MESSAGE
ELEMENT_INFO_CLASS_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:type="CLAS/OC" adtcore:name="CL_MESSAGE">
  <abapsource:properties>
    <abapsource:entry abapsource:key="visibility">global</abapsource:entry>
    <abapsource:entry abapsource:key="instantiation">public</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Abstract Superclasses for Messages</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3ACL_MESSAGE" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="INTF/OI" adtcore:name="IF_MESSAGE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="visibility">global</abapsource:entry>
      <abapsource:entry abapsource:key="instantiation">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Part of Interface for Accessing Message Texts</abapsource:documentation>
    <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="adtcom:/sap/bc/adt/documentation/sapscript/documents/if/if_message?language=e&amp;mode=adteleminfo" rel="http://www.sap.com/adt/relations/longtext" type="text/html"/>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="CONSTRUCTOR">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="constructor">true</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Constructor</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="CREATE_FOR_EXCEPTION">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">static</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Generates a message for the exception entered</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="GET_CLASS_NAME">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">returns the class name of this instance</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="GET_LONGTEXT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Returns message long text</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="GET_LONGTEXT_INSTANCE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">returns the object representing the long text</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="GET_RAW_TEXT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Returns output text of long text (contains placeholder)</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="GET_TEXT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Returns message short text</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="GET_TEXT_FOR_EXCEPTION">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">static</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Returns text of an exception (service routine for CX_ROOT)</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="SET_LANGUAGE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">sets the message language</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="SET_SUBSTITUTION_TABLE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Sets the table of placeholder replacements</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OM" adtcore:name="SPEAK_ABOUT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Attributes of object entered will be added to the message</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OA" adtcore:name="LANGUAGE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE SYLANGU</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
      <abapsource:entry abapsource:key="readOnly">true</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Raw Text Language</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OA" adtcore:name="SUBSTITUTION_TABLE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE NAME2VALUE_TABLE</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
      <abapsource:entry abapsource:key="readOnly">true</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Table of placeholder replacements for messages</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/sool" adtcore:type="DEVC/K" adtcore:name="SOOL">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">SOOL</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:/DMO/CL_FLIGHT_LEGACY\ME:CREATE_TRAVEL - only some of the components
ELEMENT_INFO_METHOD_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:type="CLAS/OM" adtcore:name="CREATE_TRAVEL">
  <abapsource:properties>
    <abapsource:entry abapsource:key="level">instance</abapsource:entry>
    <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
  </abapsource:properties>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3A%2FDMO%2FCL_FLIGHT_LEGACY%5CME%3ACREATE_TRAVEL" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="CLAS/OOP" adtcore:name="IS_TRAVEL">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">false</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE /DMO/S_TRAVEL_IN</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OOP" adtcore:name="IT_BOOKING">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE /DMO/T_BOOKING_IN</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OOP" adtcore:name="IV_NUMBERING_MODE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE T_NUMBERING_MODE</abapsource:entry>
      <abapsource:entry abapsource:key="paramDefaultValue">/DMO/IF_FLIGHT_LEGACY=&gt;NUMBERING_MODE-EARLY</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OOP" adtcore:name="ES_TRAVEL">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">exporting</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE /DMO/TRAVEL</abapsource:entry>
      <abapsource:entry abapsource:key="globalType">true</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OOP" adtcore:name="ET_MESSAGES">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">exporting</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE TT_IF_T100_MESSAGE</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:CL_ABAP_TYPEDESCR\ME:DESCRIBE_BY_NAME
ELEMENT_INFO_METHOD_DOC_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:type="CLAS/OM" adtcore:name="DESCRIBE_BY_NAME">
  <abapsource:properties>
    <abapsource:entry abapsource:key="level">static</abapsource:entry>
    <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Description of the type using relative/absolute name</abapsource:documentation>
  <abapsource:documentation abapsource:rel="abapdoc" abapsource:type="text/html">&lt;p class=&quot;shorttext synchronized&quot;&gt;Description of the type using relative/absolute name&lt;/p&gt;</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="adtcom:/sap/bc/adt/documentation/sapscript/documents/co/cl_abap_typedescr%20%20%20%20%20%20%20%20%20%20%20%20%20describe_by_name?language=e&amp;mode=adteleminfo" rel="http://www.sap.com/adt/relations/longtext" type="text/html"/>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3ACL_ABAP_TYPEDESCR%5CME%3ADESCRIBE_BY_NAME" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="CLAS/OOP" adtcore:name="P_NAME">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">false</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE ANY</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Type name</abapsource:documentation>
    <abapsource:documentation abapsource:rel="abapdoc" abapsource:type="text/html">&lt;p class=&quot;shorttext synchronized&quot;&gt;Type name&lt;/p&gt;</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OOP" adtcore:name="P_DESCR_REF">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">returning</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">true</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE REF TO CL_ABAP_TYPEDESCR</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Reference to description object</abapsource:documentation>
    <abapsource:documentation abapsource:rel="abapdoc" abapsource:type="text/html">&lt;p class=&quot;shorttext synchronized&quot;&gt;Reference to description object&lt;/p&gt;</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="CLAS/OEX" adtcore:name="TYPE_NOT_FOUND">
    <abapsource:properties>
      <abapsource:entry abapsource:key="resumable">false</abapsource:entry>
      <abapsource:entry abapsource:key="classException">false</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Type with name p_name could not be found</abapsource:documentation>
    <abapsource:documentation abapsource:rel="abapdoc" abapsource:type="text/html">&lt;p class=&quot;shorttext synchronized&quot;&gt;Type with name p_name could not be found&lt;/p&gt; When describe_by_name is called by a method with language version ABAP for SAP Cloud Platform, it is checked whether type p_name is released or belongs to the same delivery unit as the caller. When the check fails, an exception cx_sy_rtti_type_not_released is raised.</abapsource:documentation>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:CL_MESSAGE\IN:IF_MESSAGE\ME:GET_TEXT
ELEMENT_INFO_INTF_METHOD_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:type="INTF/IO" adtcore:name="GET_TEXT">
  <abapsource:properties>
    <abapsource:entry abapsource:key="level">instance</abapsource:entry>
    <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Returns message short text</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3ACL_MESSAGE%5CIN%3AIF_MESSAGE%5CME%3AGET_TEXT" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="INTF/IOP" adtcore:name="RESULT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">returning</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">true</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE STRING</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">---</abapsource:documentation>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:IF_MESSAGE
ELEMENT_INFO_INTERFACE_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:type="INTF/OI" adtcore:name="IF_MESSAGE">
  <abapsource:properties>
    <abapsource:entry abapsource:key="visibility">global</abapsource:entry>
    <abapsource:entry abapsource:key="instantiation">public</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Part of Interface for Accessing Message Texts</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="adtcom:/sap/bc/adt/documentation/sapscript/documents/if/if_message?language=e&amp;mode=adteleminfo" rel="http://www.sap.com/adt/relations/longtext" type="text/html"/>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3AIF_MESSAGE" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="INTF/IO" adtcore:name="GET_LONGTEXT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Returns message long text</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="INTF/IO" adtcore:name="GET_TEXT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="level">instance</abapsource:entry>
      <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Returns message short text</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/s_abap_exceptions" adtcore:type="DEVC/K" adtcore:name="S_ABAP_EXCEPTIONS">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">S_ABAP_EXCEPTIONS</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:TMSDOMNAM
ELEMENT_INFO_DTEL_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:uri="/sap/bc/adt/ddic/dataelements/tmsdomnam" adtcore:type="DTEL/DE" adtcore:name="tmsdomnam">
  <abapsource:properties>
    <abapsource:entry abapsource:key="ddicDataType">char</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLength">000010</abapsource:entry>
    <abapsource:entry abapsource:key="ddicHeading">Transport Domain</abapsource:entry>
    <abapsource:entry abapsource:key="ddicHeadingLength">16</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelShort">Domain</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelShortLength">06</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelMedium">Domain</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelMediumLength">06</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelLong">Transport Domain</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelLongLength">16</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">TMS: Transport Domain</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3ATMSDOMNAM" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="DOMA/DD" adtcore:name="tmsdomnam">
    <abapsource:properties/>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/stma" adtcore:type="DEVC/K" adtcore:name="STMA">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">STMA</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:TIMESTAMPL
ELEMENT_INFO_DTEL_DEC_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:uri="/sap/bc/adt/ddic/dataelements/timestampl" adtcore:type="DTEL/DE" adtcore:name="timestampl">
  <abapsource:properties>
    <abapsource:entry abapsource:key="ddicDataType">dec</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLength">000021</abapsource:entry>
    <abapsource:entry abapsource:key="ddicDecimals">000007</abapsource:entry>
    <abapsource:entry abapsource:key="ddicHeading">Time Stamp</abapsource:entry>
    <abapsource:entry abapsource:key="ddicHeadingLength">19</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelShort">Time Stamp</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelShortLength">10</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelMedium">Time Stamp</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelMediumLength">15</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelLong">Time Stamp</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLabelLongLength">20</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">UTC Time Stamp in Long Form (YYYYMMDDhhmmssmmmuuun)</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="adtcom:/sap/bc/adt/documentation/sapscript/documents/de/timestampl?language=e&amp;mode=adteleminfo" rel="http://www.sap.com/adt/relations/longtext" type="text/html"/>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3ATIMESTAMPL" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="DOMA/DD" adtcore:name="tzntstmpl">
    <abapsource:properties/>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/sztz" adtcore:type="DEVC/K" adtcore:name="SZTZ">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">SZTZ</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \DO:XFELD
ELEMENT_INFO_DOMAIN_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:uri="/sap/bc/adt/ddic/domains/xfeld" adtcore:type="DOMA/DD" adtcore:name="xfeld">
  <abapsource:properties>
    <abapsource:entry abapsource:key="ddicDataType">char</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLength">000001</abapsource:entry>
    <abapsource:entry abapsource:key="ddicSupportLowerCase">true</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLowerCaseOn">false</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Yes/No field</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CDO%3AXFELD" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo>
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicDomaValue">'X'</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDomaValueText">Yes</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo>
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicDomaValue">' '</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDomaValueText">No</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/suti" adtcore:type="DEVC/K" adtcore:name="SUTI">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">SUTI</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \DO:S_CARR_ID
ELEMENT_INFO_DOMAIN_TABLE_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:uri="/sap/bc/adt/ddic/domains/s_carr_id" adtcore:type="DOMA/DD" adtcore:name="s_carr_id">
  <abapsource:properties>
    <abapsource:entry abapsource:key="ddicDataType">char</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLength">000003</abapsource:entry>
    <abapsource:entry abapsource:key="ddicSupportLowerCase">true</abapsource:entry>
    <abapsource:entry abapsource:key="ddicLowerCaseOn">false</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Airline ID</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CDO%3AS_CARR_ID" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="TABL/DT" adtcore:name="scarr">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicValueTable">true</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/sapbc_datamodel" adtcore:type="DEVC/K" adtcore:name="SAPBC_DATAMODEL">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">SAPBC_DATAMODEL</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:/DMO/TRAVEL - only some of the components
ELEMENT_INFO_TABLE_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:uri="/sap/bc/adt/ddic/tables/%2fdmo%2ftravel" adtcore:type="TABL/DT" adtcore:name="/dmo/travel">
  <abapsource:properties/>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Flight Reference Scenario: Managing Travels</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3A%2FDMO%2FTRAVEL" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="TABL/DTF" adtcore:name="client">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicIsKey">true</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataType">clnt</abapsource:entry>
      <abapsource:entry abapsource:key="ddicLength">000003</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="TABL/DTF" adtcore:name="travel_id">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicIsKey">true</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataElement">/dmo/travel_id</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataType">numc</abapsource:entry>
      <abapsource:entry abapsource:key="ddicLength">000008</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Flight Reference Scenario: Travel ID</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/ddic/structures/%2fdmo%2ftravel_data/source/main" adtcore:type="TABL/DS" adtcore:name=".include">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicIncludeName">/dmo/travel_data</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Flight Reference Scenario: Managing Travels - Data Include</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="TABL/DTF" adtcore:name="agency_id">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicIsKey">false</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataElement">/dmo/agency_id</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataType">numc</abapsource:entry>
      <abapsource:entry abapsource:key="ddicLength">000006</abapsource:entry>
      <abapsource:entry abapsource:key="ddicIsPartOfInclude">/dmo/travel_data</abapsource:entry>
      <abapsource:entry abapsource:key="ddicIncludeHierarchyLevel">1</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Flight Reference Scenario: Agency ID</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="TABL/DTF" adtcore:name="booking_fee">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicIsKey">false</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataElement">/dmo/booking_fee</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataType">curr</abapsource:entry>
      <abapsource:entry abapsource:key="ddicLength">000016</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDecimals">000002</abapsource:entry>
      <abapsource:entry abapsource:key="ddicIsPartOfInclude">/dmo/travel_data</abapsource:entry>
      <abapsource:entry abapsource:key="ddicIncludeHierarchyLevel">1</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Flight Reference Scenario: Booking Fee</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/ddic/structures/%2fdmo%2ftravel_admin/source/main" adtcore:type="TABL/DS" adtcore:name=".include">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicIncludeName">/dmo/travel_admin</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Flight Reference Scenario: Managing Travels - Admin Include</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/%2fdmo%2fflight_legacy" adtcore:type="DEVC/K" adtcore:name="/DMO/FLIGHT_LEGACY">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">/DMO/FLIGHT_LEGACY</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:BAPIRET2 - only some of the components
ELEMENT_INFO_STRUCTURE_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:uri="/sap/bc/adt/ddic/structures/bapiret2" adtcore:type="TABL/DS" adtcore:name="bapiret2">
  <abapsource:properties/>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Return Parameter</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3ABAPIRET2" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="TABL/DTF" adtcore:name="type">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicIsKey">false</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataElement">bapi_mtype</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataType">char</abapsource:entry>
      <abapsource:entry abapsource:key="ddicLength">000001</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Message type: S Success, E Error, W Warning, I Info, A Abort</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="TABL/DTF" adtcore:name="id">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicIsKey">false</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataElement">symsgid</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataType">char</abapsource:entry>
      <abapsource:entry abapsource:key="ddicLength">000020</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Message Class</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="TABL/DTF" adtcore:name="message">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicIsKey">false</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataElement">bapi_msg</abapsource:entry>
      <abapsource:entry abapsource:key="ddicDataType">char</abapsource:entry>
      <abapsource:entry abapsource:key="ddicLength">000220</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Message Text</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/sbf_bapi" adtcore:type="DEVC/K" adtcore:name="SBF_BAPI">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">SBF_BAPI</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:BAPIRET2_T
ELEMENT_INFO_TABLETYPE_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:uri="/sap/bc/adt/ddic/tabletypes/bapiret2_t" adtcore:type="TTYP/DA" adtcore:name="bapiret2_t">
  <abapsource:properties>
    <abapsource:entry abapsource:key="ddicAccessMode">Standard Table</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Return table</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3ABAPIRET2_T" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="TABL/DS" adtcore:name="bapiret2">
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicRowType">X</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/sdfm" adtcore:type="DEVC/K" adtcore:name="SDFM">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">SDFM</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:STRINGTAB
ELEMENT_INFO_TABLETYPE_BUILTIN_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:uri="/sap/bc/adt/ddic/tabletypes/stringtab" adtcore:type="TTYP/DA" adtcore:name="stringtab">
  <abapsource:properties>
    <abapsource:entry abapsource:key="ddicAccessMode">Standard Table</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Table with Strings</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3ASTRINGTAB" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo>
    <abapsource:properties>
      <abapsource:entry abapsource:key="ddicRowType">X</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:uri="/sap/bc/adt/packages/sldapsync" adtcore:type="DEVC/K" adtcore:name="SLDAPSYNC">
    <abapsource:properties>
      <abapsource:entry abapsource:key="parentName">SLDAPSYNC</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:IF_HTTP_CLIENT\ME:SEND
ELEMENT_INFO_INTF_METHOD_EXC_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:type="INTF/IO" adtcore:name="SEND">
  <abapsource:properties>
    <abapsource:entry abapsource:key="level">instance</abapsource:entry>
    <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
  </abapsource:properties>
  <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Structure of HTTP connection and dispatch of data</abapsource:documentation>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="adtcom:/sap/bc/adt/documentation/sapscript/documents/io/if_http_client%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20%20send?language=e&amp;mode=adteleminfo" rel="http://www.sap.com/adt/relations/longtext" type="text/html"/>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3AIF_HTTP_CLIENT%5CME%3ASEND" rel="http://www.sap.com/adt/relations/navigation"/>
  <abapsource:elementInfo adtcore:type="INTF/IOP" adtcore:name="REQUEST_SSE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">false</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE ABAP_BOOL</abapsource:entry>
      <abapsource:entry abapsource:key="paramDefaultValue">ABAP_FALSE</abapsource:entry>
    </abapsource:properties>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="INTF/IOP" adtcore:name="TIMEOUT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="paramType">importing</abapsource:entry>
      <abapsource:entry abapsource:key="optional">true</abapsource:entry>
      <abapsource:entry abapsource:key="byValue">false</abapsource:entry>
      <abapsource:entry abapsource:key="preferred">true</abapsource:entry>
      <abapsource:entry abapsource:key="abapType">TYPE I</abapsource:entry>
      <abapsource:entry abapsource:key="paramDefaultValue">CO_TIMEOUT_DEFAULT</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Timeout of response waiting time</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="INTF/IEX" adtcore:name="HTTP_COMMUNICATION_FAILURE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="resumable">false</abapsource:entry>
      <abapsource:entry abapsource:key="classException">false</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Communication Error</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="INTF/IEX" adtcore:name="HTTP_INVALID_STATE">
    <abapsource:properties>
      <abapsource:entry abapsource:key="resumable">false</abapsource:entry>
      <abapsource:entry abapsource:key="classException">false</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Invalid state</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="INTF/IEX" adtcore:name="HTTP_PROCESSING_FAILED">
    <abapsource:properties>
      <abapsource:entry abapsource:key="resumable">false</abapsource:entry>
      <abapsource:entry abapsource:key="classException">false</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Error when processing method</abapsource:documentation>
  </abapsource:elementInfo>
  <abapsource:elementInfo adtcore:type="INTF/IEX" adtcore:name="HTTP_INVALID_TIMEOUT">
    <abapsource:properties>
      <abapsource:entry abapsource:key="resumable">false</abapsource:entry>
      <abapsource:entry abapsource:key="classException">false</abapsource:entry>
    </abapsource:properties>
    <abapsource:documentation abapsource:rel="shorttext" abapsource:type="text/plain">Invalid Time Entry</abapsource:documentation>
  </abapsource:elementInfo>
</abapsource:elementInfo>
'''

# \TY:ABAP_BOOL
ELEMENT_INFO_TYPEGROUP_XML = \
r'''<?xml version="1.0" encoding="utf-8"?>
<abapsource:elementInfo xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" adtcore:type="DTEL/DE" adtcore:name="ABAP_BOOL">
  <abapsource:properties>
    <abapsource:entry abapsource:key="visibility">public</abapsource:entry>
    <abapsource:entry abapsource:key="kind">value</abapsource:entry>
    <abapsource:entry abapsource:key="abapType">TYPE C LENGTH 1</abapsource:entry>
  </abapsource:properties>
  <atom:link xmlns:atom="http://www.w3.org/2005/Atom" href="/sap/bc/adt/navigation/target?fullname=%5CTY%3AABAP_BOOL" rel="http://www.sap.com/adt/relations/navigation"/>
</abapsource:elementInfo>
'''
