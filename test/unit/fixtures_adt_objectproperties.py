"""ADT Object Properties fixtures"""

OBJECT_PROPERTIES_MIME = 'application/vnd.sap.adt.repository.objproperties.result.v1+xml'

PROGRAM_NAME = 'ZAWESOME_SAPCLI'

GET_PROGRAM_ADT_XML = f'''<?xml version="1.0" encoding="utf-8"?>
<program:abapProgram xmlns:program="http://www.sap.com/adt/programs/programs" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:adtcore="http://www.sap.com/adt/core" program:lockedByEditor="false" program:programType="executableProgram" abapsource:sourceUri="source/main" abapsource:fixPointArithmetic="true" abapsource:activeUnicodeCheck="true" adtcore:responsible="JAKUB" adtcore:masterLanguage="EN" adtcore:masterSystem="A4H" adtcore:abapLanguageVersion="standard" adtcore:name="{PROGRAM_NAME}" adtcore:type="PROG/P" adtcore:changedAt="2026-11-03T18:12:10Z" adtcore:version="active" adtcore:createdAt="2026-11-01T00:00:00Z" adtcore:changedBy="JAKUB" adtcore:createdBy="FILAK" adtcore:description="This project is fantastic." adtcore:language="EN">
  <adtcore:packageRef adtcore:uri="/sap/bc/adt/packages/zvictorious" adtcore:type="DEVC/K" adtcore:name="ZVICTORIOUS"/>
</program:abapProgram>
'''

PROGRAM_OBJECT_PROPERTIES_XML = f'''<?xml version="1.0" encoding="utf-8"?>
<opr:objectProperties xmlns:opr="http://www.sap.com/adt/ris/objectProperties">
  <opr:object text="This project is fantastic." name="{PROGRAM_NAME}" package="ZVICTORIOUS" type="PROG/P" expandable="true">
    <atom:link href="/sap/bc/adt/programs/programs/zawesome_sapcli" rel="http://www.sap.com/adt/relations/objects" title="ADT Object Reference" xmlns:atom="http://www.w3.org/2005/Atom"/>
  </opr:object>
  <opr:property facet="APPL" name="BC" displayName="BC" text="Basis Components" hasChildrenOfSameFacet="true"/>
  <opr:property facet="APPL" name="BC-WIN" displayName="BC-WIN" text="Calisthenics &amp; Philosophy"/>
  <opr:property facet="PACKAGE" name="ZVICTORIOUS" displayName="ZVICTORIOUS">
    <atom:link href="/sap/bc/adt/packages/zvictorious" rel="http://www.sap.com/adt/relations/packages" type="application/vnd.sap.sapgui" title="ADT Object Reference" xmlns:atom="http://www.w3.org/2005/Atom"/>
  </opr:property>
  <opr:property facet="API" name="RELEASED" displayName="RELEASED"/>
  <opr:property facet="API" name="RELEASED" displayName="RELEASED"/>
  <opr:property facet="COMP" name="HOME" displayName="HOME" text="Customer Developments"/>
  <opr:property facet="ABAPLV" name="STANDARD" displayName="Standard ABAP"/>
</opr:objectProperties>
'''

# ADT describes the parent Function Group for Function Modules and Function Includes
FUNCTION_GROUP_OBJECT_PROPERTIES_XML = '''<?xml version="1.0" encoding="utf-8"?>
<opr:objectProperties xmlns:opr="http://www.sap.com/adt/ris/objectProperties">
  <opr:object text="Group of champions" name="ZFG_HELLO_WORLD" package="$TEST" type="FUGR/F" expandable="true"/>
  <opr:property facet="APPL" name="-" displayName="-" text="No application component assigned"/>
  <opr:property facet="API" name="NOT_RELEASED" displayName="NOT_RELEASED"/>
  <opr:property facet="COMP" name="LOCAL" displayName="LOCAL" text="Local Development"/>
  <opr:property facet="ABAPLV" name="STANDARD" displayName="Standard ABAP"/>
</opr:objectProperties>
'''

PACKAGE_OBJECT_PROPERTIES_XML = '''<?xml version="1.0" encoding="utf-8"?>
<opr:objectProperties xmlns:opr="http://www.sap.com/adt/ris/objectProperties">
  <opr:object text="This is a package" name="$IAMTHEKING" package="" type="DEVC/K" expandable="true"/>
  <opr:property facet="APPL" name="-" displayName="-" text="No application component assigned"/>
  <opr:property facet="API" name="NOT_RELEASED" displayName="NOT_RELEASED"/>
  <opr:property facet="COMP" name="LOCAL" displayName="LOCAL" text="Local Development"/>
  <opr:property facet="ABAPLV" name="STANDARD" displayName="Standard ABAP"/>
</opr:objectProperties>
'''

ERROR_XML_RESOURCE_NOT_FOUND = '<?xml version="1.0" encoding="utf-8"?><exc:exception xmlns:exc="http://www.sap.com/abapxml/types/communicationframework"><namespace id="com.sap.adt"/><type id="ExceptionResourceNotFound"/><message lang="EN">Resource does not exist.</message><localizedMessage lang="EN">Resource does not exist.</localizedMessage><properties/></exc:exception>'
