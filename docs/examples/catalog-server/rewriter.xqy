xquery version "1.0-ml";

if (xdmp:get-request-path() eq "/app/catalog") then
  fn:replace(xdmp:get-request-url(), "^/app/catalog", "/catalog-example/catalog.xqy")
else
  "/catalog-example/not-found.xqy"
