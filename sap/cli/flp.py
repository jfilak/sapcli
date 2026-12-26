"""flp methods"""

import sap.cli.core
import sap.flp


class CommandGroup(sap.cli.core.CommandGroup):
    """Management for FLP Catalog"""

    def __init__(self):
        super().__init__('flp', description='SAP Fiori Launchpad')


@CommandGroup.argument('--config', type=str, required=True, help="Path to the YAML file with the definition of the Fiori Launchpad content")
@CommandGroup.command()
def init(connection, args):
    """Creates the catalogs, groups, and tiles listed in the configuration file"""

    builder = sap.flp.builder.Builder(connection, args.config)
    builder.run()
