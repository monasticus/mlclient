xquery version "1.0-ml";

declare variable $local:CATALOG_ROUTE as xs:string := "/app/catalog";
declare variable $local:CATALOG_MODULE as xs:string := "/catalog-example/catalog.xqy";
declare variable $local:NOT_FOUND_MODULE as xs:string := "/catalog-example/not-found.xqy";

if (xdmp:get-request-path() eq $local:CATALOG_ROUTE) then
    $local:CATALOG_MODULE || fn:substring-after(xdmp:get-request-url(), $local:CATALOG_ROUTE)
else
    $local:NOT_FOUND_MODULE
