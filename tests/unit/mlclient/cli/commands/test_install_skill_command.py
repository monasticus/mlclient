"""Exercise skill installation through CLI commands and filesystem results."""

import json
import os
import stat
from importlib.resources import files
from pathlib import Path

import pytest
from cleo.testers.command_tester import CommandTester

from mlclient.cli import MLCLIentApplication
from mlclient.cli.commands import install_skill
from mlclient.exceptions import WrongParametersError

SKILLS = {
    "codex": ".agents/skills/mlclient",
    "claude": ".claude/skills/mlclient",
    "cursor": ".cursor/skills/mlclient",
    "copilot": ".github/skills/mlclient",
}


@pytest.fixture(autouse=True)
def project(tmp_path, monkeypatch):
    work = tmp_path / "project"
    home = tmp_path / "home"
    work.mkdir()
    home.mkdir()
    monkeypatch.chdir(work)
    monkeypatch.setattr(Path, "home", lambda: home)
    return work, home


def command():
    return CommandTester(MLCLIentApplication().find("install skill"))


@pytest.mark.parametrize("agent", SKILLS)
def test_install_has_complete_references_templates_and_tracking(project, agent):
    work, home = project
    tester = command()
    tester.execute(agent)
    destination = work / SKILLS[agent]
    assert "name: mlclient" in (destination / "SKILL.md").read_text()
    template = destination / "assets/concurrent_eval.py"
    assert "async def evaluate" in template.read_text()
    assert (
        "docs.marklogic.com/12.0/REST"
        in (destination / "references/endpoints/v12.md").read_text()
    )
    output = tester.io.fetch_output()
    for path in destination.rglob("*"):
        if path.is_file():
            assert str(path) in output
    assert "Restart" in output
    registry = home / ".mlclient/ai-installations.json"
    assert json.loads(registry.read_text()) == [
        {"agent": agent, "root": str(work), "global": False},
    ]
    assert str(registry) in output


@pytest.mark.parametrize("agent", SKILLS)
@pytest.mark.parametrize("scope", ["--global", "-g"])
def test_global_skill_uses_user_directory(project, agent, scope):
    work, home = project
    command().execute(f"{agent} {scope}")
    relative = ".copilot/skills/mlclient" if agent == "copilot" else SKILLS[agent]
    assert (home / relative / "SKILL.md").exists()
    assert not any(work.iterdir())


def test_missing_agent_prompts():
    tester = command()
    tester.execute(inputs="1\n", interactive=True)
    output = tester.io.fetch_output() + tester.io.fetch_error()
    assert "Install for which agent" in output


@pytest.mark.parametrize("selector", ["", "unknown"])
def test_noninteractive_selector_validation(selector):
    with pytest.raises(WrongParametersError, match="Choose an agent"):
        command().execute(selector, interactive=False)


def test_identical_reinstall_does_not_rewrite_files(project):
    work, home = project
    command().execute("codex")
    skill = work / SKILLS["codex"] / "SKILL.md"
    registry = home / ".mlclient/ai-installations.json"
    modified = skill.stat().st_mtime_ns, registry.stat().st_mtime_ns
    tester = command()
    tester.execute("codex")
    assert (skill.stat().st_mtime_ns, registry.stat().st_mtime_ns) == modified
    bundled = sum(1 for path in skill.parent.rglob("*") if path.is_file())
    assert tester.io.fetch_output().splitlines() == [
        f"{bundled} files unchanged in {skill.parent}",
        "Restart the agent or start a new session to load MLClient.",
    ]


def test_conflict_preflight_preserves_every_file(project):
    work, _ = project
    target = work / SKILLS["codex"]
    conflict = target / "references/search.md"
    conflict.parent.mkdir(parents=True)
    conflict.write_text("custom content")
    with pytest.raises(WrongParametersError, match="--force"):
        command().execute("codex")
    assert conflict.read_text() == "custom content"
    assert not (target / "SKILL.md").exists()
    command().execute("codex --force")
    bundled = files("mlclient").joinpath("resources/skills/mlclient/references")
    assert conflict.read_text() == bundled.joinpath("search.md").read_text()


