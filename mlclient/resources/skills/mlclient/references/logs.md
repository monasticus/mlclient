# Investigate logs across a cluster

## CLI

```sh
ml logs -e dev --all-hosts --from '2026-10-05T10:00:00' --to '2026-10-05T10:05:00'
ml logs -e dev --all-hosts --from '2026-10-05T10:00:00' --regex 'XDMP-|SVC-'
ml logs -e dev --all-hosts -s content --from '2026-10-05T10:00:00'
ml logs -e dev -H host-1 --list
ml logs -e dev -H host-1 -s content -l access
ml logs -e dev -H host-1 -s content -l request
ml logs -e dev -s TaskServer --from '2026-10-05T10:00:00'
```

- Start with a small time window across all hosts, then narrow by host, App
  Server and regex. A regex hides the warnings around a failure: keep an
  unfiltered interval around each match.
- `-s` takes an environment App Server identifier or a port. Without it the
  command reads `ErrorLog.txt`; `-s 0` or `TaskServer` reads the Task Server logs.
- `--all-hosts` discovers the hosts through Manage, reads them concurrently and
  merges error events chronologically with host labels. It works with Manage-only
  environments and cannot be combined with `--host`, `--list` or a non-error
  `-l`. It is a snapshot, not a tail.
- If some hosts fail to read, the logs that were read are still printed, stderr
  names the failed hosts and the command exits with status 1. A failure to
  discover the hosts is fatal. An empty result without failures exits with 0.
- Every mode uses the Manage connection, including the download links printed by
  `--list`; `-s` only selects whose logs are read.
- `--from`, `--to` and `--regex` filter error logs only. Access and request
  records come back as plain text lines.
- Time filters are reduced to `YYYY-MM-DDTHH:MM:SS`: offsets (`Z`, `+02:00`) and
  fractions are dropped. Pass the server's wall-clock time, which can differ
  from the local zone: `meta.current-time` of any Manage JSON response gives it.

## Python: structured reports

```python
from mlclient import MLClientManager
from mlclient.services.diagnostics import AsyncLogsService

async def incident(host, start, end):
    async with MLClientManager('dev').get_async_client('manage') as ml:
        service = AsyncLogsService(ml.manage)
        files = await service.list(host=host)
        entries = await service.get(
            host=host, start_time=start, end_time=end, timeout=30,
        )
        return files, [{**event, 'host': host} for event in entries]
```

- `await service.get()` returns a normal iterator: use `for`, not `async for`.
  Error events have `timestamp`, `level` (lowercase: `error`, `warning`, `info`,
  ...) and `message`; other events have only `message`.
- `list()` returns a dict with the `source`, `parsed` and `grouped` views of the
  available files.
- Sync `LogsService` has the same signatures without `await`.

## Several hosts in Python

List the hosts with `await ml.manage.hosts.get_list(data_format='json')` and read
`host-default-list.list-items.list-item[*].nameref`. Reuse one async client and
fetch bounded batches through the worker pool in
[concurrent_eval.py](../assets/concurrent_eval.py); for a short set use
`asyncio.gather(..., return_exceptions=True)` and re-raise afterwards. See the
"Async" section of [CLI and Python execution](python-cli.md). Tag each event with
its host. A deliberately partial report states which hosts and files it misses.

## Rotated files

`get()` and the CLI read only the current file. To read a rotation, list the
files and fetch the one that covers the incident explicitly:

```python
response = await ml.manage.logs.get(
    filename='ErrorLog_1.txt', host='host-1', data_format='json',
    start_time=start, end_time=end,
)
response.raise_for_status()
payload = response.json()
```

- Use the filename returned by `list()`. The rotation number does not tell the
  date of its contents and hosts rotate at different times.
- The response shape of rotated files is not the same as for current files; see
  `/manage/v2/logs` in the [endpoints](endpoints.md) documentation links.

## Temporary diagnostics

`ml log-level` and `ml trace-events` (services `LogLevelService` and
`TraceEventsService`, sync only) show the current setting when called without a
value. Read it first, change only what you need, and restore the original value.
Trace events can change the workload's behaviour.

```sh
ml log-level -e dev
ml trace-events -e dev -E 'Some Event'
```

`mlclient.logging.MLLogHandler` (`setup_ml_logger`) forwards Python log records to
MarkLogic; it does not read server logs.
