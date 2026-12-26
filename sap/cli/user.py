"""ABAP User handling methods"""

import sap.cli.core
import sap.cli.helpers
import sap.rfc.user


class CommandGroup(sap.cli.core.CommandGroup):
    """Adapter converting command line parameters to sap.rfc.user
       methods calls.
    """

    def __init__(self):
        super().__init__('user', description='ABAP users')


@CommandGroup.argument('username', help='User name')
@CommandGroup.command()
def details(connection, args):
    """Prints out the alias and the last login of the user"""

    manager = sap.rfc.user.UserManager()
    rfc_details = manager.fetch_user_details(connection, args.username)
    sap.cli.core.printout('User      :', args.username)
    sap.cli.core.printout('Alias     :', rfc_details['ALIAS']['USERALIAS'])
    sap.cli.core.printout('Last Login:', rfc_details['LOGONDATA']['LTIME'])


@CommandGroup.argument('--type', choices=['Dialog', 'Service', 'System'], default='Dialog',
                       help='Type of the new user (default: Dialog)')
@CommandGroup.argument('--new-password', nargs='?', help='Password of the new user')
@CommandGroup.argument('username', help='User name')
@CommandGroup.command()
def create(connection, args):
    """Creates a new user"""

    manager = sap.rfc.user.UserManager()

    builder = manager.user_builder()
    builder.set_username(args.username)
    builder.set_type(args.type)
    builder.set_password(args.new_password)

    sap.cli.core.printout(manager.create_user(connection, builder))


@CommandGroup.argument('--new-password', nargs='?', help='New password of the user')
@CommandGroup.argument('username', help='User name')
@CommandGroup.command()
def change(connection, args):
    """Changes the password of the user"""

    manager = sap.rfc.user.UserManager()

    builder = manager.user_builder()
    builder.set_username(args.username)
    builder.set_password(args.new_password)

    sap.cli.core.printout(manager.change_user(connection, builder))
