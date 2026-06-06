import argparse
import json
from pathlib import Path

from pydantic import ValidationError

from app.database import get_connection, init_db
from app.monitor import run_monitor
from app.reporting import build_markdown_report, save_report
from app.repository import get_report, get_run, list_runs, save_run
from app.schemas import MonitorRequest, MonitorTarget


def main() -> None:
    parser = argparse.ArgumentParser(description="Monitorea DNS, puertos TCP y HTTP.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser("check", help="Ejecuta un monitoreo.")
    check_parser.add_argument("--target", action="append", required=True, help="IP o dominio.")
    check_parser.add_argument("--type", choices=["dns", "tcp", "http"], default="tcp")
    check_parser.add_argument("--port", type=int, help="Puerto TCP u HTTP opcional.")
    check_parser.add_argument("--scheme", choices=["http", "https"], default="https")
    check_parser.add_argument("--path", default="/", help="Ruta HTTP. Debe comenzar con /.")
    check_parser.add_argument("--timeout", type=float, default=3.0, help="Timeout en segundos.")
    check_parser.add_argument("--name", help="Nombre del monitoreo.")
    check_parser.add_argument("--json", action="store_true", help="Imprime salida JSON.")

    list_parser = subparsers.add_parser("list", help="Lista monitoreos guardados.")
    list_parser.add_argument("--json", action="store_true", help="Imprime salida JSON.")

    report_parser = subparsers.add_parser("report", help="Imprime un reporte Markdown.")
    report_parser.add_argument("run_id", help="ID del monitoreo.")

    args = parser.parse_args()
    init_db()

    if args.command == "check":
        _run_check(args)
    elif args.command == "list":
        _list_runs(args)
    elif args.command == "report":
        _print_report(args.run_id)


def _run_check(args: argparse.Namespace) -> None:
    try:
        targets = [
            MonitorTarget(
                host=target,
                check_type=args.type,
                port=args.port,
                scheme=args.scheme,
                path=args.path,
            )
            for target in args.target
        ]
        request = MonitorRequest(
            name=args.name,
            targets=targets,
            timeout_seconds=args.timeout,
        )
    except ValidationError as error:
        raise SystemExit(f"Entrada invalida: {error}") from error

    run = run_monitor(request)
    markdown = build_markdown_report(run)
    report_path = save_report(run, markdown)
    run = run.model_copy(update={"report_path": report_path})

    with get_connection() as connection:
        save_run(connection, run, markdown)

    if args.json:
        print(run.model_dump_json(indent=2))
        return

    _print_run_summary(run.id, run.name, run.summary, Path(report_path))
    for result in run.results:
        target = result.target
        label = f"{target.host}:{target.port}" if target.port else target.host
        print(f"- {result.status:<7} {target.check_type:<4} {label:<28} {result.latency_ms:>8} ms")


def _list_runs(args: argparse.Namespace) -> None:
    with get_connection() as connection:
        runs = list_runs(connection)

    if args.json:
        print(json.dumps([run.model_dump(mode="json") for run in runs], indent=2))
        return

    if not runs:
        print("No hay monitoreos guardados.")
        return

    for run in runs:
        name = run.name or "-"
        print(
            f"{run.id} | {run.created_at:%Y-%m-%d %H:%M} | "
            f"{name} | ok={run.ok} warning={run.warning} down={run.down} error={run.error}"
        )


def _print_report(run_id: str) -> None:
    with get_connection() as connection:
        get_run(connection, run_id)
        print(get_report(connection, run_id))


def _print_run_summary(run_id, name, summary, report_path: Path) -> None:
    print(f"Monitoreo creado: {run_id}")
    print(f"Nombre: {name or '-'}")
    print(
        "Resumen: "
        f"total={summary.total}, ok={summary.ok}, warning={summary.warning}, "
        f"down={summary.down}, error={summary.error}"
    )
    print(f"Reporte: {report_path}")


if __name__ == "__main__":
    main()
