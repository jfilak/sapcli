"""ADT SQL Console Functions"""

import json

import sap.adt
from sap.cli.core import printout
import sap.cli.core


class CommandGroup(sap.cli.core.CommandGroup):
    """Adapter converting command line parameters to sap.adt.DataPreview methods
       calls.
    """

    def __init__(self):
        super().__init__('datapreview', description='Query database tables and CDS views with ABAP SQL')


@CommandGroup.argument('-n', '--noheadings', action='store_true', default=False,
                       help='Do not print the column names (human only)')
@CommandGroup.argument('-o', '--output', choices=['human', 'json'], default='human',
                       help='Output format (default: human)')
@CommandGroup.argument('--noaging', action='store_false', default=True, help='Turn data aging off')
@CommandGroup.argument('--rows', type=int, default=100, help='Maximum number of returned rows (default: 100)')
@CommandGroup.argument('statement', type=str, help='ABAP SQL syntax without period')
@CommandGroup.examples('sapcli datapreview osql "SELECT mandt, cccategory FROM t000"',
                       'sapcli datapreview osql --output json --rows 10 "SELECT * FROM tadir WHERE obj_name LIKE \'ZCL_WIN%\'"')
@CommandGroup.command()
def osql(connection, args):
    """Executes the given ABAP SQL (Open SQL) SELECT and prints out the results"""

    sqlconsole = sap.adt.DataPreview(connection)
    table = sqlconsole.execute(args.statement, rows=args.rows, aging=args.noaging)

    if args.output == 'json':
        printout(json.dumps(table, indent=2))
    else:
        header = args.noheadings
        for row in table:
            if not header:
                printout(' | '.join(row.keys()))
                header = True

            printout(' | '.join(row.values()))
