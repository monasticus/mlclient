"""Verify self-update through CLI effects and package-manager process boundaries."""

import importlib.metadata
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from cleo.testers.command_tester import CommandTester

from mlclient.cli import MLCLIentApplication
from mlclient.exceptions import WrongParametersError


@pytest.fixture(autouse=True)
def directories(tmp_path, monkeypatch):
    project = tmp_path / "project"
    home = tmp_path / "home"
    prefix = tmp_path / "venv"
    for path in (project, home, prefix):
        path.mkdir()
    monkeypatch.chdir(project)
    monkeypatch.setattr(Path, "home", lambda: home)
    monkeypatch.setattr(sys, "prefix", str(prefix))
    monkeypatch.delenv("CODEX_HOME", raising=False)
    monkeypatch.setattr(importlib.util, "find_spec", lambda _: None)
    monkeypatch.setattr(shutil, "which", lambda name: "/tools/" + name)
    installed_from(monkeypatch)
    return project, home, prefix


def installed_from(
    monkeypatch,
    direct_url=None,
    installer="pip",
    versions=("1.0.0", "1.0.0"),
):
    """Replace installed metadata; each lookup returns the next version."""
    metadata = {
        "direct_url.json": None if direct_url is None else json.dumps(direct_url),
        "INSTALLER": installer + "\n",
    }
    remaining_versions = iter(versions)

    def distribution(name):
        assert name == "mlclient"
        return SimpleNamespace(read_text=metadata.get, version=next(remaining_versions))

    monkeypatch.setattr(importlib.metadata, "distribution", distribution)


def command(name="self update"):
    return CommandTester(MLCLIentApplication().find(name))


@pytest.mark.parametrize(
    ("manager", "expected"),
    [
        ("pipx", ["/tools/pipx", "upgrade", "mlclient"]),
        ("uv", ["/tools/uv", "tool", "upgrade", "mlclient"]),
        ("pip", [sys.executable, "-m", "pip", "install", "--upgrade", "mlclient"]),
        (
            "uv-pip",
            [
                "/tools/uv",
                "pip",
                "install",
                "--upgrade",
                "mlclient",
                "--python",
                sys.executable,
            ],
        ),
    ],
)
def test_upgrade_uses_owning_manager_and_its_configured_index(
    directories,
    monkeypatch,
    manager,
    expected,
):
    _, _, prefix = directories
    marker = {"pipx": "pipx_metadata.json", "uv": "uv-receipt.toml"}.get(manager)
    if marker:
        (prefix / marker).write_text("")
    if manager == "pip":
        monkeypatch.setattr(importlib.util, "find_spec", lambda name: name == "pip")
    calls = []

    def run(args, **kwargs):
        calls.append((args, kwargs))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(subprocess, "run", run)
    tester = command()
    assert tester.execute() == 0
    assert len(calls) == 1
    assert calls[0][0] == expected


def test_refreshes_recorded_other_project_and_legacy_global_install(
    directories,
    monkeypatch,
):
    project, home, _ = directories
    other = project.parent / "other"
    other.mkdir()
    monkeypatch.chdir(other)
    command("install skill").execute("codex")
    skill = other / ".agents/skills/mlclient/SKILL.md"
    skill.write_text("old skill")
    monkeypatch.chdir(project)
    global_skill = home / ".claude/skills/mlclient/SKILL.md"
    global_skill.parent.mkdir(parents=True)
    global_skill.write_text("old global skill")
    calls = []

    def run(args, **kwargs):
        calls.append((args, kwargs))
        if "install" in args and args[1] == "-c":
            assert "from mlclient.cli import main" in args[2]
            with monkeypatch.context() as context:
                context.chdir(kwargs["cwd"])
                tester = command("install " + args[4])
                tester.execute(" ".join(args[5:]))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(subprocess, "run", run)
    assert command().execute() == 0
    assert len(calls) == 3
    assert calls[1][1]["cwd"] == str(other)
    assert "name: mlclient" in skill.read_text()
    assert "--global" in calls[2][0]
    assert "name: mlclient" in global_skill.read_text()
    assert not (project / ".agents").exists()


@pytest.mark.parametrize(
    ("failed_call", "message"),
    [(1, "upgrade failed"), (2, "refresh failed")],
)
def test_failure_is_reported_without_running_later_steps(
    directories,
    monkeypatch,
    failed_call,
    message,
):
    project, _, _ = directories
    for agent in ("codex", "cursor"):
        command("install skill").execute(agent)
    calls = []

    def run(args, **_):
        calls.append(args)
        return SimpleNamespace(returncode=7 if len(calls) == failed_call else 0)

    monkeypatch.setattr(subprocess, "run", run)
    tester = command()
    assert tester.execute() == 7
    assert len(calls) == failed_call
    assert message in tester.io.fetch_error()
    assert (project / ".agents/skills/mlclient/SKILL.md").exists()


def test_skips_removed_installations(directories, monkeypatch):
    project, _, _ = directories
    command("install skill").execute("codex")
    shutil.rmtree(project / ".agents")
    calls = []
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda args, **_: calls.append(args) or SimpleNamespace(returncode=0),
    )
    command().execute()
    assert len(calls) == 1


def test_ancestor_project_is_refreshed_only_once(directories, monkeypatch):
    project, _, _ = directories
    command("install skill").execute("codex")
    nested = project / "src"
    nested.mkdir()
    monkeypatch.chdir(nested)
    calls = []
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda args, **kwargs: (
            calls.append((args, kwargs)) or SimpleNamespace(returncode=0)
        ),
    )
    command().execute()
    assert len(calls) == 2
    assert calls[1][1]["cwd"] == str(project)


