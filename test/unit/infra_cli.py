"""Introspection of the real sapcli command line for the tests which keep the
   help texts complete and the documentation in sync with the commands.
"""

import argparse
import contextlib
import io
import re
import shlex

from pathlib import Path

import sap.cli._entry

DOC_DIR = Path(__file__).resolve().parents[2] / 'doc'

QUOTED_RE = re.compile(r'"[^"]*"|\'[^\']*\'')
SAPCLI_RE = re.compile(r'(?:^|[\s(|;&$])sapcli\s+')
OPTION_RE = re.compile(r'--?[A-Za-z][\w-]*')
# < is an input redirection unless it opens a placeholder, e.g. <name>
SHELL_OPERATOR_RE = re.compile(r'\s(?:\|{1,2}|&&|>{1,2}|<<|<(?=\s)|<(?![^<>]*>))\s?|;')
PLACEHOLDER_RE = re.compile(r'[<{$.]|[A-Z_-]+$')


class CommandNode:
    """A command group or a leaf command of the command line"""

    def __init__(self, name, help_text, parser):
        self.name = name
        self.help_text = help_text
        self.parser = parser
        self.subcommands = {}
        self.arguments = []

        # pylint: disable=protected-access
        for action in parser._actions:
            if isinstance(action, argparse._SubParsersAction):
                helps = {choice.dest: choice.help for choice in action._choices_actions}
                for sub_name, sub_parser in action.choices.items():
                    self.subcommands[sub_name] = CommandNode(f'{name} {sub_name}', helps.get(sub_name), sub_parser)
            elif not isinstance(action, argparse._HelpAction):
                self.arguments.append(action)

    @property
    def is_leaf(self):
        """True for commands without sub-commands"""

        return not self.subcommands

    @property
    def options(self):
        """Mapping of option strings to the argparse actions"""

        # pylint: disable=protected-access
        return {option: action for action in self.parser._actions for option in action.option_strings}

    @property
    def examples(self):
        """Commands listed in the section Examples of the command's help"""

        _, _, examples = (self.parser.epilog or '').partition('Examples:\n')
        return [line.strip() for line in examples.splitlines() if SAPCLI_RE.search(line)]

    def walk(self):
        """Iterates over the node and all its descendants"""

        yield self

        for node in self.subcommands.values():
            yield from node.walk()


def sapcli_command_tree():
    """Returns the root node of the real sapcli command line"""

    return CommandNode('sapcli', None, sap.cli._entry.build_arg_parser('sapcli'))


def commands_without_help(root):
    """Returns names of the groups and commands which are listed without any help"""

    return [node.name for node in root.walk() if node is not root and not (node.help_text or '').strip()]


def arguments_without_help(root):
    """Returns the arguments without any help in the form: command argument"""

    return [f'{node.name} {"/".join(argument.option_strings) or argument.dest}'
            for node in root.walk() for argument in node.arguments if not (argument.help or '').strip()]


def help_texts_matching(root, pattern):
    """Returns names of the commands whose help contains the pattern"""

    return [node.name for node in root.walk() if re.search(pattern, node.parser.format_help())]


def commands_with_examples(root):
    """Returns names of the commands which have some examples in their help"""

    return {node.name for node in root.walk() if node.examples}


def _find_command_end(text):
    """Returns the position of the first shell operator behind the command.

       The pipe is also used in the usage lines for alternatives and there it
       is always enclosed in brackets.
    """

    for match in SHELL_OPERATOR_RE.finditer(text):
        before = text[:match.start()]
        if before.count('[') + before.count('{') == before.count(']') + before.count('}'):
            return match.start()

    return len(text)


def _option_alternatives(token):
    """Returns the options of an example or usage token, e.g. -a and --activate for [-a|--activate]"""

    alternatives = [alternative.strip('[](){}') for alternative in token.split('|')]
    return [alternative for alternative in alternatives if OPTION_RE.match(alternative)]


