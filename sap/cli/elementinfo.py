"""Printing of ADT Element Info: the output of the commands describe"""

import html
import json
import re

import sap.cli.core
from sap.adt.elementinfo import TypeResolver, get_object_element_info
from sap.adt.errors import ElementInfoNotFoundError


OUTPUT_FORMATS = ['human', 'json']

OBJECT_TITLES = {
    'FUGR/FF': 'FUNCTION',
    'CLAS/OC': 'CLASS',
    'INTF/OI': 'INTERFACE',
    'DTEL/DE': 'DATA ELEMENT',
    'DOMA/DD': 'DOMAIN',
    'TABL/DT': 'TABLE',
    'TABL/DS': 'STRUCTURE',
    'TTYP/DA': 'TABLE TYPE',
}

COMPONENT_TITLES = {
    'INTF/OI': 'INTERFACES',
    'CLAS/OM': 'METHODS',
    'INTF/IO': 'METHODS',
    'CLAS/OA': 'ATTRIBUTES',
    'INTF/IA': 'ATTRIBUTES',
    'CLAS/OT': 'TYPES',
    'INTF/IT': 'TYPES',
    'CLAS/OE': 'EVENTS',
    'INTF/IE': 'EVENTS',
    'TABL/DTF': 'FIELDS',
    'TABL/DS': 'FIELDS',
}

# ADT sends it for parameters without description
MISSING_SHORT_TEXT = '---'

# ADT reports all returned parameters as optional
INPUT_PARAMETER_TYPES = ('importing', 'changing', 'tables')


def _is_true(element, key):
    return element.get(key) == 'true'


def _description(element):
    """The short text or ABAP Doc without HTML tags on a single line"""

    if element.short_text and element.short_text != MISSING_SHORT_TEXT:
        return element.short_text

    return ' '.join(html.unescape(re.sub('<[^>]*>', ' ', element.abap_doc or '')).split())


def _ddic_type(element):
    """Returns the technical type like CHAR(10) or CURR(16,2); None if the element does not have it"""

    datatype = element.get('ddicDataType')
    if not datatype:
        return None

    sizes = [int(size) for size in (element.get('ddicLength'), element.get('ddicDecimals')) if size and int(size)]
    if not sizes:
        return datatype.upper()

    return f'{datatype.upper()}({",".join(str(size) for size in sizes)})'


def _table_type(element):
    row = next((child for child in element.children if child.get('ddicRowType')), None)
    # ADT does not name built-in types
    row_type = row.name.upper() if row is not None and row.name else 'a built-in type'

    return f'{element.get("ddicAccessMode")} of {row_type}'


def _type_description(element):
    """Returns a short description of the type on a single line"""

    if element.adt_type == 'TTYP/DA':
        return _table_type(element)

    if element.from_type_group:
        abap_type = (element.get('abapType') or 'structure').removeprefix('TYPE ')
        return f'{abap_type} (type group)'

    return _ddic_type(element) or OBJECT_TITLES.get(element.adt_type, element.adt_type).lower()


def _resolved_type_text(resolved):
    if resolved is None:
        return ''

    if resolved.element is None:
        return '-> not resolved'

    row = 'row: ' if resolved.is_row else ''
    return f'-> {row}{_type_description(resolved.element)}'


def _flags(element):
    """Returns ABAP additions of the component"""

    flags = []

    if _is_true(element, 'constant'):
        flags.append('CONSTANT')
    elif element.get('level') == 'static':
        flags.append('STATIC')

    if _is_true(element, 'abstract'):
        flags.append('ABSTRACT')

    if _is_true(element, 'readOnly'):
        flags.append('READ-ONLY')

    if _is_true(element, 'ddicIsKey'):
        flags.append('KEY')

    if _is_true(element, 'resumable'):
        flags.append('RESUMABLE')

    if element.get('paramType') in INPUT_PARAMETER_TYPES and _is_true(element, 'optional'):
        flags.append('OPTIONAL')

    default_value = element.get('paramDefaultValue')
    if default_value:
        flags.append(f'{"DEFAULT" if element.get("paramType") else "VALUE"} {default_value}')

    return ' '.join(flags)


def _section_title(component):
    if component.get('paramType'):
        return component.get('paramType').upper()

    if component.get('classException'):
        return 'EXCEPTIONS'

    if component.get('ddicDomaValue'):
        return 'FIXED VALUES'

    # Unknown components are printed too, only without a nice title
    return COMPONENT_TITLES.get(component.adt_type, component.adt_type or 'OTHER')


