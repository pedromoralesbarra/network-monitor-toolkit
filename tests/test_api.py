from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.database import get_connection, get_db, init_db
from app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient]:
    db_path = tmp_path / "api.db"
    init_db(db_path)

    def override_get_db() -> Generator:
        connection = get_connection(db_path)
        try:
            yield connection
        finally:
            connection.close()

    app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setattr("app.main.save_report", lambda run, markdown: "reports/test.md")

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_health(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_web_app_loads(client: TestClient) -> None:
    response = client.get("/app")

    assert response.status_code == 200
    assert "Network Monitor Toolkit" in response.text
    assert "Nueva revision" in response.text


def test_create_check_and_get_report(client: TestClient) -> None:
    response = client.post(
        "/checks",
        json={"name": "local", "targets": [{"host": "localhost", "check_type": "dns"}]},
    )

    assert response.status_code == 201
    run_id = response.json()["id"]

    report_response = client.get(f"/runs/{run_id}/report.md")
    assert report_response.status_code == 200
    assert "Network monitor report" in report_response.text


def test_api_key_protects_private_endpoints(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("NETWORK_MONITOR_API_KEY", "test-secret")

    response = client.get("/runs")
    assert response.status_code == 401

    authorized_response = client.get(
        "/runs",
        headers={"X-API-Key": "test-secret"},
    )
    assert authorized_response.status_code == 200

    health_response = client.get("/health")
    assert health_response.status_code == 200
