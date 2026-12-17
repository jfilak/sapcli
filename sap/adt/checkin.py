"""ADT steps shared by the checkin of objects of all serializations"""

import sap.adt
import sap.adt.checks
import sap.adt.textelements
from sap import get_logger
from sap.adt.errors import ExceptionCheckinFailure, ExceptionResourceAlreadyExists


# Parts of a class in the order they are written: the part id and the include
# type in Class.include_types. The main source has no include type, so it is
# never emptied.
CLASS_PARTS = (
    ('clas', None),
    ('locals_def', 'definitions'),
    ('locals_imp', 'implementations'),
    ('macros', 'macros'),
    ('testclasses', 'testclasses'),
)


def mod_log():
    """Module logger"""

    return get_logger()


def check_package(adt_object, package_name, label):
    """Fetches the existing object and raises ExceptionCheckinFailure if the
       object is not in the package.
    """

    adt_object.fetch()

    existing_package = adt_object.reference.name
    # ADT returns upper case names but the package name comes from the command
    # line or a directory name and checkin creates packages in upper case
    if existing_package.upper() != package_name.upper():
        raise ExceptionCheckinFailure(f'Cannot checkin {label} {adt_object.name} into package {package_name}.'
                                      f' It already exists in package {existing_package}.')


def create_in_package(adt_object, corrnr, package_name, label):
    """Creates the object. If the object already exists, checks that it is in
       the package. Returns True if the object was created and False if it
       already existed.
    """

    try:
        adt_object.create(corrnr)
    except ExceptionResourceAlreadyExists as err:
        mod_log().info(err.message)
        check_package(adt_object, package_name, label)
        return False

    return True


def create_class(context, name, description):
    """Creates the class in the package of the context or fetches the existing
       class of the package. Returns (sap.adt.Class, True if created).

       context: sap.platform.abap.localrepository.CheckinContext
    """

    context.observer.creating('Class', name)

    metadata = sap.adt.ADTCoreData(language='EN', master_language='EN', responsible=sap.adt.responsible_for(context.connection),
                                   description=description)
    clas = sap.adt.Class(context.connection, name.upper(), package=context.package_name, metadata=metadata)

    created = create_in_package(clas, context.corrnr, context.package_name, 'class')
    return (clas, created)


def _class_part_object(clas, part_id):
    """The ADT object of the class part to write and check"""

    return {
        'clas': clas,
        'locals_def': clas.definitions,
        'locals_imp': clas.implementations,
        'macros': clas.macros,
        'testclasses': clas.test_classes,
    }[part_id]


def _class_parts_to_write(clas, created, parts, part_ids):
    """Returns (part id, source label, source code, emptied) in the write
       order. The includes of an existing class which the format knows but
       has no part for are emptied; an include which the system does not
       have is not created.
    """

    by_id = {part_id: (source_label, source_code) for part_id, source_label, source_code in parts}

    to_write = []
    for part_id, include_type in CLASS_PARTS:
        if part_id in by_id:
            to_write.append((part_id,) + by_id[part_id] + (False,))
        elif not created and part_id in part_ids and include_type in clas.include_types:
            to_write.append((part_id, None, '', True))

    return to_write


def _check_class_parts(clas, to_write):
    """Checks all parts together before any of them is written - a part
       checked alone would be judged against the other parts stored in the
       system
    """

    result = sap.adt.checks.run_object_parts_check(
        clas, [(_class_part_object(clas, part_id), source_code) for part_id, _, source_code, _ in to_write])

    if result.has_errors:
        source_labels = {sap.adt.checks.source_artifact_uri(_class_part_object(clas, part_id)): source_label
                         for part_id, source_label, _, _ in to_write if source_label is not None}
        raise sap.adt.checks.ObjectCheckFindings(clas, result, source_labels=source_labels)


def _update_class_description(context, name, clas, description):
    """Writes the description of the existing class if it differs"""

    description = description or ''
    if (clas.description or '') != description:
        context.observer.writing('Clas', name, 'description')
        clas.write_description(description, corrnr=context.corrnr)


def write_class(context, name, clas, created, description, parts, part_ids):
    """Writes the class returned by create_class: checks all parts together
       (if the context asks for it), writes the description of an existing
       class, writes the parts and empties the includes of an existing class
       which the format knows (part_ids) but has no part for.

       parts: [(part id of CLASS_PARTS, source label or None, source code)];
              the source label (e.g. the file) is shown in check findings
       Returns the source labels of the written parts in the write order.
    """

    to_write = _class_parts_to_write(clas, created, parts, part_ids)

    if context.check_before_save:
        _check_class_parts(clas, to_write)

    if not created:
        _update_class_description(context, name, clas, description)

    used_labels = []

    for part_id, source_label, source_code, emptied in to_write:
        if emptied:
            context.observer.writing('Clas', name, f'{part_id} (empty)')
        else:
            context.observer.writing('Clas', name, part_id)

        if source_label is not None:
            used_labels.append(source_label)

        # The parts were checked together above - a part checked alone
        # would be judged against the other parts stored in the system
        sap.adt.checks.write_source(source_code, _class_part_object(clas, part_id), corrnr=context.corrnr,
                                    source_label=source_label, check_before_save=False,
                                    check_after_failed_save=not context.check_before_save)

    return used_labels


def write_class_text_symbols(context, name, text_symbols):
    """Replaces the text symbols of the class if there are any. Returns the
       text elements to activate or None.
    """

    if not text_symbols:
        return None

    context.observer.writing('Clas', name, 'text elements')
    text_elements = sap.adt.textelements.ClassTextElements(context.connection, name.upper())

    with text_elements.open_editor(corrnr=context.corrnr) as editor:
        editor.write(sap.adt.textelements.serialize_symbols(text_symbols))

    return text_elements
