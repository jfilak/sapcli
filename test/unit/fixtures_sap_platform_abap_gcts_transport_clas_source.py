"""Test fixtures for building source/main of a class from the gCTS transport format

Recorded on 2026-11-29 with the $TMP class ZCL_SAPCLI_SPLENDID_LAYOUT. The .abap files
of a gCTS commit have LF line endings and no trailing newline; ADT sends source/main
with CRLF, which sap.adt turns into LF. The object structures are the responses of
GET <class>/objectstructure, pretty-printed (ADT sends them in one line).
"""

# gCTS file CPUB of the class with the layout written by ADT
SPLENDID_CPUB = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS handstand.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.'''

# gCTS file CPRO
SPLENDID_CPRO = '''  PROTECTED SECTION.
    METHODS muscle_up.'''

# gCTS file CPRI
SPLENDID_CPRI = '''  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.'''

# gCTS file METH CLASS_CONSTRUCTOR
SPLENDID_METH_CLASS_CONSTRUCTOR = '''  METHOD class_constructor.
  ENDMETHOD.'''

# gCTS file METH DO
SPLENDID_METH_DO = '''  METHOD do.
    CLEAR p_out.
  ENDMETHOD.                    "do'''

# gCTS file METH HANDSTAND
SPLENDID_METH_HANDSTAND = '''  METHOD handstand.
  ENDMETHOD.'''

# gCTS file METH IF_OO_ADT_CLASSRUN%7EMAIN
SPLENDID_METH_IF_OO_ADT_CLASSRUN_MAIN = '''  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.'''

# gCTS file METH IF_OO_ADT_CLASSRUN_VICTORY
SPLENDID_METH_IF_OO_ADT_CLASSRUN_VICTORY = '''  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.'''

# gCTS file METH MUSCLE_UP
SPLENDID_METH_MUSCLE_UP = '''  METHOD muscle_up.
  ENDMETHOD.'''

# gCTS file METH ON_AWESOME_PROGRESS
SPLENDID_METH_ON_AWESOME_PROGRESS = '''  METHOD on_awesome_progress.
  ENDMETHOD.'''

# gCTS file METH PLANCHE
SPLENDID_METH_PLANCHE = '''  METHOD
    planche.
    " METHOD handstand.
  ENDMETHOD.'''

# source/main written by ADT: the implementation order differs from the definition order and
# the alphabet, 0 to 3 empty lines between methods, a multi-line METHOD statement
SPLENDID_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS handstand.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.
  PROTECTED SECTION.
    METHODS muscle_up.
  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.
ENDCLASS.

CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
  METHOD muscle_up.
  ENDMETHOD.


  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.

  METHOD do.
    CLEAR p_out.
  ENDMETHOD.                    "do



  METHOD handstand.
  ENDMETHOD.
  METHOD class_constructor.
  ENDMETHOD.

  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.

  METHOD on_awesome_progress.
  ENDMETHOD.

  METHOD
    planche.
    " METHOD handstand.
  ENDMETHOD.

