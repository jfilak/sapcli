![Build Status](https://github.com/jfilak/sapcli/actions/workflows/python-package.yml/badge.svg)
[![codecov](https://codecov.io/gh/jfilak/sapcli/branch/master/graph/badge.svg)](https://codecov.io/gh/jfilak/sapcli)

# SAP CLI

Command line interface to SAP products

This tool provides command line interface for ADT which should help you to
build your CI tools.

This tool also provides a limited set of RFC Functionality for the cases
where ADT is not sufficient or possible.

## Features

The primary goal was to build a tool which would allow us to run ABAP Unit tests (even with test coverage):

```bash
sapcli aunit run class zcl_foo --output junit4
sapcli aunit run program zfoo_report --output junit4
sapcli aunit run package '$local_package' --output junit4
```

We also use it to run ATC checks and install [abapGit](https://github.com/larshp/abapGit),
which is delivered as a single-source ABAP program (report, SE38 thing):

```bash
sapcli package create '$abapgit' 'git for ABAP by Lars'
sapcli program create 'zabapgit' 'github.com/larshp/abapGit' '$abapgit'
curl https://raw.githubusercontent.com/abapGit/build/master/zabapgit.abap | sapcli program write 'zabapgit' - --activate
```

However, the tool's scope has broadened in the meantime and we use
sapcli to install the development abapGit:
```bash
sapcli checkin package '$abapgit'
```

We also use it to create and release transports/tasks, operate gCTS, and much more.

By the way, coding agents love `sapcli abap run` which allows them to run ABAP
snippets:

```bash
sapcli abap run - <<_EOF
    out->write( |Hello, { sy-uname }!| ).
_EOF
```

See the complete list of supported operations in [doc/commands.md](doc/commands.md)
or read the documentation without leaving your terminal:

```bash
sapcli help
sapcli help gcts
```

## Installation and usage

You need Python 3 (>=3.10) and very few basic Python packages to run sapcli.
No other dependencies are required since ADT operates over HTTP.

### Ubuntu

First of all, install Python 3:

```bash
sudo apt-get install -y python3.12
```

sapcli is not published as a PyPI package and is frequently updated, so the best
way to install it is direct installation from git repository (the rigorous
testing ensures the main branch is always in a working state).

Currently, the most comfortable tool is [pipx](https://pipx.pypa.io/), available
in Ubuntu 24.04 repositories:

```bash
sudo apt-get install -y pipx
```

Finally, install sapcli:

```bash
pipx install git+https://github.com/jfilak/sapcli.git
```

### Windows

Install **Python**:
- Open [https://www.python.org/downloads/](https://www.python.org/downloads/)
- Find the latest "bugfix"
- Click the download link
- Scroll down to the section Files
- Click the Download Python install manager button in the Windows rectangle
- Scroll down to the section Files
- Click the Download Installer (MSIX) button in the Windows rectangle
- Open the downloaded file and proceed with the installation

Note: for sapcli, you don't need CPython

Install **pipx**:
- Press the Windows Key, type "cmd", and press Enter
- Run: py -m pip install --user pipx
- If you need more details consult [pipx how-to](https://pipx.pypa.io/stable/how-to/install-pipx/#on-windows):

Note: the pipx documentation warns about PATH, so watch the output and run `ensurepath` if needed

```
<User Dir>\AppData\Roaming\Python\Python3XY\Scripts\pipx.exe ensurepath
```

Finally install **sapcli**:
- Go to [Releases](https://github.com/jfilak/sapcli/releases)
- Unfold Assets
- Copy the link to "sapcli-*.whl"
- Go to "cmd" again
- Run: `pipx install <the copied link>`
- Verify the installation by running: `sapcli --version`

#### Installing sapcli.exe to a custom folder

By default, pipx places `sapcli.exe` in `%USERPROFILE%\.local\bin`. If that folder
is scanned by Microsoft Defender (or another antivirus tool) and causes performance
issues or blocks execution, you can install `sapcli.exe` into a folder that is
excluded from scanning instead. If sapcli is already installed, uninstall it first:

```cmd
pipx uninstall sapcli
```

Then set the `PIPX_BIN_DIR` environment variable before running the install command.

**Command Prompt (cmd):**

```cmd
set PIPX_BIN_DIR=C:\REPLACE_ME\sapcli
pipx install <the copied link>
```

**PowerShell:**

```powershell
$env:PIPX_BIN_DIR = "C:\REPLACE_ME\sapcli"
pipx install <the copied link>
```

Afterwards, make sure `C:\REPLACE_ME\sapcli` is on your PATH by adding it to the
user environment variables in the Windows system settings, or from PowerShell:

```powershell
[System.Environment]::SetEnvironmentVariable("PATH", $env:PATH + ";C:\REPLACE_ME\sapcli", "User")
```

`PIPX_BIN_DIR` only controls where the `sapcli.exe` shim is placed — the Python
virtual environment resides under the configured `PIPX_HOME` location (in the
`venvs\sapcli` subfolder). You can check the current `PIPX_HOME` value by running:

```cmd
pipx environment --value PIPX_HOME
```

### Enable RFC features

RFC features are not enabled until you install the required dependencies, but sapcli is perfectly operational even without them because the other features only need HTTP connectivity.

sapcli uses [PyRFC](https://sap.github.io/PyRFC/intro.html) which provides Python API for communication
over SAP NetWeaver RFC.

Please follow the official installation instructions at:
[https://sap.github.io/PyRFC/install.html](https://sap.github.io/PyRFC/install.html)

#### Linux hints

It is not necessary to modify */etc/ld.so.conf.d/nwrfcsdk.conf* as you can
just set the environment variable LD\_LIBRARY\_PATH.

The required libraries are compiled in a way that allows you to execute them on any x86-64
GNU/Linux, so you can use the libraries located on your application server.

## Usage

You must provide the tool with hostname, client, user and password. It is
possible to use either command line parameters or environment variables.

You can prepare a configuration file like the following:

```bash
cat > .npl001.sapcli.openrc << _EOF
export SAP_USER=DEVELOPER
export SAP_PASSWORD=Down1oad
export SAP_ASHOST=vhcalpnlci
export SAP_CLIENT=001
export SAP_PORT=8000
export SAP_SSL=no
_EOF
```

and then you can source the configuration file in your shell to avoid the need
to repeat the configuration on command line parameters:

```bash
source .npl001.sapcli.openrc

sapcli package create '$abapgit' 'git for ABAP by Lars'
sapcli program create zabapgit 'github.com/larshp/abapGit' '$abapgit'
sapcli aunit run class zabapgit
```

### Configuration file

sapcli also supports a kubeconfig-style YAML configuration file at
`~/.sapcli/config.yml` (on Windows `C:\Users\<user>\.sapcli\config.yml`)
with named connections, users, and contexts:

```yaml
current-context: dev

connections:
  sap-standard:
    client: "100"
    port: 443
    ssl: true

users:
  dev-user:
    user: DEVELOPER

contexts:
  dev:
    connection: sap-standard
    user: dev-user
    ashost: dev.example.com
  qa:
    connection: sap-standard
    user: dev-user
    ashost: qa.example.com
```

Switch between systems instantly:

```bash
sapcli --context qa aunit run class zcl_foo
SAPCLI_CONTEXT=prod sapcli program read zreport
sapcli config use-context dev
```

The tool asks only for user and password if missing. All other parameters
either have own default value or causes fatal error if not provided.

### Authentication strategies

In addition to HTTP Basic Auth and OAuth 2.0 (for SAP BTP ABAP
Environment / "Steampunk"), sapcli supports **kubectl-style auth
plugins** for cases neither covers: SAML2 single sign-on, client
certificates stored in the operating system's keystore, or any
corporate IdP that needs a browser. The plugin is an external command
that you point sapcli at:

```yaml
users:
  sso-user:
    auth_plugin:
      command: /path/to/your-plugin
      parameters:
        channel: msedge
```

sapcli runs the plugin once, caches the cookies (or token, or cert
reference) it returns under `~/.local/state/sapcli/` (or
`~/Library/Application Support/sapcli/` on macOS,
`%LOCALAPPDATA%\sapcli\` on Windows), and reuses them across ADT, gCTS,
and OData commands until they expire.
`sapcli --auth-plugin-invalidate-cache` forces a re-authentication.

The plugin can be implemented in any language and pull in whatever
dependencies it needs (playwright for browser SSO, pywin32 for the
Windows cert store, ...) without polluting sapcli's installation. A
reference plugin that wraps Basic Auth lives at
`plugins/auth/basic-auth-cookies.py`. See the
[Auth plugins section](doc/configuration.md#auth-plugins) of the
configuration documentation for the protocol and writing-your-own
guide.

Find the complete documentation in [doc/configuration.md](doc/configuration.md)

#### Available plugins

- [sapcli-auth-plugin-sso](https://github.com/jfilak/sapcli-auth-plugin-sso) -
  Client certificate (mTLS) single sign-on using the operating system's
  keystore (Windows Certificate Store, macOS Keychain, Linux NSS), including
  non-exportable keys.

Have you written a plugin? Pull requests adding it to this list are welcome.

### RFC usage

When using the RFC features you have to provide the following additional
parameters:

* __--sysnr__ which can be provided as the environment value **SAP\_SYSNR**

## For developers

Your contribution is more than welcome! Nothing is worse than the code that does not exist.

Have a look into [CONTRIBUTING guide](CONTRIBUTING.md), if you are not sure how to start.

And even seasoned GitHub contributors might consider checking out [HACKING guide](HACKING.md).
