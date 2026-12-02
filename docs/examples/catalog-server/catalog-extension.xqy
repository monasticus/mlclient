xquery version "1.0-ml";
module namespace extension = "http://marklogic.com/rest-api/resource/catalog";

import module namespace catalog = "https://example.com/catalog"
    at "/catalog-example/catalog-lib.xqy";
import module namespace const = "https://example.com/catalog/constants"
    at "/catalog-example/constants.xqy";

declare namespace rapi = "http://marklogic.com/rest-api";

declare function extension:get(
    $context as map:map,
    $params as map:map
) as document-node()* {
    extension:respond(
        $context,
        $params => map:get($const:SKU_PARAM) => catalog:read()
    )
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
            map:get($params, $const:SKU_PARAM),
            $input/node()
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
            map:get($params, $const:SKU_PARAM),
            $input/node()
        )
    )
};

declare private function extension:respond(
    $context as map:map,
    $result as map:map
) as document-node() {
    map:put($context, "output-types", $const:JSON_CONTENT_TYPE),
    map:put($context, "output-status", map:get($result, "status")),
    document { map:get($result, "body") }
};
