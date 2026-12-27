"""ADT proxy for ABAP Interface (OO)"""

import sap.adt
import sap.cli.object


class CommandGroup(sap.cli.object.CommandGroupObjectMaster):
    """Adapter converting command line parameters to sap.adt.Interface methods
       calls.
    """

    object_type = sap.adt.Interface.OBJTYPE.code
    has_describe = True

    def __init__(self):
        super().__init__('interface', description='ABAP interfaces')

        self.define()

    def instance(self, connection, name, args, metadata=None):
        package = None
        if hasattr(args, 'package'):
            package = args.package

        return sap.adt.Interface(connection, name.upper(), package=package, metadata=metadata)

    def define_describe(self, commands):
        describe_cmd = super().define_describe(commands)
        describe_cmd.description = '''Prints out components of the given interface or parameters of its methods

            Use it instead of reading the whole source code. Run sapcli help describe
            to learn how to read the output.'''
        describe_cmd.insert_argument(1, 'method', nargs='*', help='Method name; methods, attributes, and types of '
                                                                  'the interface are printed if omitted')
        self.declare_describe_resolve_types(describe_cmd)
        describe_cmd.append_examples('sapcli interface describe ZIF_AWESOME_SAPCLI',
                                     'sapcli interface describe ZIF_AWESOME_SAPCLI DO_HANDSTAND --resolve-types')

        return describe_cmd
