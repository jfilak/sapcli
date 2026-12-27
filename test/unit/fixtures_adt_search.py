"""Fixtures of ADT quick search responses"""

SEARCH_RESPONSE_EMPTY_XML = '''<?xml version="1.0" encoding="utf-8"?>
<adtcore:objectReferences xmlns:adtcore="http://www.sap.com/adt/core"/>
'''

# ADT returns all subtypes of Enhancement Implementations
SEARCH_RESPONSE_ENHO_XML = '''<?xml version="1.0" encoding="utf-8"?>
<adtcore:objectReferences xmlns:adtcore="http://www.sap.com/adt/core">
  <adtcore:objectReference adtcore:uri="/sap/bc/adt/enhancements/enhoxhh/awesome_source_plugin" adtcore:type="ENHO/XHH" adtcore:name="AWESOME_SOURCE_PLUGIN" adtcore:packageName="CALISTHENICS" adtcore:description="Pull up the source"/>
  <adtcore:objectReference adtcore:uri="/sap/bc/adt/enhancements/enhoxhb/awesome_victory" adtcore:type="ENHO/XHB" adtcore:name="AWESOME_VICTORY" adtcore:packageName="CALISTHENICS" adtcore:description="Jakub is handsome genius"/>
</adtcore:objectReferences>
'''

# ADT does not return descriptions if the type is requested including the subtype
SEARCH_RESPONSE_TABL_DT_XML = '''<?xml version="1.0" encoding="utf-8"?>
<adtcore:objectReferences xmlns:adtcore="http://www.sap.com/adt/core">
  <adtcore:objectReference adtcore:uri="/sap/bc/adt/ddic/tables/awesome_pullups" adtcore:type="TABL/DT" adtcore:name="AWESOME_PULLUPS"/>
</adtcore:objectReferences>
'''
