# Understand a MarkLogic project before querying it

## Derive the environment

```sh
ml env init dev --from-gradle=dev
ml env show -e dev --defaults
```

`--from-gradle` takes an environment name or a properties file path. It reads
project files only: it does not run Gradle, custom plugins, dynamic properties or
credential sources, so check the result with `ml env show`. Do not print
credential files into reports.

## Read the project layout

Start with `build.gradle` / `build.gradle.kts`, the settings, the Gradle wrapper
version, the project properties and the environment overlays (their naming depends
on the properties plugin in use). Look for custom tasks and subprojects before
assuming the default layout.

| Default location | What it tells you |
| --- | --- |
| `src/main/ml-config/databases/` | Databases, indexes, lexicons, forests, associations |
| `src/main/ml-config/servers/`, `rest-api.json` | App Server ports, database bindings, authentication |
| `src/main/ml-config/security/` | Application roles, privileges, document defaults |
| `src/main/ml-modules/root/` | XQuery/SJS modules, namespaces, query patterns |
| `src/main/ml-modules/services/` | Custom REST resource extensions |
| `src/main/ml-modules/transforms/`, `options/` | Transforms and named Search API options |
| `src/main/ml-schemas/`, often `tde/` | XML schemas, TDE templates and views |
| `src/main/ml-data/` | Seed data and example document shapes |
| `src/test/ml-modules/` | Server-side test suites and fixtures |

- Paths can be changed with `mlConfigPaths`, `mlModulePaths`, `mlSchemaPaths`,
  the build configuration and subprojects.
- Tokens such as `%%mlAppName%%` are not resolved names: look at the token
  overrides and the environment properties.
- Configuration can be JSON or XML.

## Turn project knowledge into a query

1. Find the intended content database and REST App Server, then verify the live
   binding of the App Server to its database.
2. Read the indexes: for range indexes the QName namespace, scalar type, collation
   and path namespace mappings; check URI and collection lexicons, word/field
   settings and position indexes separately.
3. Read the fixtures and modules for root names, JSON property names, collection
   conventions and permissions. An index name is not a schema.
4. Compare declared indexes with the deployed ones:

   ```python
   ml.manage.databases.get_properties(name, data_format='json')
   ```

   Source configuration shows intent, not what is deployed or reindexed; read the
   database status after recent changes.
5. Write the query with [search guidance](search.md) and
   [code conventions](marklogic-code.md); try it on a small result set. For TDE
   views read the schema, view and column definitions and namespaces before
   writing Optic joins, and check the template is in the schemas database that
   the content database is associated with.

A REST extension under `services/` is often simpler than rebuilding its logic
with eval: call it through `ml.resources` (see [extensions.md](extensions.md)) and
keep its `rs:` parameter names. Transforms and search options have their own REST
contracts.

## Deployment and tests

- Use the project's `./gradlew` and list its tasks; they differ between plugin
  versions. `mlLoadModules` loads modules and does not remove modules deleted
  from the project.
- Clearing or reloading databases, deploying security and changing indexes are
  mutations, separate from inspecting a project.
- Server-side unit tests usually live under `root/test/suites` in the test module
  paths; reuse their assertions and setup/teardown, and run them against the
  intended test database since a suite runner can change state. Cover
  cardinality, namespaces and types, missing values, updates and permissions.
- Python HTTP tests check MLClient usage; only server-side execution checks
  XQuery behaviour and indexes.

ml-gradle: [layout](https://github.com/marklogic/ml-gradle/wiki/Project-layout),
[configuration](https://github.com/marklogic/ml-gradle/wiki/Configuring-ml-gradle),
[properties](https://github.com/marklogic/ml-gradle/wiki/Property-reference),
[tasks](https://github.com/marklogic/ml-gradle/wiki/Task-reference).
