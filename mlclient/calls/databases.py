"""The ML Database Api Calls module.

This module provides call classes for database-related REST resources.

It exports 7 classes:
    * DatabasesGetCall
        A GET request to get databases summary.
    * DatabasesPostCall
        A POST request to create a new database.
    * DatabaseGetCall
        A GET request to get database details.
    * DatabasePostCall
        A POST request to manage a database.
    * DatabaseDeleteCall
        A DELETE request to remove a database from a cluster.
    * DatabasePropertiesGetCall
        A GET request to get a database properties.
    * DatabasePropertiesPutCall
        A PUT request to modify database properties.
"""

from __future__ import annotations

import json
import re
from typing import ClassVar

from mlclient import _constants as constants
from mlclient import _utils as utils
from mlclient import exceptions
from mlclient.calls import _utils as call_utils
from mlclient.calls.base import ApiCall


class DatabasesGetCall(ApiCall):
    """A GET request to get databases summary.

    An ApiCall implementation representing a single GET request
    to the /manage/v2/databases endpoint.

    Lists the cluster's databases.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/GET/manage/v2/databases
    """

    _API_VERSION: int = 2

    _ENDPOINT: str = "/manage/v{}/databases"

    _FORMAT_PARAM: str = "format"
    _VIEW_PARAM: str = "view"

    _SUPPORTED_FORMATS: ClassVar[list] = ["xml", "json", "html"]
    _SUPPORTED_VIEWS: ClassVar[list] = [
        "describe",
        "default",
        "metrics",
        "package",
        "schema",
        "properties-schema",
    ]

    def __init__(
        self,
        data_format: str | None = "xml",
        view: str | None = "default",
    ) -> None:
        """Initialize DatabasesGetCall instance.

        Parameters
        ----------
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data.
            Can be schema, properties-schema, metrics, package, describe, or default.
        """
        data_format = data_format if data_format is not None else "xml"
        view = view if view is not None else "default"
        self._validate_params(data_format, view)

        super().__init__(
            method="GET",
            accept=utils.get_accept_header_for_format(data_format),
        )
        self.add_param(self._FORMAT_PARAM, data_format)
        self.add_param(self._VIEW_PARAM, view)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Databases call.

        Returns
        -------
        str
            A Databases call endpoint
        """
        return self._ENDPOINT.format(self._API_VERSION)

    @classmethod
    def _validate_params(
        cls,
        data_format: str | None,
        view: str | None,
    ) -> None:
        call_utils.validate_supported(
            [data_format],
            cls._SUPPORTED_FORMATS,
            "formats",
            required=True,
        )
        call_utils.validate_supported(
            [view],
            cls._SUPPORTED_VIEWS,
            "views",
            required=True,
        )


class DatabasesPostCall(ApiCall):
    """A POST request to create a new database.

    An ApiCall implementation representing a single POST request
    to the /manage/v2/databases endpoint.

    Adds a database to the cluster.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/POST/manage/v2/databases
    """

    _API_VERSION: int = 2

    _ENDPOINT: str = "/manage/v{}/databases"

    def __init__(
        self,
        body: str | dict,
    ) -> None:
        """Initialize DatabasesPostCall instance.

        Parameters
        ----------
        body : str | dict
            A database properties in XML or JSON format.
        """
        self._validate_params(body)
        content_type = utils.get_content_type_header_for_data(body)
        if content_type == constants.HEADER_JSON and isinstance(body, str):
            body = json.loads(body)
        super().__init__(method="POST", content_type=content_type, body=body)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Databases call.

        Returns
        -------
        str
            A Databases call endpoint
        """
        return self._ENDPOINT.format(self._API_VERSION)

    @classmethod
    def _validate_params(
        cls,
        body: str | dict | None,
    ) -> None:
        if body is None or (isinstance(body, str) and re.search("^\\s*$", body)):
            msg = "No request body provided for POST /manage/v2/databases!"
            raise exceptions.WrongParametersError(msg)


