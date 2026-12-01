"""The ML Values Api Calls module.

It exports 3 classes:
    * ValuesGetCall
        A GET request to list lexicon configurations of query options.
    * ValueGetCall
        A GET request to query the values in a lexicon or range index.
    * ValuePostCall
        A POST request to query lexicon values with a query in the request body.
"""

from __future__ import annotations

from typing import ClassVar
from urllib.parse import quote

from mlclient import _constants as constants
from mlclient import _utils as utils
from mlclient import exceptions
from mlclient.calls import _utils as call_utils
from mlclient.calls.base import ApiCall


class ValuesGetCall(ApiCall):
    """A GET request to list lexicon configurations of query options.

    An ApiCall implementation representing a single GET request
    to the /v1/values endpoint.

    Lists the values and tuples definitions that GET /v1/values/{name} can use.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/GET/v1/values
    """

    _API_VERSION: int = 1

    _ENDPOINT: str = "/v{}/values"

    _DATABASE_PARAM: str = "database"
    _FORMAT_PARAM: str = "format"
    _OPTIONS_PARAM: str = "options"

    _SUPPORTED_FORMATS: ClassVar[list] = ["json", "xml"]

    def __init__(
        self,
        database: str | None = None,
        data_format: str | None = "xml",
        options: str | None = None,
    ) -> None:
        """Initialize ValuesGetCall instance.

        Parameters
        ----------
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        data_format : str
            Response format, ``json`` or ``xml`` (default; None is rejected); it also
            sets the Accept header.
        options : str
            The query options for which to list available lexicon configurations.
        """
        self._validate_params(data_format)
        super().__init__(
            method=constants.METHOD_GET,
            accept=utils.get_accept_header_for_format(data_format),
        )
        self._params = call_utils.query_params(
            {
                self._DATABASE_PARAM: database,
                self._FORMAT_PARAM: data_format,
                self._OPTIONS_PARAM: options,
            },
            None,
        )

    @classmethod
    def _validate_params(cls, data_format: str | None) -> None:
        """Validate the values-list response format.

        Parameters
        ----------
        data_format : str
            Requested response format.

        Raises
        ------
        WrongParametersError
            If the format is missing or unsupported.
        """
        call_utils.validate_supported(
            data_format,
            cls._SUPPORTED_FORMATS,
            "formats",
            required=True,
        )

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Values call.

        Returns
        -------
        str
            A Values call endpoint
        """
        return self._ENDPOINT.format(self._API_VERSION)


class _ValueCall(ApiCall):
    """Query parameters, validation and endpoint shared by /v1/values/{name}."""

    _API_VERSION: int = 1

    _ENDPOINT_TEMPLATE: str = "/v{}/values/{}"

    _Q_PARAM: str = "q"
    _STRUCTURED_QUERY_PARAM: str = "structuredQuery"
    _OPTIONS_PARAM: str = "options"
    _DATABASE_PARAM: str = "database"
    _VIEW_PARAM: str = "view"
    _FORMAT_PARAM: str = "format"
    _COLLECTION_PARAM: str = "collection"
    _DIRECTORY_PARAM: str = "directory"
    _DIRECTION_PARAM: str = "direction"
    _FREQUENCY_PARAM: str = "frequency"
    _LIMIT_PARAM: str = "limit"
    _START_PARAM: str = "start"
    _PAGE_LENGTH_PARAM: str = "pageLength"
    _AGGREGATE_PARAM: str = "aggregate"
    _AGGREGATE_PATH_PARAM: str = "aggregatePath"
    _TRANSFORM_PARAM: str = "transform"
    _TIMESTAMP_PARAM: str = "timestamp"
    _TXID_PARAM: str = "txid"
    _FOREST_NAME_PARAM: str = "forest-name"

    _SUPPORTED_FORMATS: ClassVar[list] = ["json", "xml"]
    _SUPPORTED_VIEWS: ClassVar[list] = ["values", "aggregate", "all"]
    _SUPPORTED_DIRECTIONS: ClassVar[list] = ["ascending", "descending"]
    _SUPPORTED_FREQUENCIES: ClassVar[list] = ["item", "fragment"]

    def __init__(
        self,
        name: str,
        *,
        method: str = "GET",
        body: str | dict | bytes | None = None,
        accept: str | None = None,
        content_type: str | None = None,
        params: dict | None = None,
        headers: dict | None = None,
    ) -> None:
        """Initialize the shared named-values request and its transport arguments."""
        super().__init__(
            method=method,
            body=body,
            accept=accept,
            content_type=content_type,
            params=params,
            headers=headers,
        )
        self._name = name

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Value call.

        Returns
        -------
        str
            A Value call endpoint with the definition name percent-encoded
        """
        return self._ENDPOINT_TEMPLATE.format(
            self._API_VERSION,
            quote(self._name, safe=""),
        )

    @classmethod
    def _validate_params(
        cls,
        name: str | None,
        view: str | None,
        data_format: str | None,
        direction: str | None,
        frequency: str | None,
    ) -> None:
        """Reject a missing name and enumerated values MarkLogic does not accept.

        Parameters
        ----------
        name : str
            A values or tuples definition name.
        view : str | None
            A values response view.
        data_format : str
            A response format.
        direction : str | None
            A sort direction.
        frequency : str | None
            A frequency calculation method.

        Raises
        ------
        WrongParametersError
            If the name is blank, the format is omitted, or a value, including
            an empty string, is outside its case-sensitive set.
        """
        if not name or not name.strip():
            msg = "No values name provided for /v1/values/{name}!"
            raise exceptions.WrongParametersError(msg)
        call_utils.validate_supported(view, cls._SUPPORTED_VIEWS, "views")
        call_utils.validate_supported(
            data_format,
            cls._SUPPORTED_FORMATS,
            "formats",
            required=True,
        )
        call_utils.validate_supported(
            direction,
            cls._SUPPORTED_DIRECTIONS,
            "directions",
        )
        call_utils.validate_supported(
            frequency,
            cls._SUPPORTED_FREQUENCIES,
            "frequencies",
        )


