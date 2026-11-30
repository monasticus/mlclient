"""The ML API Call module.

It exports 1 class:
    * ApiCall
        An abstract class representing a single request to a MarkLogic API endpoint.
"""

from __future__ import annotations

from abc import ABCMeta, abstractmethod
from types import NotImplementedType
from typing import TYPE_CHECKING

from mlclient import _constants as constants

if TYPE_CHECKING:
    from collections.abc import Sequence


class ApiCall(metaclass=ABCMeta):
    """An abstract class representing a single request to a MarkLogic API endpoint."""

    def __init__(
        self,
        method: str = constants.METHOD_GET,
        params: dict | None = None,
        headers: dict | None = None,
        body: str | dict | bytes | None = None,
        accept: str | None = None,
        content_type: str | None = None,
    ) -> None:
        """Initialize ApiCall implementation instance.

        Parameters
        ----------
        method : str
            a request method
        params : dict
            request parameters
        headers : dict
            request headers
        body : str | dict | bytes
            a request body
        accept : str
            an Accept header value
        content_type : str
            a Content-Type header value
        """
        self.method = method
        self.params = params
        self.headers = headers
        self.body = body
        if accept:
            self.add_header(constants.HEADER_NAME_ACCEPT, accept)
        if content_type:
            self.add_header(constants.HEADER_NAME_CONTENT_TYPE, content_type)

    @classmethod
    def __subclasshook__(
        cls,
        subclass: type,
    ) -> bool | NotImplementedType:
        """Recognize concrete Calls without confusing unrelated endpoint types.

        Parameters
        ----------
        subclass : type
            An ApiCall subclass

        Returns
        -------
        bool | NotImplementedType
            Whether a concrete class provides an endpoint property. The ApiCall
            base recognizes itself; concrete Call types use normal subclass checks.
        """
        if cls is not ApiCall:
            return NotImplemented
        if subclass is ApiCall:
            return True
        return (
            not getattr(subclass, "__abstractmethods__", ())
            and hasattr(subclass, "endpoint")
            and not callable(subclass.endpoint)
        )

    @property
    @abstractmethod
    def endpoint(
        self,
    ) -> str:
        """An endpoint of the ApiCall.

        Returns
        -------
        str
            An endpoint
        """
        raise NotImplementedError

    @property
    def method(
        self,
    ) -> str:
        """A request method.

        Returns
        -------
        str
            a request method
        """
        return self._method

    @method.setter
    def method(
        self,
        method: str,
    ) -> None:
        """Set a request method.

        Parameters
        ----------
        method : str
            A request method
        """
        self._method = method

    @property
    def params(
        self,
    ) -> dict:
        """Request parameters.

        Returns
        -------
        dict
            request parameters
        """
        return self._params.copy()

    @params.setter
    def params(
        self,
        params: dict | None,
    ) -> None:
        """Set request parameters.

        Parameters
        ----------
        params : dict
            Request parameters
        """
        self._params: dict = {}
        if params:
            for key, value in params.items():
                self.add_param(key, value)

    @property
    def headers(
        self,
    ) -> dict:
        """Request headers.

        Returns
        -------
        dict
            request headers
        """
        return self._headers.copy()

    @headers.setter
    def headers(
        self,
        headers: dict | None,
    ) -> None:
        """Set request headers.

        Parameters
        ----------
        headers : dict
            Request headers
        """
        self._headers: dict = {}
        if headers:
            for key, value in headers.items():
                self.add_header(key, value)

    @property
    def body(
        self,
    ) -> str | dict | bytes | None:
        """A request body.

        Returns
        -------
        str | dict
            a request body
        """
        if isinstance(self._body, (str, bytes)):
            return self._body
        if isinstance(self._body, dict):
            return self._body.copy()
        return None

    @body.setter
    def body(
        self,
        body: str | dict | bytes | None,
    ) -> None:
        """Set a request body.

        Parameters
        ----------
        body : str | dict
            a request body
        """
        self._body = body

    def add_param(
        self,
        param_name: str,
        param_value: str
        | int
        | float
        | bool
        | Sequence[str | int | float | bool]
        | None,
    ) -> None:
        """Put a request parameter if it's name and value exist.

        Parameters
        ----------
        param_name : str
            a request parameter name
        param_value : str | int | float | bool | Sequence | None
            a request parameter value
        """
        if param_name and param_value:
            self._params[param_name] = param_value

    def add_header(
        self,
        header_name: str,
        header_value: str | None,
    ) -> None:
        """Put a request header if it's name and value exist.

        Parameters
        ----------
        header_name : str
            a request header name
        header_value : str | None
            a request header value
        """
        if header_name and header_value:
            self._headers[header_name] = header_value
