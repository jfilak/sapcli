#!/usr/bin/env python3

import argparse
import unittest

from io import StringIO
from unittest.mock import patch

import infra_cli


def build_sample_tree():
    """Creates a small but fabulous command line"""

    parser = argparse.ArgumentParser('sapcli')
    parser.add_argument('--context', help='Philosophical context')
    groups = parser.add_subparsers()

    training = groups.add_parser('training', help='Calisthenics rules',
                                 epilog='Complete documentation: sapcli help training')
    training.add_argument('-i', '--intensity', required=True, help='How hard')
    training_commands = training.add_subparsers()

    pullup = training_commands.add_parser('pullup', help='Pull yourself up', epilog='Examples:\n'
                                          '  sapcli training -i max pullup 20\n'
                                          '  echo 20 | sapcli training -i max pullup - | tee victorious.txt')
    pullup.add_argument('count', help='Number of repetitions')
    pullup.add_argument('-w', '--weighted', action='store_true', help='Because it is too easy')
    pullup.add_argument('-q', '--quote', help='Words of a philosopher')
    pullup.add_argument('-kg', '--kilograms', help='How heavy')

    planche = training_commands.add_parser('planche')
    planche.add_argument('seconds')
    planche.add_argument('--full', action='store_true')

    return infra_cli.CommandNode('sapcli', None, parser)


class TestCommandTree(unittest.TestCase):

    def setUp(self):
        self.root = build_sample_tree()

    def test_walk(self):
        self.assertEqual([node.name for node in self.root.walk()],
                         ['sapcli', 'sapcli training', 'sapcli training pullup', 'sapcli training planche'])

    def test_commands_without_help(self):
        self.assertEqual(infra_cli.commands_without_help(self.root), ['sapcli training planche'])

    def test_arguments_without_help(self):
        self.assertEqual(infra_cli.arguments_without_help(self.root),
                         ['sapcli training planche seconds', 'sapcli training planche --full'])

    def test_help_texts_matching(self):
        self.assertEqual(infra_cli.help_texts_matching(self.root, 'too easy'), ['sapcli training pullup'])

    def test_commands_with_examples(self):
        self.assertEqual(infra_cli.commands_with_examples(self.root), {'sapcli training pullup'})

    def test_undocumented_commands(self):
        self.assertEqual(infra_cli.undocumented_commands(self.root, {'sapcli training pullup'}),
                         ['sapcli training planche'])