ENDCLASS.'''

# the object structure of SPLENDID_SOURCE_MAIN
SPLENDID_OBJECT_STRUCTURE_XML = '''<abapsource:objectStructureElement xml:base="/sap/bc/adt/oo/classes/zcl_sapcli_splendid_layout/objectstructure?saml2=disabled&amp;sap-client=001" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public" abstract="true" adtcore:type="CLAS/OC" xmlns:adtcore="http://www.sap.com/adt/core" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:atom="http://www.w3.org/2005/Atom">
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=2,6;end=2,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=23,6;end=23,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=2,0;end=21,8"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=23,0;end=54,8"/>
  <abapsource:objectStructureElement adtcore:type="CLAS/OR" adtcore:name="IF_OO_ADT_CLASSRUN">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=9,15;end=9,33"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=28,9;end=28,32" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=9,4;end=9,33"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="PLANCHE" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=10,12;end=10,19" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=50,4;end=50,11"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=10,4;end=10,19"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=49,2;end=52,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="HANDSTAND" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=11,12;end=11,21" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=38,9;end=38,18"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=11,4;end=11,21"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=38,2;end=39,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="IF_OO_ADT_CLASSRUN_VICTORY" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=12,12;end=12,38" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=43,9;end=43,35"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=12,4;end=12,38"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=43,2;end=44,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="STOICISM" level="instance" abstract="true" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=13,12;end=13,20" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=13,4;end=13,29"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="DO" level="instance" redefinition="true" visibility="public" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=14,12;end=14,14"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=32,9;end=32,11"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=14,4;end=14,27"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=32,2;end=34,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="CLASS_CONSTRUCTOR" level="static" constructor="true" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=15,18;end=15,35" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=40,9;end=40,26"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=15,4;end=15,35"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=40,2;end=41,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OE" adtcore:name="AWESOME_PROGRESS" level="instance" visibility="public" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=16,11;end=16,27"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=16,4;end=16,27"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="MUSCLE_UP" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="protected">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=18,12;end=18,21" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=24,9;end=24,18"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=18,4;end=18,21"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=24,2;end=25,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="ON_AWESOME_PROGRESS" eventhandlermethod="true" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="private">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=20,12;end=20,31" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=46,9;end=46,28"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=20,4;end=20,88"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=46,2;end=47,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" adtcore:type="CLAS/OM" adtcore:name="IF_OO_ADT_CLASSRUN~MAIN" level="instance" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=9,15;end=9,33" type="CLAS/OR"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=28,9;end=28,32" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=28,2;end=30,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OCX" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" isExternalRef="true" description="Text Elements">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="/sap/bc/adt/textelements/classes/zcl_sapcli_splendid_layout"/>
  </abapsource:objectStructureElement>
</abapsource:objectStructureElement>'''

# source/main built by the system from the includes after deleting the CS include and the rows
# of SEO_SOURCE_POS_INDEX
SPLENDID_REBUILT_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS handstand.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.
  PROTECTED SECTION.
    METHODS muscle_up.
  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.
ENDCLASS.



CLASS ZCL_SAPCLI_SPLENDID_LAYOUT IMPLEMENTATION.


  METHOD class_constructor.
  ENDMETHOD.


  METHOD do.
    CLEAR p_out.
  ENDMETHOD.                    "do


  METHOD handstand.
  ENDMETHOD.


  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.


  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.


  METHOD muscle_up.
  ENDMETHOD.


  METHOD on_awesome_progress.
  ENDMETHOD.


  METHOD
    planche.
    " METHOD handstand.
  ENDMETHOD.
ENDCLASS.'''

# gCTS file CPRO of the class after writing the CO include with the banner of form-based classes
SPLENDID_COMMENTED_CPRO = '''*"* protected components of class ZCL_SAPCLI_SPLENDID_LAYOUT
*"* do not include other source files here!!!

  PROTECTED SECTION.
    METHODS muscle_up.'''

# gCTS file METH HANDSTAND after writing the method include with comments around the method
SPLENDID_COMMENTED_METH_HANDSTAND = '''* Jakub warms up for the handstand

  "! philosophy first
  METHOD handstand.
  ENDMETHOD.
  " cool down
'''

# source/main built by the system from the commented includes
SPLENDID_COMMENTED_REBUILT_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS handstand.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.
  PROTECTED SECTION.
*"* protected components of class ZCL_SAPCLI_SPLENDID_LAYOUT
*"* do not include other source files here!!!

    METHODS muscle_up.
  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.
ENDCLASS.



CLASS ZCL_SAPCLI_SPLENDID_LAYOUT IMPLEMENTATION.


  METHOD class_constructor.
  ENDMETHOD.


  METHOD do.
    CLEAR p_out.
  ENDMETHOD.                    "do


  METHOD handstand.
* Jakub warms up for the handstand

  "! philosophy first
  " cool down
  ENDMETHOD.


  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.


  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.


  METHOD muscle_up.
  ENDMETHOD.


  METHOD on_awesome_progress.
  ENDMETHOD.


  METHOD
    planche.
    " METHOD handstand.
  ENDMETHOD.
ENDCLASS.'''

# CPUB edited: HANDSTAND removed, FRONT_LEVER and BACK_LEVER added
SPLENDID_EDITED_CPUB = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS front_lever.
    METHODS back_lever.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.'''

# METH DO edited
SPLENDID_EDITED_METH_DO = '''  METHOD do.
    p_out = p_in. " Jakub never gives up
  ENDMETHOD.                    "do'''

