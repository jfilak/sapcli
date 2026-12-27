"""ADT proxy for ABAP Functions"""

import argparse
import os
from typing import Optional

import sap.adt
import sap.adt.errors
import sap.cli.core
import sap.cli.object
from sap.adt.core import Connection
from sap.adt.repository import is_source_symbol


GROUP_ARGUMENT_HELP = 'Function Group name; resolved automatically if omitted or -'
NAME_ARGUMENT_HELP = 'Function Module name'


def get_group(connection: Connection, args: argparse.Namespace, name: Optional[str] = None) -> str:
    """Returns the function group name from args, resolving it via search
       if the user omitted it or passed '-' instead of a group name.

       :param name: optional explicit function module name to search for;
                    if not provided, args.name is used (must be a string)
    """

    if args.group_name == '-':
        if name is None:
            name = args.name
        return sap.adt.FunctionModule.resolve_group(connection, name)

    return args.group_name


def _get_container_properties(obj):
    """Returns pairs (label, value) of the properties specific for parts of function groups"""

    return [('Function Group', obj.function_group_reference.object_name)]


def _get_function_module_properties(fmodule):
    """Returns pairs (label, value) of the properties specific for function modules"""

    return _get_container_properties(fmodule) + [
        ('Processing Type', fmodule.processing_type),
        ('RFC Scope', fmodule.rfc_scope),
        ('RFC Interface Contract', fmodule.rfc_version),
    ]


class CommandGroupFunctionGroupInclude(sap.cli.object.CommandGroupObjectTemplate):
    """Container for definition commands."""

    name_help = 'Function Group Include name'

    def __init__(self):
        super().__init__('include', description='Includes of function groups')

        self.define()

    def build_new_metadata(self, connection, args):
        return sap.adt.ADTCoreData(language='EN', master_language='EN',
                                   responsible=sap.adt.responsible_for(connection))

    def build_new_object(self, connection, args, metadata):
        return sap.adt.FunctionInclude(connection, args.name.upper(), args.group, metadata=metadata)

    def instance(self, connection, name, args, metadata=None):
        return sap.adt.FunctionInclude(connection, name.upper(), args.group, metadata=metadata)

    def define_create(self, commands):
        create_cmd = super().define_create(commands)

        # Function Modules belong to a function group and not into a package!
        create_cmd.insert_argument(0, 'group', help='Function Group name')

        return create_cmd

    def define_read(self, commands):
        read_cmd = super().define_read(commands)

        # Function Modules belong to a function group and not into a package!
        read_cmd.insert_argument(0, 'group', help='Function Group name')

        return read_cmd

    def define_write(self, commands):
        write_cmd = super().define_write(commands)

        # Function Modules belong to a function group and not into a package!
        write_cmd.insert_argument(0, 'group', help='Function Group name')

        return write_cmd

    def define_activate(self, commands):
        activate_cmd = super().define_activate(commands)

        # Function Modules belong to a function group and not into a package!
        activate_cmd.insert_argument(0, 'group', help='Function Group name')

        return activate_cmd

    def define_properties(self, commands):
        properties_cmd = super().define_properties(commands)

        # Function Include belong to a function group and not into a package!
        properties_cmd.insert_argument(0, 'group', help='Function Group name')

        return properties_cmd

    def print_properties(self, connection, args):
        """Prints out properties of the given object: package, description, responsible, etc."""

        return sap.cli.object.print_object_properties(connection, self.instance(connection, args.name, args),
                                                      args.console_factory(),
                                                      get_type_properties=_get_container_properties)