@pytest.mark.parametrize("manager", ["pipx", "uv", "uv-pip"])
def test_missing_manager_fails_before_any_upgrade(directories, monkeypatch, manager):
    _, _, prefix = directories
    marker = {"pipx": "pipx_metadata.json", "uv": "uv-receipt.toml"}.get(manager)
    if marker:
        (prefix / marker).write_text("")
    monkeypatch.setattr(shutil, "which", lambda _: None)
    with pytest.raises(WrongParametersError, match="requires"):
        command().execute()


@pytest.mark.parametrize("content", ["invalid", "{}", '[{"kind":"other"}]'])
def test_invalid_registry_is_not_overwritten(directories, content):
    _, home, _ = directories
    directory = home / ".mlclient"
    directory.mkdir()
    path = directory / "ai-installations.json"
    path.write_text(content)
    with pytest.raises(WrongParametersError, match="registry"):
        command().execute()
    with pytest.raises(WrongParametersError, match="registry"):
        command("install skill").execute("claude")
    assert path.read_text() == content


@pytest.mark.parametrize(
    ("direct_url", "expected_message"),
    [
        (
            {"url": "file:///src/mlclient", "dir_info": {"editable": True}},
            "MLClient is an editable install of file:///src/mlclient; update that "
            "checkout instead, then refresh skills with "
            "ml install skill AGENT --force.",
        ),
        (
            {"url": "file:///src/mlclient", "dir_info": {}},
            "MLClient was installed from file:///src/mlclient, not from a package "
            "index; reinstall it from that source instead, then refresh skills with "
            "ml install skill AGENT --force.",
        ),
        (
            {
                "url": "https://github.com/monasticus/mlclient.git",
                "vcs_info": {"vcs": "git", "commit_id": "c4270821"},
            },
            "MLClient was installed from https://github.com/monasticus/mlclient.git, "
            "not from a package index; reinstall it from that source instead, then "
            "refresh skills with ml install skill AGENT --force.",
        ),
    ],
)
@pytest.mark.parametrize("manager", ["pip", "pipx", "uv"])
def test_source_installation_is_refused_before_any_process(
    directories,
    monkeypatch,
    direct_url,
    expected_message,
    manager,
):
    _, _, prefix = directories
    marker = {"pipx": "pipx_metadata.json", "uv": "uv-receipt.toml"}.get(manager)
    if marker:
        (prefix / marker).write_text("")
    installed_from(monkeypatch, direct_url)
    calls = []
    monkeypatch.setattr(subprocess, "run", lambda args, **_: calls.append(args))
    with pytest.raises(WrongParametersError, match="instead") as error:
        command().execute()
    assert str(error.value) == expected_message
    assert calls == []


@pytest.mark.parametrize("installer", ["poetry", "Poetry 2.3.2"])
def test_poetry_managed_dependency_is_refused(monkeypatch, installer):
    installed_from(monkeypatch, installer=installer)
    calls = []
    monkeypatch.setattr(subprocess, "run", lambda args, **_: calls.append(args))
    with pytest.raises(WrongParametersError, match="Poetry") as error:
        command().execute()
    assert str(error.value) == (
        "MLClient is a dependency managed by Poetry; run poetry update mlclient in "
        "the project instead, then refresh skills with ml install skill AGENT --force."
    )
    assert calls == []


def test_uv_project_dependency_is_refused(directories, monkeypatch):
    project, _, _ = directories
    environment = project / ".venv"
    environment.mkdir()
    (project / "uv.lock").write_text("")
    monkeypatch.setattr(sys, "prefix", str(environment))
    installed_from(monkeypatch, installer="uv")
    calls = []
    monkeypatch.setattr(subprocess, "run", lambda args, **_: calls.append(args))
    with pytest.raises(WrongParametersError, match="uv project") as error:
        command().execute()
    assert str(error.value) == (
        f"MLClient is a dependency of the uv project {project}; run uv lock "
        "--upgrade-package mlclient and uv sync there instead, then refresh skills "
        "with ml install skill AGENT --force."
    )
    assert calls == []


def test_uv_installation_outside_a_project_is_upgraded(monkeypatch):
    installed_from(monkeypatch, installer="uv")
    calls = []
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda args, **_: calls.append(args) or SimpleNamespace(returncode=0),
    )
    assert command().execute() == 0
    assert calls[0][:4] == ["/tools/uv", "pip", "install", "--upgrade"]


@pytest.mark.parametrize(
    ("versions", "expected_line"),
    [
        (("1.0.0", "1.1.0"), "MLClient updated from 1.0.0 to 1.1.0."),
        (("1.1.0", "1.1.0"), "MLClient 1.1.0 is already the latest version."),
    ],
)
def test_result_reports_the_installed_version(monkeypatch, versions, expected_line):
    installed_from(monkeypatch, versions=versions)
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *_, **__: SimpleNamespace(returncode=0),
    )
    tester = command()
    assert tester.execute() == 0
    assert tester.io.fetch_output().splitlines()[-2:] == [
        expected_line,
        "Restart the agent or start a new session.",
    ]


def test_previous_version_is_read_before_the_upgrade_removes_it(monkeypatch):
    class Installed:
        """A distribution whose metadata disappears when the upgrade runs."""

        removed = False

        def read_text(self, name):
            return "pip\n" if name == "INSTALLER" else None

        @property
        def version(self):
            return None if Installed.removed else "1.0.0"

    upgraded = SimpleNamespace(read_text=lambda _: None, version="1.1.0")

    def distribution(_name):
        return upgraded if Installed.removed else Installed()

    def run(*_, **__):
        Installed.removed = True
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(importlib.metadata, "distribution", distribution)
    monkeypatch.setattr(subprocess, "run", run)
    tester = command()
    assert tester.execute() == 0
    assert "MLClient updated from 1.0.0 to 1.1.0." in tester.io.fetch_output()
