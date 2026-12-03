"""Classes in the abapGit serialization"""

from types import SimpleNamespace

import sap.adt
import sap.adt.errors
import sap.adt.textelements
import sap.adt.checkin
import sap.platform.abap.abapgit
from sap.platform.abap.localrepository import ObjectHandler, ObjectCheckinResult
from sap.platform.abap.abapgit.files import download_abap_source, dump_attributes_to_file, find_object_file
from sap.platform.abap.abapgit.textpool import (
    build_text_pool,
    download_text_symbols,
    text_symbols_from_tpool,
)
from sap.platform.abap.ddic import VSEOCLASS, TPOOL, DESCRIPTIONS_SUB
from sap.platform.language import iso_code_to_sap_code


# Class parts by the suffix of their source files - the part ids of
# sap.adt.checkin.CLASS_PARTS which abapGit stores
CLASS_PARTS = ('clas', 'locals_def', 'locals_imp', 'testclasses')

# Ends of file names of class parts by ADT source parts
SOURCE_PART_FILES = {
    'source/main': '.clas.abap',
    'includes/definitions': '.clas.locals_def.abap',
    'includes/implementations': '.clas.locals_imp.abap',
    'includes/testclasses': '.clas.testclasses.abap',
}


def build_class_abap_attributes(clas):
    """Returns populated ABAP structure with attributes"""

    vseoclass = VSEOCLASS()
    vseoclass.CLSNAME = clas.name
    vseoclass.VERSION = '1' if clas.active == 'active' else '0'
    vseoclass.LANGU = iso_code_to_sap_code(clas.master_language)
    vseoclass.DESCRIPT = clas.description
    vseoclass.STATE = '0' if clas.modeled else '1'
    # TODO: real value!
    vseoclass.CLSCCINCL = 'X'
    vseoclass.FIXPT = 'X' if clas.fix_point_arithmetic else ' '
    # TODO: class:abapClass/abapSource:syntaxConfiguration/abapSource:language/abapSource:version
    #   X = Standard ABAP (Unicode), 2 3 4 -> ABAP PaaS?
    vseoclass.UNICODE = 'X'

    return vseoclass


class ClassHandler(ObjectHandler):
    """Class: <name>.clas.xml, <name>.clas.abap and optional
       <name>.clas.locals_def.abap, <name>.clas.locals_imp.abap,
       <name>.clas.testclasses.abap
    """

    FILE_TYPE = 'clas'
    METADATA_EXT = 'xml'
    ADT_TYPES = ('CLAS/OC',)

    def checkout(self, connection, adt_type, name, destdir, observer):
        observer.checking_out(name)
        clas = sap.adt.Class(connection, name)
        clas.fetch()

        download_abap_source(observer, name, clas, '.clas', destdir=destdir)
        download_abap_source(observer, name, clas.definitions, '.clas.locals_def', destdir=destdir)
        download_abap_source(observer, name, clas.implementations, '.clas.locals_imp', destdir=destdir)
        download_abap_source(observer, name, clas.test_classes, '.clas.testclasses', destdir=destdir)

        abap_attributes = (build_class_abap_attributes(clas),)

        text_symbols = download_text_symbols(observer, sap.adt.textelements.ClassTextElements(connection, name))
        if text_symbols:
            abap_attributes += (build_text_pool(text_symbols),)

        dump_attributes_to_file(observer, name, abap_attributes, '.clas', 'LCL_OBJECT_CLAS', destdir=destdir)

    def prepare(self, repo_obj, observer):
        if find_object_file(repo_obj, '.clas.abap') is None:
            raise sap.adt.errors.ExceptionCheckinFailure(f'No source file for class {repo_obj.name}')

        with open(repo_obj.path, encoding='utf-8') as abap_data_file:
            # DESCRIPTIONS_SUB is parsed only to detect abapGit XML format changes
            # - ADT generates the sub-component descriptions from source code
            results = sap.platform.abap.abapgit.from_xml(
                [VSEOCLASS, sap.platform.abap.abapgit.OptionalBody(TPOOL),
                 sap.platform.abap.abapgit.OptionalBody(DESCRIPTIONS_SUB)],
                abap_data_file.read())

        text_symbols = text_symbols_from_tpool(observer, results.get('TPOOL', []), repo_obj.name)

        parts = []
        for source_file in repo_obj.files:
            if not source_file.endswith('.abap'):
                raise sap.adt.errors.ExceptionCheckinFailure(
                    f'No .abap suffix of source file for class {repo_obj.name}: {source_file}')

            sub_obj_id = source_file.split('.')[-2]
            if sub_obj_id not in CLASS_PARTS:
                observer.warning(f'Unknown class part {source_file}')
                continue

            with open(source_file, 'r', encoding='utf-8') as source:
                parts.append((sub_obj_id, source_file, source.read()))

        return SimpleNamespace(abap_data=results['VSEOCLASS'], text_symbols=text_symbols, parts=parts)

    def checkin(self, context, repo_obj, prepared):
        description = prepared.abap_data.DESCRIPT
        clas, created = sap.adt.checkin.create_class(context, repo_obj.name, description)

        used_files = sap.adt.checkin.write_class(context, repo_obj.name, clas, created, description, prepared.parts,
                                                 CLASS_PARTS)

        abap_objects = [clas]

        text_elements = sap.adt.checkin.write_class_text_symbols(context, repo_obj.name, prepared.text_symbols)
        if text_elements is not None:
            abap_objects.append(text_elements)

        return ObjectCheckinResult(abap_objects, used_files)

    def locate(self, repo_obj, part, line):
        file_name_end = SOURCE_PART_FILES.get(part)
        if file_name_end is None:
            return None

        file_path = find_object_file(repo_obj, file_name_end)
        if file_path is None:
            return None

        return (file_path, line)
