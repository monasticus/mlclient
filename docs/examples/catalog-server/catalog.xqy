xquery version "1.0-ml";

import module namespace catalog = "urn:example:catalog"
    at "/catalog-example/catalog-lib.xqy";
import module namespace const = "urn:example:catalog:constants"
    at "/catalog-example/constants.xqy";

declare option xdmp:update "true";

declare variable $local:REQUEST_BODY_FORMAT as xs:string := "json";
declare variable $local:ALLOW_HEADER as xs:string := "Allow";
declare variable $local:METHOD_ERROR as xs:string := "Use GET, POST or PUT";

let $method := xdmp:get-request-method()
let $result :=
    if ($method eq $const:METHOD_GET) then
        catalog:read((xdmp:get-request-field($const:SKU_PARAM)))
    else if ($method = ($const:METHOD_POST, $const:METHOD_PUT)) then
        catalog:save(
            $method,
            (xdmp:get-request-field($const:SKU_PARAM)),
            (xdmp:get-request-body($local:REQUEST_BODY_FORMAT) ! ./node())
        )
    else (
        xdmp:add-response-header($local:ALLOW_HEADER, $const:ALLOWED_METHODS),
        map:new((
            map:entry("status", ($const:STATUS_METHOD_NOT_ALLOWED)),
            map:entry("body", (object-node { "error": $local:METHOD_ERROR }))
        ))
    )
let $status := $result => map:get("status")
return (
    xdmp:set-response-code($status[1], $status[2]),
    xdmp:set-response-content-type($const:JSON_CONTENT_TYPE),
    $result => map:get("body")
)