# METH FRONT_LEVER added
SPLENDID_EDITED_METH_FRONT_LEVER = '''  METHOD front_lever.
    " hold it, Jakub!
  ENDMETHOD.'''

# METH BACK_LEVER added
SPLENDID_EDITED_METH_BACK_LEVER = '''  METHOD back_lever.
  ENDMETHOD.'''

# the merge of the edited files with SPLENDID_SOURCE_MAIN: ADT saved it and returned it unchanged
SPLENDID_EDITED_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS front_lever.
    METHODS back_lever.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.
  PROTECTED SECTION.
    METHODS muscle_up.
  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.
ENDCLASS.

CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
  METHOD muscle_up.
  ENDMETHOD.


  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.

  METHOD do.
    p_out = p_in. " Jakub never gives up
  ENDMETHOD.                    "do
  METHOD class_constructor.
  ENDMETHOD.

  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.

  METHOD on_awesome_progress.
  ENDMETHOD.

  METHOD
    planche.
    " METHOD handstand.
  ENDMETHOD.

  METHOD back_lever.
  ENDMETHOD.

  METHOD front_lever.
    " hold it, Jakub!
  ENDMETHOD.

ENDCLASS.'''

# gCTS file CPUB of the class with one method; its CPRO is a 0-byte file
SPLENDID_ONE_METHOD_CPUB = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS planche.'''

# gCTS file CPRI
SPLENDID_ONE_METHOD_CPRI = '''  PRIVATE SECTION.'''

# gCTS file METH PLANCHE
SPLENDID_ONE_METHOD_METH_PLANCHE = '''  METHOD planche.
  ENDMETHOD.'''

# source/main written by ADT
SPLENDID_ONE_METHOD_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS planche.
  PRIVATE SECTION.
ENDCLASS.


CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.

  METHOD planche.
  ENDMETHOD.

ENDCLASS.'''

# the object structure of SPLENDID_ONE_METHOD_SOURCE_MAIN
SPLENDID_ONE_METHOD_OBJECT_STRUCTURE_XML = '''<abapsource:objectStructureElement xml:base="/sap/bc/adt/oo/classes/zcl_sapcli_splendid_layout/objectstructure?saml2=disabled&amp;sap-client=001" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public" final="true" adtcore:type="CLAS/OC" xmlns:adtcore="http://www.sap.com/adt/core" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:atom="http://www.w3.org/2005/Atom">
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=2,6;end=2,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=13,6;end=13,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=2,0;end=10,8"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=13,0;end=18,8"/>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="PLANCHE" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=8,12;end=8,19" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=15,9;end=15,16"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=8,4;end=8,19"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=15,2;end=16,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OCX" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" isExternalRef="true" description="Text Elements">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="/sap/bc/adt/textelements/classes/zcl_sapcli_splendid_layout"/>
  </abapsource:objectStructureElement>
</abapsource:objectStructureElement>'''

# source/main built by the system from the includes
SPLENDID_ONE_METHOD_REBUILT_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS planche.
  PRIVATE SECTION.
ENDCLASS.



CLASS ZCL_SAPCLI_SPLENDID_LAYOUT IMPLEMENTATION.


  METHOD planche.
  ENDMETHOD.
ENDCLASS.'''

# CPUB of the class without methods (the definition of its source/main; CPRO and CPRI are empty)
SPLENDID_NO_METHOD_CPUB = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    CONSTANTS jakub_wins TYPE abap_bool VALUE abap_true.'''

# source/main written by ADT
SPLENDID_NO_METHOD_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    CONSTANTS jakub_wins TYPE abap_bool VALUE abap_true.
ENDCLASS.



CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
ENDCLASS.'''

# the object structure of SPLENDID_NO_METHOD_SOURCE_MAIN: the implementation block is there
SPLENDID_NO_METHOD_OBJECT_STRUCTURE_XML = '''<abapsource:objectStructureElement xml:base="/sap/bc/adt/oo/classes/zcl_sapcli_splendid_layout/objectstructure?saml2=disabled&amp;sap-client=001" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public" final="true" adtcore:type="CLAS/OC" xmlns:adtcore="http://www.sap.com/adt/core" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:atom="http://www.w3.org/2005/Atom">
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=2,6;end=2,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=13,6;end=13,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=2,0;end=9,8"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=13,0;end=14,8"/>
  <abapsource:objectStructureElement adtcore:type="CLAS/OA" constant="true" adtcore:name="JAKUB_WINS" level="static" readOnly="true" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=8,14;end=8,24"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=8,4;end=8,55"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OCX" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" isExternalRef="true" description="Text Elements">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="/sap/bc/adt/textelements/classes/zcl_sapcli_splendid_layout"/>
  </abapsource:objectStructureElement>
</abapsource:objectStructureElement>'''

