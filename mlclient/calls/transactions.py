"""The ML Transaction Api Calls module.

This module provides call classes for multi-statement transaction REST resources.

It exports 3 classes:
    * TransactionsPostCall
        A POST request to create a multi-statement transaction.
    * TransactionGetCall
        A GET request to get a transaction status.
    * TransactionPostCall
        A POST request to commit or roll back a transaction.
"""

from __future__ import annotations

from typing import ClassVar

from mlclient import _constants as constants
from mlclient import _utils as utils
from mlclient.calls import _utils as call_utils
from mlclient.calls.base import ApiCall


class TransactionsPostCall(ApiCall):
    """A POST request to create a multi-statement transaction.

    An ApiCall implementation representing a single POST request
    to the /v1/transactions endpoint.

    Opens a multi-statement transaction. Passing the returned id as txid makes later
    requests run inside it.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/POST/v1/transactions
    """

    _API_VERSION: int = 1

    _ENDPOINT: str = "/v{}/transactions"

    _NAME_PARAM: str = "name"
    _TIME_LIMIT_PARAM: str = "timeLimit"
    _DATABASE_PARAM: str = "database"

    def __init__(
        self,
        name: str | None = None,
        time_limit: int | None = None,
        database: str | None = None,
    ) -> None:
        """Initialize TransactionsPostCall instance.

        Parameters
        ----------
        name : str
            A symbolic name for the transaction. Default: client-txn.
        time_limit : int
            Seconds the transaction may stay open; the server rolls it back when it is
            neither committed nor rolled back in time.
        database : str
            Content database name or ID to use instead of the REST server's default.
        """
        super().__init__(
            method=constants.METHOD_POST,
            content_type=constants.HEADER_PLAIN_TEXT,
        )
        self.add_param(self._NAME_PARAM, name)
        self.add_param(self._TIME_LIMIT_PARAM, time_limit)
        self.add_param(self._DATABASE_PARAM, database)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Transactions call.

        Returns
        -------
        str
            A Transactions call endpoint
        """
        return self._ENDPOINT.format(self._API_VERSION)


class TransactionGetCall(ApiCall):
    """A GET request to get a transaction status.

    An ApiCall implementation representing a single GET request
    to the /v1/transactions/{txid} endpoint.

    Reads the status of the transaction identified by txid.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/GET/v1/transactions/[txid]
    """

    _API_VERSION: int = 1

    _ENDPOINT_TEMPLATE: str = "/v{}/transactions/{}"

    _FORMAT_PARAM: str = "format"
    _DATABASE_PARAM: str = "database"

    _SUPPORTED_FORMATS: ClassVar[list] = ["xml", "json"]

    def __init__(
        self,
        txid: str,
        data_format: str | None = "xml",
        database: str | None = None,
    ) -> None:
        """Initialize TransactionGetCall instance.

        Parameters
        ----------
        txid : str
            A transaction identifier, as returned by TransactionsPostCall.
        data_format : str
            Response format, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        database : str
            Content database name or ID to use instead of the REST server's default.
        """
        data_format = data_format if data_format is not None else "xml"
        self._validate_params(data_format)

        super().__init__(
            method=constants.METHOD_GET,
            accept=utils.get_accept_header_for_format(data_format),
        )
        self._txid = txid
        self.add_param(self._FORMAT_PARAM, data_format)
        self.add_param(self._DATABASE_PARAM, database)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Transaction call.

        Returns
        -------
        str
            A Transaction call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._txid)

    @classmethod
    def _validate_params(
        cls,
        data_format: str | None,
    ) -> None:
        call_utils.validate_supported(
            [data_format],
            cls._SUPPORTED_FORMATS,
            "formats",
            required=True,
        )


class TransactionPostCall(ApiCall):
    """A POST request to commit or roll back a transaction.

    An ApiCall implementation representing a single POST request
    to the /v1/transactions/{txid} endpoint.

    Commits or rolls back the transaction identified by txid.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/POST/v1/transactions/[txid]
    """

    _API_VERSION: int = 1

    _ENDPOINT_TEMPLATE: str = "/v{}/transactions/{}"

    _RESULT_PARAM: str = "result"
    _DATABASE_PARAM: str = "database"

    _SUPPORTED_RESULTS: ClassVar[list] = ["commit", "rollback"]

    def __init__(
        self,
        txid: str,
        result: str,
        database: str | None = None,
    ) -> None:
        """Initialize TransactionPostCall instance.

        Parameters
        ----------
        txid : str
            A transaction identifier, as returned by TransactionsPostCall.
        result : str
            The desired outcome of the transaction. Allowed values: commit, rollback.
        database : str
            Content database name or ID to use instead of the REST server's default.
        """
        self._validate_params(result)
        super().__init__(
            method=constants.METHOD_POST,
            content_type=constants.HEADER_PLAIN_TEXT,
        )
        self._txid = txid
        self.add_param(self._RESULT_PARAM, result)
        self.add_param(self._DATABASE_PARAM, database)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Transaction call.

        Returns
        -------
        str
            A Transaction call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._txid)

    @classmethod
    def _validate_params(
        cls,
        result: str | None,
    ) -> None:
        call_utils.validate_supported(
            [result],
            cls._SUPPORTED_RESULTS,
            "results",
            required=True,
        )
