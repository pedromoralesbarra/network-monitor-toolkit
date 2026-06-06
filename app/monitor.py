import socket
import time
from datetime import UTC, datetime
from ipaddress import ip_address
from uuid import uuid4

import httpx

from app.schemas import CheckResult, MonitorRequest, MonitorRun, MonitorSummary, MonitorTarget


def run_monitor(request: MonitorRequest) -> MonitorRun:
    results = [_check_target(target, request.timeout_seconds) for target in request.targets]
    summary = _build_summary(results)

    return MonitorRun(
        id=uuid4().hex[:12],
        name=request.name,
        created_at=datetime.now(UTC),
        timeout_seconds=request.timeout_seconds,
        summary=summary,
        results=results,
    )


def _check_target(target: MonitorTarget, timeout_seconds: float) -> CheckResult:
    if target.check_type == "dns":
        return _check_dns(target, timeout_seconds)
    if target.check_type == "tcp":
        return _check_tcp(target, timeout_seconds)

    return _check_http(target, timeout_seconds)


def _base_result(
    target: MonitorTarget,
    status: str,
    started_at: float,
    http_status: int | None = None,
    error: str | None = None,
    metadata: dict[str, object] | None = None,
) -> CheckResult:
    latency_ms = round((time.perf_counter() - started_at) * 1000, 2)

    return CheckResult(
        target=target,
        status=status,
        checked_at=datetime.now(UTC),
        latency_ms=latency_ms,
        http_status=http_status,
        error=error,
        metadata=metadata or {},
    )


def _check_dns(target: MonitorTarget, timeout_seconds: float) -> CheckResult:
    started_at = time.perf_counter()

    try:
        try:
            ip_address(target.host)
            return _base_result(
                target,
                "ok",
                started_at,
                metadata={"resolved_addresses": [target.host], "source": "ip_address"},
            )
        except ValueError:
            pass

        previous_timeout = socket.getdefaulttimeout()
        socket.setdefaulttimeout(timeout_seconds)
        try:
            records = socket.getaddrinfo(target.host, None)
        finally:
            socket.setdefaulttimeout(previous_timeout)

        addresses = sorted({record[4][0] for record in records})[:5]
        return _base_result(
            target,
            "ok",
            started_at,
            metadata={"resolved_addresses": addresses},
        )
    except Exception as error:
        return _base_result(target, "down", started_at, error=_safe_error(error))


def _check_tcp(target: MonitorTarget, timeout_seconds: float) -> CheckResult:
    started_at = time.perf_counter()

    try:
        if target.port is None:
            raise ValueError("tcp checks require a port")

        with socket.create_connection((target.host, target.port), timeout=timeout_seconds):
            return _base_result(
                target,
                "ok",
                started_at,
                metadata={"port": target.port},
            )
    except Exception as error:
        return _base_result(target, "down", started_at, error=_safe_error(error))


def _check_http(target: MonitorTarget, timeout_seconds: float) -> CheckResult:
    started_at = time.perf_counter()
    port = f":{target.port}" if target.port else ""
    url = f"{target.scheme}://{target.host}{port}{target.path}"

    try:
        with httpx.Client(timeout=timeout_seconds, follow_redirects=True) as client:
            response = client.get(url)

        status = _status_from_http_code(response.status_code)
        return _base_result(
            target,
            status,
            started_at,
            http_status=response.status_code,
            metadata={"url": url, "final_url": str(response.url)},
        )
    except Exception as error:
        return _base_result(
            target,
            "down",
            started_at,
            error=_safe_error(error),
            metadata={"url": url},
        )


def _status_from_http_code(status_code: int) -> str:
    if 200 <= status_code <= 399:
        return "ok"
    if 400 <= status_code <= 499:
        return "warning"

    return "down"


def _build_summary(results: list[CheckResult]) -> MonitorSummary:
    counts = {"ok": 0, "warning": 0, "down": 0, "error": 0}

    for result in results:
        counts[result.status] += 1

    return MonitorSummary(total=len(results), **counts)


def _safe_error(error: Exception) -> str:
    message = str(error).replace("\n", " ").replace("\r", " ").strip()
    if len(message) > 160:
        message = f"{message[:157]}..."

    return f"{type(error).__name__}: {message}" if message else type(error).__name__
