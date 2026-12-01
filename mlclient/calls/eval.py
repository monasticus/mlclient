"""The ML Eval Api Call module.

It exports 1 class:
    * EvalCall
        A POST request to evaluate an ad-hoc query.
"""

from __future__ import annotations

from json import dumps

from mlclient import _constants as constants
from mlclient import exceptions
from mlclient.calls.base import ApiCall


class EvalCall(ApiCall):
    """A POST request to evaluate an ad-hoc query.

    An ApiCall implementation representing a single request
    to the /v1/eval endpoint.

    Runs an ad-hoc XQuery or server-side JavaScript snippet on the server.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/POST/v1/eval
    """

    _API_VERSION: int = 1

    _ENDPOINT: str = "/v{}/eval"

    _XQ_PARAM: str = "xquery"
    _JS_PARAM: str = "javascript"
    _VARS_PARAM: str = "vars"
    _DATABASE_PARAM: str = "database"
    _TXID_PARAM: str = "txid"

    def __init__(
        self,
        xquery: str | None = None,
        javascript: str | None = None,
        variables: dict | None = None,
        database: str | None = None,
        txid: str | None = None,
    ) -> None:
        """Initialize EvalCall instance.

        Parameters
        ----------
        xquery : str
            XQuery code to run. Exactly one of xquery and javascript is required.
        javascript : str
            Server-side JavaScript code to run. Exactly one of xquery and javascript
            is required.
        variables
            External variable values bound in the code
        database
            Content database name or ID to use instead of the REST server's default.
        txid
            Identifier of an open multi-statement transaction to run the request in.
        """
        self._validate_params(xquery, javascript)

        super().__init__(
            method=constants.METHOD_POST,
            accept=constants.HEADER_MULTIPART_MIXED,
            content_type=constants.HEADER_X_WWW_FORM_URLENCODED,
        )
        self.add_param(self._DATABASE_PARAM, database)
        self.add_param(self._TXID_PARAM, txid)
        self.body = self._build_body(xquery, javascript, variables)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Eval call.

        Returns
        -------
        str
            An Eval call endpoint
        """
        return self._ENDPOINT.format(self._API_VERSION)

    @classmethod
    def _validate_params(
        cls,
        xquery: str | None,
        javascript: str | None,
    ) -> None:
        if not xquery and not javascript:
            msg = "You must include either the xquery or the javascript parameter!"
            raise exceptions.WrongParametersError(msg)
        if xquery and javascript:
            msg = "You cannot include both the xquery and the javascript parameter!"
            raise exceptions.WrongParametersError(msg)

    @classmethod
    def _build_body(
        cls,
        xquery: str | None,
        javascript: str | None,
        variables: dict | None,
    ) -> dict[str, str | None]:
        code_lang = cls._XQ_PARAM if xquery else cls._JS_PARAM
        code_to_eval = xquery or javascript
        body = {code_lang: code_to_eval}
        if variables:
            body[cls._VARS_PARAM] = dumps(variables)
        return body
