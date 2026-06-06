import json
import sqlite3
from datetime import datetime

from app.schemas import CheckResult, MonitorRun, MonitorSummary, MonitorTarget, StoredRun


class RunNotFoundError(Exception):
    pass


def save_run(connection: sqlite3.Connection, run: MonitorRun, report_markdown: str) -> None:
    connection.execute(
        """
        INSERT INTO monitor_runs (
            id, name, created_at, timeout_seconds, total, ok, warning, down,
            error, report_markdown, report_path
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            run.id,
            run.name,
            run.created_at.isoformat(),
            run.timeout_seconds,
            run.summary.total,
            run.summary.ok,
            run.summary.warning,
            run.summary.down,
            run.summary.error,
            report_markdown,
            run.report_path,
        ),
    )

    for result in run.results:
        connection.execute(
            """
            INSERT INTO check_results (
                run_id, host, check_type, port, scheme, path, status, checked_at,
                latency_ms, http_status, error, metadata_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run.id,
                result.target.host,
                result.target.check_type,
                result.target.port,
                result.target.scheme,
                result.target.path,
                result.status,
                result.checked_at.isoformat(),
                result.latency_ms,
                result.http_status,
                result.error,
                json.dumps(result.metadata, ensure_ascii=False),
            ),
        )

    connection.commit()


def list_runs(connection: sqlite3.Connection) -> list[StoredRun]:
    rows = connection.execute(
        """
        SELECT id, name, created_at, total, ok, warning, down, error, report_path
        FROM monitor_runs
        ORDER BY created_at DESC
        """
    ).fetchall()

    return [_stored_run_from_row(row) for row in rows]


def get_run(connection: sqlite3.Connection, run_id: str) -> MonitorRun:
    row = connection.execute(
        "SELECT * FROM monitor_runs WHERE id = ?",
        (run_id,),
    ).fetchone()

    if row is None:
        raise RunNotFoundError

    result_rows = connection.execute(
        """
        SELECT *
        FROM check_results
        WHERE run_id = ?
        ORDER BY id ASC
        """,
        (run_id,),
    ).fetchall()

    return MonitorRun(
        id=row["id"],
        name=row["name"],
        created_at=datetime.fromisoformat(row["created_at"]),
        timeout_seconds=row["timeout_seconds"],
        summary=MonitorSummary(
            total=row["total"],
            ok=row["ok"],
            warning=row["warning"],
            down=row["down"],
            error=row["error"],
        ),
        results=[_result_from_row(result_row) for result_row in result_rows],
        report_path=row["report_path"],
    )


def get_report(connection: sqlite3.Connection, run_id: str) -> str:
    row = connection.execute(
        "SELECT report_markdown FROM monitor_runs WHERE id = ?",
        (run_id,),
    ).fetchone()

    if row is None:
        raise RunNotFoundError

    return str(row["report_markdown"])


def _stored_run_from_row(row: sqlite3.Row) -> StoredRun:
    return StoredRun(
        id=row["id"],
        name=row["name"],
        created_at=datetime.fromisoformat(row["created_at"]),
        total=row["total"],
        ok=row["ok"],
        warning=row["warning"],
        down=row["down"],
        error=row["error"],
        report_path=row["report_path"],
    )


def _result_from_row(row: sqlite3.Row) -> CheckResult:
    target = MonitorTarget(
        host=row["host"],
        check_type=row["check_type"],
        port=row["port"],
        scheme=row["scheme"],
        path=row["path"],
    )

    return CheckResult(
        target=target,
        status=row["status"],
        checked_at=datetime.fromisoformat(row["checked_at"]),
        latency_ms=row["latency_ms"],
        http_status=row["http_status"],
        error=row["error"],
        metadata=json.loads(row["metadata_json"]),
    )
