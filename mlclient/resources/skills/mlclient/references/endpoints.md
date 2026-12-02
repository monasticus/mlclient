# REST endpoints: MLClient method and documentation

Find the endpoint in the index for the server's major version (`ml version -e ENV`):

```sh
rg 'GET /manage/v2/databases' references/endpoints/v12.md
```

```text
| `GET /manage/v2/databases/{id&#124;name}/properties` | `ml.manage.databases.get_properties` | [docs](https://docs.marklogic.com/12.0/REST/GET/manage/v2/databases/[id-or-name]/properties) |
```

| MarkLogic | Index |
| --- | --- |
| 10 | [endpoints/v10.md](endpoints/v10.md) |
| 11 | [endpoints/v11.md](endpoints/v11.md) |
| 12 | [endpoints/v12.md](endpoints/v12.md) |

Paths are relative to this skill, not the user's project. Each row gives:

- **MLClient** - the named wrapper (sync; the same attribute path is awaited on
  `AsyncMLClient`), or `-` when there is none. `with view=status` means the
  wrapper covers that variant through its parameter. A wrapper may not expose
  every parameter or view: compare its [signature](api-methods.md). Dedicated
  services (documents, eval, invoke, resources, search, CTS) sit above the
  wrappers and are the better choice when they fit.
- **Documentation** - the endpoint's page for that version: parameters,
  headers, bodies, responses, privileges and examples. Read it before building a
  request; the index holds no contract details.

For `-`, send the request with `ml.http` of a client opened on that connection
(`MLClientManager(env).get_client('manage')` for `/manage/...`, `'admin'` for
`/admin/...`) or write a custom `ApiCall` ([extensions](extensions.md)); the CLI
reaches any endpoint with `ml http -c manage ...`.

Reading the documentation: `+` after a parameter means one or more, `*` zero or
more, `?` zero or one, nothing exactly one. Tell query parameters, form fields,
URL segments and JSON/XML bodies apart, and set `Content-Type` and `Accept`
separately; responses can be XML, JSON, text, multipart or binary. When a page
cannot be opened, the version's index is `https://docs.marklogic.com/MAJOR.0/REST`.
An unreachable page does not mean the endpoint is unsupported.

Regenerate the indexes and [API methods](api-methods.md) after adding wrappers
or for a new MarkLogic version: `python scripts/build_skill_endpoints.py` in an
MLClient checkout.
