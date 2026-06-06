from datetime import UTC, datetime
from pathlib import Path
from re import sub

from app.schemas import MonitorRun


REPORTS_DIR = Path("reports")


def build_markdown_report(run: MonitorRun) -> str:
    name = run.name or "network monitor run"
    lines = [
        f"# Network monitor report: {name}",
        "",
        f"- Run ID: {run.id}",
        f"- Created at: {run.created_at.strftime('%Y-%m-%d %H:%M UTC')}",
        f"- Timeout: {run.timeout_seconds} seconds",
        f"- Targets: {run.summary.total}",
        f"- OK: {run.summary.ok}",
        f"- Warning: {run.summary.warning}",
        f"- Down: {run.summary.down}",
        f"- Error: {run.summary.error}",
        "",
        "## Results",
        "",
        "| Status | Type | Target | Latency | HTTP | Notes |",
        "| --- | --- | --- | ---: | ---: | --- |",
    ]

    for result in run.results:
        target = _target_label(result)
        http_status = str(result.http_status) if result.http_status is not None else "-"
        notes = result.error or _metadata_note(result.metadata)
        lines.append(
            "| "
            f"{result.status} | "
            f"{result.target.check_type} | "
            f"{target} | "
            f"{result.latency_ms} ms | "
            f"{http_status} | "
            f"{_escape_table(notes)} |"
        )

    lines.extend(
        [
            "",
            "## Security notes",
            "",
            "- Checks use Python networking libraries, not shell commands.",
            "- Results are stored in SQLite with parameterized queries.",
            "- Generated reports are written only under the `reports/` directory.",
        ]
    )

    return "\n".join(lines)


def save_report(run: MonitorRun, markdown: str) -> str:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    slug = _safe_slug(run.name or run.id)
    filename = f"{datetime.now(UTC).strftime('%Y%m%d-%H%M%S')}-{run.id}-{slug}.md"
    path = REPORTS_DIR / filename
    path.write_text(markdown, encoding="utf-8")
    return str(path)


def _target_label(run_result) -> str:
    target = run_result.target

    if target.check_type == "tcp":
        return f"{target.host}:{target.port}"
    if target.check_type == "http":
        port = f":{target.port}" if target.port else ""
        return f"{target.scheme}://{target.host}{port}{target.path}"

    return target.host


def _metadata_note(metadata: dict[str, object]) -> str:
    if "resolved_addresses" in metadata:
        values = metadata["resolved_addresses"]
        if isinstance(values, list):
            return ", ".join(str(value) for value in values)

    if "final_url" in metadata:
        return str(metadata["final_url"])

    return "-"


def _safe_slug(value: str) -> str:
    slug = sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug[:60] or "monitor"


def _escape_table(value: str) -> str:
    return value.replace("|", "/").replace("\n", " ").replace("\r", " ")
