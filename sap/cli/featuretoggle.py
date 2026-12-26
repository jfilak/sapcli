"""Feature Toggle Command Line Interface"""

import sap.cli.core
import sap.cli.helpers
import sap.adt.featuretoggle


class CommandGroup(sap.cli.core.CommandGroup):
    """Adapter converting command line parameters to sap.rfc.user
       methods calls.
    """

    def __init__(self):
        super().__init__('featuretoggle', description='Feature toggles: print their state and switch them on or off')


@CommandGroup.argument('id', help='Feature Toggle identifier')
@CommandGroup.command()
def state(connection, args):
    """Print out the client and user state of the Feature Toggle"""

    manager = sap.adt.featuretoggle.FeatureToggleManager(connection)
    states = manager.fetch_feature_toggle_state(args.id.lower())

    console = args.console_factory()
    console.printout(f"Client {args.client}: {states.client_state.value}")
    console.printout(f"User {args.user}: {states.user_state.value}")
    return 0


@CommandGroup.argument('--corrnr', type=str, required=True,
                       help='Transport Request to capture Feature Toggle changes')
@CommandGroup.argument('id', help='Feature Toggle identifier')
@CommandGroup.command()
def on(connection, args):
    """Enable Feature Toggle"""

    manager = sap.adt.featuretoggle.FeatureToggleManager(connection)
    manager.switch_feature_toggle_on(args.id.lower(), corrnr=args.corrnr)
    return 0


@CommandGroup.argument('--corrnr', type=str, required=True,
                       help='Transport Request to capture Feature Toggle changes')
@CommandGroup.argument('id', help='Feature Toggle identifier')
@CommandGroup.command()
def off(connection, args):
    """Disable Feature Toggle"""

    manager = sap.adt.featuretoggle.FeatureToggleManager(connection)
    manager.switch_feature_toggle_off(args.id.lower(), corrnr=args.corrnr)
    return 0
