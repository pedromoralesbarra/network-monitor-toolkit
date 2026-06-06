import pytest
from pydantic import ValidationError

from app.schemas import MonitorRequest, MonitorTarget


def test_rejects_host_with_protocol() -> None:
    with pytest.raises(ValidationError):
        MonitorTarget(host="https://example.com", check_type="dns")


def test_rejects_tcp_without_port() -> None:
    with pytest.raises(ValidationError):
        MonitorTarget(host="example.com", check_type="tcp")


def test_accepts_valid_http_target() -> None:
    target = MonitorTarget(host="example.com", check_type="http", scheme="https")

    assert target.host == "example.com"
    assert target.path == "/"


def test_limits_monitor_request_size() -> None:
    targets = [MonitorTarget(host=f"host{i}.example.com", check_type="dns") for i in range(51)]

    with pytest.raises(ValidationError):
        MonitorRequest(targets=targets)
