# CLI and Python execution

## Evaluate code

```sh
ml eval -e dev -c content '1 + 1'
ml eval -e dev -c content -j '1 + 1'
ml eval -e dev -c content ./query.xqy -d Documents
ml eval -e dev -c content ./query.js
ml eval -e dev -x 'declare variable $uri external; fn:doc($uri)' --var uri=/a.json
```

```python
from mlclient import MLClientManager

with MLClientManager('dev').get_client('content') as ml:
    values = ml.eval.file(
        'query.xqy', variables={'uri': '/a.json'},
        database='Documents', timeout=10,
    )
    other = ml.eval.file('query.sjs')
```

- Inline code is XQuery; `-j` makes it JavaScript, `-x` makes XQuery explicit.
  A path argument is read as a file; `@path` forces a file.
- `ml.eval.file()` sends the file's contents (the extension picks the language),
  not a server-side module path. Use `ml invoke` for installed modules.
- Results are parsed: a scalar, a list, or `[]` for an empty sequence. Do not
  assume a list. `output_type=str` or `bytes` keeps raw items.

### Variables

- CLI `--var name=value` values arrive as `xs:untypedAtomic`: declare the type
  (`declare variable $n as xs:integer external;`) or cast in the query. Bind a
  namespaced variable with `--var '{https://example.com/ns}name=value'`.
- Raw code must declare its own `external` variables; the service does not add
  them. The expression builder declares its own bindings.

### Output formatting

- `eval`, `invoke` and `sample` pretty-print XML and JSON; add `--no-pretty` for
  pipelines. `http` prints the response as received; add `--pretty` to format.
- Formatting keeps mixed-content text and `xml:space="preserve"` subtrees intact,
  but it is for display, not a faithful export.
- `-q` suppresses normal output, `--no-ansi` disables styling.

### Timeouts

- `--timeout SECONDS` (CLI) and `timeout=` (Python) set the HTTP timeout; the
  CLI default is connect 5 s, read 60 s, and `0` waits indefinitely.