@pytest.mark.parametrize("force", ["--force", "-f"])
def test_force_preserves_unrelated_files_and_permissions(project, force):
    work, _ = project
    command().execute("cursor")
    target = work / SKILLS["cursor"]
    custom = target / "custom.txt"
    custom.write_text("keep")
    skill = target / "SKILL.md"
    skill.write_text("old")
    skill.chmod(0o640)
    command().execute(f"cursor {force}")
    assert custom.read_text() == "keep"
    assert stat.S_IMODE(skill.stat().st_mode) == 0o640


def test_symlink_destination_is_rejected(project):
    work, home = project
    target = work / ".agents"
    target.symlink_to(home, target_is_directory=True)
    with pytest.raises(WrongParametersError, match="symlink"):
        command().execute("codex --force")
    assert not any(home.iterdir())


def test_failed_atomic_replace_keeps_old_file(project, monkeypatch):
    work, _ = project
    target = work / SKILLS["codex"]
    target.mkdir(parents=True)
    skill = target / "SKILL.md"
    skill.write_text("old")

    def fail_replace(_self, _target):
        message = "cannot replace"
        raise OSError(message)

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(OSError, match="cannot replace"):
        command().execute("codex --force")
    assert skill.read_text() == "old"
    assert list(target.iterdir()) == [skill]


@pytest.mark.parametrize("scope", ["", "--global"])
def test_multiple_agents_install_once_and_record_each_target(project, scope):
    work, home = project
    command().execute(f"claude codex claude {scope}")
    root = home if scope else work
    for agent in ("claude", "codex"):
        assert (root / SKILLS[agent] / "SKILL.md").is_file()
    assert json.loads((home / ".mlclient/ai-installations.json").read_text()) == [
        {"agent": agent, "root": str(root), "global": bool(scope)}
        for agent in ("claude", "codex")
    ]


@pytest.mark.parametrize(
    ("agent", "directory"),
    [
        ("codex", ".agents/skills"),
        ("claude", ".claude"),
        ("cursor", ".cursor"),
        ("copilot", ".github/skills"),
    ],
)
def test_enter_selects_only_detected_agent(project, agent, directory):
    work, _ = project
    (work / directory).mkdir(parents=True)
    command().execute(inputs="\n", interactive=True)
    assert (work / SKILLS[agent] / "SKILL.md").is_file()
    assert all(
        not (work / path / "SKILL.md").exists()
        for other, path in SKILLS.items()
        if other != agent
    )


@pytest.mark.parametrize("directories", [[], [".claude", ".cursor"], [".github"]])
def test_ambiguous_or_missing_detection_keeps_codex_default(project, directories):
    work, _ = project
    for directory in directories:
        (work / directory).mkdir()
    command().execute(inputs="\n", interactive=True)
    assert (work / SKILLS["codex"] / "SKILL.md").is_file()


def test_global_prompt_detects_user_directory(project):
    work, home = project
    (work / ".claude").mkdir()
    (home / ".copilot/skills").mkdir(parents=True)
    command().execute("--global", inputs="\n", interactive=True)
    assert (home / ".copilot/skills/mlclient/SKILL.md").is_file()
    assert not (work / SKILLS["claude"] / "SKILL.md").exists()


def test_interactive_choice_can_override_detected_default(project):
    work, _ = project
    (work / ".claude").mkdir()
    command().execute(inputs="0\n", interactive=True)
    assert (work / SKILLS["codex"] / "SKILL.md").is_file()
    assert not (work / SKILLS["claude"] / "SKILL.md").exists()


def test_multiple_agent_validation_precedes_all_writes(project):
    work, home = project
    expected = "Choose an agent: codex, claude, cursor, copilot."
    with pytest.raises(WrongParametersError, match="Choose an agent") as error:
        command().execute("codex unknown")
    assert str(error.value) == expected
    assert not any(work.iterdir())
    assert not any(home.iterdir())


def test_multiple_agent_conflict_preflight_preserves_all_targets(project):
    work, home = project
    conflict = work / SKILLS["claude"] / "SKILL.md"
    conflict.parent.mkdir(parents=True)
    conflict.write_text("custom")
    expected = f"Existing MLClient content in {conflict}; use --force to replace."
    with pytest.raises(WrongParametersError, match="--force") as error:
        command().execute("codex claude")
    assert str(error.value) == expected
    assert conflict.read_text() == "custom"
    assert not (work / ".agents").exists()
    assert not any(home.iterdir())