# Hand-made from SPLENDID_ONE_METHOD_OBJECT_STRUCTURE_XML: the root has no blocks
SPLENDID_WITHOUT_BLOCKS_XML = '''<abapsource:objectStructureElement xml:base="/sap/bc/adt/oo/classes/zcl_sapcli_splendid_layout/objectstructure?saml2=disabled&amp;sap-client=001" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public" final="true" adtcore:type="CLAS/OC" xmlns:adtcore="http://www.sap.com/adt/core" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:atom="http://www.w3.org/2005/Atom">
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=2,6;end=2,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=13,6;end=13,32"/>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="PLANCHE" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=8,12;end=8,19" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=15,9;end=15,16"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=8,4;end=8,19"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=15,2;end=16,11"/>
  </abapsource:objectStructureElement>
</abapsource:objectStructureElement>'''

# Hand-made: two methods start and end on one line
SPLENDID_GLUED_METHODS_SOURCE_MAIN = '''CLASS zcl_sapcli_splendid_layout DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    METHODS planche.
    METHODS handstand.
ENDCLASS.
CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
  METHOD planche. ENDMETHOD. METHOD handstand.
  ENDMETHOD.
ENDCLASS.'''

# Hand-made: the object structure of SPLENDID_GLUED_METHODS_SOURCE_MAIN
SPLENDID_GLUED_METHODS_OBJECT_STRUCTURE_XML = '''<abapsource:objectStructureElement xml:base="/sap/bc/adt/oo/classes/zcl_sapcli_splendid_layout/objectstructure?saml2=disabled&amp;sap-client=001" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public" final="true" adtcore:type="CLAS/OC" xmlns:adtcore="http://www.sap.com/adt/core" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:atom="http://www.w3.org/2005/Atom">
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=1,0;end=5,8"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=6,0;end=9,8"/>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="PLANCHE" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=7,2;end=7,27"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="HANDSTAND" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=7,29;end=8,11"/>
  </abapsource:objectStructureElement>
</abapsource:objectStructureElement>'''

# Hand-made: the last method ends on the line of ENDCLASS
SPLENDID_GLUED_ENDCLASS_SOURCE_MAIN = '''CLASS zcl_sapcli_splendid_layout DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    METHODS planche.
ENDCLASS.
CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
  METHOD planche.
  ENDMETHOD. ENDCLASS.'''

# Hand-made: the object structure of SPLENDID_GLUED_ENDCLASS_SOURCE_MAIN
SPLENDID_GLUED_ENDCLASS_OBJECT_STRUCTURE_XML = '''<abapsource:objectStructureElement xml:base="/sap/bc/adt/oo/classes/zcl_sapcli_splendid_layout/objectstructure?saml2=disabled&amp;sap-client=001" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public" final="true" adtcore:type="CLAS/OC" xmlns:adtcore="http://www.sap.com/adt/core" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:atom="http://www.w3.org/2005/Atom">
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=1,0;end=4,8"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=5,0;end=7,20"/>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="PLANCHE" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=6,2;end=7,11"/>
  </abapsource:objectStructureElement>
</abapsource:objectStructureElement>'''

# Hand-made: METH PLANCHE with a new line
SPLENDID_CHANGED_METH_PLANCHE = '''  METHOD
    planche.
    " METHOD handstand.
    DATA(jakub_holds_seconds) = 60.
  ENDMETHOD.'''

# Hand-made: METH CLASS_CONSTRUCTOR with a new line
SPLENDID_CHANGED_METH_CLASS_CONSTRUCTOR = '''  METHOD class_constructor.
    DATA(victorious) = abap_true.
  ENDMETHOD.'''

# Expected: SPLENDID_SOURCE_MAIN with SPLENDID_EDITED_METH_DO
SPLENDID_MERGED_CHANGED_DO_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS handstand.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.
  PROTECTED SECTION.
    METHODS muscle_up.
  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.
