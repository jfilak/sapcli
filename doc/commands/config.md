# config

Commands for displaying and modifying the configuration file of sapcli. The
format of the file and the other ways of configuring sapcli are described on the
page [configuration](../configuration.md).

1. [Managing connections](#managing-connections)
2. [Managing users](#managing-users)
3. [Managing contexts](#managing-contexts)
4. [Merging configuration files](#merging-configuration-files)

```bash
# Show the current effective configuration
sapcli config view

# Show the current context name
sapcli config current-context

# Switch the active context
sapcli config use-context prod

# List available contexts
sapcli config get-contexts

# Merge a shared configuration file into your config
sapcli config merge --source /shared/team-connections.yml

# Merge from an HTTPS URL
sapcli config merge --source https://config.company.com/sapcli/common.yml

# Merge and overwrite existing entries
sapcli config merge --source /shared/team-connections.yml --overwrite

# Merge from an HTTP URL (not recommended)
sapcli config merge --source http://internal-server/config.yml --insecure

# Merge from HTTPS without certificate validation (e.g. self-signed cert)
sapcli --skip-ssl-validation config merge --source https://internal-server/config.yml
```

## Managing connections

```bash
# Create a new connection
sapcli config set-connection dev-server --ashost dev.example.com --client 100 --port 443 --ssl

# Update an existing connection (only specified fields change, others preserved)
sapcli config set-connection dev-server --port 8443

# Add OAuth 2.0 credentials to a connection (see "OAuth 2.0 authentication" in configuration.md)
sapcli config set-connection cloud-srv \
    --token-url https://auth.example.com \
    --client-id sb-app!t12345 \
    --client-secret my-client-secret

# List all connections
sapcli config get-connections

# Delete a connection (blocked if referenced by contexts)
sapcli config delete-connection dev-server

# Force delete even if referenced
sapcli config delete-connection dev-server --force
```

## Managing users

```bash
# Create a new user
sapcli config set-user dev-user --user DEVELOPER

# Update a user (add or change password)
sapcli config set-user dev-user --password secret

# List all users
sapcli config get-users

# Delete a user (blocked if referenced by contexts)
sapcli config delete-user dev-user

# Force delete even if referenced
sapcli config delete-user dev-user --force
```

## Managing contexts

```bash
# Create a context linking a connection and user
sapcli config set-context dev --connection dev-server --user dev-user

# Update a context with field overrides
sapcli config set-context qa --connection dev-server --user dev-user --ashost qa.example.com

# Add a password override to a context
sapcli config set-context prod --password prod-secret

# Delete a context (unsets current-context if it pointed here)
sapcli config delete-context qa
```

All `set-*` commands use **upsert semantics**: they create the entry if it
does not exist, or merge the provided fields into the existing entry. Fields
not specified on the command line are preserved (patch/merge behavior).

## Merging configuration files

The `merge` command allows you to incorporate connection details from a shared
configuration file into your personal config. This is useful for onboarding
new users or distributing common system connection details across a team.

**Merge semantics:**

- The `connections`, `users`, and `contexts` sections are merged additively.
- Existing entries with the same name are **not overwritten** by default. Your
  personal config always wins. Use `--overwrite` to replace existing entries.
- Your `current-context` is never changed by the merge.
- The command prints a summary of what was added and what was skipped.

**Source types:**

- **Local file path**: any file path on the local filesystem.
- **HTTPS URL**: a remote configuration file served over HTTPS. Plain HTTP
  is rejected for security reasons.

**Security notes:**

- Shared configuration files should not contain passwords. The command will
  warn if the source file contains credentials.
- Remote sources must use HTTPS. Plain HTTP URLs are rejected unless
  `--insecure` is passed, which should only be used for trusted internal
  networks.
- For HTTPS servers with self-signed certificates or CA trust issues (common
  on Windows), use the global `--skip-ssl-validation` flag to skip certificate
  verification:
  ```bash
  sapcli --skip-ssl-validation config merge --source https://internal-server/config.yml
  ```
