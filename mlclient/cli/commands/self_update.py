"""Upgrade MLClient and refresh existing agent integrations from the new package."""

from __future__ import annotations

import importlib.metadata
import importlib.util
import json
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from cleo.commands.command import Command

from mlclient.cli.commands.install_skill import find_installed_skills
from mlclient.exceptions import WrongParametersError

# Exclude the working directory so project sources cannot shadow the upgraded wheel.
ENTRYPOINT = (
    "import sys; sys.path.pop(0); from mlclient.cli import main; sys.exit(main())"
)


class SelfUpdateCommand(Command):
    """Upgrade the running installation and its recorded agent integrations."""

    name = "self update"
    description = "Upgrade MLClient and refresh installed skills"

    def handle(self) -> int:
        """Run the package upgrade before invoking installers from the new version.

        Returns
        -------
        int
            Zero on success, or the failing updater/installer exit status.

        Raises
        ------
        WrongParametersError
            If MLClient was not installed from a package index, a required
            package manager is unavailable or installation configuration is invalid.
        OSError
            If a process cannot start or an installation cannot be inspected.
        """
        installed = importlib.metadata.distribution("mlclient")
        _ensure_installed_from_package_index(installed)
        # Read now: the upgrade deletes this distribution's metadata files.
        previous_version = installed.version
        upgrade = _upgrade_command()
        records = find_installed_skills()
        self.line("Update MLClient: " + shlex.join(upgrade))
        for record in records:
            scope = "user" if record["global"] else str(record["root"])
            self.line(f"Refresh skill for {record['agent']} ({scope})")
        result = subprocess.run(upgrade, check=False)
        if result.returncode:
            self.line_error(
                "Package upgrade failed; agent integrations were not changed.",
            )
            return result.returncode
        for record in records:
            args = [
                sys.executable,
                "-c",
                ENTRYPOINT,
                "install",
                "skill",
                record["agent"],
                "--force",
                "--no-interaction",
            ]
            if record["global"]:
                args.append("--global")
            result = subprocess.run(args, cwd=record["root"], check=False)
            if result.returncode:
                self.line_error(
                    "MLClient was upgraded, but an integration refresh failed. "
                    "Fix the reported error and rerun ml self update.",
                )
                return result.returncode
        self.line(_version_change(previous_version))
        self.line("Restart the agent or start a new session.")
        return 0


def _ensure_installed_from_package_index(
    distribution: importlib.metadata.Distribution,
) -> None:
    """Refuse installations that a package-index upgrade would replace or bypass.

    A source checkout, local directory, archive or VCS installation would be
    replaced by the released wheel, and a dependency of a Poetry or uv project
    would diverge from the project's lock file.

    Parameters
    ----------
    distribution : importlib.metadata.Distribution
        The running MLClient distribution.

    Raises
    ------
    WrongParametersError
        If the running installation is not owned by a package-index installer.
    """
    refresh = "then refresh skills with ml install skill AGENT --force."
    direct_url = distribution.read_text("direct_url.json")
    if direct_url is not None:
        source = json.loads(direct_url)
        if source.get("dir_info", {}).get("editable"):
            message = (
                f"MLClient is an editable install of {source['url']}; "
                f"update that checkout instead, {refresh}"
            )
        else:
            message = (
                f"MLClient was installed from {source['url']}, not from a package "
                f"index; reinstall it from that source instead, {refresh}"
            )
        raise WrongParametersError(message)
    installer = (distribution.read_text("INSTALLER") or "").strip().lower()
    if installer.startswith("poetry"):
        message = (
            "MLClient is a dependency managed by Poetry; run poetry update mlclient "
            f"in the project instead, {refresh}"
        )
        raise WrongParametersError(message)
    project = Path(sys.prefix).parent
    if installer == "uv" and (project / "uv.lock").is_file():
        message = (
            f"MLClient is a dependency of the uv project {project}; run uv lock "
            f"--upgrade-package mlclient and uv sync there instead, {refresh}"
        )
        raise WrongParametersError(message)


def _upgrade_command() -> list[str]:
    """Select the owning package manager for the running installation.

    The package manager's own index configuration applies (pip.conf, uv and
    pipx settings), so private mirrors keep working.

    Returns
    -------
    list[str]
        Upgrade process arguments targeting the running installation.

    Raises
    ------
    WrongParametersError
        If the installation's package manager is unavailable.
    """
    prefix = Path(sys.prefix)
    if (prefix / "pipx_metadata.json").is_file():
        return [_required_executable("pipx"), "upgrade", "mlclient"]
    if (prefix / "uv-receipt.toml").is_file():
        return [_required_executable("uv"), "tool", "upgrade", "mlclient"]
    if importlib.util.find_spec("pip"):
        return [sys.executable, "-m", "pip", "install", "--upgrade", "mlclient"]
    return [
        _required_executable("uv"),
        "pip",
        "install",
        "--upgrade",
        "mlclient",
        "--python",
        sys.executable,
    ]


def _required_executable(name: str) -> str:
    """Find a package manager or report why self-update cannot proceed.

    Parameters
    ----------
    name : str
        Package manager executable name.

    Returns
    -------
    str
        Executable path from the current PATH.

    Raises
    ------
    WrongParametersError
        If the executable is unavailable.
    """
    path = shutil.which(name)
    if path is None:
        message = f"Self-update requires {name} for this installation."
        raise WrongParametersError(message)
    return path


def _version_change(previous: str) -> str:
    """Describe the upgrade by comparing installed versions.

    Parameters
    ----------
    previous : str
        Version that was installed before the upgrade.

    Returns
    -------
    str
        One sentence naming the old and new version, or saying none was newer.
    """
    current = importlib.metadata.distribution("mlclient").version
    if current == previous:
        return f"MLClient {current} is already the latest version."
    return f"MLClient updated from {previous} to {current}."
