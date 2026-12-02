xquery version "1.0-ml";

declare variable $collection as xs:string external;
declare variable $start external;
declare variable $size external;

let $start := xs:integer($start)
let $size := xs:integer($size)
return
if ($start lt 1 or $size lt 1 or $size gt 1000) then
  fn:error(xs:QName("local:INVALID-PAGE"), "Use positive start and size up to 1000")
else
  let $query := cts:collection-query($collection)
  let $options := ("filtered", "score-zero", cts:document-order("ascending"))
  let $page := cts:search(/, $query, $options)[$start to $start + $size - 1]
  return document {
    object-node {
      "estimated-documents": cts:estimate($query),
      "uris": array-node { $page ! fn:base-uri(.) }
    }
  }