class DatabaseGetCall(ApiCall):
    """A GET request to get database details.

    An ApiCall implementation representing a single GET request
    to the /manage/v2/databases/{id|name} endpoint.

    Reads one database, given by id or name.
    Documentation of the REST Resource API:
    https://docs.marklogic.com/REST/GET/manage/v2/databases/[id-or-name]
    """

    _API_VERSION: int = 2

    _ENDPOINT_TEMPLATE: str = "/manage/v{}/databases/{}"

    _FORMAT_PARAM: str = "format"
    _VIEW_PARAM: str = "view"

    _SUPPORTED_FORMATS: ClassVar[list] = ["xml", "json", "html"]
    _SUPPORTED_VIEWS: ClassVar[list] = [
        "describe",
        "default",
        "config",
        "counts",
        "edit",
        "package",
        "status",
        "forest-storage",
        "properties-schema",
    ]

    def __init__(
        self,
        database: str,
        data_format: str | None = "xml",
        view: str | None = "default",
    ) -> None:
        """Initialize DatabaseGetCall instance.

        Parameters
        ----------
        database : str
            Database name or ID.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header. Ignored with view=edit.
        view : str
            A specific view of the returned data.
            Can be: properties-schema, package, describe, config, counts, edit, status,
            forest-storage, or default.
        """
        data_format = data_format if data_format is not None else "xml"
        view = view if view is not None else "default"
        self._validate_params(data_format, view)

        super().__init__(
            method="GET",
            accept=utils.get_accept_header_for_format(data_format),
        )
        self._database = database
        self.add_param(self._FORMAT_PARAM, data_format)
        self.add_param(self._VIEW_PARAM, view)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Database call.

        Returns
        -------
        str
            A Database call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._database)

    @classmethod
    def _validate_params(
        cls,
        data_format: str | None,
        view: str | None,
    ) -> None:
        call_utils.validate_supported(
            [data_format],
            cls._SUPPORTED_FORMATS,
            "formats",
            required=True,
        )
        call_utils.validate_supported(
            [view],
            cls._SUPPORTED_VIEWS,
            "views",
            required=True,
        )


class DatabasePostCall(ApiCall):
    """A POST request to manage a database.

    An ApiCall implementation representing a single POST request
    to the /manage/v2/databases/{id|name} endpoint.

    Runs an operation, such as clearing its content, on one database given by id or
    name.
    Documentation of the REST Resource API:
    https://docs.marklogic.com/REST/POST/manage/v2/databases/[id-or-name]
    """

    _API_VERSION: int = 2

    _ENDPOINT_TEMPLATE: str = "/manage/v{}/databases/{}"

    def __init__(
        self,
        database: str,
        body: str | dict,
    ) -> None:
        """Initialize DatabasePostCall instance.

        Parameters
        ----------
        database : str
            Database name or ID.
        body : str | dict
            A database properties in XML or JSON format.
        """
        self._validate_params(body)
        content_type = utils.get_content_type_header_for_data(body)
        if content_type == constants.HEADER_JSON and isinstance(body, str):
            body = json.loads(body)
        super().__init__(method="POST", content_type=content_type, body=body)
        self._database = database

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Database call.

        Returns
        -------
        str
            A Database call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._database)

    @classmethod
    def _validate_params(
        cls,
        body: str | dict | None,
    ) -> None:
        if body is None or (isinstance(body, str) and re.search("^\\s*$", body)):
            msg = "No request body provided for POST /manage/v2/databases/{id|name}!"
            raise exceptions.WrongParametersError(msg)