def test_force_removes_files_dropped_from_the_bundle(project):
    work, _ = project
    command().execute("claude")
    target = work / SKILLS["claude"]
    dropped = target / "references/retired/old.md"
    dropped.parent.mkdir()
    dropped.write_text("retired guidance")
    manifest = target / ".mlclient-files"
    manifest.write_text(manifest.read_text() + "references/retired/old.md\n")
    custom = target / "notes.md"
    custom.write_text("keep")
    tester = command()
    tester.execute("claude --force")
    assert not dropped.parent.exists()
    assert custom.read_text() == "keep"
    assert f"Remove {dropped}" in tester.io.fetch_output().splitlines()
    assert "references/retired/old.md" not in manifest.read_text()


def test_dropped_file_without_force_is_a_conflict(project):
    work, _ = project
    command().execute("claude")
    target = work / SKILLS["claude"]
    dropped = target / "references/old.md"
    dropped.write_text("retired guidance")
    manifest = target / ".mlclient-files"
    manifest.write_text(manifest.read_text() + "references/old.md\n")
    expected = f"Existing MLClient content in {dropped}; use --force to replace."
    with pytest.raises(WrongParametersError, match="--force") as error:
        command().execute("claude")
    assert str(error.value) == expected
    assert dropped.read_text() == "retired guidance"


def test_manifest_lists_every_bundled_file(project):
    work, _ = project
    command().execute("codex")
    target = work / SKILLS["codex"]
    installed = sorted(
        path.relative_to(target).as_posix()
        for path in target.rglob("*")
        if path.is_file() and path.name != ".mlclient-files"
    )
    assert (target / ".mlclient-files").read_text().splitlines() == installed


def test_new_files_follow_the_umask(project):
    work, home = project
    previous = os.umask(0o022)
    try:
        command().execute("claude")
    finally:
        os.umask(previous)
    skill = work / SKILLS["claude"] / "SKILL.md"
    registry = home / ".mlclient/ai-installations.json"
    assert stat.S_IMODE(skill.stat().st_mode) == 0o644
    assert stat.S_IMODE(registry.stat().st_mode) == 0o644


def test_symlinked_home_is_accepted(project, monkeypatch, tmp_path):
    _, home = project
    linked = tmp_path / "linked-home"
    linked.symlink_to(home, target_is_directory=True)
    monkeypatch.setattr(Path, "home", lambda: linked)
    command().execute("claude --global")
    assert (home / SKILLS["claude"] / "SKILL.md").is_file()


@pytest.mark.parametrize(
    ("scope", "directories", "agent"),
    [
        ("", [".claude", ".agents"], "codex"),
        ("--global", [".claude", ".agents"], "codex"),
        ("--global", [".copilot"], "copilot"),
    ],
)
def test_agent_directory_marks_detected_agent(project, scope, directories, agent):
    work, home = project
    root = home if scope else work
    for directory in directories:
        (root / directory).mkdir()
    command().execute(scope, inputs="\n", interactive=True)
    relative = ".copilot/skills/mlclient" if agent == "copilot" else SKILLS[agent]
    assert (root / relative / "SKILL.md").is_file()


@pytest.mark.parametrize("entry", ["../../outside.md", "/tmp/outside.md"])
def test_manifest_entries_outside_the_skill_are_never_removed(project, entry):
    work, _ = project
    command().execute("claude")
    target = work / SKILLS["claude"]
    outside = work / "outside.md"
    outside.write_text("project file")
    manifest = target / ".mlclient-files"
    absolute = entry.startswith("/")
    listed = str(outside) if absolute else entry
    manifest.write_text(manifest.read_text() + listed + "\n")
    command().execute("claude --force")
    assert outside.read_text() == "project file"


def test_python_bytecode_next_to_bundled_templates_is_not_installed(
    project,
    monkeypatch,
    tmp_path,
):
    work, _ = project
    package = tmp_path / "package"
    skill = package / "resources/skills/mlclient"
    (skill / "assets/__pycache__").mkdir(parents=True)
    (skill / "SKILL.md").write_text("name: mlclient\n")
    (skill / "assets/template.py").write_text("VALUE = 1\n")
    (skill / "assets/__pycache__/template.cpython-310.pyc").write_bytes(b"\0")
    monkeypatch.setattr(install_skill, "files", lambda _: package)
    command().execute("claude")
    target = work / SKILLS["claude"]
    installed = sorted(
        path.relative_to(target).as_posix()
        for path in target.rglob("*")
        if path.is_file()
    )
    assert installed == [".mlclient-files", "SKILL.md", "assets/template.py"]
