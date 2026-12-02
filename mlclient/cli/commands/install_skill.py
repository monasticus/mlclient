"""The Install Skill Command module.

It exports an implementation for 'install skill' command:
    * InstallSkillCommand
        Installs MLClient knowledge and templates for a coding agent.
"""

from __future__ import annotations

import json
import os
import stat
import tempfile
from importlib.resources import files
from pathlib import Path
from typing import ClassVar

from cleo.commands.command import Command
from cleo.formatters.formatter import Formatter
from cleo.helpers import argument, option
from cleo.io.inputs.argument import Argument
from cleo.io.inputs.option import Option

from mlclient.exceptions import WrongParametersError

_SKILL_DIRS = {
    "codex": ".agents/skills",
    "claude": ".claude/skills",
    "cursor": ".cursor/skills",
    "copilot": ".github/skills",
}

# A directory whose presence suggests the agent is in use. Copilot is detected
# by its skills directory because almost every GitHub repository has .github/.
_PROJECT_MARKERS = {
    "codex": ".agents",
    "claude": ".claude",
    "cursor": ".cursor",
    "copilot": ".github/skills",
}
_USER_MARKERS = {**_PROJECT_MARKERS, "copilot": ".copilot"}

MANIFEST = ".mlclient-files"
"""File in an installed skill listing the files MLClient installed there."""


class InstallSkillCommand(Command):
    """Installs MLClient knowledge and templates for a coding agent.

    Copies the bundled skill into the selected agent's project or user directory.
    Reports file changes, preserves unrelated files and records the installation
    so ``self update`` can refresh it after upgrading MLClient.

    Usage:
      install skill [options] [--] [<agent>...]

    Arguments:
      agent
            One or more: codex, claude, cursor or copilot.
            Omit to choose one interactively.

    Options:
      -g, --global
            Install for the current user
      -f, --force
            Replace or remove files of an existing MLClient installation
    """

    name: str = "install skill"
    description: str = "Install MLClient knowledge and templates for a coding agent"
    arguments: ClassVar[list[Argument]] = [
        argument(
            "agent",
            "One or more: codex, claude, cursor or copilot",
            optional=True,
            multiple=True,
        ),
    ]
    options: ClassVar[list[Option]] = [
        option("global", "g", description="Install for the current user"),
        option(
            "force",
            "f",
            description="Replace or remove files of an existing MLClient installation",
        ),
    ]

    def handle(self) -> int:
        """Install the requested skill and report every changed file.

        Returns
        -------
        int
            Zero after a successful installation.

        Raises
        ------
        WrongParametersError
            If the agent, registry or a destination is invalid or conflicts.
        OSError
            If reading or writing an installation file fails.
        """
        agents, root = self._resolve_targets()
        _installation_records()
        targets = [
            _installation_path(agent, root, global_scope=self.option("global"))
            for agent in agents
        ]
        plans = [(target, _skill_changes(target, root)) for target in targets]
        self._apply_changes(plans, root)
        for agent in agents:
            self._record_installation(agent, root)
        return 0

    def _resolve_targets(self) -> tuple[list[str], Path]:
        """Resolve agents and project or user scope, prompting for one if omitted.

        Returns
        -------
        tuple[list[str], Path]
            Supported agents in first-given order and installation root. The
            interactive choice defaults to the sole agent whose marker directory
            exists in the root, or Codex when none or several exist.

        Raises
        ------
        WrongParametersError
            If a selector is unsupported or missing in noninteractive mode.
        """
        global_scope = self.option("global")
        root = Path.home() if global_scope else Path.cwd()
        agents = list(dict.fromkeys(self.argument("agent")))
        if not agents and self.io.is_interactive():
            choices = list(_SKILL_DIRS)
            markers = _USER_MARKERS if global_scope else _PROJECT_MARKERS
            detected = [agent for agent in choices if (root / markers[agent]).is_dir()]
            default = choices.index(detected[0]) if len(detected) == 1 else 0
            agents = [self.choice("Install for which agent?", choices, default)]
        if not agents or any(agent not in _SKILL_DIRS for agent in agents):
            message = f"Choose an agent: {', '.join(_SKILL_DIRS)}."
            raise WrongParametersError(message)
        return agents, root

    def _apply_changes(
        self,
        plans: list[tuple[Path, dict[Path, bytes | None]]],
        root: Path,
    ) -> None:
        """Preflight every destination, then write and remove what changed.

        Parameters
        ----------
        plans : list[tuple[Path, dict[Path, bytes | None]]]
            Skill directories with their proposed files: complete contents, or
            None for a previously installed file that is no longer bundled.
        root : Path
            Project or user root; symbolic links above it are accepted.

        Returns
        -------
        None
            Reports each written and removed file and the unchanged-file count
            per skill directory, then reports session reload.

        Raises
        ------
        WrongParametersError
            If an existing installed file differs without ``--force``, or a
            destination below the root is a symlink. The manifest is MLClient's
            own record and is always rewritten.
        OSError
            If the destination cannot be read or written.
        """
        pending = []
        for target, changes in plans:
            updates = {}
            unchanged = 0
            for path, content in sorted(changes.items()):
                _check_destination(path, root)
                old = path.read_bytes() if path.exists() else None
                if old == content:
                    unchanged += 1
                    continue
                replaceable = self.option("force") or path == target / MANIFEST
                if old is not None and not replaceable:
                    message = (
                        f"Existing MLClient content in {path}; use --force to replace."
                    )
                    raise WrongParametersError(Formatter.escape(message))
                updates[path] = content
            pending.append((target, updates, unchanged))
        for target, updates, unchanged in pending:
            for path, content in updates.items():
                if content is None:
                    self.line(f"Remove {Formatter.escape(str(path))}")
                    _remove_file(path, target)
                else:
                    self.line(f"Write {Formatter.escape(str(path))}")
                    _write_file(path, content)
            if unchanged:
                where = Formatter.escape(str(target))
                self.line(f"{unchanged} files unchanged in {where}")
        self.line("Restart the agent or start a new session to load MLClient.")

    def _record_installation(self, agent: str, root: Path) -> None:
        """Remember a successful installation so self-update can find other projects.

        Parameters
        ----------
        agent : str
            Supported agent identifier.
        root : Path
            Project or user installation root.

        Raises
        ------
        WrongParametersError
            If the installation registry is malformed or uses a symlink.
        OSError
            If reading or publishing the installation registry fails.
        """
        records = _installation_records()
        record = {
            "agent": agent,
            "root": str(root),
            "global": bool(self.option("global")),
        }
        if record not in records:
            records.append(record)
            path = _registry_path()
            self.line(f"Write {Formatter.escape(str(path))} (installation record)")
            _write_file(path, (json.dumps(records, indent=2) + "\n").encode())


