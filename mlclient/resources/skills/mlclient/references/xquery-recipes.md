# Run XQuery through MLClient

Keep substantial XQuery in `.xqy` files and send them with MLClient. Python
strings that generate XQuery source are not needed: bind values instead.

## Run a file with variables

```sh
ml eval -e dev -c content ./report.xqy -d Documents --var uri=/a.json
```

```python
from mlclient import MLClientManager

with MLClientManager('dev').get_client('content') as ml:
    result = ml.eval.file('report.xqy', variables={'uri': '/a.json'},
                          database='Documents')
```

- `eval.file` sends the local file text; the extension (`.xqy`/`.sjs`) selects
  the language. The module must contain `declare variable $uri external;` -
  MLClient does not add declarations.
- Python `int`, `bool` and `float` values arrive typed (`xs:integer`,
  `xs:boolean`, `xs:decimal`). Python strings and every CLI `--var` value arrive
  as `xs:untypedAtomic`: cast in the query (`xs:integer($start)`) or declare
  the type (`as xs:integer external`), both work.
- Namespaced variables use Clark notation: `variables={'{https://example.com/ns}v': 'x'}` or
  `--var '{https://example.com/ns}v=x'` binds `declare variable $n:v external;`.
- `output_type=str` or `bytes` returns the raw result items instead of parsed
  values. Without it, a result can be a scalar, a list or `None`: do not assume
  a list.

More options (timeout, scoped services, `invoke`): [python-cli.md](python-cli.md).

## Build expressions without writing XQuery

```python
from mlclient.xquery import cts

query = cts.and_query([
    cts.collection_query('orders'),
    cts.json_property_value_query('status', 'OPEN'),
])
count = ml.eval.expression(cts.estimate(query))
```

`cts`, `fn`, `xdmp` and `xs` builders construct expressions with no request;
`ml.eval.expression` compiles, binds the values and runs them. Details in
[python-builders.md](python-builders.md).

## Invoke an installed module

```sh
ml invoke /ext/report.xqy -e dev -c content --var period=2026-10
```

`invoke` runs a module already deployed on the App Server and needs the
`xdmp-invoke` privilege; `eval` needs `xdmp-eval`. See
[python-cli.md](python-cli.md).

## Updates and transactions

```python
with ml.transaction(database='Reports') as txn:
    ml.eval.file('write.xqy', variables={'id': 1}, **txn)
    ml.eval.file('write.xqy', variables={'id': 2}, **txn)
```

- Pass `**txn` to every request of the unit; the context manager commits on
  success and rolls back on error. `asyncio.gather` is not atomicity: keep
  dependent writes sequential.
- Inside one eval, updates are pending until the statement ends, so a later
  expression does not see them. Semicolon-separated statements are separate
  transactions. Details: [documents.md](documents.md).
- After a timeout or transport failure the request may still have run on the
  server: check the state before replaying a mutation.

## Pitfalls when writing the query

- A test that passes against `eval` can still fail for an application user:
  queries run with that user's permissions, and imports need module read and
  execute permissions.
- An unexpected empty result is usually namespace, collection, database or
  permission scope, not the query logic. Check node names with a targeted
  eval (`ml sample -e ENV`, see [cli-reference.md](cli-reference.md)).
- Test empty, single and multiple results, namespaces and duplicate values.
  A mocked HTTP test does not prove native code or index configuration.

Language and function reference:
[XQuery guide](https://docs.marklogic.com/guide/xquery),
[function pages](https://docs.marklogic.com/12.0/cts:search) (replace the name).
Style: [marklogic-code.md](marklogic-code.md).
