"""The ML Search Api Calls module.

It exports 3 classes:
    * SearchGetCall
        A GET request to search the database or read matching documents.
    * SearchPostCall
        A POST request to search the database using a query in the request body.
    * SearchDeleteCall
        A DELETE request to remove documents in a collection or directory.
"""

from __future__ import annotations

from typing import ClassVar

from mlclient import _constants as constants
from mlclient import _utils as utils
from mlclient import exceptions
from mlclient.calls import _utils as call_utils
from mlclient.calls.base import ApiCall
from mlclient.models.document_parts import Category


class _SearchCall(ApiCall):
    """Query parameters, validation and endpoint shared by /v1/search reads."""

    _API_VERSION: int = 1

    _ENDPOINT: str = "/v{}/search"

    _Q_PARAM: str = "q"
    _STRUCTURED_QUERY_PARAM: str = "structuredQuery"
    _START_PARAM: str = "start"
    _PAGE_LENGTH_PARAM: str = "pageLength"
    _OPTIONS_PARAM: str = "options"
    _VIEW_PARAM: str = "view"
    _CATEGORY_PARAM: str = "category"
    _DATABASE_PARAM: str = "database"
    _FORMAT_PARAM: str = "format"
    _TXID_PARAM: str = "txid"
    _COLLECTION_PARAM: str = "collection"
    _DIRECTORY_PARAM: str = "directory"
    _TRANSFORM_PARAM: str = "transform"
    _TIMESTAMP_PARAM: str = "timestamp"
    _FOREST_NAME_PARAM: str = "forest-name"

    _SUPPORTED_FORMATS: ClassVar[list] = ["json", "xml"]
    _SUPPORTED_VIEWS: ClassVar[list] = ["facets", "results", "metadata", "all", "none"]
    _SUPPORTED_CATEGORIES: ClassVar[list] = [category.value for category in Category]

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Search call.

        Returns
        -------
        str
            A Search call endpoint
        """
        return self._ENDPOINT.format(self._API_VERSION)

    @classmethod
    def _validate_params(
        cls,
        view: str | None,
        category: str | list | tuple | None,
        data_format: str | None,
        *,
        multipart: bool,
    ) -> None:
        """Reject enumerated values and combinations MarkLogic does not accept.

        Parameters
        ----------
        view : str | None
            A search response view.
        category : str | list | tuple | None
            One or more document data categories.
        data_format : str | None
            A response format.
        multipart : bool
            Whether the request is a multi-document read.

        Raises
        ------
        WrongParametersError
            If any value, including an empty string, is outside its supported,
            case-sensitive set, or a category is given outside a multi-document
            read, which MarkLogic rejects with REST-UNSUPPORTEDPARAM.
        """
        call_utils.validate_supported(view, cls._SUPPORTED_VIEWS, "views")
        call_utils.validate_supported(category, cls._SUPPORTED_CATEGORIES, "categories")
        call_utils.validate_supported(data_format, cls._SUPPORTED_FORMATS, "formats")
        if category is not None and not multipart:
            msg = "category is supported only in a multi-document read (multipart=True)"
            raise exceptions.WrongParametersError(msg)

    @staticmethod
    def _accept_header(data_format: str | None, multipart: bool) -> str | None:
        """Return the Accept header selecting a search or a multi-document read.

        Parameters
        ----------
        data_format : str | None
            A response format, used when the request is not a multi-document read.
        multipart : bool
            Whether matching documents are requested.

        Returns
        -------
        str | None
            multipart/mixed, the format's MIME type, or None for the server default.
        """
        if multipart:
            return constants.HEADER_MULTIPART_MIXED
        if data_format:
            return utils.get_accept_header_for_format(data_format)
        return None


class SearchGetCall(_SearchCall):
    """A GET request to search the database or read matching documents.

    An ApiCall implementation representing a single GET request
    to the /v1/search endpoint.

    Search documents with a string, structured or cts query; the response holds
    search results, the matching documents, or both.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/GET/v1/search
    """

    def __init__(
        self,
        q: str | None = None,
        structured_query: str | None = None,
        start: int | None = None,
        page_length: int | None = None,
        options: str | None = None,
        view: str | None = None,
        category: str | list | None = None,
        database: str | None = None,
        data_format: str | None = None,
        txid: str | None = None,
        collection: str | list | None = None,
        directory: str | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        timestamp: str | None = None,
        forest_name: str | list | None = None,
        multipart: bool = False,
    ) -> None:
        """Initialize SearchGetCall instance.

        Parameters
        ----------
        q : str
            A string query expressed in the Search API grammar.
        structured_query : str
            Serialized structured query (search:query) or cts:query, as XML or JSON
            text.
        start : int
            One-based position of the first result to return (server default 1).
        page_length : int
            Number of results per page; the server uses 10 or the page length set in the
            query options.
        options : str
            Name of persistent query options installed through /v1/config/query.
        view : str
            Parts of the search response to include: facets, results, metadata, all or
            none. The server includes all for a search and none for a multi-document
            read.
        category : str | list
            Multi-document reads only: what to return for each match - content
            (default), metadata (every category except content), metadata-values,
            collections, permissions, properties or quality; several may be combined.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        data_format : str
            ``json`` or ``xml``; the server defaults to ``xml``. For a search it sets
            the result format in place of the Accept header; for a multi-document read
            it sets the format of metadata and search results, not of document content.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        collection : str | list
            Collection name(s) the matches must belong to; several names match any of
            them.
        directory : str
            Database directory the matching documents must be in.
        transform : str
            Name of an installed transform applied to the response.
        transform_params : dict
            Transform parameter names and values, passed to the named transform.
        timestamp : str
            Point-in-time to read at, typically the ML-Effective-Timestamp value of an
            earlier response.
        forest_name : str | list
            Forest name(s) to restrict the results to.
        multipart : bool, default False
            Request a multi-document read (Accept: multipart/mixed) returning
            matching content and/or metadata instead of only search results.
        """
        self._validate_params(view, category, data_format, multipart=multipart)
        super().__init__(
            method=constants.METHOD_GET,
            accept=self._accept_header(data_format, multipart),
        )
        self._params.update(
            call_utils.query_params(
                {
                    self._Q_PARAM: q,
                    self._STRUCTURED_QUERY_PARAM: structured_query,
                    self._START_PARAM: start,
                    self._PAGE_LENGTH_PARAM: page_length,
                    self._OPTIONS_PARAM: options,
                    self._VIEW_PARAM: view,
                    self._CATEGORY_PARAM: category,
                    self._DATABASE_PARAM: database,
                    self._FORMAT_PARAM: data_format,
                    self._TXID_PARAM: txid,
                    self._COLLECTION_PARAM: collection,
                    self._DIRECTORY_PARAM: directory,
                    self._TRANSFORM_PARAM: transform,
                    self._TIMESTAMP_PARAM: timestamp,
                    self._FOREST_NAME_PARAM: forest_name,
                },
                transform_params,
            ),
        )


class SearchPostCall(_SearchCall):
    """A POST request to search the database using a query in the request body.

    An ApiCall implementation representing a single POST request
    to the /v1/search endpoint.

    The body carries a string, structured, cts or combined query; the response
    holds search results, the content or metadata of matches, or both.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/POST/v1/search
    """

    def __init__(
        self,
        body: str | dict,
        q: str | None = None,
        start: int | None = None,
        page_length: int | None = None,
        options: str | None = None,
        view: str | None = None,
        category: str | list | None = None,
        database: str | None = None,
        data_format: str | None = None,
        txid: str | None = None,
        collection: str | list | None = None,
        directory: str | None = None,
        transform: str | None = None,
        transform_params: dict | None = None,
        timestamp: str | None = None,
        forest_name: str | list | None = None,
        multipart: bool = False,
    ) -> None:
        """Initialize SearchPostCall instance.

        Parameters
        ----------
        body : str | dict
            A string, structured, cts or combined query in XML or JSON format.
        q : str
            Search API string query, combined with the body query using AND.
        start : int
            One-based position of the first result to return (server default 1).
        page_length : int
            Number of results per page; the server uses 10 or the page length set in the
            query options.
        options : str
            Name of persistent query options installed through /v1/config/query.
        view : str
            Parts of the search response to include: facets, results, metadata, all or
            none. The server includes all for a search and none for a multi-document
            read.
        category : str | list
            Multi-document reads only: what to return for each match - content
            (default), metadata (every category except content), metadata-values,
            collections, permissions, properties or quality; several may be combined.
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        data_format : str
            ``json`` or ``xml``; sets the request and response format together with, or
            instead of, the Content-Type and Accept headers, and wins over Accept.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        collection : str | list
            Collection name(s) the matches must belong to; several names match any of
            them.
        directory : str
            Database directory the matching documents must be in.
        transform : str
            Name of an installed transform applied to the response; for a multi-document
            read it also runs on every returned document.
        transform_params : dict
            Transform parameter names and values, passed to the named transform.
        timestamp : str
            Point-in-time to read at, typically the ML-Effective-Timestamp value of an
            earlier response.
        forest_name : str | list
            Forest name(s) to restrict the results to.
        multipart : bool, default False
            Request a multi-document read (Accept: multipart/mixed) returning
            matching content and/or metadata instead of only search results.
        """
        self._validate_params(view, category, data_format, multipart=multipart)
        body, content_type = call_utils.request_body_with_content_type(
            body,
            "POST /v1/search",
        )
        super().__init__(
            method=constants.METHOD_POST,
            body=body,
            accept=self._accept_header(data_format, multipart),
            content_type=content_type,
        )
        self._params.update(
            call_utils.query_params(
                {
                    self._Q_PARAM: q,
                    self._START_PARAM: start,
                    self._PAGE_LENGTH_PARAM: page_length,
                    self._OPTIONS_PARAM: options,
                    self._VIEW_PARAM: view,
                    self._CATEGORY_PARAM: category,
                    self._DATABASE_PARAM: database,
                    self._FORMAT_PARAM: data_format,
                    self._TXID_PARAM: txid,
                    self._COLLECTION_PARAM: collection,
                    self._DIRECTORY_PARAM: directory,
                    self._TRANSFORM_PARAM: transform,
                    self._TIMESTAMP_PARAM: timestamp,
                    self._FOREST_NAME_PARAM: forest_name,
                },
                transform_params,
            ),
        )


class SearchDeleteCall(ApiCall):
    """A DELETE request to remove documents in a collection or directory.

    An ApiCall implementation representing a single DELETE request
    to the /v1/search endpoint.

    Remove documents in a collection or directory, or clear the database.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/DELETE/v1/search
    """

    _API_VERSION: int = 1

    _ENDPOINT: str = "/v{}/search"

    _DATABASE_PARAM: str = "database"
    _TXID_PARAM: str = "txid"
    _COLLECTION_PARAM: str = "collection"
    _DIRECTORY_PARAM: str = "directory"

    def __init__(
        self,
        database: str | None = None,
        txid: str | None = None,
        collection: str | None = None,
        directory: str | None = None,
        *,
        clear_database: bool = False,
    ) -> None:
        """Initialize SearchDeleteCall instance.

        Without a collection or directory the request clears the whole content
        database, which requires the rest-admin role. That request is built only
        when clear_database confirms it.

        Parameters
        ----------
        database : str
            Content database to use instead of the REST server's default; requires the
            ``eval-in`` privilege.
        txid : str
            Identifier of an open multi-statement transaction to run the request in.
        collection : str
            Remove documents in the named collection.
        directory : str
            Remove documents in the named directory.
        clear_database : bool, default False
            Confirm removing every document in the database. Required when
            neither a collection nor a directory is given; rejected with one.

        Raises
        ------
        WrongParametersError
            If a supplied filter is not a string, if an explicitly supplied
            parameter is blank, if neither filter is given without
            clear_database, or if clear_database is combined with a filter.
        """
        params = {
            self._DATABASE_PARAM: database,
            self._TXID_PARAM: txid,
            self._COLLECTION_PARAM: collection,
            self._DIRECTORY_PARAM: directory,
        }
        self._validate_params(params, clear_database=clear_database)
        super().__init__(method=constants.METHOD_DELETE)
        self._params = {
            name: value for name, value in params.items() if value is not None
        }

    @classmethod
    def _validate_params(cls, params: dict, *, clear_database: bool) -> None:
        """Reject invalid filters before checking the destructive request scope.

        Parameters
        ----------
        params : dict
            Database, transaction and deletion filter parameters.
        clear_database : bool
            Explicit confirmation of an unfiltered deletion.

        Raises
        ------
        WrongParametersError
            For blank parameters, non-string filters or an unconfirmed scope.
        """
        for name, value in params.items():
            if (
                name in {cls._COLLECTION_PARAM, cls._DIRECTORY_PARAM}
                and value is not None
                and not isinstance(value, str)
            ):
                message = f"{name} must be a string in DELETE /v1/search"
                raise exceptions.WrongParametersError(message)
            if isinstance(value, str) and not value.strip():
                message = f"{name} must not be blank in DELETE /v1/search"
                raise exceptions.WrongParametersError(message)
        _validate_delete_scope(
            params[cls._COLLECTION_PARAM],
            params[cls._DIRECTORY_PARAM],
            clear_database=clear_database,
        )

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Search call.

        Returns
        -------
        str
            A Search call endpoint
        """
        return self._ENDPOINT.format(self._API_VERSION)


def _validate_delete_scope(
    collection: str | None,
    directory: str | None,
    *,
    clear_database: bool,
) -> None:
    """Require explicit confirmation before a DELETE clears the whole database.

    Parameters
    ----------
    collection : str | None
        The collection whose documents are removed.
    directory : str | None
        The directory whose documents are removed.
    clear_database : bool
        Whether the caller confirmed removing every document in the database.

    Raises
    ------
    WrongParametersError
        If no filter is given without confirmation, or a filter is combined
        with the confirmation.
    """
    has_filter = collection is not None or directory is not None
    if not has_filter and not clear_database:
        message = (
            "DELETE /v1/search without a collection or directory removes every "
            "document in the database; pass clear_database=True to confirm"
        )
        raise exceptions.WrongParametersError(message)
    if has_filter and clear_database:
        message = (
            "clear_database=True removes every document in the database "
            "and cannot be combined with a collection or directory"
        )
        raise exceptions.WrongParametersError(message)
