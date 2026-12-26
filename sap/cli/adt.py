"""ADT configuration and parameters"""

import sap.adt
import sap.cli.core


class CommandGroup(sap.cli.core.CommandGroup):
    """Commands for discovering ADT configuration"""

    def __init__(self):
        super().__init__('adt', description='ADT (ABAP Development Tools) services provided by the system')


@CommandGroup.command('collections')
def abapclass(connection, args):
    """List ADT resources provided by the system and the supported versions of their formats"""

    console = args.console_factory()

    for typ, versions in connection.collection_types.items():
        console.printout(typ)

        for ver in versions:
            console.printout(' ', ver)