class CommandGroupFunctionGroup(sap.cli.object.CommandGroupObjectMaster):
    """Commands for Function Groups"""

    name_help = 'Function Group name'
    object_type = sap.adt.FunctionGroup.OBJTYPE.code

    def __init__(self):
        super().__init__('functiongroup', description='Function groups and their includes')

        self.function_group_include_grp = CommandGroupFunctionGroupInclude()

        self.define()

    def install_parser(self, arg_parser):
        activation_group = super().install_parser(arg_parser)

        self.install_sub_group(activation_group, self.function_group_include_grp)

    def build_new_object(self, connection, args, metadata):
        return sap.adt.FunctionGroup(connection, args.name.upper(), package=args.package, metadata=metadata)

    def instance(self, connection, name, args, metadata=None):
        return sap.adt.FunctionGroup(connection, name.upper(), metadata=metadata)

    def define(self):
        commands = super().define()

        if commands is not None:
            self.define_list(commands)

        return commands

    def define_list(self, commands):
        """Declares the List command with its parameters and returns
           the definition.
        """

        list_cmd = commands.add_command(self.list_objects, name='list')
        list_cmd.append_argument('-l', '--long', default=False, action='store_true', help='Print object details')
        list_cmd.append_argument('name', help=self.name_help)

        return list_cmd

    def list_objects(self, connection, args):
        """Lists function modules, includes, and other objects of the function group"""

        _, _, objects = self.instance(connection, args.name, args).walk(withdescr=args.long)[0]

        items = [(obj.typ, obj.name, obj.description) for obj in objects if not is_source_symbol(obj)]

        sap.cli.object.print_object_list(args.console_factory(), items, args.long)

        return 0


