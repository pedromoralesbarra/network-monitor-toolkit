from datetime import datetime
from ipaddress import ip_address
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


CheckType = Literal["dns", "tcp", "http"]
CheckStatus = Literal["ok", "warning", "down", "error"]
Scheme = Literal["http", "https"]


def _is_valid_host(value: str) -> bool:
    try:
        ip_address(value)
        return True
    except ValueError:
        pass

    if value == "localhost":
        return True

    labels = value.split(".")
    if not labels or any(not label for label in labels):
        return False

    for label in labels:
        if len(label) > 63:
            return False
        if label.startswith("-") or label.endswith("-"):
            return False
        if not all(char.isalnum() or char == "-" for char in label):
            return False

    return True


class MonitorTarget(BaseModel):
    host: str = Field(min_length=1, max_length=253, examples=["example.com"])
    check_type: CheckType = Field(default="tcp", examples=["tcp"])
    port: int | None = Field(default=None, ge=1, le=65535, examples=[443])
    scheme: Scheme = Field(default="https", examples=["https"])
    path: str = Field(default="/", min_length=1, max_length=120, examples=["/"])

    @field_validator("host")
    @classmethod
    def validate_host(cls, value: str) -> str:
        host = value.strip().lower()

        if not host:
            raise ValueError("host is required")
        if "://" in host or "/" in host or "\\" in host or "@" in host:
            raise ValueError("host must not include protocol, paths, or credentials")
        if ":" in host:
            raise ValueError("host must not include a port; use the port field")
        if any(char.isspace() for char in host):
            raise ValueError("host must not contain whitespace")
        if not _is_valid_host(host):
            raise ValueError("host must be a valid IPv4 address or domain")

        return host

    @field_validator("path")
    @classmethod
    def validate_path(cls, value: str) -> str:
        path = value.strip()

        if not path.startswith("/"):
            raise ValueError("path must start with /")
        if "\\" in path or "\x00" in path or any(char.isspace() for char in path):
            raise ValueError("path contains invalid characters")

        return path

    @model_validator(mode="after")
    def validate_target(self) -> "MonitorTarget":
        if self.check_type == "tcp" and self.port is None:
            raise ValueError("tcp checks require a port")

        return self


class MonitorRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    targets: list[MonitorTarget] = Field(min_length=1, max_length=50)
    timeout_seconds: float = Field(default=3.0, ge=0.2, le=15.0)


class MonitorSummary(BaseModel):
    total: int
    ok: int
    warning: int
    down: int
    error: int


class CheckResult(BaseModel):
    target: MonitorTarget
    status: CheckStatus
    checked_at: datetime
    latency_ms: float
    http_status: int | None = None
    error: str | None = None
    metadata: dict[str, object] = Field(default_factory=dict)


class MonitorRun(BaseModel):
    id: str
    name: str | None = None
    created_at: datetime
    timeout_seconds: float
    summary: MonitorSummary
    results: list[CheckResult]
    report_path: str | None = None


class StoredRun(BaseModel):
    id: str
    name: str | None
    created_at: datetime
    total: int
    ok: int
    warning: int
    down: int
    error: int
    report_path: str | None = None


class ReportResponse(BaseModel):
    run_id: str
    markdown: str
