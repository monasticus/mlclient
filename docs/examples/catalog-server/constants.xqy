xquery version "1.0-ml";
module namespace const = "https://example.com/catalog/constants";

declare variable $const:METHOD_GET as xs:string := "GET";
declare variable $const:METHOD_POST as xs:string := "POST";
declare variable $const:METHOD_PUT as xs:string := "PUT";
declare variable $const:ALLOWED_METHODS as xs:string :=
    fn:string-join(($const:METHOD_GET, $const:METHOD_POST, $const:METHOD_PUT), ", ");

declare variable $const:STATUS_OK as item()+ := (200, "OK");
declare variable $const:STATUS_CREATED as item()+ := (201, "Created");
declare variable $const:STATUS_BAD_REQUEST as item()+ := (400, "Bad Request");
declare variable $const:STATUS_NOT_FOUND as item()+ := (404, "Not Found");
declare variable $const:STATUS_CONFLICT as item()+ := (409, "Conflict");
declare variable $const:STATUS_METHOD_NOT_ALLOWED as item()+ := (405, "Method Not Allowed");

declare variable $const:JSON_CONTENT_TYPE as xs:string := "application/json";
declare variable $const:SKU_PARAM as xs:string := "sku";
declare variable $const:PRODUCT_URI_PREFIX as xs:string := "/catalog/";
declare variable $const:PRODUCT_URI_SUFFIX as xs:string := ".json";
