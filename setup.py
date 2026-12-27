"""Packaging of the parts which cannot be described in pyproject.toml"""

from setuptools import find_namespace_packages, setup

# The documentation is stored in the directory doc but the command sapcli help
# needs it inside the package sap. The option packages.find of pyproject.toml
# cannot be combined with a package from a different directory.
setup(
    packages=find_namespace_packages(include=['sap', 'sap.*', 'plugins', 'plugins.*']) + ['sap.doc'],
    package_dir={'sap.doc': 'doc'},
    # The list must match PAGES in sap/cli/help.py
    package_data={'sap.doc': ['commands.md', 'configuration.md', 'commands/*.md']},
)