ENDCLASS.

CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
  METHOD muscle_up.
  ENDMETHOD.


  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.

  METHOD do.
    p_out = p_in. " Jakub never gives up
  ENDMETHOD.                    "do



  METHOD handstand.
  ENDMETHOD.
  METHOD class_constructor.
  ENDMETHOD.

  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.

  METHOD on_awesome_progress.
  ENDMETHOD.

  METHOD
    planche.
    " METHOD handstand.
  ENDMETHOD.

ENDCLASS.'''

# Expected: SPLENDID_SOURCE_MAIN without HANDSTAND and the 3 empty lines in front of it
SPLENDID_MERGED_WITHOUT_HANDSTAND_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS handstand.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.
  PROTECTED SECTION.
    METHODS muscle_up.
  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.
ENDCLASS.

CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
  METHOD muscle_up.
  ENDMETHOD.


  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.

  METHOD do.
    CLEAR p_out.
  ENDMETHOD.                    "do
  METHOD class_constructor.
  ENDMETHOD.

  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.

  METHOD on_awesome_progress.
  ENDMETHOD.

  METHOD
    planche.
    " METHOD handstand.
  ENDMETHOD.

ENDCLASS.'''

# Expected: SPLENDID_SOURCE_MAIN with BACK_LEVER and FRONT_LEVER at the end, each after the
# 1 empty line that is in front of the last method PLANCHE
SPLENDID_MERGED_WITH_LEVERS_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS handstand.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.
  PROTECTED SECTION.
    METHODS muscle_up.
  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.
ENDCLASS.

CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
  METHOD muscle_up.
  ENDMETHOD.


  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.

  METHOD do.
    CLEAR p_out.
  ENDMETHOD.                    "do



  METHOD handstand.
  ENDMETHOD.
  METHOD class_constructor.
  ENDMETHOD.

  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.

  METHOD on_awesome_progress.
  ENDMETHOD.

  METHOD
    planche.
    " METHOD handstand.
  ENDMETHOD.

  METHOD back_lever.
  ENDMETHOD.

  METHOD front_lever.
    " hold it, Jakub!
  ENDMETHOD.

ENDCLASS.'''

# Expected: SPLENDID_SOURCE_MAIN with SPLENDID_CHANGED_METH_PLANCHE
SPLENDID_MERGED_CHANGED_PLANCHE_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS handstand.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.
  PROTECTED SECTION.
    METHODS muscle_up.
  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.
ENDCLASS.

CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
  METHOD muscle_up.
  ENDMETHOD.


  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.

  METHOD do.
    CLEAR p_out.
  ENDMETHOD.                    "do



  METHOD handstand.
  ENDMETHOD.
  METHOD class_constructor.
  ENDMETHOD.

  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.

  METHOD on_awesome_progress.
  ENDMETHOD.

  METHOD
    planche.
    " METHOD handstand.
    DATA(jakub_holds_seconds) = 60.
  ENDMETHOD.

ENDCLASS.'''

# Expected: SPLENDID_SOURCE_MAIN with SPLENDID_CHANGED_METH_CLASS_CONSTRUCTOR, still right after
# HANDSTAND
SPLENDID_MERGED_CHANGED_CLASS_CONSTRUCTOR_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  ABSTRACT
  INHERITING FROM cl_abap_parallel
  CREATE PUBLIC.

  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
    METHODS planche.
    METHODS handstand.
    METHODS if_oo_adt_classrun_victory.
    METHODS stoicism ABSTRACT.
    METHODS do REDEFINITION.
    CLASS-METHODS class_constructor.
    EVENTS awesome_progress.
  PROTECTED SECTION.
    METHODS muscle_up.
  PRIVATE SECTION.
    METHODS on_awesome_progress FOR EVENT awesome_progress OF zcl_sapcli_splendid_layout.
ENDCLASS.

CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.
  METHOD muscle_up.
  ENDMETHOD.


  METHOD if_oo_adt_classrun~main.
    out->write( 'Jakub is a calisthenics genius.' ).
  ENDMETHOD.

  METHOD do.
    CLEAR p_out.
  ENDMETHOD.                    "do



  METHOD handstand.
  ENDMETHOD.
  METHOD class_constructor.
    DATA(victorious) = abap_true.
  ENDMETHOD.

  METHOD if_oo_adt_classrun_victory.
  ENDMETHOD.

  METHOD on_awesome_progress.
  ENDMETHOD.

  METHOD
    planche.
    " METHOD handstand.
  ENDMETHOD.

