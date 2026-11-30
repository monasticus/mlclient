xquery version "1.0-ml";
module namespace extension = "http://marklogic.com/rest-api/resource/catalog";
import module namespace catalog = "urn:example:catalog"
  at "/catalog-example/catalog-lib.xqy";
declare namespace rapi = "http://marklogic.com/rest-api";

declare private function extension:respond(
  $context as map:map, $result as object-node()
) as document-node() {
  map:put($context, "output-types", "application/json"),
  map:put($context, "output-status", (xs:integer($result/status), fn:string($result/reason))),
  document { $result/body }
};

declare function extension:get($context as map:map, $params as map:map) as document-node()* {
  extension:respond($context, catalog:read(map:get($params, "sku")))
};

declare %rapi:transaction-mode("update") function extension:post(
  $context as map:map, $params as map:map, $input as document-node()*
) as document-node()* {
  extension:respond($context, catalog:save("POST", map:get($params, "sku"), $input/node()))
};

declare function extension:put(
  $context as map:map, $params as map:map, $input as document-node()?
) as document-node()? {
  extension:respond($context, catalog:save("PUT", map:get($params, "sku"), $input/node()))
};