def find_installed_skills() -> list[dict]:
    """Find recorded skills plus user and ancestor-project installations.

    Returns
    -------
    list[dict]
        Existing agent/root/scope records, deduplicated by installation.

    Raises
    ------
    WrongParametersError
        If configuration is malformed or a skill path is a symlink.
    OSError
        If the registry or an installation cannot be inspected.
    """
    candidates = _installation_records()
    scopes = [(Path.home(), True)]
    scopes.extend((root, False) for root in (Path.cwd(), *Path.cwd().parents))
    candidates.extend(
        {"agent": agent, "root": str(root), "global": scope}
        for root, scope in scopes
        for agent in _SKILL_DIRS
    )
    existing = {}
    for record in candidates:
        root = Path(record["root"])
        path = _installation_path(record["agent"], root, global_scope=record["global"])
        path /= "SKILL.md"
        if not path.is_file():
            continue
        _check_destination(path, root)
        existing[str(path)] = record
    return list(existing.values())


def _installation_records() -> list[dict]:
    """Read recorded integration destinations without changing agent state.

    Returns
    -------
    list[dict]
        Validated agent, root and global-scope records.

    Raises
    ------
    WrongParametersError
        If the registry is malformed or uses a symlink destination.
    OSError
        If the registry cannot be read.
    """
    path = _registry_path()
    _check_destination(path, Path.home())
    if not path.exists():
        return []
    try:
        records = json.loads(path.read_text())
        valid = isinstance(records, list) and all(
            isinstance(record, dict)
            and set(record) == {"agent", "root", "global"}
            and record["agent"] in _SKILL_DIRS
            and isinstance(record["root"], str)
            and Path(record["root"]).is_absolute()
            and isinstance(record["global"], bool)
            for record in records
        )
        if valid:
            return records
    except (ValueError, TypeError):
        pass
    message = f"Invalid AI installation registry: {path}"
    raise WrongParametersError(Formatter.escape(message))


def _registry_path() -> Path:
    """Return the file recording every skill installation of this user.

    Returns
    -------
    Path
        ``~/.mlclient/ai-installations.json``.
    """
    return Path.home() / ".mlclient/ai-installations.json"


