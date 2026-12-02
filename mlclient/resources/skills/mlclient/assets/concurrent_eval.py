"""Evaluate one query across databases with bounded async HTTP concurrency."""

from __future__ import annotations

import asyncio
from collections.abc import Coroutine, Iterable
from typing import Any

from mlclient import MLClientManager
from mlclient.models import ParsedValue


async def evaluate(
    environment: str,
    connection: str,
    databases: Iterable[str],
    query_file: str,
    *,
    concurrency: int = 8,
) -> dict[str, ParsedValue]:
    """Run independent evaluations with at most `concurrency` in flight.

    A fixed pool of workers takes the next database as soon as one finishes,
    so a slow database delays only its own worker.

    Parameters
    ----------
    environment, connection : str
        Configured environment and REST connection identifiers.
    databases : iterable of str
        Databases in which to run the query; a repeated name runs once.
    query_file : str
        Local query-only .xqy/.sjs file evaluated independently in each database.
    concurrency : int, default 8
        Maximum simultaneous evaluations and pooled connections.

    Returns
    -------
    dict
        Results by database, in input order.

    Raises
    ------
    ValueError
        If concurrency is not positive.
    Exception
        If an evaluation fails, after every other evaluation has been cancelled.
    """
    if concurrency < 1:
        message = "concurrency must be positive"
        raise ValueError(message)
    ordered = list(dict.fromkeys(databases))
    pending = iter(ordered)
    results: dict[str, ParsedValue] = {}
    manager = await asyncio.to_thread(MLClientManager, environment)
    async with manager.get_async_client(connection, limits=concurrency) as ml:

        async def work() -> None:
            # Workers share one iterator; next() never awaits, so each
            # database is taken by exactly one worker.
            for database in pending:
                results[database] = await ml.eval.file(query_file, database=database)

        await run_all([work() for _ in range(concurrency)])
    return {database: results[database] for database in ordered}


async def run_all(coroutines: list[Coroutine[Any, Any, None]]) -> None:
    """Await coroutines together; on the first failure cancel and await the rest.

    Python 3.11+ can use ``asyncio.TaskGroup`` instead.

    Parameters
    ----------
    coroutines : list of coroutine
        Independent units of work.

    Raises
    ------
    Exception
        The first failure, once no other task is still running.
    """
    tasks = [asyncio.create_task(coroutine) for coroutine in coroutines]
    try:
        await asyncio.gather(*tasks)
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
