"""Command names and import paths for the CLI command loader."""

COMMANDS: dict[str, str] = {
    "self update": "mlclient.cli.commands.self_update.SelfUpdateCommand",
    "install skill": "mlclient.cli.commands.install_skill.InstallSkillCommand",
    "logs": "mlclient.cli.commands.logs.LogsCommand",
    "eval": "mlclient.cli.commands.eval.EvalCommand",
    "invoke": "mlclient.cli.commands.invoke.InvokeCommand",
    "http": "mlclient.cli.commands.http.HttpCommand",
    "sample": "mlclient.cli.commands.sample.SampleCommand",
    "env init": "mlclient.cli.commands.env_init.EnvInitCommand",
    "env list": "mlclient.cli.commands.env_list.EnvListCommand",
    "env show": "mlclient.cli.commands.env_show.EnvShowCommand",
    "env edit": "mlclient.cli.commands.env_edit.EnvEditCommand",
    "env copy": "mlclient.cli.commands.env_copy.EnvCopyCommand",
    "env remove": "mlclient.cli.commands.env_remove.EnvRemoveCommand",
    "env compare": "mlclient.cli.commands.env_compare.EnvCompareCommand",
    "health": "mlclient.cli.commands.health.HealthCommand",
    "log-level": "mlclient.cli.commands.log_level.LogLevelCommand",
    "trace-events": "mlclient.cli.commands.trace_events.TraceEventsCommand",
    "url": "mlclient.cli.commands.url.UrlCommand",
    "version": "mlclient.cli.commands.version.VersionCommand",
}
