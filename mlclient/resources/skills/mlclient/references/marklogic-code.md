# MarkLogic code to send through MLClient

Follow the project's existing style first. For the language see the
[XQuery guide](https://docs.marklogic.com/guide/xquery).

## Paged search with an external count

```sh
ml eval -e dev ./page.xqy --var collection=products --var start=1 --var size=20
```

```xquery
xquery version "1.0-ml";
declare namespace p = "https://example.com/products";
declare variable $collection as xs:string external;
declare variable $start external;
declare variable $size external;

let $start := xs:integer($start)
let $size := xs:integer($size)
let $query := cts:collection-query($collection)
let $options := ("filtered", "score-zero", cts:document-order("ascending"))
return document {
  object-node {
    "estimated-products": xdmp:estimate(cts:search(/p:product, $query)),
    "items": array-node {
      for $hit in cts:search(/p:product, $query, $options)[$start to $start + $size - 1]
      return object-node {
        "uri": fn:base-uri($hit),
        "name": $hit/p:name/fn:string(.)
      }
    }
  }
}
```

- Validate that `start` and `size` are positive and bounded before running.
- `xdmp:estimate` needs the search expression itself, not a variable holding it
  (`XDMP-UNSEARCHABLE`). It is an unfiltered estimate, not an exact count.
- Order the search (`cts:document-order` or an index order) so pages are
  deterministic; the positional predicate lets MarkLogic fetch only that page.
- Build JSON with `object-node`/`array-node`; an empty array stays an array.

## Rules for code sent through eval

- Bind data as external variables (see [xquery-recipes.md](xquery-recipes.md));
  do not interpolate user strings into query source.
- Declare application namespaces; `/order` does not match `/p:order`.
- Import library modules (admin, search, op) with `import module ... at`;
  a namespace declaration alone does not import functions.
- Server-side JavaScript runs in MarkLogic, not Node.js: variables come
  through the same eval contract, and an updating module needs
  `declareUpdate()`.
- Check existence with `xdmp:exists`/`cts:estimate` rather than materializing
  documents; verify performance with `xdmp:plan` and timing on the target data.
  More in [search.md](search.md).

## REST extensions

Validate JSON input with node tests (`$body/text("name")`,
`$body/number-node("stock")`), because `$body/name` also matches inside
arrays. The complete contract, including installing and calling the extension
from MLClient, is in [extensions.md](extensions.md). Deployment conventions:
[ml-gradle.md](ml-gradle.md).

Function signatures: `https://docs.marklogic.com/12.0/FUNCTION`, for example
[cts:search](https://docs.marklogic.com/12.0/cts:search).