class CommandGroupFunctionModule(sap.cli.object.CommandGroupObjectTemplate):
    """Commands for Function Modules"""

    name_help = NAME_ARGUMENT_HELP
    object_type = sap.adt.FunctionModule.OBJTYPE.code
    has_describe = True

    def __init__(self):
        super().__init__('functionmodule', description='''Function modules

            You do not need to know the function group. If you omit it or use - in its place,
            sapcli finds the function group on its own.
            Use - if you give several function modules or files.
            Only the command create requires the name of the function group.
            The commands describe and find do not accept it.

              sapcli functionmodule read Z_FUNCTION_MODULE
              sapcli functionmodule read - Z_FUNCTION_MODULE
              sapcli functionmodule read ZFG_PARENT Z_FUNCTION_MODULE

            To get the function group and package of a function module, run:

              sapcli functionmodule properties Z_FUNCTION_MODULE''')

        self.define()

    def build_new_metadata(self, connection, args):
        return sap.adt.ADTCoreData(language='EN', master_language='EN',
                                   responsible=sap.adt.responsible_for(connection))

    def instance(self, connection: Connection, name: str, args: argparse.Namespace,
                 metadata: Optional[sap.adt.ADTCoreData] = None) -> sap.adt.FunctionModule:
        group = get_group(connection, args, name=name)
        return sap.adt.FunctionModule(connection, name.upper(), group, metadata=metadata)

    def instance_from_file_path(self, connection: Connection, filepath: str,
                                args: argparse.Namespace,
                                metadata: Optional[sap.adt.ADTCoreData] = None) -> sap.adt.FunctionModule:
        basename = os.path.basename(filepath)
        parts = basename.split('.', 3)

        if len(parts) < 4 or not parts[0] or parts[1].lower() != 'fugr' or not parts[2] or parts[3].lower() != 'abap':
            raise sap.cli.core.InvalidCommandLineError(
                f'"{basename}" does not match the pattern FUNCTIONGROUP.fugr.FUNCTIONMODULE.abap')

        group = parts[0]
        name = parts[2]
        return sap.adt.FunctionModule(connection, name.upper(), group, metadata=metadata)

    def _insert_group_argument(self, cmd_def, more=None):
        group_help = GROUP_ARGUMENT_HELP
        if more is not None:
            # The first one would be taken for the group
            group_help += f'; it cannot be omitted if more {more} are given'

        # The name group is taken by the logon group from the global option --group
        cmd_def.insert_argument(0, 'group_name', nargs='?', default='-', help=group_help)

    def define_create(self, commands):
        create_cmd = super().define_create(commands)

        # Function Modules belong to a function group and not into a package!
        # The group cannot be resolved because the module does not exist yet.
        create_cmd.insert_argument(0, 'group_name', help='Function Group name')

        return create_cmd

    def define_read(self, commands):
        read_cmd = super().define_read(commands)

        # Function Modules belong to a function group and not into a package!
        self._insert_group_argument(read_cmd)

        return read_cmd

    def define_write(self, commands):
        write_cmd = super().define_write(commands)

        # Function Modules belong to a function group and not into a package!
        self._insert_group_argument(write_cmd, more='files')

        return write_cmd

    def define_activate(self, commands):
        activate_cmd = super().define_activate(commands)

        # Function Modules belong to a function group and not into a package!
        self._insert_group_argument(activate_cmd, more='names')

        return activate_cmd

    def define_delete(self, commands):
        delete_cmd = super().define_delete(commands)

        # The function group is needed to build the URL of the function module!
        self._insert_group_argument(delete_cmd, more='names')

        return delete_cmd

    def define_whereused(self, commands):
        whereused_cmd = super().define_whereused(commands)

        # The function group is needed to build the URL of the function module!
        self._insert_group_argument(whereused_cmd)

        return whereused_cmd

    def define_edit(self, commands):
        edit_cmd = super().define_edit(commands)

        # The function group is needed to build the URL of the function module!
        self._insert_group_argument(edit_cmd)

        return edit_cmd

    def define_properties(self, commands):
        properties_cmd = super().define_properties(commands)

        # Function Modules belong to a function group and not into a package!
        self._insert_group_argument(properties_cmd)

        return properties_cmd

    def define_describe(self, commands):
        describe_cmd = super().define_describe(commands)

        # The function group is not needed!
        describe_cmd.description = '''Prints out parameters and exceptions of the given function module

            Use it instead of reading the whole source code. Run sapcli help describe
            to learn how to read the output.'''
        self.declare_describe_resolve_types(describe_cmd)
        describe_cmd.append_examples('sapcli functionmodule describe Z_PRAISE_JAKUB',
                                     'sapcli functionmodule describe Z_PRAISE_JAKUB --resolve-types')

        return describe_cmd

    def print_properties(self, connection, args):
        """Prints out properties of the given function module: function group, package,
           description, processing type, RFC scope, etc.
        """

        console = args.console_factory()

        try:
            fmodule = self.instance(connection, args.name, args)
        except sap.adt.errors.FunctionModuleNotFoundError as ex:
            console.printerr(str(ex))
            return sap.cli.core.EXIT_CODE_NOT_FOUND

        return sap.cli.object.print_object_properties(connection, fmodule, console,
                                                      get_type_properties=_get_function_module_properties)


@CommandGroupFunctionModule.argument_corrnr()
@CommandGroupFunctionModule.argument('-t', '--processing_type', choices=['rfc', 'normal'],
                                     help='Processing type: remote-enabled (rfc) or normal function module')
@CommandGroupFunctionModule.argument('name', help=NAME_ARGUMENT_HELP)
@CommandGroupFunctionModule.argument('group_name', nargs='?', default='-', help=GROUP_ARGUMENT_HELP)
@CommandGroupFunctionModule.command()
def chattr(connection: Connection, args: argparse.Namespace) -> None:
    """Changes attributes of the given Function Module"""

    group = get_group(connection, args)
    fmodule = sap.adt.FunctionModule(connection, args.name.upper(), group)

    with fmodule.open_editor(corrnr=args.corrnr) as editor:
        # All attributes are sent back, hence they must be read under the lock.
        # Otherwise, changes made by others in the meantime would be overwritten.
        fmodule.fetch()

        if hasattr(args, 'processing_type'):
            fmodule.processing_type = args.processing_type  # type: ignore[method-assign]

        editor.push()
