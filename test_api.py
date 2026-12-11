
from fastapi.testclient import TestClient
import main


client = TestClient(main.app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"



def test_process_notice_success(monkeypatch):

    def fake_process_notice(notice_text):
        return {
            "graph_verified": True,
            "impact_report": {
                "affected_orders": 2,
                "total_shortage": 50
            },
            "executive_report": {
                "executive_summary": {
                    "supplier_id": "SUP-002",
                    "product_id": "BX-200",
                    "affected_orders": 2,
                    "total_shortage": 50
                }
            }
        }

    def fake_save_report(report):
        assert report["graph_verified"] is True
        assert report["impact_report"]["total_shortage"] == 50
        return 1

    monkeypatch.setattr(
        main,
        "process_notice",
        fake_process_notice
    )

    monkeypatch.setattr(
        main,
        "save_report",
        fake_save_report
    )

    response = client.post(
        "/process-notice",
        json={
            "notice_text": (
                "Supplier SUP-002 announces a packaging change."
            )
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert result["success"] is True
    assert result["report_id"] == 1
    assert result["report"]["graph_verified"] is True
    assert result["report"]["impact_report"]["total_shortage"] == 50


def test_empty_notice_rejected():

    response = client.post(
        "/process-notice",
        json={"notice_text": ""}
    )

    assert response.status_code == 422


def test_short_notice_rejected():

    response = client.post(
        "/process-notice",
        json={"notice_text": "Too short"}
    )

    assert response.status_code == 422
