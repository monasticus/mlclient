"""The ML Server Api Calls module.

This module provides call classes for server-related REST resources.

It exports 6 classes:
    * ServersGetCall
        A GET request to get app servers summary.
    * ServersPostCall
        A POST request to create a new app server.
    * ServerGetCall
        A GET request to get app server details.
    * ServerDeleteCall
        A DELETE request to remove an app server.
    * ServerPropertiesGetCall
        A GET request to get app server properties.
    * ServerPropertiesPutCall
        A PUT request to modify app server properties.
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


class ServersGetCall(ApiCall):
    """A GET request to get app servers summary.

    An ApiCall implementation representing a single GET request
    to the /manage/v2/servers endpoint.

    Lists the cluster's App Servers; the view parameter selects the level of detail, a
    summary by default.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/GET/manage/v2/servers
    """

    _API_VERSION: int = 2

    _ENDPOINT: str = "/manage/v{}/servers"

    _FORMAT_PARAM: str = "format"
    _GROUP_ID_PARAM: str = "group-id"
    _VIEW_PARAM: str = "view"
    _FULL_REFS_PARAM: str = "fullrefs"

    _SUPPORTED_FORMATS: ClassVar[list] = ["xml", "json", "html"]
    _SUPPORTED_VIEWS: ClassVar[list] = [
        "describe",
        "default",
        "status",
        "metrics",
        "package",
        "schema",
        "properties-schema",
    ]

    def __init__(
        self,
        data_format: str | None = "xml",
        group_id: str | None = None,
        view: str | None = "default",
        full_refs: bool | None = None,
    ) -> None:
        """Initialize ServersGetCall instance.

        Parameters
        ----------
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        group_id : str
            Group (id or name) to limit the list to; all App Servers when omitted.
        view : str
            A specific view of the returned data.
            Can be schema, properties-schema, metrics, package, describe, or default.
        full_refs : bool
            Whether to expand every relationship reference rather than only the first
            ones (default false). Ignored for view=package.
        """
        data_format = data_format if data_format is not None else "xml"
        view = view if view is not None else "default"
        self._validate_params(data_format, view)

        super().__init__(
            method="GET",
            accept=utils.get_accept_header_for_format(data_format),
        )
        self.add_param(self._FORMAT_PARAM, data_format)
        self.add_param(self._GROUP_ID_PARAM, group_id)
        self.add_param(self._VIEW_PARAM, view)
        self.add_param(
            self._FULL_REFS_PARAM,
            str(full_refs).lower() if full_refs is not None else None,
        )

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Servers call.

        Returns
        -------
        str
            A Servers call endpoint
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


class ServersPostCall(ApiCall):
    """A POST request to create a new app server.

    An ApiCall implementation representing a single POST request
    to the /manage/v2/servers endpoint.

    Adds an App Server to a group.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/POST/manage/v2/servers
    """

    _API_VERSION: int = 2

    _ENDPOINT: str = "/manage/v{}/servers"

    _GROUP_ID_PARAM: str = "group-id"
    _SERVER_TYPE_PARAM: str = "server-type"

    _SUPPORTED_SERVER_TYPES: ClassVar[list] = ["http", "odbc", "xdbc", "webdav"]

    def __init__(
        self,
        body: str | dict,
        group_id: str | None = None,
        server_type: str | None = None,
    ) -> None:
        """Initialize ServersPostCall instance.

        Parameters
        ----------
        body : str | dict
            A server properties in XML or JSON format.
        group_id : str
            Group (id or name) of the new App Server. Give it here or as group-name in
            the body; if both are given they must agree.
        server_type : str
            Kind of App Server: http, odbc, xdbc or webdav. Give it here or in the body;
            if both are given they must agree.
        """
        self._validate_params(server_type, body)
        content_type = utils.get_content_type_header_for_data(body)
        if content_type == constants.HEADER_JSON and isinstance(body, str):
            body = json.loads(body)
        super().__init__(method="POST", content_type=content_type, body=body)
        self.add_param(self._GROUP_ID_PARAM, group_id)
        self.add_param(self._SERVER_TYPE_PARAM, server_type)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Servers call.

        Returns
        -------
        str
            A Servers call endpoint
        """
        return self._ENDPOINT.format(self._API_VERSION)

    @classmethod
    def _validate_params(
        cls,
        server_type: str | None,
        body: str | dict | None,
    ) -> None:
        if server_type and server_type not in cls._SUPPORTED_SERVER_TYPES:
            joined_supported_server_types = ", ".join(cls._SUPPORTED_SERVER_TYPES)
            msg = f"The supported server types are: {joined_supported_server_types}"
            raise exceptions.WrongParametersError(msg)
        if body is None or (isinstance(body, str) and re.search("^\\s*$", body)):
            msg = "No request body provided for POST /manage/v2/servers!"
            raise exceptions.WrongParametersError(msg)


