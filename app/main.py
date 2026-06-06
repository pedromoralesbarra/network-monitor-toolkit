from contextlib import asynccontextmanager
from sqlite3 import Connection

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import PlainTextResponse

from app.database import get_db, init_db
from app.monitor import run_monitor
from app.reporting import build_markdown_report, save_report
from app.repository import RunNotFoundError, get_report, get_run, list_runs, save_run
from app.schemas import CheckType, MonitorRequest, MonitorRun, ReportResponse, StoredRun
from app.security import require_api_key
from app.web import render_web_app


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Network Monitor Toolkit",
    description="API para monitorear DNS, puertos TCP y estado HTTP/HTTPS.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["health"])
def root() -> dict[str, str]:
    return {
        "message": "Network Monitor Toolkit funcionando",
        "app": "/app",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/app", include_in_schema=False)
def web_app():
    return render_web_app()


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/target-types", response_model=list[CheckType], tags=["monitor"])
def target_types() -> list[str]:
    return ["dns", "tcp", "http"]


@app.post(
    "/checks",
    response_model=MonitorRun,
    status_code=status.HTTP_201_CREATED,
    tags=["monitor"],
    dependencies=[Depends(require_api_key)],
)
def create_check(
    request: MonitorRequest,
    db: Connection = Depends(get_db),
) -> MonitorRun:
    run = run_monitor(request)
    markdown = build_markdown_report(run)
    report_path = save_report(run, markdown)
    run = run.model_copy(update={"report_path": report_path})
    save_run(db, run, markdown)
    return run


@app.get(
    "/runs",
    response_model=list[StoredRun],
    tags=["runs"],
    dependencies=[Depends(require_api_key)],
)
def read_runs(db: Connection = Depends(get_db)) -> list[StoredRun]:
    return list_runs(db)


@app.get(
    "/runs/{run_id}",
    response_model=MonitorRun,
    tags=["runs"],
    dependencies=[Depends(require_api_key)],
)
def read_run(run_id: str, db: Connection = Depends(get_db)) -> MonitorRun:
    try:
        return get_run(db, run_id)
    except RunNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Monitoreo no encontrado.",
        ) from error


@app.get(
    "/runs/{run_id}/report",
    response_model=ReportResponse,
    tags=["runs"],
    dependencies=[Depends(require_api_key)],
)
def read_report(run_id: str, db: Connection = Depends(get_db)) -> ReportResponse:
    try:
        markdown = get_report(db, run_id)
    except RunNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Monitoreo no encontrado.",
        ) from error

    return ReportResponse(run_id=run_id, markdown=markdown)


@app.get(
    "/runs/{run_id}/report.md",
    response_class=PlainTextResponse,
    tags=["runs"],
    dependencies=[Depends(require_api_key)],
)
def read_report_markdown(run_id: str, db: Connection = Depends(get_db)) -> str:
    try:
        return get_report(db, run_id)
    except RunNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Monitoreo no encontrado.",
        ) from error