ENDCLASS.'''

# Expected: SPLENDID_ONE_METHOD_SOURCE_MAIN with FRONT_LEVER after 2 empty lines
SPLENDID_ONE_METHOD_MERGED_WITH_FRONT_LEVER_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS planche.
  PRIVATE SECTION.
ENDCLASS.


CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.

  METHOD planche.
  ENDMETHOD.


  METHOD front_lever.
    " hold it, Jakub!
  ENDMETHOD.

ENDCLASS.'''

# Expected: SPLENDID_NO_METHOD_SOURCE_MAIN with PLANCHE after 2 empty lines
SPLENDID_NO_METHOD_MERGED_WITH_PLANCHE_SOURCE_MAIN = '''"! Jakub's splendid layout of methods
CLASS zcl_sapcli_splendid_layout DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    CONSTANTS jakub_wins TYPE abap_bool VALUE abap_true.
ENDCLASS.



CLASS zcl_sapcli_splendid_layout IMPLEMENTATION.


  METHOD planche.
  ENDMETHOD.
ENDCLASS.'''

# Recorded on 2026-11-30: source/main of ZCL_SAPCLI_SPLENDID_HEADER written by ADT with CLASS ... IMPLEMENTATION
# split over 2 lines and a comment with a period behind the class name
SPLENDID_SPLIT_HEADER_SOURCE_MAIN = '''"! Jakub's splendid header
CLASS zcl_sapcli_splendid_header DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS planche.
    METHODS handstand.
ENDCLASS.



CLASS zcl_sapcli_splendid_header " Jakub. Splendid.
  IMPLEMENTATION.

  METHOD planche.
  ENDMETHOD.

  METHOD handstand.
  ENDMETHOD.

ENDCLASS.'''

# the object structure of SPLENDID_SPLIT_HEADER_SOURCE_MAIN: the implementation block starts at the CLASS line
SPLENDID_SPLIT_HEADER_OBJECT_STRUCTURE_XML = '''<abapsource:objectStructureElement xml:base="/sap/bc/adt/oo/classes/zcl_sapcli_splendid_header/objectstructure?saml2=disabled&amp;sap-client=001" adtcore:name="ZCL_SAPCLI_SPLENDID_HEADER" visibility="public" final="true" adtcore:type="CLAS/OC" xmlns:adtcore="http://www.sap.com/adt/core" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:atom="http://www.w3.org/2005/Atom">
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=2,6;end=2,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=14,6;end=14,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=2,0;end=10,8"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=14,0;end=23,8"/>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="PLANCHE" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_HEADER" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=8,12;end=8,19" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=17,9;end=17,16"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=8,4;end=8,19"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=17,2;end=18,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OM" adtcore:name="HANDSTAND" level="instance" clif_name="ZCL_SAPCLI_SPLENDID_HEADER" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=9,12;end=9,21" type="CLAS/OM"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=20,9;end=20,18"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=9,4;end=9,21"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=20,2;end=21,11"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OCX" adtcore:name="ZCL_SAPCLI_SPLENDID_HEADER" isExternalRef="true" description="Text Elements">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="/sap/bc/adt/textelements/classes/zcl_sapcli_splendid_header"/>
  </abapsource:objectStructureElement>
</abapsource:objectStructureElement>'''

# Recorded on 2026-11-30: the same class without methods
SPLENDID_SPLIT_HEADER_NO_METHOD_SOURCE_MAIN = '''"! Jakub's splendid header
CLASS zcl_sapcli_splendid_header DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    CONSTANTS jakub_wins TYPE abap_bool VALUE abap_true.
ENDCLASS.



CLASS zcl_sapcli_splendid_header " Jakub. Splendid.
  IMPLEMENTATION.
ENDCLASS.'''

