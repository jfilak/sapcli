"""Building source/main of a class from the gCTS transport format

gCTS stores a class as its includes: the sections (CPUB, CPRO, CPRI) and one
METH file per method. ADT reads and writes the class as one source, source/main,
which the system builds from the includes in the same way (CL_OO_CLIF_SOURCE).

The files contain neither the implementation order of the methods nor the empty
lines between them. A class new to the system therefore gets the standard
layout: the methods sorted by name. An existing class keeps the layout of the
system: the methods are merged into the system source/main at the lines that
the ADT object structure gives.

All functions work with lists of lines without line endings. The lines of
a gCTS file are text.split('\\n') because gCTS writes LF without a trailing
newline.
"""

from sap.errors import SAPCliError


SOURCE_MAIN = 'source/main'
METHOD_ADT_TYPE = 'CLAS/OM'

# The empty lines in front of every method of the standard layout
STANDARD_METHOD_GAP = ['', '']


class ClassLayoutError(SAPCliError):
    """The object structure does not fit source/main of the class"""


def _is_comment_or_empty(line):
    """A line is a comment if it starts with * or if only spaces are in front of
       its first double quote. A line of spaces is a statement line as in ABAP.
    """

    if line == '' or line.startswith('*'):
        return True

    before_quote, quote, _ = line.partition('"')
    return quote != '' and before_quote.strip(' ') == ''


def _normalize(lines, comments_at_end=False):
    """The lines of an include as the system puts them into source/main
       (lcl_clif_source_part->normalize_source of CL_OO_CLIF_SOURCE):

       - the comment and empty lines in front of the first statement line
         move behind it;
       - with comments_at_end, the comment lines behind the last statement
         line move in front of it and the empty lines at the end are dropped;
         without such comment lines, the empty lines at the end stay because
         the system does not change a method for empty lines only;
       - an include without a statement line gives no lines.
    """

    first = next((index for index, line in enumerate(lines) if not _is_comment_or_empty(line)), None)
    if first is None:
        return []

    normalized = [lines[first]] + lines[:first] + lines[first + 1:]

    if not comments_at_end:
        return normalized

    last = max(index for index, line in enumerate(normalized) if not _is_comment_or_empty(line))

    end = len(normalized)
    while normalized[end - 1] == '':
        end -= 1

    trailing = normalized[last + 1:end]
    if not trailing:
        return normalized

    return normalized[:last] + trailing + [normalized[last]]


def definition_lines(cpub, cpro, cpri):
    """The definition of the class (without ENDCLASS) from the lines of the
       files CPUB, CPRO and CPRI.

       CPUB stays as it is because the class ABAP Doc is in front of the
       CLASS statement.
    """

    return cpub + _normalize(cpro) + _normalize(cpri)


def method_lines(lines):
    """The lines of a METH file as the system puts them into source/main;
       no lines if the file has no statement line.
    """

    return _normalize(lines, comments_at_end=True)


def standard_main_source(class_name, definition, methods):
    """source/main as the system builds it for a class it has never had.

       definition: the result of definition_lines
       methods: {method name in upper case: the result of method_lines}
    """

    lines = definition + ['ENDCLASS.', '', '', '', f'CLASS {class_name.upper()} IMPLEMENTATION.']

    for name in sorted(methods):
        lines += STANDARD_METHOD_GAP + methods[name]

    lines.append('ENDCLASS.')
    return '\n'.join(lines)


def _in_source_main(position):
    return position is not None and position.object_part == SOURCE_MAIN


def _method_blocks(structure):
    """(name, implementation block) of the methods in source/main in the order
       of their start lines
    """

    blocks = [(child.name, child.implementation_block) for child in structure.children
              if child.adt_type == METHOD_ADT_TYPE and _in_source_main(child.implementation_block)]

    return sorted(blocks, key=lambda name_block: name_block[1].start_line)


