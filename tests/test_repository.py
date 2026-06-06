from pathlib import Path

from app.database import get_connection, init_db
from app.monitor import run_monitor
from app.reporting import build_markdown_report
from app.repository import get_report, get_run, list_runs, save_run
from app.schemas import MonitorRequest, MonitorTarget


def test_save_and_read_run(tmp_path: Path) -> None:
    db_path = tmp_path / "monitor.db"
    init_db(db_path)
    request = MonitorRequest(
        name="local dns",
        targets=[MonitorTarget(host="localhost", check_type="dns")],
    )
    run = run_monitor(request)
    markdown = build_markdown_report(run)

    with get_connection(db_path) as connection:
        save_run(connection, run, markdown)
        runs = list_runs(connection)
        stored = get_run(connection, run.id)
        report = get_report(connection, run.id)

    assert len(runs) == 1
    assert stored.name == "local dns"
    assert stored.summary.total == 1
    assert report.startswith("# Network monitor report")