class ServerGetCall(ApiCall):
    """A GET request to get app server details.

    An ApiCall implementation representing a single GET request
    to the /manage/v2/servers/{id|name} endpoint.

    Reads one App Server, given by id or name; the view parameter selects the level of
    detail, a summary with links by default.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/GET/manage/v2/servers/[id-or-name]
    """

    _API_VERSION: int = 2

    _ENDPOINT_TEMPLATE: str = "/manage/v{}/servers/{}"

    _GROUP_ID_PARAM: str = "group-id"
    _FORMAT_PARAM: str = "format"
    _VIEW_PARAM: str = "view"
    _HOST_ID_PARAM: str = "host-id"
    _FULL_REFS_PARAM: str = "fullrefs"
    _MODULES_PARAM: str = "modules"

    _SUPPORTED_FORMATS: ClassVar[list] = ["xml", "json", "html"]
    _SUPPORTED_VIEWS: ClassVar[list] = [
        "describe",
        "default",
        "config",
        "edit",
        "package",
        "status",
        "xdmp:server-status",
        "properties-schema",
    ]

    def __init__(
        self,
        server: str,
        group_id: str,
        data_format: str | None = "xml",
        view: str | None = "default",
        host_id: str | None = None,
        full_refs: bool | None = None,
        modules: bool | None = None,
    ) -> None:
        """Initialize ServerGetCall instance.

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
        data_format : str
            Response format, ``html``, ``json`` or ``xml`` (default, also for None); it
            also sets the Accept header.
        view : str
            A specific view of the returned data.
            Can be properties-schema, config, edit, package, describe, status,
            xdmp:server-status or default.
        host_id : str
            Host (id or name) whose server status to report; used only with view=status.
        full_refs : bool
            Whether to expand every relationship reference rather than only the first
            ones (default false). Ignored for view=package.
        modules : bool
            Whether a view=package result also lists the App Server's modules database
            content (default false). Fails for servers that load modules from the
            filesystem.
        """
        data_format = data_format if data_format is not None else "xml"
        view = view if view is not None else "default"
        self._validate_params(data_format, view)

        super().__init__(
            method="GET",
            accept=utils.get_accept_header_for_format(data_format),
        )
        self._server = server
        self.add_param(self._GROUP_ID_PARAM, group_id)
        self.add_param(self._FORMAT_PARAM, data_format)
        self.add_param(self._VIEW_PARAM, view)
        self.add_param(self._HOST_ID_PARAM, host_id)
        self.add_param(
            self._FULL_REFS_PARAM,
            str(full_refs).lower() if full_refs is not None else None,
        )
        self.add_param(
            self._MODULES_PARAM,
            str(modules).lower() if modules is not None else None,
        )

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Server call.

        Returns
        -------
        str
            A Server call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._server)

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


class ServerDeleteCall(ApiCall):
    """A DELETE request to remove an app server.

    An ApiCall implementation representing a single DELETE request
    to the /manage/v2/servers/{id|name} endpoint.

    Removes one App Server from its group.
    Documentation of the REST Resource API: https://docs.marklogic.com/REST/DELETE/manage/v2/servers/[id-or-name]
    """

    _API_VERSION: int = 2

    _ENDPOINT_TEMPLATE: str = "/manage/v{}/servers/{}"

    _GROUP_ID_PARAM: str = "group-id"

    def __init__(
        self,
        server: str,
        group_id: str,
    ) -> None:
        """Initialize ServerDeleteCall instance.

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
        """
        super().__init__(method=constants.METHOD_DELETE)
        self.add_param(self._GROUP_ID_PARAM, group_id)
        self._server = server

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Server call.

        Returns
        -------
        str
            A Server call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._server)


class ServerPropertiesGetCall(ApiCall):
    """A GET request to get app server properties.

    An ApiCall implementation representing a single GET request
    to the /manage/v2/servers/{id|name}/properties endpoint.

    Reads the editable properties of one App Server.
    Documentation of the REST Resource API:
    https://docs.marklogic.com/REST/GET/manage/v2/servers/[id-or-name]/properties
    """

    _API_VERSION: int = 2

    _ENDPOINT_TEMPLATE: str = "/manage/v{}/servers/{}/properties"

    _GROUP_ID_PARAM: str = "group-id"
    _FORMAT_PARAM: str = "format"

    _SUPPORTED_FORMATS: ClassVar[list] = ["xml", "json", "html"]

    def __init__(
        self,
        server: str,
        group_id: str,
        data_format: str | None = "xml",
    ) -> None:
        """Initialize ServerPropertiesGetCall instance.

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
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
        self._server = server
        self.add_param(self._GROUP_ID_PARAM, group_id)
        self.add_param(self._FORMAT_PARAM, data_format)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Server Properties call.

        Returns
        -------
        str
            A Server Properties call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._server)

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


class ServerPropertiesPutCall(ApiCall):
    """A PUT request to modify app server properties.

    An ApiCall implementation representing a single PUT request
    to the /manage/v2/servers/{id|name}/properties endpoint.

    Initiate a properties change on the specified App Server.
    Documentation of the REST Resource API:
    https://docs.marklogic.com/REST/PUT/manage/v2/servers/[id-or-name]/properties
    """

    _API_VERSION: int = 2

    _ENDPOINT_TEMPLATE: str = "/manage/v{}/servers/{}/properties"

    _GROUP_ID_PARAM: str = "group-id"

    def __init__(
        self,
        server: str,
        group_id: str,
        body: str | dict,
    ) -> None:
        """Initialize ServerPropertiesPutCall instance.

        Parameters
        ----------
        server : str
            App Server id or name.
        group_id : str
            Group (id or name) of the App Server; required.
        body : str | dict
            A server properties in XML or JSON format.
        """
        self._validate_params(body)
        content_type = utils.get_content_type_header_for_data(body)
        if content_type == constants.HEADER_JSON and isinstance(body, str):
            body = json.loads(body)
        super().__init__(method="PUT", content_type=content_type, body=body)
        self._server = server
        self.add_param(self._GROUP_ID_PARAM, group_id)

    @property
    def endpoint(
        self,
    ) -> str:
        """An endpoint for the Server Properties call.

        Returns
        -------
        str
            A Server Properties call endpoint
        """
        return self._ENDPOINT_TEMPLATE.format(self._API_VERSION, self._server)

    @classmethod
    def _validate_params(
        cls,
        body: str | dict | None,
    ) -> None:
        if body is None or (isinstance(body, str) and re.search("^\\s*$", body)):
            msg = (
                "No request body provided for "
                "PUT /manage/v2/servers/{id|name}/properties!"
            )
            raise exceptions.WrongParametersError(msg)