def _check_blocks(class_name, definition, implementation, method_blocks, line_count):
    """Every block must start on a line behind the end of the previous one
       because the merge copies whole lines.
    """

    ranges = [('definition', definition.start_line, definition.end_line),
              ('CLASS IMPLEMENTATION', implementation.start_line, implementation.start_line)]
    ranges += [(f'method {name}', block.start_line, block.end_line) for name, block in method_blocks]
    ranges.append(('ENDCLASS', implementation.end_line, implementation.end_line))

    previous_end = 0
    for label, start, end in ranges:
        if not previous_end < start <= end <= line_count:
            where = f'line {start}' if start == end else f'lines {start}-{end}'
            raise ClassLayoutError(f'The object structure of {class_name} does not fit {SOURCE_MAIN} of {line_count} lines:'
                                   f' {label} at the {where}')

        previous_end = end


def _implementation_statement_end(class_name, system, implementation_block, method_blocks):
    """The line with the period of CLASS ... IMPLEMENTATION. The statement
       can span several lines, and a line of it can end with a comment
       (ADT refuses comment lines in it). The object structure gives only
       its first line.
    """

    next_start = method_blocks[0][1].start_line if method_blocks else implementation_block.end_line
    for line_number in range(implementation_block.start_line, next_start):
        line = system[line_number - 1]
        if not _is_comment_or_empty(line) and '.' in line.partition('"')[0]:
            return line_number

    raise ClassLayoutError(f'The object structure of {class_name} does not fit {SOURCE_MAIN} of {len(system)} lines:'
                           f' CLASS IMPLEMENTATION at the line {implementation_block.start_line} has no period'
                           f' in front of the line {next_start}')


def merge_main_source(definition, methods, system_source, structure):
    """source/main that keeps the method order and the empty lines between
       the methods of the system source/main.

       definition: the result of definition_lines
       methods: {method name in upper case: the result of method_lines}
       system_source: source/main of the class in the system
       structure: sap.adt.objectstructure.ObjectStructureElement of the class
                  in the same version as system_source

       Raises ClassLayoutError if the object structure is missing or does not
       fit system_source.
    """

    if structure is None:
        raise ClassLayoutError(f'There is no object structure of the class to merge with {SOURCE_MAIN}')

    definition_block = structure.definition_block
    implementation_block = structure.implementation_block
    if not _in_source_main(definition_block) or not _in_source_main(implementation_block):
        raise ClassLayoutError(f'The object structure of {structure.name} has no definition and implementation block'
                               f' in {SOURCE_MAIN}')

    system = system_source.split('\n')
    method_blocks = _method_blocks(structure)
    _check_blocks(structure.name, definition_block, implementation_block, method_blocks, len(system))
    implementation_statement_end = _implementation_statement_end(structure.name, system, implementation_block,
                                                                 method_blocks)

    # from ENDCLASS of the definition to the end of CLASS ... IMPLEMENTATION
    lines = definition + system[definition_block.end_line - 1:implementation_statement_end]

    previous_end = implementation_statement_end
    for name, block in method_blocks:
        # a removed method takes the empty lines in front of it along
        if name in methods:
            lines += system[previous_end:block.start_line - 1] + methods[name]

        previous_end = block.end_line

    new_method_gap = STANDARD_METHOD_GAP
    if len(method_blocks) > 1:
        new_method_gap = system[method_blocks[-2][1].end_line:method_blocks[-1][1].start_line - 1]

    system_methods = {name for name, _ in method_blocks}
    for name in sorted(methods.keys() - system_methods):
        lines += new_method_gap + methods[name]

    # the empty lines in front of ENDCLASS and ENDCLASS
    lines += system[previous_end:]
    return '\n'.join(lines)


def build_main_source(observer, class_name, definition, methods, system_source=None, structure=None):
    """source/main of the class: the standard layout without system_source
       (a new class), otherwise merged with system_source and its object
       structure. If the object structure does not fit, the observer gets
       a warning and the result is the standard layout.
    """

    if system_source is None:
        return standard_main_source(class_name, definition, methods)

    try:
        return merge_main_source(definition, methods, system_source, structure)
    except ClassLayoutError as ex:
        observer.warning(f'{ex}: the methods of {class_name} get the standard layout')

    return standard_main_source(class_name, definition, methods)
