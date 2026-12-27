# help

Prints the documentation in the format Markdown. The command needs neither
a connection to a system nor a valid configuration file.

```bash
sapcli help [TOPIC]
```

* _TOPIC_ the name of a command group or of another topic, e.g.
  `configuration` or `properties`; the list of all topics is printed by default

**Examples:**

```bash
sapcli help
sapcli help gcts
sapcli help configuration
```

The option `--help` of the commands prints just the list of parameters:

```bash
sapcli gcts clone --help
```