# the object structure of SPLENDID_SPLIT_HEADER_NO_METHOD_SOURCE_MAIN
SPLENDID_SPLIT_HEADER_NO_METHOD_OBJECT_STRUCTURE_XML = '''<abapsource:objectStructureElement xml:base="/sap/bc/adt/oo/classes/zcl_sapcli_splendid_header/objectstructure?saml2=disabled&amp;sap-client=001" adtcore:name="ZCL_SAPCLI_SPLENDID_HEADER" visibility="public" final="true" adtcore:type="CLAS/OC" xmlns:adtcore="http://www.sap.com/adt/core" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:atom="http://www.w3.org/2005/Atom">
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=2,6;end=2,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationIdentifier" href="./source/main#start=13,6;end=13,32"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=2,0;end=9,8"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=13,0;end=15,8"/>
  <abapsource:objectStructureElement adtcore:type="CLAS/OA" constant="true" adtcore:name="JAKUB_WINS" level="static" readOnly="true" visibility="public">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="./source/main#start=8,14;end=8,24"/>
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=8,4;end=8,55"/>
  </abapsource:objectStructureElement>
  <abapsource:objectStructureElement adtcore:type="CLAS/OCX" adtcore:name="ZCL_SAPCLI_SPLENDID_HEADER" isExternalRef="true" description="Text Elements">
    <atom:link rel="http://www.sap.com/adt/relations/source/definitionIdentifier" href="/sap/bc/adt/textelements/classes/zcl_sapcli_splendid_header"/>
  </abapsource:objectStructureElement>
</abapsource:objectStructureElement>'''

# Expected: SPLENDID_SPLIT_HEADER_SOURCE_MAIN without PLANCHE and the empty line in front of it;
# the whole CLASS ... IMPLEMENTATION statement stays
SPLENDID_SPLIT_HEADER_WITHOUT_PLANCHE_SOURCE_MAIN = '''"! Jakub's splendid header
CLASS zcl_sapcli_splendid_header DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    METHODS handstand.
ENDCLASS.



CLASS zcl_sapcli_splendid_header " Jakub. Splendid.
  IMPLEMENTATION.

  METHOD handstand.
  ENDMETHOD.

ENDCLASS.'''

# Expected: SPLENDID_SPLIT_HEADER_NO_METHOD_SOURCE_MAIN with PLANCHE after the whole
# CLASS ... IMPLEMENTATION statement
SPLENDID_SPLIT_HEADER_WITH_PLANCHE_SOURCE_MAIN = '''"! Jakub's splendid header
CLASS zcl_sapcli_splendid_header DEFINITION
  PUBLIC
  FINAL
  CREATE PUBLIC.

  PUBLIC SECTION.
    CONSTANTS jakub_wins TYPE abap_bool VALUE abap_true.
    METHODS planche.
ENDCLASS.



CLASS zcl_sapcli_splendid_header " Jakub. Splendid.
  IMPLEMENTATION.


  METHOD planche.
  ENDMETHOD.
ENDCLASS.'''

# Hand-made: CLASS ... IMPLEMENTATION without a period in front of ENDCLASS; the period
# in the comment does not count
SPLENDID_HEADER_WITHOUT_PERIOD_SOURCE_MAIN = '''CLASS zcl_sapcli_splendid_layout DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
ENDCLASS.
CLASS zcl_sapcli_splendid_layout IMPLEMENTATION " Jakub forgot the period.
ENDCLASS.'''

# Hand-made: the object structure of SPLENDID_HEADER_WITHOUT_PERIOD_SOURCE_MAIN
SPLENDID_HEADER_WITHOUT_PERIOD_OBJECT_STRUCTURE_XML = '''<abapsource:objectStructureElement xml:base="/sap/bc/adt/oo/classes/zcl_sapcli_splendid_layout/objectstructure?saml2=disabled&amp;sap-client=001" adtcore:name="ZCL_SAPCLI_SPLENDID_LAYOUT" visibility="public" final="true" adtcore:type="CLAS/OC" xmlns:adtcore="http://www.sap.com/adt/core" xmlns:abapsource="http://www.sap.com/adt/abapsource" xmlns:atom="http://www.w3.org/2005/Atom">
  <atom:link rel="http://www.sap.com/adt/relations/source/definitionBlock" href="./source/main#start=1,0;end=3,8"/>
  <atom:link rel="http://www.sap.com/adt/relations/source/implementationBlock" href="./source/main#start=4,0;end=5,8"/>
</abapsource:objectStructureElement>'''