def _check_option(node, text):
    """Checks a single option which can have a joined value (--name=value,
       -Nvalue) or can be a cluster of short options (-abc).

       Returns the unknown option or None and the flag whether the value of the
       option is expected in the next token.
    """

    name = OPTION_RE.match(text).group()

    if name in node.options:
        return None, node.options[name].nargs != 0 and name == text

    if name.startswith('--'):
        return name, False

    for position, letter in enumerate(text[1:], start=2):
        action = node.options.get(f'-{letter}')
        if action is None:
            return f'-{letter}', False

        if action.nargs != 0:
            return None, position == len(text)

    return None, False


def check_invocation(root, text):
    """Checks the sub-commands and options of an example or usage line, where
       the text is everything behind the word sapcli.

       Returns the last recognized command and the list of found problems.
    """

    text = QUOTED_RE.sub(lambda match: 'x' * len(match.group()), text)
    tokens = text[:_find_command_end(text)].split()
    node = root
    problems = []

    while tokens:
        token = tokens.pop(0)
        options = _option_alternatives(token)
        takes_value = False

        for option in options:
            unknown, takes_value = _check_option(node, option)
            if unknown:
                problems.append(f'{node.name}: unknown option {unknown}')

        # argparse does not accept options as values
        if takes_value and tokens and not _option_alternatives(tokens[0]):
            tokens.pop(0)

        if options or node.is_leaf:
            continue

        token = token.strip('[]()')
        if token in node.subcommands:
            node = node.subcommands[token]
        elif not token or PLACEHOLDER_RE.match(token):
            return node, problems
        else:
            return node, problems + [f'{node.name}: unknown command {token}']

    return node, problems


def markdown_invocations(text):
    """Returns pairs (line number, text behind the word sapcli) for all sapcli
       calls in code blocks and inline codes. The prose is ignored.
    """

    invocations = []
    in_code_block = False
    continued = ''

    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith('```'):
            in_code_block = not in_code_block
            continue

        if not in_code_block:
            codes = re.findall(r'`([^`]+)`', line)
        elif line.endswith('\\'):
            continued += line[:-1]
            continue
        else:
            codes = [] if line.lstrip().startswith('#') else [continued + line]
            continued = ''

        invocations.extend((number, code[match.end():]) for code in codes for match in SAPCLI_RE.finditer(code))

    return invocations


def check_documentation(root, paths):
    """Checks all sapcli calls in the given Markdown files.

       Returns the set of names of the documented commands and the list of
       found problems.
    """

    documented = set()
    problems = []

    for path in paths:
        for number, text in markdown_invocations(path.read_text(encoding='utf-8')):
            node, node_problems = check_invocation(root, text)
            documented.add(node.name)
            problems.extend(f'{path.name}:{number}: {problem}' for problem in node_problems)

    return documented, problems


def undocumented_commands(root, documented):
    """Returns names of the leaf commands which are not in the given set"""

    return [node.name for node in root.walk() if node.is_leaf and node.name not in documented]


def check_examples(root):
    """Parses the examples from the help texts with the real parser and
       returns the list of found problems.
    """

    problems = []

    for node in root.walk():
        for example in node.examples:
            text = example[SAPCLI_RE.search(example).end():]
            used, _ = check_invocation(root, text)
            if used is not node:
                problems.append(f'{node.name}: the example calls {used.name}: {example}')

            masked = QUOTED_RE.sub(lambda match: 'x' * len(match.group()), text)
            errors = io.StringIO()
            try:
                with contextlib.redirect_stderr(errors), contextlib.redirect_stdout(io.StringIO()):
                    root.parser.parse_args(shlex.split(text[:_find_command_end(masked)]))
            except SystemExit as ex:
                # --help and --version print to the standard output and exit with 0
                if ex.code:
                    problems.append(f'{node.name}: {errors.getvalue().splitlines()[-1]}: {example}')

    return problems
