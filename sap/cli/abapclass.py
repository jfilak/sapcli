"""ADT proxy for ABAP Class (OO)"""

import sap.adt
import sap.adt.textelements
import sap.adt.wb
import sap.cli.core
import sap.cli.object


SOURCE_TYPES = ['main', 'definitions', 'implementations', 'macros', 'testclasses', 'textelements']
TYPE_HELP = ('Part of the class: the global class (main), local class definitions, local class implementations, '
             'macros, local test classes, or text symbols (textelements) (default: main)')

FILE_NAME_SUFFIX_TYPES = {
    'clas.abap': None,
    'clas.locals_def.abap': 'definitions',
    'clas.testclasses.abap': 'testclasses',
    'clas.locals_imp.abap': 'implementations',
    'clas.macros.abap': 'macros',
}


def instance_from_args(connection, name, typ, args, metadata):
    """Converts command line arguments to an instance of an ADT class
       based on the given typ.
    """

    package = None
    if hasattr(args, 'package'):
        package = args.package

    clas = sap.adt.Class(connection, name.upper(), package=package, metadata=metadata)

    if typ == 'definitions':
        return clas.definitions

    if typ == 'implementations':
        return clas.implementations

    if typ == 'macros':
        return clas.macros

    if typ == 'testclasses':
        return clas.test_classes

    if typ == 'textelements':
        return sap.adt.textelements.ClassTextElements(connection, name.upper())

    return clas


class CommandGroup(sap.cli.object.CommandGroupObjectMaster):
    """Commands for Class"""

    object_type = sap.adt.Class.OBJTYPE.code
    has_describe = True

    def __init__(self):
        super().__init__('class',
                         description='ABAP classes including their local classes, test classes, and text symbols')

        self.define()

    def instance(self, connection, name, args, metadata=None):
        typ = None
        if hasattr(args, 'type'):
            typ = args.type

        return instance_from_args(connection, name, typ, args, metadata)

    def instance_from_file_path(self, connection, filepath, args, metadata=None):
        name, suffix = sap.cli.object.object_name_from_source_file(filepath)

        try:
            typ = FILE_NAME_SUFFIX_TYPES[suffix]
        except KeyError as ex:
            raise sap.cli.core.InvalidCommandLineError(f'Unknown class file name suffix: "{suffix}"') from ex

        return instance_from_args(connection, name, typ, args, metadata)

    def define_read(self, commands):
        read_cmd = super().define_read(commands)
        read_cmd.insert_argument(1, '--type', default=SOURCE_TYPES[0], choices=SOURCE_TYPES, help=TYPE_HELP)
        read_cmd.append_examples('sapcli class read ZCL_AWESOME_SAPCLI',
                                 'sapcli class read ZCL_AWESOME_SAPCLI --type testclasses')

        return read_cmd

    def define_write(self, commands):
        write_cmd = super().define_write(commands)
        write_cmd.insert_argument(1, '--type', default=SOURCE_TYPES[0], choices=SOURCE_TYPES, help=TYPE_HELP)
        write_cmd.append_examples('sapcli class write ZCL_AWESOME_SAPCLI --type testclasses tests.abap --activate',
                                  'sapcli class write - zcl_awesome_sapcli.clas.abap '
                                  'zcl_awesome_sapcli.clas.testclasses.abap --activate')

        return write_cmd

    def define_describe(self, commands):
        describe_cmd = super().define_describe(commands)
        describe_cmd.description = '''Prints out public components of the given class or parameters of its methods

            Use it instead of reading the whole source code. Run sapcli help describe
            to learn how to read the output.'''
        describe_cmd.insert_argument(1, 'method', nargs='*',
                                     help='Method name including private methods and INTERFACE~METHOD; '
                                          'public components of the class are printed if omitted')
        self.declare_describe_resolve_types(describe_cmd)
        describe_cmd.append_examples('sapcli class describe ZCL_AWESOME_SAPCLI',
                                     'sapcli class describe ZCL_AWESOME_SAPCLI DO_HANDSTAND ZIF_ATHLETE~TRAIN',
                                     'sapcli class describe ZCL_AWESOME_SAPCLI DO_HANDSTAND --resolve-types')

        return describe_cmd


@CommandGroup.argument('name', help='Class name')
@CommandGroup.command()
def attributes(connection, args):
    """Prints out basic attributes of the given class"""

    clas = sap.adt.Class(connection, args.name.upper())
    clas.fetch()

    print(f'Name       : {clas.name}')
    print(f'Description: {clas.description}')
    print(f'Responsible: {clas.responsible}')
    # pylint: disable=no-member
    print(f'Package    : {clas.reference.name}')


@CommandGroup.argument('name', help='Class name')
@CommandGroup.command()
def execute(connection, args):
    """Runs the method IF_OO_ADT_CLASSRUN~MAIN of the given class and prints its output"""

    clas = sap.adt.Class(connection, args.name.upper())
    print(clas.execute())
