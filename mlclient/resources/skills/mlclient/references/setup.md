# Set up MLClient

Goal: a working `ml` invocation plus connection environments. Reuse an existing
installation, name the invocation you use (`ml`, `poetry run ml`, or a virtualenv
executable) and use it consistently. Discovery, inheritance and secrets:
[configuration](configuration.md).

## Install or select the package

```sh
pipx install mlclient            # user-wide CLI, isolated environment

python -m venv .venv             # or: a project virtualenv
.venv/bin/python -m pip install mlclient
.venv/bin/ml --help

poetry add mlclient              # or: an existing Poetry project
poetry run ml --help
```

Pick one route (Windows virtualenv paths use `Scripts`). First check Python
(3.10+), the project's dependency manager and any existing `ml` with its version;
do not replace an existing installation without saying what changes.

Unreleased code or local modifications (choose the branch or revision; `main` may
lack an unmerged feature):

```sh
git clone https://github.com/monasticus/mlclient.git
pipx install ./mlclient
# live source edits: pipx install --editable ./mlclient
# or in a virtualenv: python -m pip install --editable /path/to/mlclient
```

- A regular source install needs reinstalling after edits; an editable install
  needs it only when metadata, dependencies or entry points change.
- `ml self update` upgrades only a release installed from a package index. It
  refuses editable, local-directory, archive and VCS installs (update the
  checkout or reinstall from that source) and MLClient as a Poetry or uv project
  dependency (`poetry update mlclient`, or `uv lock --upgrade-package mlclient`
  and `uv sync`). Refresh skills afterwards with `ml install skill AGENT --force`.
- A released version may lack newer commands, including the skill installer.
  Run `ml --help` and say so before proposing a source build.
- Installing the package does not refresh an agent's copied skill; see
  [ai-integration](ai-integration.md).

## Discover configuration and plan

1. Locate the project root, the nearest `.mlclient` directory and `~/.mlclient`;
   list existing environment names with masked output.
2. Look for `gradle.properties` and `gradle-*.properties` in the project or
   subproject and confirm they hold ml-gradle connections.
3. Check whether code relies on personal home environments
   ([project reproducibility check](configuration.md#project-code-that-depends-on-personal-environments)).
4. Show the discovered profiles and existing environments, and propose importing
   the applicable ones. Before writing, let the user choose project (default) or
   home scope once, and show the exact directory and filenames, collisions
   included.

From the Gradle project directory:

```sh
ml env init --from-gradle=dev
ml env init --from-gradle=qa
ml env init local --from-gradle=./gradle.properties
```

- A profile selector merges `gradle-NAME.properties` over `gradle.properties` and
  names the environment. A file path reads that file alone, so name the
  environment yourself and pass the base file; do not import overlays by filename
  (the base settings would be lost).
- Add `--global` to every command for home scope. Use `--force` only for a
  collision the user agreed to replace.

Without suitable Gradle properties, use an existing YAML file or one of:

```sh
ml env init
ml env init local
ml env init local --from-host=localhost:8002 --interactive
```

Confirm the real host, auth and connections with the user; a localhost default
does not prove a server is running. For HTTPS discovery, review the generated
`ssl.verify: false` and configure a trusted CA.

## Validate and finish

```sh
ml env show -e NAME --defaults
ml health -e NAME
ml version -e NAME
```

Report unreachable targets and missing credentials as unfinished setup; do not
provision a server or deploy code. Tell the user which `.mlclient` directory
commands will discover: a nearer project directory shadows home entirely, even
for environments it lacks (include that in the write plan), and home is used only
when no ancestor has one. To use the home YAML regardless of cwd, load it
explicitly in Python.

Finish with the created or reused files, the working invocation and the verified
targets. If setup was entered from [demo](demo.md), return there.