def _component_row(component, resolver):
    if component.get('ddicDomaValue'):
        return (component.get('ddicDomaValue'), component.get('ddicDomaValueText') or '')

    return (
        (component.name or '').upper(),
        component.get('abapType') or _ddic_type(component) or '',
        _resolved_type_text(resolver.resolve(component)) if resolver is not None else '',
        (component.get('ddicDataElement') or component.get('ddicIncludeName') or '').upper(),
        _flags(component),
        _description(component)
    )


def _print_section(console, title, rows):
    """Prints the rows aligned to columns without the columns which are empty in all rows"""

    console.printout(title)

    widths = [max(len(cell) for cell in column) for column in zip(*rows)]
    for row in rows:
        cells = [cell.ljust(width) for cell, width in zip(row, widths) if width]
        console.printout(f'  {"  ".join(cells)}'.rstrip())


def _print_components(console, components, resolver):
    sections = {}
    for component in components:
        sections.setdefault(_section_title(component), []).append(_component_row(component, resolver))

    if sections:
        console.printout()

    for title, rows in sections.items():
        _print_section(console, title, rows)


def _print_type_details(console, element):
    """Prints out the attributes of types from ABAP Dictionary and returns
       the components which are not a part of them.
    """

    if element.adt_type == 'TTYP/DA' or element.get('ddicDataType'):
        console.printout(f'Type: {_type_description(element)}')
    elif element.from_type_group:
        console.printout(f'Type: {(element.get("abapType") or "structure").removeprefix("TYPE ")}')

    components = []
    for component in element.children:
        if component.adt_type == 'DOMA/DD':
            console.printout(f'Domain: {component.name.upper()}')
        elif component.get('ddicValueTable'):
            console.printout(f'Value Table: {component.name.upper()}')
        elif component.adt_type == 'DEVC/K':
            console.printout(f'Package: {component.name}')
        elif not component.get('ddicRowType'):
            components.append(component)

    return components


def _object_header(element):
    name = element.name.upper()

    if element.from_type_group:
        return f'TYPE {name} (type group)'

    additions = [flag for flag in ('abstract', 'final') if _is_true(element, flag)]
    if element.get('instantiation') not in (None, 'public'):
        additions.append(f'create {element.get("instantiation")}')

    return f'{OBJECT_TITLES[element.adt_type]} {name}' + (f' ({", ".join(additions)})' if additions else '')


def _method_header(owner, method, element):
    selector = '=>' if element.get('level') == 'static' else '->'
    additions = [element.get('visibility')]
    additions.extend(flag for flag in ('abstract', 'final', 'redefinition') if _is_true(element, flag))

    return f'METHOD {owner.upper()}{selector}{method.upper()} ({", ".join(additions)})'


def _print_human(console, header, element, resolver):
    console.printout(header)

    description = _description(element)
    if description:
        console.printout(description)

    _print_components(console, _print_type_details(console, element), resolver)


def _resolved_type_to_dict(resolved):
    if resolved.element is None:
        return None

    return {
        'type': resolved.element.adt_type,
        'name': resolved.name,
        'description': _type_description(resolved.element),
    }


def _element_to_dict(element, resolver):
    """Returns everything ADT sent without empty members"""

    members = {
        'type': element.adt_type,
        'name': element.name,
        'uri': element.uri,
        'shortText': element.short_text,
        'abapDoc': element.abap_doc,
        'properties': element.properties,
        'components': [_element_to_dict(child, resolver) for child in element.children],
    }

    result = {key: value for key, value in members.items() if value}

    resolved = resolver.resolve(element) if resolver is not None else None
    if resolved is not None:
        result['resolvedType'] = _resolved_type_to_dict(resolved)

    return result


# pylint: disable=too-many-arguments
def describe(connection, console, adt_type, name, methods=None, output='human', resolve_types=False):
    """Prints out the element info of the object or of the given methods of the object
       and returns the exit code.
    """

    try:
        # Everything is fetched first to not print an incomplete output
        if methods:
            elements = [get_object_element_info(connection, adt_type, name, method=method) for method in methods]
        else:
            elements = [get_object_element_info(connection, adt_type, name)]
    except ElementInfoNotFoundError as ex:
        console.printerr(str(ex))
        return sap.cli.core.EXIT_CODE_NOT_FOUND

    resolver = TypeResolver(connection) if resolve_types else None

    if output == 'json':
        result = [_element_to_dict(element, resolver) for element in elements]
        # The type of the output depends only on the command line and not on the number of methods
        console.printout(json.dumps(result if methods else result[0], indent=2))
        return sap.cli.core.EXIT_CODE_OK

    if not methods:
        _print_human(console, _object_header(elements[0]), elements[0], resolver)
        return sap.cli.core.EXIT_CODE_OK

    for index, (method, element) in enumerate(zip(methods, elements)):
        if index:
            console.printout()

        _print_human(console, _method_header(name, method, element), element, resolver)

    return sap.cli.core.EXIT_CODE_OK
