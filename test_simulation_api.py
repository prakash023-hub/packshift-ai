
import pytest
from fastapi.testclient import TestClient

import main
import history


@pytest.fixture
def client(tmp_path, monkeypatch):

    monkeypatch.setattr(
        history,
        "DB_PATH",
        tmp_path / "test_api.db"
    )

    with TestClient(main.app) as test_client:
        yield test_client


@pytest.fixture
def payload():

    return {
        "supplier_id": "SUP-002",
        "product_id": "BX-200",
        "old_pack_size": 10,
        "new_pack_size": 8,
        "effective_date": "2026-12-19"
    }


def test_simulation_api_success(client, payload):

    response = client.post(
        "/simulate-change",
        json=payload
    )

    assert response.status_code == 200

    result = response.json()

    assert result["success"] is True
    assert result["mode"] == "SIMULATION"

    report = result["report"]

    assert report["total_shortage"] == 100
    assert report["baseline_shortage"] == 50
    assert report["total_additional_cases"] == 13
    assert report["graph_modified"] is False
    assert report["requires_human_approval"] is True


def test_invalid_supplier(client, payload):

    payload["supplier_id"] = "SUP-999"

    response = client.post(
        "/simulate-change",
        json=payload
    )

    assert response.status_code == 422

    assert "Supplier or product not found" in (
        response.json()["detail"]
    )


def test_invalid_supplier_format(client, payload):

    payload["supplier_id"] = "INVALID"

    response = client.post(
        "/simulate-change",
        json=payload
    )

    assert response.status_code == 422


def test_negative_packaging(client, payload):

    payload["new_pack_size"] = -5

    response = client.post(
        "/simulate-change",
        json=payload
    )

    assert response.status_code == 422


def test_missing_required_field(client, payload):

    del payload["product_id"]

    response = client.post(
        "/simulate-change",
        json=payload
    )

    assert response.status_code == 422


def test_invalid_effective_date(client, payload):

    payload["effective_date"] = "invalid-date"

    response = client.post(
        "/simulate-change",
        json=payload
    )

    assert response.status_code == 422


def test_same_packaging_quantity(client, payload):

    payload["new_pack_size"] = 10

    response = client.post(
        "/simulate-change",
        json=payload
    )

    assert response.status_code == 422


def test_simulation_does_not_save_history(
    client,
    payload
):

    before = client.get("/reports").json()

    response = client.post(
        "/simulate-change",
        json=payload
    )

    assert response.status_code == 200

    after = client.get("/reports").json()

    assert before == after


def test_unexpected_backend_failure(
    client,
    payload,
    monkeypatch
):

    def failing_simulation(**kwargs):

        raise RuntimeError(
            "Simulated graph database failure"
        )

    monkeypatch.setattr(
        main,
        "simulate_change",
        failing_simulation
    )

    response = client.post(
        "/simulate-change",
        json=payload
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Simulation processing failed."
    )


def test_missing_historical_report(client):

    response = client.get("/reports/99999")

    assert response.status_code == 404
