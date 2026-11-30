xquery version "1.0-ml";
module namespace catalog = "urn:example:catalog";

import module namespace const = "urn:example:catalog:constants"
    at "/catalog-example/constants.xqy";

declare private variable $catalog:INVALID_SKU_MESSAGE as xs:string :=
    "One non-empty sku is required";
declare private variable $catalog:INVALID_PRODUCT_MESSAGE as xs:string :=
    "JSON name and non-negative integer stock are required";
declare private variable $catalog:UNKNOWN_SKU_MESSAGE as xs:string := "Unknown sku";
declare private variable $catalog:DUPLICATE_SKU_MESSAGE as xs:string := "sku already exists";

declare function catalog:read($sku as xs:string*) as map:map {
    if (catalog:invalid-sku(($sku))) then
        catalog:bad-request($catalog:INVALID_SKU_MESSAGE)
    else
        let $uri := catalog:product-uri($sku[1])
        return
            if (fn:doc-available($uri)) then
                catalog:response(($const:STATUS_OK), fn:doc($uri)/object-node())
            else
                catalog:response(
                    ($const:STATUS_NOT_FOUND),
                    object-node { "error": $catalog:UNKNOWN_SKU_MESSAGE }
                )
};

declare function catalog:save(
    $method as xs:string,
    $sku as xs:string*,
    $body as node()*
) as map:map {
    if (catalog:invalid-sku(($sku))) then
        catalog:bad-request($catalog:INVALID_SKU_MESSAGE)
    else if (fn:not(catalog:valid-product(($body)))) then
        catalog:bad-request($catalog:INVALID_PRODUCT_MESSAGE)
    else
        let $uri := catalog:product-uri($sku[1])
        return (
            xdmp:lock-for-update($uri),
            if ($method eq $const:METHOD_POST and fn:doc-available($uri)) then
                catalog:response(
                    ($const:STATUS_CONFLICT),
                    object-node { "error": $catalog:DUPLICATE_SKU_MESSAGE }
                )
            else if ($method eq $const:METHOD_PUT and fn:not(fn:doc-available($uri))) then
                catalog:response(
                    ($const:STATUS_NOT_FOUND),
                    object-node { "error": $catalog:UNKNOWN_SKU_MESSAGE }
                )
            else
                let $product := object-node {
                    "sku": $sku[1],
                    "name": fn:string($body/name[. instance of text()]),
                    "stock": xs:integer($body/stock[. instance of number-node()])
                }
                return (
                    xdmp:document-insert($uri, $product),
                    catalog:response(
                        (if ($method eq $const:METHOD_POST) then
                            $const:STATUS_CREATED
                        else
                            $const:STATUS_OK),
                        $product
                    )
                )
        )
};

declare private function catalog:invalid-sku($sku as xs:string*) as xs:boolean {
    fn:count($sku) ne 1 or fn:normalize-space($sku[1]) eq ""
};

declare private function catalog:valid-product($body as node()*) as xs:boolean {
    $body instance of object-node()
        and ($body/name[. instance of text()][1] => fn:string() => fn:normalize-space()) ne ""
        and ($body/stock[. instance of number-node()][1] => fn:string())
            castable as xs:nonNegativeInteger
};

declare private function catalog:product-uri($sku as xs:string) as xs:string {
    $const:PRODUCT_URI_PREFIX || xdmp:url-encode($sku) || $const:PRODUCT_URI_SUFFIX
};

declare private function catalog:bad-request($message as xs:string) as map:map {
    catalog:response(($const:STATUS_BAD_REQUEST), object-node { "error": $message })
};

declare private function catalog:response(
    $status as item()+,
    $body as object-node()
) as map:map {
    map:new((
        map:entry("status", ($status)),
        map:entry("body", ($body))
    ))
};
