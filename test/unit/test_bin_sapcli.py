#!/usr/bin/env python3

import importlib.util
import unittest

from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest.mock import patch

import sap.cli.help
from sap.cli._entry import main

ROOT_DIR = Path(__file__).resolve().parents[2]


def load_script():
    """Loads the script the same way as the script sapcli in the root directory"""

    path = str(ROOT_DIR / 'bin' / 'sapcli')
    spec = importlib.util.spec_from_file_location('sapcli', path, loader=SourceFileLoader('sapcli', path))
    module = importlib.util.module_from_spec(spec)
    # Do not litter the directory bin with the directory __pycache__
    with patch('sys.dont_write_bytecode', True):
        spec.loader.exec_module(module)

    return module


class TestBinSapcli(unittest.TestCase):

    def setUp(self):
        patcher = patch.object(sap.cli.help, 'DOC_DIR', Path('/not/the/repository'))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_main_is_available(self):
        self.assertIs(load_script().main, main)

    def test_documentation_of_repository_is_used(self):
        load_script()

        self.assertEqual(sap.cli.help.DOC_DIR, ROOT_DIR / 'doc')


if __name__ == '__main__':
    unittest.main()