class ValueGetCall(_ValueCall):
    """A GET request to query the values in a lexicon or range index.

    An ApiCall implementation representing a single GET request
    to the /v1/values/{name} endpoint.

    Reads lexicon or range index values, or co-occurrences across several range
    indexes, optionally aggregated.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/GET/v1/values/[name]
    """

    def __init__(
        self,
        name: str,
        q: str | None = None,
        structured_query: str | None = None,
        options: str | None = None,
        database: str | None = None,
        view: str | None = None,
        data_format: str | None = "xml",
        collection: str | list | None = None,
        directory: str | None = None,
        direction: str | None = None,
        frequency: str | None = None,
        limit: int | None = None,
        start: int | None = None,
        page_length: int | None = None,
        aggregate: str | None = None,
        aggregate_path: str | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        timestamp: str | None = None,
        txid: str | None = None,
        forest_name: str | list | None = None,
    ) -> None:
        """Initialize ValueGetCall instance.

        Parameters
        ----------
        name : str
            The name of a values or tuples definition in the query options.
        q : str
            A string query.
        structured_query : str
            Serialized structured query or cts:query; only values from documents it
            matches are returned.
        options : str
            Name of persistent query options installed through /v1/config/query.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        view : str
            Parts of the response to include: values, aggregate or all (the server
            default).
        data_format : str
            Response format, ``json`` or ``xml`` (default; None is rejected); it also
            sets the Accept header.
        collection : str | list
            Collection name(s) the matches must belong to; several names match any of
            them.
        directory : str
            Database directory the matching documents must be in.
        direction : str
            ``ascending`` or ``descending``; without it the order defined in the query
            options applies.
        frequency : str
            How frequencies are counted: ``item`` (default) or ``fragment``.
        limit : int
            Upper bound on the values or tuples read from the lexicon; unbounded when
            omitted.
        start : int
            One-based position, within the limited subset, of the first result to
            return (server default 1).
        page_length : int
            Number of values to return from the limited subset, counted from start; all
            of them when omitted.
        aggregate : str
            Aggregate function to apply to the lexicon values, built in or user defined;
            a user-defined one also needs aggregate_path.
        aggregate_path : str
            Path of the native plugin library that implements the user-defined
            aggregate.
        transform : str
            Name of an installed transform applied to the response.
        transform_params : dict
            Transform parameter names and values, passed to the named transform.
        timestamp : str
            Point-in-time to read at, typically the ML-Effective-Timestamp value of an
            earlier response.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        forest_name : str | list
            Forest name(s) to restrict the results to.
        """
        self._validate_params(name, view, data_format, direction, frequency)
        super().__init__(
            name,
            method=constants.METHOD_GET,
            accept=utils.get_accept_header_for_format(data_format),
        )
        self._params.update(
            call_utils.query_params(
                {
                    self._Q_PARAM: q,
                    self._STRUCTURED_QUERY_PARAM: structured_query,
                    self._OPTIONS_PARAM: options,
                    self._DATABASE_PARAM: database,
                    self._VIEW_PARAM: view,
                    self._FORMAT_PARAM: data_format,
                    self._COLLECTION_PARAM: collection,
                    self._DIRECTORY_PARAM: directory,
                    self._DIRECTION_PARAM: direction,
                    self._FREQUENCY_PARAM: frequency,
                    self._LIMIT_PARAM: limit,
                    self._START_PARAM: start,
                    self._PAGE_LENGTH_PARAM: page_length,
                    self._AGGREGATE_PARAM: aggregate,
                    self._AGGREGATE_PATH_PARAM: aggregate_path,
                    self._TRANSFORM_PARAM: transform,
                    self._TIMESTAMP_PARAM: timestamp,
                    self._TXID_PARAM: txid,
                    self._FOREST_NAME_PARAM: forest_name,
                },
                transform_params,
            ),
        )


