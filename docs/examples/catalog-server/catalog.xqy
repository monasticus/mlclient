xquery version "1.0-ml";
import module namespace catalog = "urn:example:catalog"
  at "/catalog-example/catalog-lib.xqy";
declare option xdmp:update "true";

let $method := xdmp:get-request-method()
let $sku := xdmp:get-request-field("sku")
let $result :=
  if ($method eq "GET") then catalog:read($sku)
  else if ($method = ("POST", "PUT")) then
    catalog:save($method, $sku, xdmp:get-request-body("json")/node())
  else (
    xdmp:add-response-header("Allow", "GET, POST, PUT"),
    object-node {
      "status": 405, "reason": "Method Not Allowed",
      "body": object-node { "error": "Use GET, POST or PUT" }
    }
  )
return (
  xdmp:set-response-code(xs:integer($result/status), fn:string($result/reason)),
  xdmp:set-response-content-type("application/json"),
  $result/body
)
