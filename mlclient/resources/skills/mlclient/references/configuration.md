# Configuration and environment discovery

## Find and inspect environments

```sh
ml env show
ml env show -e dev --defaults
ml env show -e dev content --defaults
ml env show --global
ml env init dev
ml env init personal --global
ml env copy dev dev-alt --edit
ml env edit dev
```

```python
from pathlib import Path
from mlclient.env import find_mlclient_directory

config_dir = find_mlclient_directory(Path.cwd())
config_file = config_dir / 'mlclient-dev.yaml'
```

- Project scope: `.mlclient/mlclient-NAME.yaml` in the checkout. Personal scope:
  `~/.mlclient/mlclient-NAME.yaml` for ad hoc CLI work and scripts run outside a
  project.
- Discovery walks from cwd through its parents (not the filesystem root) and stops
  at the nearest `.mlclient` directory. Only when none exists does it use
  `~/.mlclient`. Directories are never merged, and a nearer directory that lacks
  the requested environment does not fall back to home.
- `--global` belongs to `ml env ...` and `ml install ...` only; server commands
  have no such option. To use a home file regardless of cwd, load it explicitly
  (`MLEnvironment.load_file`, below).
- `ml env show` masks secrets. `--raw` prints the file verbatim and `--secrets`
  reveals values; use them only when needed and keep the output out of
  generated text and commits.
- To keep commented alternate credentials, edit with `ml env edit` or a focused
  text edit; a YAML parser drops comments. Prefer a separate named environment
  for an alternate account.

## Project code that depends on personal environments

When code uses `MLClientManager('NAME')` or the default manager, check whether the
repository can reproduce that configuration or silently relies on the author's
`~/.mlclient`:

1. Resolve the `.mlclient` directory for the intended launch directory.
2. Check what is tracked: `git ls-files -- .mlclient`, plus the setup docs. A file
   on disk may be ignored on purpose (secret hygiene); an explicit
   `manager.config = ...` assignment or a documented external-config contract may
   already solve the problem.
3. If the code resolves only to home and the repository has no project config,
   template or setup docs, say so once and offer project setup, for example:

> This code uses the dev environment from your home directory. The repository
> does not provide project configuration or a setup template, so another checkout
> will not have that connection. Shall I prepare project-local environments and
> a sanitized setup template for the team?

Then continue the requested work. On acceptance follow [setup](setup.md): keep real
credentials only in ignored local files, track only sanitized templates, and
create just the environments the code references (a new nearer `.mlclient`
directory shadows all of home). Do not migrate, overwrite or commit connection
files unasked. If names or cwd are dynamic, report the uncertainty, not a defect.

## Minimal environment

```yaml
app-name: example
host: localhost
protocol: http
username: my-user
password: REPLACE_LOCALLY
auth: digest
app-servers:
  - id: content
    port: 8100
    rest: true
```

```python
from mlclient import MLClientManager
from mlclient.env import MLEnvironment

manager = MLClientManager('dev')
with manager.get_client('content') as ml:
    print(ml.version)

environment = MLEnvironment.load_file('/path/to/mlclient-dev.yaml')
manager.config = environment
```

- Defaults provided besides your servers: `app-services` (8000), `manage` (8002),
  `admin` (8001), `health` (7997). An explicit entry with the same id replaces
  the default. Select the content connection explicitly when its REST server is
  not the default.
- Root settings inherit into servers; server-specific connection and SSL fields
  override them. Omitted server `auth` inherits; `auth: null` (or `app`)
  disables HTTP authentication. Explicit SSL fields merge field by field with
  the root SSL.
- YAML holds connection and auth data only, not `retry`, `timeout` or `limits`.
  Shell `${VAR}` placeholders are not expanded. Unknown keys, invalid auth and
  missing OAuth tokens fail early with the field path (no secret values).
- `manager.config` returns a copy: assign it back to affect later factories. It
  does not change the YAML or open clients.
- CLI `-c 8100` overrides the default REST connection's port; it does not discover
  App Servers. For `ml logs`, `--server` selects a log target, not a connection.
- Raw `.http` uses the selected primary connection; `.manage` uses Manage
  independently.
- The argument of `get_client` / `get_async_client` is an App Server id from
  `ml env show` (`'content'` in these examples is such an id); without one the
  first REST server is used. Requests run in that server's content database
  unless `database=` (CLI `-d`) names another. Read it with
  `ml http get /manage/v2/servers/ID/properties group-id=Default format=json -c manage -e dev`
  (`content-database`, `modules-database`).

## Runtime policies

```python
import httpx
from httpx_retries import Retry
from mlclient import MLClientManager

async def main():
    manager = MLClientManager('dev')
    async with manager.get_async_client(
        'content',
        timeout=httpx.Timeout(30, connect=5, pool=5),
        limits=httpx.Limits(max_connections=8, max_keepalive_connections=8),
        retry=Retry(total=2, backoff_factor=0.5, allowed_methods=['GET', 'HEAD']),
    ) as ml:
        return await ml.version()
```

Concurrency and deadlines: see python-cli.md "Async". `limits` bound open
connections, not created tasks. A per-request `timeout=5` overrides only that
request. An overall deadline wraps the coroutine (`asyncio.wait_for` on 3.10,
`asyncio.timeout` on 3.11+).

- Defaults: connect/pool 5s, read/write 60s. Health uses its own 5s defaults and
  no retries unless overridden. `timeout=None` disables every HTTP timeout;
  omitted or `UNSET` inherits.
- Retry default: up to 5 retries, backoff 0.5, methods HEAD/GET/PUT/DELETE/
  OPTIONS/TRACE, statuses 429/502/503 and eligible connection/write/pool/network
  errors. POST (including eval and invoke), ReadTimeout and 504 are not retried.
  `retry=0` disables retries, `retry=None` restores the tier default, an integer
  changes only the count. A bare `httpx_retries.Retry` uses that library's
  defaults (may include ReadTimeout and 504), so configure it deliberately.
- Timeouts bound one attempt, not the total across retries. Before replaying an
  uncertain mutation, check whether the server already committed it.
- Factory overrides (`get_client`, `get_async_client`, `get_config`) apply to the
  primary connection; manager-wide policy also reaches the auxiliary
  Manage/Admin/Health connections, so prefer factory policies to keep health
  fast. Misspelled keywords fail. Auxiliary sessions are lazy, shared between
  compatible configurations and closed with the client.
- `HTTPConfig.resolve(...)` builds a config and `config.clone(...)` changes one.
  `config=` takes precedence over separate keyword arguments.
- TLS verification and a client certificate are independent: `verify=False` keeps
  a configured certificate. Prefer a trusted CA. Use `SSLConfig` (CA, cert, key,
  key_password) and `AuthConfig` or a native `httpx.Auth`. Kerberos needs the
  optional `pyspnego`.
- Without a 401 challenge digest sends no credentials: use `auth=None` on
  application-level servers, or basic when credentials must be sent.
- OAuth: `AuthConfig(method="oauth", token=...)` with a JWT Resource Server
  (MarkLogic 11.2+); your code acquires and refreshes the token.
- Passwords, bearer tokens, key passwords and Cloud API keys are `SecretStr`;
  `get_secret_value()` discloses them. Never log or persist an unmasked dump.

More: [environments](https://monasticus.github.io/mlclient/dev/guides/environments/),
[connections](https://monasticus.github.io/mlclient/dev/advanced/connections/),
[HTTP configuration](https://monasticus.github.io/mlclient/dev/advanced/http/).
