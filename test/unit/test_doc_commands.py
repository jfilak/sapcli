#!/usr/bin/env python3
"""Keeps the documentation in the directory doc/ in sync with the commands.

   If a test fails, either document the listed command in doc/commands/ or fix
   the listed line to match the output of sapcli COMMAND --help.
"""

import re
import unittest

import infra_cli

COMMANDS_DIR = infra_cli.DOC_DIR / 'commands'


class TestCommandsDocumentation(unittest.TestCase):

    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.root = infra_cli.sapcli_command_tree()
        cls.documented, cls.problems = infra_cli.check_documentation(
            cls.root, sorted(COMMANDS_DIR.glob('*.md')) + [infra_cli.DOC_DIR / 'configuration.md'])

    def test_all_commands_are_documented(self):
        self.assertEqual(infra_cli.undocumented_commands(self.root, self.documented), [])

    def test_all_command_groups_have_page(self):
        pages = {path.stem for path in COMMANDS_DIR.glob('*.md')}

        self.assertEqual(sorted(set(self.root.subcommands) - pages), [])

    def test_documented_calls_are_valid(self):
        self.assertEqual(self.problems, [])


class TestCommandsIndex(unittest.TestCase):

    def test_index_contains_all_files(self):
        index = (infra_cli.DOC_DIR / 'commands.md').read_text(encoding='utf-8')
        linked = re.findall(r'\(commands/([^)]+)\)', index)

        self.assertEqual(sorted(linked), sorted(path.name for path in COMMANDS_DIR.glob('*.md')))


if __name__ == '__main__':
    unittest.main()