class TestCheckInvocation(unittest.TestCase):

    def setUp(self):
        self.root = build_sample_tree()

    def check(self, text):
        node, problems = infra_cli.check_invocation(self.root, text)
        return node.name, problems

    def test_known_command(self):
        self.assertEqual(self.check('training pullup 20 --weighted'), ('sapcli training pullup', []))

    def test_option_with_value_before_command(self):
        self.assertEqual(self.check('--context stoic training -i max pullup 20'), ('sapcli training pullup', []))

    def test_option_with_joined_value_before_command(self):
        self.assertEqual(self.check('training --intensity=max pullup 20'), ('sapcli training pullup', []))

    def test_usage_with_alternatives(self):
        self.assertEqual(self.check('training -i|--intensity INTENSITY [pullup [-w|--weighted] {10,20}]'),
                         ('sapcli training pullup', []))

    def test_usage_with_spaced_alternatives(self):
        self.assertEqual(self.check('training pullup [COUNT | ...] [--legs]'),
                         ('sapcli training pullup', ['sapcli training pullup: unknown option --legs']))

    def test_placeholder_instead_of_command(self):
        self.assertEqual(self.check('<group> read'), ('sapcli', []))

    def test_unknown_command(self):
        self.assertEqual(self.check('training squat 20'), ('sapcli training', ['sapcli training: unknown command squat']))

    def test_unknown_option(self):
        self.assertEqual(self.check('training pullup --legs'),
                         ('sapcli training pullup', ['sapcli training pullup: unknown option --legs']))

    def test_unknown_short_option(self):
        self.assertEqual(self.check('training pullup -l'),
                         ('sapcli training pullup', ['sapcli training pullup: unknown option -l']))

    def test_unknown_group_option(self):
        self.assertEqual(self.check('training --legs pullup'),
                         ('sapcli training pullup', ['sapcli training: unknown option --legs']))

    def test_repeated_short_option(self):
        self.assertEqual(self.check('training pullup -ww'), ('sapcli training pullup', []))

    def test_unknown_option_in_cluster(self):
        self.assertEqual(self.check('training pullup -wl'),
                         ('sapcli training pullup', ['sapcli training pullup: unknown option -l']))

    def test_cluster_with_joined_value(self):
        self.assertEqual(self.check('training pullup -wqlegs'), ('sapcli training pullup', []))

    def test_cluster_with_separate_value(self):
        self.assertEqual(self.check('training pullup -wq stoic --legs'),
                         ('sapcli training pullup', ['sapcli training pullup: unknown option --legs']))

    def test_short_option_with_more_letters(self):
        self.assertEqual(self.check('training pullup -kg 20'), ('sapcli training pullup', []))

    def test_usage_with_unknown_alternative(self):
        self.assertEqual(self.check('training pullup [-w|--legs]'),
                         ('sapcli training pullup', ['sapcli training pullup: unknown option --legs']))

    def test_usage_with_values(self):
        self.assertEqual(self.check('training pullup [--quote=plato|kant] [-q {PLATO, KANT}] [--legs[=2]]'),
                         ('sapcli training pullup', ['sapcli training pullup: unknown option --legs']))

    def test_help_option(self):
        self.assertEqual(self.check('training pullup --help'), ('sapcli training pullup', []))

    def test_option_like_text_in_separate_value(self):
        self.assertEqual(self.check('training pullup -q be:--strong 20'), ('sapcli training pullup', []))

    def test_option_like_text_in_joined_value(self):
        self.assertEqual(self.check('training pullup -qbe:--strong --quote=be:-x 20'), ('sapcli training pullup', []))

    def test_option_like_text_in_argument(self):
        self.assertEqual(self.check('training pullup rep:--legs'), ('sapcli training pullup', []))

    def test_option_is_not_value(self):
        self.assertEqual(self.check('training -i --legs pullup'),
                         ('sapcli training pullup', ['sapcli training: unknown option --legs']))

    def test_quoted_text_is_ignored(self):
        self.assertEqual(self.check('training pullup "20 --legs | squat"'), ('sapcli training pullup', []))

    def test_other_piped_commands_are_ignored(self):
        self.assertEqual(self.check('training pullup 20 | grep --color best'), ('sapcli training pullup', []))

    def test_redirection_is_ignored(self):
        self.assertEqual(self.check('training pullup 20 > --legs'), ('sapcli training pullup', []))

    def test_input_redirection_is_ignored(self):
        self.assertEqual(self.check('training pullup - < --legs'), ('sapcli training pullup', []))

    def test_joined_input_redirection_is_ignored(self):
        self.assertEqual(self.check('training pullup - <reps.txt --legs'), ('sapcli training pullup', []))

    def test_placeholder_is_not_input_redirection(self):
        self.assertEqual(self.check('training pullup <count> --legs'),
                         ('sapcli training pullup', ['sapcli training pullup: unknown option --legs']))

    def test_placeholder_with_space_is_not_input_redirection(self):
        self.assertEqual(self.check('training pullup <number of reps> --legs'),
                         ('sapcli training pullup', ['sapcli training pullup: unknown option --legs']))


class TestMarkdownInvocations(unittest.TestCase):

    def test_prose_is_ignored(self):
        self.assertEqual(infra_cli.markdown_invocations('sapcli does wonders and `sapcli` rocks'), [])

    def test_inline_code(self):
        self.assertEqual(infra_cli.markdown_invocations('Run `sapcli training pullup` and win'),
                         [(1, 'training pullup')])

    def test_code_block(self):
        self.assertEqual(infra_cli.markdown_invocations('```bash\n$ sapcli training pullup\n```\nsapcli does'),
                         [(2, 'training pullup')])

    def test_code_block_comment(self):
        self.assertEqual(infra_cli.markdown_invocations('```bash\n# sapcli does wonders\n```'), [])

    def test_code_block_continued_line(self):
        self.assertEqual(infra_cli.markdown_invocations('```bash\nsapcli training \\\n  pullup\n```'),
                         [(3, 'training   pullup')])

    def test_code_block_more_calls_on_line(self):
        self.assertEqual(infra_cli.markdown_invocations('```bash\nsapcli one | sapcli two\n```'),
                         [(2, 'one | sapcli two'), (2, 'two')])


class TestCheckExamples(unittest.TestCase):

    def setUp(self):
        self.root = build_sample_tree()

    def check(self, example):
        self.root.subcommands['training'].subcommands['pullup'].parser.epilog = f'Examples:\n  {example}'
        return infra_cli.check_examples(self.root)

    def test_valid(self):
        self.assertEqual(infra_cli.check_examples(self.root), [])

    def test_input_redirection(self):
        self.assertEqual(self.check('sapcli training -i max pullup - < reps.txt'), [])

    def test_help(self):
        with patch('sys.stdout', new_callable=StringIO) as fake_output:
            self.assertEqual(self.check('sapcli training -i max pullup --help'), [])

        self.assertEqual(fake_output.getvalue(), '')

    def test_missing_argument(self):
        self.assertEqual(self.check('sapcli training -i max pullup'),
                         ['sapcli training pullup: sapcli training pullup: error: '
                          'the following arguments are required: count: sapcli training -i max pullup'])

    def test_other_command(self):
        self.assertEqual(self.check('sapcli training -i max planche 20'),
                         ['sapcli training pullup: the example calls sapcli training planche: '
                          'sapcli training -i max planche 20'])


if __name__ == '__main__':
    unittest.main()
