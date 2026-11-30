"""The ML Resources Api Calls module.

It exports 4 classes:
    * ResourceGetCall
        A GET request to a resource service extension.
    * ResourcePostCall
        A POST request to a resource service extension.
    * ResourcePutCall
        A PUT request to a resource service extension.
    * ResourceDeleteCall
        A DELETE request to a resource service extension.
"""

from __future__ import annotations

from typing import ClassVar
from urllib.parse import quote

from mlclient import _constants as constants
from mlclient import _utils as utils
from mlclient import exceptions
from mlclient.calls import _utils as call_utils
from mlclient.calls.base import ApiCall


class _ResourceCall(ApiCall):
    """Endpoint and request validation shared by /v1/resources/{name}."""

    _API_VERSION: int = 1

    _ENDPOINT_TEMPLATE: str = "/v{}/resources/{}"

    _DATABASE_PARAM: str = "database"
    _TXID_PARAM: str = "txid"

    _SUPPORTED_FORMATS: ClassVar[list] = ["json", "xml", "html", "text", "csv"]

    def __init__(
        self,
        name: str,
        method: str,
        params: dict | None,
        database: str | None,
        txid: str | None,
        data_format: str | None,
        body: str | bytes | None = None,
        content_type: str | None = None,
    ) -> None:
        """Initialize the shared part of a /v1/resources/{name} call.

        Parameters
        ----------
        name : str
            The name of an installed resource service extension.
        method : str
            The HTTP method.
        params : dict | None
            Ready-to-send URL parameter names and values, including rs: prefixes.
        database : str | None
            The content database to perform the operation on.
        txid : str | None
            The multi-statement transaction to service the request in.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv, sent as the Accept header. None sends no Accept header.
        body : str | bytes | None
            The request body.
        content_type : str | None
            The type of the request body.

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, or the body is
            unsupported or lacks a type.
        """
        self._validate_name(name)
        call_utils.validate_supported(data_format, self._SUPPORTED_FORMATS, "formats")
        body, content_type = self._validate_body(body, content_type)
        super().__init__(
            method=method,
            body=body,
            accept=utils.get_accept_header_for_format(data_format)
            if data_format
            else None,
            content_type=content_type,
        )
        self._name = name
        self._params = {
            **(params or {}),
            **call_utils.query_params(
                {self._DATABASE_PARAM: database, self._TXID_PARAM: txid},
                None,
            ),
        }

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Resource call.

        Returns
        -------
        str
            A Resource call endpoint with the extension name percent-encoded
        """
        return self._ENDPOINT_TEMPLATE.format(
            self._API_VERSION,
            quote(self._name, safe=""),
        )

    @staticmethod
    def _validate_name(
        name: str | None,
    ) -> None:
        """Reject a missing or blank extension name.

        Parameters
        ----------
        name : str | None
            A resource service extension name.

        Raises
        ------
        WrongParametersError
            If the name is None, empty or whitespace only.
        """
        if not name or not name.strip():
            msg = "No resource name provided for /v1/resources/{name}!"
            raise exceptions.WrongParametersError(msg)

    @staticmethod
    def _validate_body(
        body: str | bytes | None,
        content_type: str | None,
    ) -> tuple[str | bytes | None, str | None]:
        """Validate a pre-encoded body and preserve it and its declared type.

        Parameters
        ----------
        body : str | bytes | None
            The body to send unchanged.
        content_type : str | None
            Explicit body media type.

        Returns
        -------
        tuple[str | bytes | None, str | None]
            The original body and content type.

        Raises
        ------
        WrongParametersError
            If the body is not str/bytes, or a non-None body lacks a type.
        """
        if body is None:
            return None, content_type
        if not isinstance(body, (str, bytes)):
            msg = f"The body must be a str or bytes, got {type(body).__name__}"
            raise exceptions.WrongParametersError(msg)
        if not content_type:
            msg = "A str or bytes body requires a content_type!"
            raise exceptions.WrongParametersError(msg)
        return body, content_type


class ResourceGetCall(_ResourceCall):
    """A GET request to a resource service extension.

    An ApiCall implementation representing a single GET request
    to the /v1/resources/{name} endpoint.

    Make a GET request to the named resource service extension.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/GET/v1/resources/[name]
    """

    def __init__(
        self,
        name: str,
        params: dict | None = None,
        database: str | None = None,
        txid: str | None = None,
        data_format: str | None = None,
    ) -> None:
        """Initialize ResourceGetCall instance.

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        """
        super().__init__(
            name,
            constants.METHOD_GET,
            params,
            database,
            txid,
            data_format,
        )


class ResourcePostCall(_ResourceCall):
    """A POST request to a resource service extension.

    An ApiCall implementation representing a single POST request
    to the /v1/resources/{name} endpoint.

    Applies an extension-specific operation to a resource implemented by
    a resource service extension.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/POST/v1/resources/[name]
    """

    def __init__(
        self,
        name: str,
        params: dict | None = None,
        body: str | bytes | None = None,
        content_type: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        data_format: str | None = None,
    ) -> None:
        """Initialize ResourcePostCall instance.

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        body : str | bytes | None
            Pre-encoded request body, sent unchanged. A non-None body requires
            an explicit content_type; use the service for JSON serialization.
            Without a body the extension still runs.
        content_type : str | None
            The type of the request body. The accepted values are service
            dependent. No type is inferred. ``multipart/mixed`` with a boundary
            sends several documents.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, or the body is
            unsupported or lacks a type.
        """
        super().__init__(
            name,
            constants.METHOD_POST,
            params,
            database,
            txid,
            data_format,
            body,
            content_type,
        )


class ResourcePutCall(_ResourceCall):
    """A PUT request to a resource service extension.

    An ApiCall implementation representing a single PUT request
    to the /v1/resources/{name} endpoint.

    Perform the PUT operation associated with a resource service extension.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/PUT/v1/resources/[name]
    """

    def __init__(
        self,
        name: str,
        params: dict | None = None,
        body: str | bytes | None = None,
        content_type: str | None = None,
        database: str | None = None,
        txid: str | None = None,
        data_format: str | None = None,
    ) -> None:
        """Initialize ResourcePutCall instance.

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        body : str | bytes | None
            Pre-encoded request body, sent unchanged. A non-None body requires
            an explicit content_type; use the service for JSON serialization.
        content_type : str | None
            The type of the request body. The accepted values are service
            dependent. No type is inferred. ``multipart/mixed`` with a boundary
            sends several documents.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is not supported, or the body is
            unsupported or lacks a type.
        """
        super().__init__(
            name,
            constants.METHOD_PUT,
            params,
            database,
            txid,
            data_format,
            body,
            content_type,
        )


class ResourceDeleteCall(_ResourceCall):
    """A DELETE request to a resource service extension.

    An ApiCall implementation representing a single DELETE request
    to the /v1/resources/{name} endpoint.

    Send a DELETE request to the named resource service extension.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/DELETE/v1/resources/[name]
    """

    def __init__(
        self,
        name: str,
        params: dict | None = None,
        database: str | None = None,
        txid: str | None = None,
        data_format: str | None = None,
    ) -> None:
        """Initialize ResourceDeleteCall instance.

        Parameters
        ----------
        name : str
            The name of a resource service extension installed in the REST API
            instance.
        params : dict | None
            URL parameters exactly as supplied, with the ``rs:`` prefix already
            present for extension arguments. No prefixing or value conversion
            is performed by this layer.
        database : str | None
            Perform this operation on the named content database
            instead of the default content database associated with the REST API
            instance. The database can be identified by name or by database id.
        txid : str | None
            The transaction identifier of the multi-statement transaction
            in which to service this request.
        data_format : str | None
            The response format to ask the extension for: json, xml, html, text
            or csv. The endpoint has no format parameter, so the value is sent
            only as the Accept header. The extension reads it from its context
            (``accept-types``) and may still return another type. None sends no
            Accept header.

        Raises
        ------
        WrongParametersError
            If the name is blank or the format is not supported.
        """
        super().__init__(
            name,
            constants.METHOD_DELETE,
            params,
            database,
            txid,
            data_format,
        )