class DatabaseDeleteCall(ApiCall):
    """A DELETE request to remove a database from a cluster.

    An ApiCall implementation representing a single DELETE request
    to the /manage/v2/databases/{id|name} endpoint.

    Removes one database, given by id or name, from the cluster.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/DELETE/manage/v2/databases/[id-or-name]
    """

    _API_VERSION: int = 2

    _ENDPOINT_TEMPLATE: str = "/manage/v{}/databases/{}"

    _FOREST_DELETE_PARAM: str = "forest-delete"

    _SUPPORTED_FOREST_DELETE_OPTS: ClassVar[list] = ["configuration", "data"]

    def __init__(
        self,
        database: str,
        forest_delete: str | None = None,
    ) -> None:
        """Initialize DatabaseDeleteCall instance.

        Parameters
        ----------
        database : str
            Database name or ID.
        forest_delete : str
            What happens to the database's forests: untouched when omitted,
            "configuration" drops only their configuration and keeps the data files,
            "data" drops both.
        """
        self._validate_params(forest_delete)
        super().__init__(method=constants.METHOD_DELETE)
        self.add_param(self._FOREST_DELETE_PARAM, forest_delete)
        self._database = database

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Database call.

        Returns
        -------
        str
            A Database call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._database)

    @classmethod
    def _validate_params(
        cls,
        forest_delete: str | None,
    ) -> None:
        if forest_delete and forest_delete not in cls._SUPPORTED_FOREST_DELETE_OPTS:
            joined_supported_opts = ", ".join(cls._SUPPORTED_FOREST_DELETE_OPTS)
            msg = f"The supported forest_delete options are: {joined_supported_opts}"
            raise exceptions.WrongParametersError(msg)


class DatabasePropertiesGetCall(ApiCall):
    """A GET request to get a database properties.

    An ApiCall implementation representing a single GET request
    to the /manage/v2/databases/{id|name}/properties endpoint.

    Reads the editable properties of one database, given by id or name.
    Documentation of the REST Resource API:
    https://docs.marklogic.com/REST/GET/manage/v2/databases/[id-or-name]/properties
    """

    _API_VERSION: int = 2

    _ENDPOINT_TEMPLATE: str = "/manage/v{}/databases/{}/properties"

    _FORMAT_PARAM: str = "format"

    _SUPPORTED_FORMATS: ClassVar[list] = ["xml", "json", "html"]

    def __init__(
        self,
        database: str,
        data_format: str | None = "xml",
    ) -> None:
        """Initialize DatabasePropertiesGetCall instance.

        Parameters
        ----------
        database : str
            Database name or ID.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        """
        data_format = data_format if data_format is not None else "xml"
        self._validate_params(data_format)

        super().__init__(
            method="GET",
            accept=utils.get_accept_header_for_format(data_format),
        )
        self._database = database
        self.add_param(self._FORMAT_PARAM, data_format)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Database Properties call.

        Returns
        -------
        str
            A Database Properties call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._database)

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


class DatabasePropertiesPutCall(ApiCall):
    """A PUT request to modify database properties.

    An ApiCall implementation representing a single PUT request
    to the /manage/v2/databases/{id|name}/properties endpoint.

    Updates the editable properties (as listed by the GET variant) of one database,
    given by id or name.
    Documentation of the REST Resource API:
    https://docs.marklogic.com/REST/PUT/manage/v2/databases/[id-or-name]/properties
    """

    _API_VERSION: int = 2

    _ENDPOINT_TEMPLATE: str = "/manage/v{}/databases/{}/properties"

    def __init__(
        self,
        database: str,
        body: str | dict,
    ) -> None:
        """Initialize DatabasePropertiesPutCall instance.

        Parameters
        ----------
        database : str
            Database name or ID.
        body : str | dict
            A database properties in XML or JSON format.
        """
        self._validate_params(body)
        content_type = utils.get_content_type_header_for_data(body)
        if content_type == constants.HEADER_JSON and isinstance(body, str):
            body = json.loads(body)
        super().__init__(method="PUT", content_type=content_type, body=body)
        self._database = database

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Database Properties call.

        Returns
        -------
        str
            A Database Properties call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._database)

    @classmethod
    def _validate_params(
        cls,
        body: str | dict | None,
    ) -> None:
        if body is None or (isinstance(body, str) and re.search("^\\s*$", body)):
            msg = (
                "No request body provided for "
                "PUT /manage/v2/databases/{id|name}/properties!"
            )
            raise exceptions.WrongParametersError(msg)