def _installation_path(agent: str, root: Path, *, global_scope: bool) -> Path:
    """Resolve the skill directory for project or user scope.

    Parameters
    ----------
    agent : str
        Supported agent identifier.
    root : Path
        Project or user root.
    global_scope : bool
        Whether to select user rather than project locations.

    Returns
    -------
    Path
        Skill directory.
    """
    relative = _SKILL_DIRS[agent]
    if global_scope and agent == "copilot":
        relative = ".copilot/skills"
    return root / relative / "mlclient"


def _skill_changes(target: Path, root: Path) -> dict[Path, bytes | None]:
    """Plan the complete skill as destination-to-content pairs.

    Parameters
    ----------
    target : Path
        Destination skill directory.
    root : Path
        Project or user root containing the skill directory.

    Returns
    -------
    dict[Path, bytes | None]
        Every bundled file and the manifest with their contents, plus None for
        each file the previous manifest lists that is no longer bundled.
        Files the manifest does not list, and manifest entries pointing
        outside the skill directory, are left alone.

    Raises
    ------
    WrongParametersError
        If the existing manifest is a symlink.
    OSError
        If a bundled file or the existing manifest cannot be read.
    """
    changes: dict[Path, bytes | None] = dict(_bundled_files(target))
    manifest = target / MANIFEST
    _check_destination(manifest, root)
    if manifest.is_file():
        for relative in manifest.read_text().splitlines():
            if Path(relative).is_absolute() or ".." in Path(relative).parts:
                continue
            path = target / relative
            if path not in changes and path.is_file():
                changes[path] = None
    listed = sorted(
        path.relative_to(target).as_posix()
        for path, content in changes.items()
        if content is not None
    )
    changes[manifest] = ("\n".join(listed) + "\n").encode()
    return changes


def _bundled_files(target: Path) -> dict[Path, bytes]:
    """Read the bundled skill as destination-to-content pairs.

    Parameters
    ----------
    target : Path
        Destination skill directory.

    Returns
    -------
    dict[Path, bytes]
        All skill files: instructions, references and templates. Bytecode
        that Python or pip compiled next to the templates is not part of it.

    Raises
    ------
    OSError
        If a bundled directory or file cannot be read.
    """
    source = (
        files("mlclient").joinpath("resources").joinpath("skills").joinpath("mlclient")
    )
    pending = [(source, target)]
    bundled = {}
    while pending:
        directory, destination = pending.pop()
        for child in sorted(directory.iterdir(), key=lambda item: item.name):
            if child.name == "__pycache__":
                continue
            path = destination / child.name
            if child.is_dir():
                pending.append((child, path))
            else:
                bundled[path] = child.read_bytes()
    return bundled


def _check_destination(path: Path, root: Path) -> None:
    """Reject symlinks between a root and a destination before using it.

    Links at or above the root, such as a symlinked home directory, are the
    user's own layout and are accepted.

    Parameters
    ----------
    path : Path
        File or directory to check.
    root : Path
        Project or user root of the destination.

    Raises
    ------
    WrongParametersError
        If the destination or a directory below the root is a symbolic link.
    """
    for part in (path, *path.parents):
        if part == root:
            return
        if part.is_symlink():
            message = f"Refusing symlink destination {path}."
            raise WrongParametersError(Formatter.escape(message))


def _write_file(path: Path, content: bytes) -> None:
    """Replace one file atomically, preserving existing permissions.

    Parameters
    ----------
    path : Path
        Destination file; parent directories are created as needed.
    content : bytes
        Complete contents to publish. New files get the default permissions
        of the current umask.

    Raises
    ------
    OSError
        If staging or replacement fails. The staging file is removed and an
        existing destination remains intact when replacement fails.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        mode = stat.S_IMODE(path.stat().st_mode)
    else:
        mode = 0o666 & ~_current_umask()
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        staging = Path(temporary.name)
        try:
            temporary.write(content)
            temporary.flush()
            staging.chmod(mode)
            staging.replace(path)
        finally:
            staging.unlink(missing_ok=True)


def _current_umask() -> int:
    """Read the process umask without changing it.

    Returns
    -------
    int
        Permission bits removed from newly created files.
    """
    umask = os.umask(0)
    os.umask(umask)
    return umask


def _remove_file(path: Path, target: Path) -> None:
    """Delete a file no longer bundled, then its emptied directories.

    Parameters
    ----------
    path : Path
        File inside the skill directory.
    target : Path
        Skill directory; it is never removed itself.

    Raises
    ------
    OSError
        If the file or an emptied directory cannot be removed.
    """
    path.unlink()
    directory = path.parent
    while directory != target and not any(directory.iterdir()):
        directory.rmdir()
        directory = directory.parent