class ValuePostCall(_ValueCall):
    """A POST request to query lexicon values with a query in the request body.

    An ApiCall implementation representing a single POST request
    to the /v1/values/{name} endpoint.

    Reads lexicon or range index values, or co-occurrences across several range
    indexes, optionally aggregated. The body supplies the query and query options.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/POST/v1/values/[name]
    """

    def __init__(
        self,
        name: str,
        body: str | dict,
        q: str | None = None,
        options: str | None = None,
        database: str | None = None,
        view: str | None = None,
        data_format: str | None = "xml",
        txid: str | None = None,
        collection: str | list | None = None,
        direction: str | None = None,
        directory: str | None = None,
        frequency: str | None = None,
        limit: int | None = None,
        start: int | None = None,
        page_length: int | None = None,
        aggregate: str | None = None,
        aggregate_path: str | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        timestamp: str | None = None,
        forest_name: str | list | None = None,
    ) -> None:
        """Initialize ValuePostCall instance.

        Parameters
        ----------
        name : str
            The name of a values or tuples definition, in the query options
            from the request body or from the named options.
        body : str | dict
            A query and/or query options, usually a combined query, in XML or JSON.
        q : str
            String query, combined with the body query using AND.
        options : str
            Name of persistent query options installed through /v1/config/query.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        view : str
            Parts of the response to include: values, aggregate or all (the server
            default).
        data_format : str
            Response format, ``json`` or ``xml`` (default; None is rejected); it also
            sets the Accept header.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        collection : str | list
            Collection name(s) the matches must belong to; several names match any of
            them.
        direction : str
            ``ascending`` or ``descending``; without it the order defined in the query
            options applies.
        directory : str
            Database directory the matching documents must be in.
        frequency : str
            How frequencies are counted: ``item`` (default) or ``fragment``.
        limit : int
            Upper bound on the values or tuples read from the lexicon; unbounded when
            omitted.
        start : int
            One-based position, within the limited subset, of the first result to
            return (server default 1).
        page_length : int
            Number of values to return from the limited subset, counted from start; all
            of them when omitted.
        aggregate : str
            Aggregate function to apply to the lexicon values, built in or user defined;
            a user-defined one also needs aggregate_path.
        aggregate_path : str
            Path of the native plugin library that implements the user-defined
            aggregate.
        transform : str
            Name of an installed transform applied to the response.
        transform_params : dict
            Transform parameter names and values, passed to the named transform.
        timestamp : str
            Point-in-time to read at, typically the ML-Effective-Timestamp value of an
            earlier response.
        forest_name : str | list
            Forest name(s) to restrict the results to.
        """
        self._validate_params(name, view, data_format, direction, frequency)
        body, content_type = call_utils.request_body_with_content_type(
            body,
            "POST /v1/values/{name}",
        )
        super().__init__(
            name,
            method=constants.METHOD_POST,
            body=body,
            accept=utils.get_accept_header_for_format(data_format),
            content_type=content_type,
        )
        self._params.update(
            call_utils.query_params(
                {
                    self._Q_PARAM: q,
                    self._OPTIONS_PARAM: options,
                    self._DATABASE_PARAM: database,
                    self._VIEW_PARAM: view,
                    self._FORMAT_PARAM: data_format,
                    self._TXID_PARAM: txid,
                    self._COLLECTION_PARAM: collection,
                    self._DIRECTION_PARAM: direction,
                    self._DIRECTORY_PARAM: directory,
                    self._FREQUENCY_PARAM: frequency,
                    self._LIMIT_PARAM: limit,
                    self._START_PARAM: start,
                    self._PAGE_LENGTH_PARAM: page_length,
                    self._AGGREGATE_PARAM: aggregate,
                    self._AGGREGATE_PATH_PARAM: aggregate_path,
                    self._TRANSFORM_PARAM: transform,
                    self._TIMESTAMP_PARAM: timestamp,
                    self._FOREST_NAME_PARAM: forest_name,
                },
                transform_params,
            ),
        )
