#!/usr/bin/env python3
"""Keeps the output of sapcli --help complete because it is the manual which is
   always at hand and the first thing coding agents read.
"""

import unittest

import infra_cli


COMMANDS_WITH_EXAMPLES = {
    'sapcli aunit run',
    'sapcli atc run',
    'sapcli abap run',
    'sapcli checkin package',
    'sapcli checkout class',
    'sapcli checkout package',
    'sapcli checkout program',
    'sapcli class read',
    'sapcli class write',
    'sapcli cts create',
    'sapcli datapreview osql',
    'sapcli gcts clone',
    'sapcli gcts pull',
    'sapcli program read',
    'sapcli program write',
}


class TestHelpCompleteness(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.root = infra_cli.sapcli_command_tree()

    def test_all_commands_have_help(self):
        self.assertEqual(infra_cli.commands_without_help(self.root), [])

    def test_all_arguments_have_help(self):
        self.assertEqual(infra_cli.arguments_without_help(self.root), [])

    def test_lists_of_commands_have_only_summaries(self):
        self.assertEqual([node.name for node in self.root.walk() if '\n' in (node.help_text or '')], [])

    def test_no_implementation_details_in_help(self):
        self.assertEqual(infra_cli.help_texts_matching(self.root, r'SAPCliError|Exceptions:|``|command wrapper'), [])

    def test_release_warns_about_consequences(self):
        release = self.root.subcommands['cts'].subcommands['release'].parser.format_help()

        self.assertIn('cannot be undone', release)
        self.assertIn('explicitly', release)


class TestFindCommands(unittest.TestCase):

    maxDiff = None

    def test_groups_with_find(self):
        root = infra_cli.sapcli_command_tree()

        self.assertEqual(sorted(name for name, group in root.subcommands.items() if 'find' in group.subcommands),
                         ['abap', 'authorizationfield', 'bdef', 'class', 'dataelement', 'dcl', 'ddl', 'ddlx', 'domain',
                          'enho', 'enhs', 'functiongroup', 'functionmodule', 'include', 'interface', 'messageclass',
                          'package', 'program', 'srvb', 'srvd', 'structure', 'table', 'tabletype', 'transaction'])

    def test_groups_of_parts_do_not_have_find(self):
        """ADT quick search finds neither messages nor includes of function groups by type"""

        root = infra_cli.sapcli_command_tree()

        self.assertNotIn('find', root.subcommands['functiongroup'].subcommands['include'].subcommands)
        self.assertNotIn('find', root.subcommands['messageclass'].subcommands['message'].subcommands)


class TestHelpExamples(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.root = infra_cli.sapcli_command_tree()

    def test_popular_commands_have_examples(self):
        self.assertEqual(COMMANDS_WITH_EXAMPLES - infra_cli.commands_with_examples(self.root), set())

    def test_examples_are_valid(self):
        self.assertEqual(infra_cli.check_examples(self.root), [])


if __name__ == '__main__':
    unittest.main()
