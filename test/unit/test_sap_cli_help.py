#!/usr/bin/env python3

import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

import sap
import sap.cli.help
from sap.errors import SAPCliError

from infra import generate_parse_args
from mock import ConsoleOutputTestCase, PatcherTestCase


parse_args = generate_parse_args(sap.cli.help.CommandGroup())

INDEX_PAGE = '# Fabulous topics\n\n1. [calisthenics](commands/calisthenics.md) - Awesome training\n'
CONFIGURATION_PAGE = '# Configuration\n\nJakub is always well configured.\n'
CALISTHENICS_PAGE = '# calisthenics\n\nJakub — the best athlete.\n\n```bash\nsapcli calisthenics pullup 20\n```\n'


class TestHelp(ConsoleOutputTestCase, PatcherTestCase):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        PatcherTestCase.__init__(self)

    def setUp(self):
        super().setUp()

        tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(tmp_dir.cleanup)

        self.doc_dir = Path(tmp_dir.name) / 'doc'
        (self.doc_dir / 'commands').mkdir(parents=True)
        (self.doc_dir / 'commands.md').write_text(INDEX_PAGE, encoding='utf-8')
        (self.doc_dir / 'configuration.md').write_text(CONFIGURATION_PAGE, encoding='utf-8')
        (self.doc_dir / 'architecture.md').write_text('# For developers only\n', encoding='utf-8')
        (self.doc_dir / 'commands' / 'calisthenics.md').write_text(CALISTHENICS_PAGE, encoding='utf-8')

        self.patch_console(console=self.console)
        self.set_doc_dir(self.doc_dir)

    def tearDown(self):
        self.unpatch_all()
        super().tearDown()

    def set_doc_dir(self, path):
        patcher = patch.object(sap.cli.help, 'DOC_DIR', path)
        patcher.start()
        self.addCleanup(patcher.stop)

    def execute(self, *argv):
        args = parse_args(*argv)
        return args.execute(None, args)

    def test_command_page_is_printed_unchanged(self):
        self.assertEqual(self.execute('calisthenics'), 0)
        self.assertConsoleContents(self.console, stdout=CALISTHENICS_PAGE)

    def test_other_topic(self):
        self.assertEqual(self.execute('configuration'), 0)
        self.assertConsoleContents(self.console, stdout=CONFIGURATION_PAGE)

    def test_no_topic_prints_index(self):
        self.assertEqual(self.execute(), 0)
        self.assertConsoleContents(self.console, stdout=INDEX_PAGE)

    def test_unknown_topic(self):
        with self.assertRaises(SAPCliError) as caught:
            self.execute('couching')

        self.assertEqual(str(caught.exception),
                         'Unknown topic "couching", the available topics are: calisthenics, commands, configuration')
        self.assertEmptyConsole(self.console)

    def test_developer_documentation_is_not_available(self):
        with self.assertRaises(SAPCliError) as caught:
            self.execute('architecture')

        self.assertIn('Unknown topic "architecture"', str(caught.exception))

    def test_missing_documentation(self):
        doc_dir = self.doc_dir / 'nirvana'
        self.set_doc_dir(doc_dir)

        with self.assertRaises(SAPCliError) as caught:
            self.execute('calisthenics')

        self.assertEqual(str(caught.exception),
                         f'Documentation not found in {doc_dir} - '
                         'if you use sapcli from its git repository, run the script sapcli in the root directory')


class TestHelpDocDir(unittest.TestCase):

    def test_packaged_documentation_is_default(self):
        self.assertEqual(sap.cli.help.DOC_DIR, Path(sap.__file__).parent / 'doc')


if __name__ == '__main__':
    unittest.main()
