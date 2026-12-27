#!/usr/bin/env python3
"""Keeps the documentation in the directory doc/ in sync with the commands.

   If a test fails, either document the listed command in doc/commands/ or fix
   the listed line to match the output of sapcli COMMAND --help.
"""

import re
import unittest

import infra_cli

COMMANDS_DIR = infra_cli.DOC_DIR / 'commands'
PAGES = [infra_cli.DOC_DIR / 'commands.md', infra_cli.DOC_DIR / 'configuration.md', *sorted(COMMANDS_DIR.glob('*.md'))]

# The old names of pages which are kept to not break existing links
RENAMED_PAGES = {
    'authorizations.md': 'authorizationfield.md',
    'businessservice.md': 'rap.md',
    'featuretoggles.md': 'featuretoggle.md',
    'metadata_extension.md': 'ddlx.md',
}


class TestCommandsDocumentation(unittest.TestCase):

    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.root = infra_cli.sapcli_command_tree()
        cls.documented, cls.problems = infra_cli.check_documentation(cls.root, PAGES)

    def test_all_commands_are_documented(self):
        self.assertEqual(infra_cli.undocumented_commands(self.root, self.documented), [])

    def test_all_command_groups_have_page(self):
        pages = {path.stem for path in COMMANDS_DIR.glob('*.md')}

        self.assertEqual(sorted(set(self.root.subcommands) - pages), [])

    def test_documented_calls_are_valid(self):
        self.assertEqual(self.problems, [])


class TestPagesEncoding(unittest.TestCase):

    def test_pages_can_be_printed_on_windows(self):
        """Python on Windows encodes redirected output, e.g. captured by coding
           agents, in the ANSI code page and crashes on other characters
        """

        used = set(''.join(path.read_text(encoding='utf-8') for path in PAGES))
        printable = set(''.join(used).encode('cp1252', errors='ignore').decode('cp1252'))

        self.assertEqual(used - printable, set())


class TestCommandsIndex(unittest.TestCase):

    def test_index_contains_all_files(self):
        index = (infra_cli.DOC_DIR / 'commands.md').read_text(encoding='utf-8')
        linked = re.findall(r'\(commands/([^)]+)\)', index)

        self.assertEqual(sorted(linked),
                         sorted(path.name for path in COMMANDS_DIR.glob('*.md') if path.name not in RENAMED_PAGES))


class TestRenamedPages(unittest.TestCase):

    maxDiff = None

    def test_old_pages_link_new_pages(self):
        links = {name: re.findall(r'\(([^)]+\.md)\)', (COMMANDS_DIR / name).read_text(encoding='utf-8'))
                 for name in RENAMED_PAGES}

        self.assertEqual(links, {old: [new] for old, new in RENAMED_PAGES.items()})


if __name__ == '__main__':
    unittest.main()