- A timed-out request is not cancelled on the server and an update may still
  commit. See [running requests](administration.md#requests-still-running-after-a-timeout).

### Scoped services

```python
queries = ml.eval(database='Documents')   # no I/O; inherits the database
queries.xquery('xdmp:database-name(xdmp:database())')
queries(database=None)                    # clears the inherited database

with ml.transaction(database='Documents') as txn:
    ml.eval.xquery('1', **txn)            # pass **txn to every call
```

An explicit `database` or `txid` on a call overrides the service scope.

## Invoke an installed module

```sh
ml invoke /ext/report.xqy -e dev -c content --var period=2026-10
ml invoke /ext/report.sjs -e dev -e qa --var period=2026-10 --no-pretty
```

```python
with MLClientManager('dev').get_client('content') as ml:
    reports = ml.invoke(database='Reports')
    result = reports.module('/ext/report.sjs', variables={'period': '2026-10'})
    with ml.transaction(database='Reports') as txn:
        result = ml.invoke.module('/ext/report.xqy', period='2026-10', **txn)
```

- The module must already exist in the receiving App Server's modules
  database or directory; the extension picks the language.
- Invoking needs the `xdmp-invoke` privilege (eval needs `xdmp-eval`).
- Keyword variables override `variables`; async uses `await ml.invoke.module(...)`.
- A module may update data: invoke only modules the task names.

## Multiple CLI environments

```sh
ml version -e dev -e qa -e prod
ml url manage -e dev -e qa
ml http get /v1/config/indexes -e dev -e qa --pretty
ml eval -x 'xdmp:database-name(xdmp:database())' -e dev -e qa
ml sample -j -e dev -e qa --no-pretty
```

- Repeat `-e` for `eval`, `invoke`, `http`, `sample`, `url`, `version` and `health`.
  A repeated name runs once.
- Output is labelled per environment; one failure does not hide the others and
  the exit status is nonzero.
- Give every target the same explicit scope for any command that changes data.
- `ml url TARGET` copies a single environment's URL to the clipboard; `--open`
  opens it instead.

## Raw requests

```sh
ml http get /v1/documents uri=/a.json 'Accept:application/json' -e dev
ml http get /manage/v2/databases format=json -c manage -e dev --pretty
ml http post /v1/search 'Content-Type:application/json' --body @query.json -e dev
```

```python
with MLClientManager('dev').get_client('content') as ml:
    response = ml.http.get(
        '/v1/search',
        params={'q': 'coffee', 'pageLength': 10, 'format': 'json'},
    )
    response.raise_for_status()
    result = response.json()
```

- CLI `key=value` adds a query parameter, `key:value` a header; repeat a key for
  several values. `-c` selects the connection (and port); the path never does.
- `--body` takes a raw string, a file path or `@file`; a file's extension sets the
  default Content-Type.
- Python raw HTTP takes `body=`, not httpx's `json=`. A dict body is sent as JSON
  only with an `application/json` Content-Type, otherwise as form data.
- Set headers explicitly for generic POST and PUT; the named wrappers follow
  their endpoint's rules.
- A raw response is an `httpx.Response`: call `ml.parser.raise_for_status(response)`
  to raise MarkLogic's parsed error, then `ml.parser.parse(response)`.

## Async: fewer requests first, then concurrency

Use bulk document calls or one server-side aggregate before creating N requests.
Use sync for a small sequential script; use async for independent network calls
and when an event loop already runs. Async hides waiting, not server work. Keep
dependent reads and writes in order.

A short, fixed set of independent calls:

```python
import asyncio
from mlclient import MLClientManager

async def inspect():
    async with MLClientManager('dev').get_async_client('content') as ml:
        results = await asyncio.gather(
            ml.healthcheck(), ml.version(),
            ml.manage.databases.get_list(data_format='json'),
            return_exceptions=True,
        )
    for result in results:
        if isinstance(result, BaseException):
            raise result
    health, version, response = results
    response.raise_for_status()
    return health, version, response.json()

# At a script entry point; use `await inspect()` inside a running loop.
if __name__ == '__main__':
    print(asyncio.run(inspect()))
```

Many calls: copy the worker pool in [concurrent_eval.py](../assets/concurrent_eval.py).
At most N workers share one iterator, so at most N requests run and a slow one
delays only its own worker.

```python
from concurrent_eval import evaluate

results = await evaluate('dev', 'content', ['Documents', 'Modules'], 'query.xqy',
                         concurrency=8)
```

Rules:

- Never leave `async with` while calls are still running. A bare `gather` re-raises
  the first failure while its siblings continue, then the client closes under
  them. Use `return_exceptions=True` (above) or `run_all` from the template, which
  cancels and awaits the rest (`asyncio.TaskGroup` on Python 3.11+).
- Never call the sync `MLClient` inside an async handler; use `AsyncMLClient`. To
  run sync code from async code, use `asyncio.to_thread` and create and close the
  sync client inside that thread.
- Do not swallow `asyncio.CancelledError`.

Docs: [eval](https://monasticus.github.io/mlclient/dev/guides/eval/),
[async](https://monasticus.github.io/mlclient/dev/guides/async/),
[CLI HTTP](https://monasticus.github.io/mlclient/dev/cli/http/).

## Errors

- Services parse the response and raise on server failure. Raw HTTP and the named
  API wrappers return an `httpx.Response`: call `ml.parser.raise_for_status`
  before parsing a success body.
- `MarkLogicError` is a parsed MarkLogic error. A bodyless or generic failure can
  raise `httpx.HTTPStatusError`; connection and timeout failures raise httpx
  exceptions. `WrongParametersError` is local request validation and
  `ConfigError` a configuration problem.
- `from mlclient.exceptions import MarkLogicError`; it exposes `status_code`,
  `status`, `message_code` (e.g. `XDMP-EXTVAR`) and `message`.

```python
try:
    ml.eval.file('query.xqy', variables={'limit': 10})
except MarkLogicError as error:
    if error.message_code != 'XDMP-EXTVAR':
        raise
```

- An external variable missing in server-side JavaScript is `undefined`, not an
  error; check it in the script.
- None of these means "empty result" or "object missing". For existence checks
  use the 404-only rule in [documents](documents.md).
- Before retrying a timed-out request, read the
  [retry policy](configuration.md#runtime-policies).
- Log an error summary, not tokens, Authorization headers, passwords or document
  bodies.

## Logging

- Importing mlclient does not configure the root logger. Use standard Python
  logging; call `mlclient.logging.setup_logger` only when you want it.
- Configuration secrets are masked in models, but HTTP debug and trace logs can
  contain request headers, query text and response content. Enable verbose
  logging per run, not globally.

## Applications

- Keep one client per application lifespan, share its connection pool and close
  it at shutdown. Use `AsyncMLClient` in async handlers.
- A service created by a client is cached and shares its HTTP session; a scoped
  copy (`ml.eval(database=...)`) changes defaults without a new connection.
- Use a separate client or configuration for different credentials, gateway or
  tier. Never change a shared client's connection state per request.
