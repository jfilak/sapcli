"""ADT Object export"""
import os
import sys

import sap.adt
import sap.adt.textelements
import sap.cli.core
from sap.cli.localrepo import OBJECT_HANDLERS, REPOSITORY_LAYOUT, ConsoleObserver
from sap.platform.abap.abapgit.fugr import SourceCodeFormat, checkout_function_group
from sap.platform.abap.localrepository import UnsupportedContent


class CommandGroup(sap.cli.core.CommandGroup):
    """Commands for exporting ADT objects"""

    def __init__(self):
        super().__init__('checkout', description='Download ABAP objects into local files in the abapGit format')


def _console_observer():
    """Returns the observer printing the progress to the console"""

    return ConsoleObserver(sap.cli.core.get_console())


def _checkout_object(connection, adt_type, name):
    """Checks out the object to the current directory"""

    OBJECT_HANDLERS.for_adt_type(adt_type).checkout(connection, adt_type, name.upper(), None, _console_observer())


@CommandGroup.argument('name', help='Class name')
@CommandGroup.examples('sapcli checkout class ZCL_AWESOME_SAPCLI')
@CommandGroup.command('class')
def abapclass(connection, args):
    """Download all sources and attributes of the class"""

    _checkout_object(connection, sap.adt.Class.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='Program name')
@CommandGroup.examples('sapcli checkout program Z_AWESOME_SAPCLI')
@CommandGroup.command()
def program(connection, args):
    """Download the source code and attributes of the program"""

    _checkout_object(connection, sap.adt.Program.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='Interface name')
@CommandGroup.command()
def interface(connection, args):
    """Download the source code and attributes of the interface"""

    _checkout_object(connection, sap.adt.Interface.OBJTYPE.code, args.name)


@CommandGroup.argument('-f', '--format', type=str,
                       choices=[SourceCodeFormat.ABAP.value, SourceCodeFormat.ABAPGIT.value],
                       default=SourceCodeFormat.ABAPGIT.value,
                       help='Source code format of function modules: as serialized by abapGit (ABAPGIT) '
                            'or as stored in the system (ABAP) (default: ABAPGIT)')
@CommandGroup.argument('name', help='Function Group name')
@CommandGroup.command()
def function_group(connection, args):
    """Download function modules, includes, and attributes of the function group"""

    try:
        checkout_function_group(connection, args.name.upper(), _console_observer(),
                                source_format=SourceCodeFormat(args.format))
    except sap.cli.core.SAPCliError as ex:
        sap.cli.core.printerr(f'Checkout failed: {str(ex)}')
        return 1

    return 0


@CommandGroup.argument('name', help='Table Type name')
@CommandGroup.command()
def tabletype(connection, args):
    """Download attributes of the table type"""

    _checkout_object(connection, sap.adt.TableType.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='CDS data definition name')
@CommandGroup.command('ddl')
def datadefinition(connection, args):
    """Download the source code and attributes of the CDS data definition"""

    _checkout_object(connection, sap.adt.DataDefinition.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='CDS access control name')
@CommandGroup.command('dcl')
def accesscontrol(connection, args):
    """Download the source code and attributes of the CDS access control"""

    _checkout_object(connection, sap.adt.AccessControl.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='CDS metadata extension name')
@CommandGroup.command('ddlx')
def metadataextension(connection, args):
    """Download the source code and attributes of the CDS metadata extension"""

    _checkout_object(connection, sap.adt.MetadataExtension.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='Behavior definition name')
@CommandGroup.command('bdef')
def behaviordefinition(connection, args):
    """Download the source code and attributes of the behavior definition"""

    _checkout_object(connection, sap.adt.BehaviorDefinition.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='Table name')
@CommandGroup.command()
def table(connection, args):
    """Download attributes and technical settings of the database table"""

    _checkout_object(connection, sap.adt.Table.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='Structure name')
@CommandGroup.command()
def structure(connection, args):
    """Download attributes of the structure"""

    _checkout_object(connection, sap.adt.Structure.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='Domain name')
