xquery version "1.0-ml";
module namespace extension = "http://marklogic.com/rest-api/resource/catalog";

import module namespace catalog = "urn:example:catalog"
    at "/catalog-example/catalog-lib.xqy";
import module namespace const = "urn:example:catalog:constants"
    at "/catalog-example/constants.xqy";

declare namespace rapi = "http://marklogic.com/rest-api";

declare function extension:get(
    $context as map:map,
    $params as map:map
) as document-node()* {
    extension:respond($context, catalog:read(($params => map:get($const:SKU_PARAM))))
};

declare %rapi:transaction-mode("update") function extension:post(
    $context as map:map,
    $params as map:map,
    $input as document-node()*
) as document-node()* {
    extension:respond(
        $context,
        catalog:save(
            $const:METHOD_POST,
            ($params => map:get($const:SKU_PARAM)),
            ($input ! ./node())
        )
    )
};

declare function extension:put(
    $context as map:map,
    $params as map:map,
    $input as document-node()?
) as document-node()? {
    extension:respond(
        $context,
        catalog:save(
            $const:METHOD_PUT,
            ($params => map:get($const:SKU_PARAM)),
            ($input ! ./node())
        )
    )
};

declare private function extension:respond(
    $context as map:map,
    $result as map:map
) as document-node() {
    map:put($context, "output-types", ($const:JSON_CONTENT_TYPE)),
    map:put($context, "output-status", ($result => map:get("status"))),
    document { $result => map:get("body") }
};
