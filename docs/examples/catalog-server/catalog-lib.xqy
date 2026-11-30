xquery version "1.0-ml";
module namespace catalog = "urn:example:catalog";

declare private function catalog:response(
  $status as xs:integer, $reason as xs:string, $body as object-node()
) as object-node() {
  object-node { "status": $status, "reason": $reason, "body": $body }
};

declare private function catalog:bad-request($message as xs:string) as object-node() {
  catalog:response(400, "Bad Request", object-node { "error": $message })
};

declare function catalog:read($sku as xs:string*) as object-node() {
  if (fn:count($sku) ne 1 or fn:normalize-space($sku[1]) eq "") then
    catalog:bad-request("One non-empty sku is required")
  else
    let $uri := "/catalog/" || xdmp:url-encode($sku[1]) || ".json"
    return
      if (fn:doc-available($uri)) then
        catalog:response(200, "OK", fn:doc($uri)/object-node())
      else
        catalog:response(404, "Not Found", object-node { "error": "Unknown sku" })
};

declare function catalog:save(
  $method as xs:string, $sku as xs:string*, $body as node()*
) as object-node() {
  let $name := $body/name[. instance of text()]
  let $stock := $body/stock[. instance of number-node()]
  return
    if (fn:count($sku) ne 1 or fn:normalize-space($sku[1]) eq "") then
      catalog:bad-request("One non-empty sku is required")
    else if (fn:not($body instance of object-node()) or
             fn:normalize-space(fn:string($name[1])) eq "" or
             fn:not(fn:string($stock[1]) castable as xs:nonNegativeInteger)) then
      catalog:bad-request("JSON name and non-negative integer stock are required")
    else
      let $uri := "/catalog/" || xdmp:url-encode($sku[1]) || ".json"
      return (
        xdmp:lock-for-update($uri),
        if ($method eq "POST" and fn:doc-available($uri)) then
          catalog:response(409, "Conflict", object-node { "error": "sku already exists" })
        else if ($method eq "PUT" and fn:not(fn:doc-available($uri))) then
          catalog:response(404, "Not Found", object-node { "error": "Unknown sku" })
        else
          let $product := object-node {
            "sku": $sku[1], "name": fn:string($name), "stock": xs:integer($stock)
          }
          return (
            xdmp:document-insert($uri, $product),
            catalog:response(
              if ($method eq "POST") then 201 else 200,
              if ($method eq "POST") then "Created" else "OK",
              $product)
          )
      )
};