@CommandGroup.command()
def domain(connection, args):
    """Download attributes of the domain"""

    _checkout_object(connection, sap.adt.Domain.OBJTYPE.code, args.name)


@CommandGroup.argument('name', help='Data Element name')
@CommandGroup.command()
def dataelement(connection, args):
    """Download attributes of the data element"""

    _checkout_object(connection, sap.adt.DataElement.OBJTYPE.code, args.name)


def checkout_objects(connection, objects, observer, destdir=None, skip_unsupported=False):
    """Checkout all objects from the give list and returns the number of
       objects skipped because of unsupported contents.
    """

    if not os.path.isdir(destdir):
        os.makedirs(destdir)

    skipped = 0

    for obj in objects:
        handler = OBJECT_HANDLERS.for_adt_type(obj.typ)
        if handler is None:
            print(f'Unsupported object: {obj.typ} {obj.name}', file=sys.stderr)
            continue

        # Errors are reported by raising an SAPCliError because the command
        # line entry point prints out human friendly text.
        try:
            handler.checkout(connection, obj.typ, obj.name, destdir, observer)
        except UnsupportedContent as ex:
            if not skip_unsupported:
                raise

            # The user asked to skip such objects - the handler has not
            # written any file of the object
            observer.warning(f'Skipped {obj.typ} {obj.name}: {ex}')
            skipped += 1

    return skipped


def make_repo_dir_for_package(args):
    """Creates and populates the directory to checkout the package into."""

    repo_dir = args.directory
    if not repo_dir:
        repo_dir = args.name

    repo_dir = os.path.abspath(repo_dir)

    if not os.path.isdir(repo_dir):
        os.makedirs(repo_dir)

    REPOSITORY_LAYOUT.init_repository(repo_dir, args.starting_folder)

    return repo_dir


# @CommandGroup.argument('--folder-logic', choices=['full', 'prefix'], default='prefix')
@CommandGroup.argument('--skip-unsupported', action='store_true', default=False,
                       help='Skip objects with contents which cannot be checked out yet instead of failing')
@CommandGroup.argument('--no-recursive', dest='recursive', action='store_false',
                       help='Do not download the sub-packages')
@CommandGroup.argument('--recursive', dest='recursive', action='store_true', default=True,
                       help='Download also the sub-packages into sub-directories (default)')
@CommandGroup.argument('--starting-folder', default='src',
                       help='Sub-directory for the files of the objects (default: src)')
@CommandGroup.argument('directory', nargs='?', default=None,
                       help='To checkout the package into it; default=<PACKAGE NAME>')
@CommandGroup.argument('name', help='Package name')
@CommandGroup.examples("sapcli checkout package '$AWESOME_SAPCLI'",
                       "sapcli checkout package '$AWESOME_SAPCLI' ./victorious --no-recursive --skip-unsupported")
@CommandGroup.command()
def package(connection, args):
    """Download all objects of the package and its sub-packages"""

    repo_dir = make_repo_dir_for_package(args)
    source_code_dir = os.path.join(repo_dir, args.starting_folder)

    explored = sap.adt.Package(connection, args.name)
    observer = _console_observer()
    skipped = 0

    for package_name_hier, _, objects in sap.adt.package.walk(explored):
        destdir = os.path.abspath(source_code_dir)

        if len(package_name_hier) == 1:
            destdir = os.path.join(destdir, package_name_hier[0].lower())
        elif len(package_name_hier) > 1:
            hier_path = os.path.join(*package_name_hier)
            destdir = os.path.join(destdir, hier_path.lower())

        if not package_name_hier:
            package_name = args.name
        else:
            package_name = package_name_hier[-1]

        try:
            skipped += checkout_objects(connection, objects, observer, destdir=destdir,
                                        skip_unsupported=args.skip_unsupported)
        except UnsupportedContent as ex:
            raise sap.cli.core.SAPCliError(f'{ex} (use --skip-unsupported to skip such objects)') from ex

        REPOSITORY_LAYOUT.checkout_package(connection, package_name.upper(), destdir, observer)

        if not args.recursive:
            break

    if skipped:
        observer.warning(f'Skipped {skipped} objects with unsupported contents')
