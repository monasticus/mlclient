"""Build the bundled REST endpoint indexes and the named API method catalog.

Run from an MLClient checkout:

    python scripts/build_skill_endpoints.py

Each MarkLogic REST API index page (https://docs.marklogic.com/MAJOR.0/REST)
lists every endpoint with a link to its page. The script maps each endpoint to
the MLClient wrapper documenting the same URL and writes one index per major
version, plus ``api-methods.md`` with each wrapper's signature. No MarkLogic
documentation text is copied - only endpoint names and links.

docs.marklogic.com may serve an incomplete certificate chain. If the download
fails with a certificate error, append the issuer certificate named in the
site's certificate (Authority Information Access) to a CA bundle and point
SSL_CERT_FILE at it.
"""

import ast
import html
import re
from pathlib import Path
from urllib.parse import quote

import httpx

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "mlclient/resources/skills/mlclient/references"
VERSIONS = (10, 11, 12)
DOCS = "https://docs.marklogic.com"
LINK = re.compile(
    r'<a[^>]+href="(?P<href>[^"]*/REST/(?P<verb>GET|HEAD|POST|PUT|PATCH|DELETE)/[^"]*)"'
    r"[^>]*>(?P<text>[^<]+)</a>",
)
MANAGE_MODULES = {
    "databases",
    "forests",
    "groups",
    "hosts",
    "logs",
    "requests",
    "roles",
    "servers",
    "users",
}


def build() -> None:
    """Download the version indexes and write every generated reference."""
    wrappers = named_wrappers()
    with httpx.Client(timeout=30, follow_redirects=True) as client:
        for version in VERSIONS:
            response = client.get(f"{DOCS}/{version}.0/REST")
            response.raise_for_status()
            endpoints = documented_endpoints(response.text, version)
            write_index(version, endpoints, wrappers)
    write_api_methods(wrappers)
    print(f"Indexed MarkLogic {VERSIONS}; {len(wrappers)} named API methods.")


def named_wrappers() -> dict[tuple[str, str], tuple[str, str, str]]:
    """Index public sync API methods by the documentation URL in their docstring.

    Returns
    -------
    dict
        (verb, normalized path) -> (client attribute path, documented path,
        Python signature).
    """
    result = {}
    for path in sorted((ROOT / "mlclient/api").glob("*.py")):
        tree = ast.parse(path.read_text())
        for cls in tree.body:
            if not isinstance(cls, ast.ClassDef) or cls.name.startswith("Async"):
                continue
            for method in cls.body:
                if not isinstance(method, ast.FunctionDef):
                    continue
                doc = ast.get_docstring(method) or ""
                match = re.search(r"https://docs.marklogic.com/REST/(\w+)(/\S+)", doc)
                if not match:
                    continue
                verb, endpoint = match.groups()
                name = attribute_path(path.stem, method.name)
                signature = ast.unparse(method.args)
                result[(verb, normalized(endpoint))] = (name, endpoint, signature)
    return result


def attribute_path(module: str, method: str) -> str:
    """Name the client attribute that reaches a wrapper method.

    Parameters
    ----------
    module : str
        Module name under ``mlclient/api``.
    method : str
        Method name.

    Returns
    -------
    str
        For example ``ml.manage.databases.get`` or ``ml.admin.post_init``.
    """
    if module == "admin":
        return f"ml.admin.{method}"
    tier = "manage" if module in MANAGE_MODULES else "rest"
    return f"ml.{tier}.{module}.{method}"


def documented_endpoints(page: str, version: int) -> list[tuple[str, str, str]]:
    """Read the endpoint links of one REST index page.

    Parameters
    ----------
    page : str
        HTML of ``https://docs.marklogic.com/MAJOR.0/REST``.
    version : int
        MarkLogic major version of the page.

    Returns
    -------
    list[tuple[str, str, str]]
        (verb, path as displayed, absolute versioned URL), once per URL, in
        page order. The latest version's page links unversioned URLs; they
        are pinned to the version so the index keeps pointing at it.
    """
    endpoints = {}
    for match in LINK.finditer(page):
        href = match["href"].removeprefix(DOCS)
        if not href.startswith(f"/{version}.0/"):
            href = f"/{version}.0" + href
        text = html.unescape(match["text"]).strip()
        path = text.rsplit(" (", 1)[0]
        endpoints.setdefault(DOCS + href, (match["verb"], path, DOCS + href))
    return list(endpoints.values())


def write_index(
    version: int,
    endpoints: list[tuple[str, str, str]],
    wrappers: dict[tuple[str, str], tuple[str, str, str]],
) -> None:
    """Write the endpoint-to-method index of one major version.

    Parameters
    ----------
    version : int
        MarkLogic major version.
    endpoints : list[tuple[str, str, str]]
        Verb, displayed path and documentation URL of each endpoint.
    wrappers : dict
        Named wrappers from :func:`named_wrappers`.
    """
    rows = []
    for verb, path, url in endpoints:
        wrapper = wrappers.get((verb, normalized(path)))
        route = f"`{wrapper[0]}`" if wrapper else "-"
        if wrapper and "?" in path:
            route += f" with `{path.split('?', 1)[1]}`"
        endpoint = f"{verb} {path}".replace("|", "&#124;")
        rows.append(f"| `{endpoint}` | {route} | [docs]({url}) |")
    text = (
        f"# MarkLogic {version} REST endpoints\n\n"
        f"{len(rows)} endpoints of the MarkLogic {version} REST API reference. "
        "The MLClient column names the wrapper covering the endpoint (the same "
        "attribute path on `AsyncMLClient`, awaited); `-` means no named wrapper: "
        "use `ml.http` or a custom `ApiCall`. A wrapper may not expose every "
        "parameter; compare its signature in [API methods](../api-methods.md).\n\n"
        "| Endpoint | MLClient | Documentation |\n| --- | --- | --- |\n"
        + "\n".join(rows)
        + "\n"
    )
    directory = SKILL / "endpoints"
    directory.mkdir(exist_ok=True)
    (directory / f"v{version}.md").write_text(text)


def write_api_methods(wrappers: dict[tuple[str, str], tuple[str, str, str]]) -> None:
    """Write every named wrapper with its signature and documentation link.

    Parameters
    ----------
    wrappers : dict
        Named wrappers from :func:`named_wrappers`.
    """
    text = (
        "# Named API methods\n\nUse the same methods with `await` on AsyncMLClient. "
        "Parameters below are actual Python signatures; `timeout` controls "
        "transport, not endpoint query data.\n\n"
    )
    for (verb, _), (name, path, signature) in sorted(wrappers.items()):
        url = f"{DOCS}/12.0/REST/{verb}{quote(path, safe='/@()|=[]')}"
        text += (
            f"## `{name}`\n\n`{verb} {path}`\n\n```python\n{signature}\n```\n\n"
            f"[MarkLogic 12 documentation]({url})\n\n"
        )
    (SKILL / "api-methods.md").write_text(text.rstrip() + "\n")


def normalized(path: str) -> str:
    """Compare endpoint paths independently of placeholder spelling and query.

    Parameters
    ----------
    path : str
        Path as displayed (``{id|name}``, ``?view=``) or in a URL
        (``[id-or-name]``, ``@view=``).

    Returns
    -------
    str
        The path without its query and with every placeholder as ``{}``.
    """
    without_query = re.split(r"[?@]", path, maxsplit=1)[0]
    return re.sub(r"\{[^}]+\}|\[[^]]+\]", "{}", without_query)


if __name__ == "__main__":
    build()
