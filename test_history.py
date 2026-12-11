
import pytest
import history


@pytest.fixture
def isolated_db(tmp_path, monkeypatch):

    database = tmp_path / "test_history.db"

    monkeypatch.setattr(
        history,
        "DB_PATH",
        database
    )

    history.initialize_db()

    return database


@pytest.fixture
def sample_report():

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


def test_database_initialization(isolated_db):

    assert isolated_db.exists()


def test_empty_history(isolated_db):

    assert history.list_reports() == []


def test_save_report(isolated_db, sample_report):

    report_id = history.save_report(sample_report)

    assert isinstance(report_id, int)
    assert report_id > 0


def test_retrieve_report(isolated_db, sample_report):

    report_id = history.save_report(sample_report)

    retrieved = history.get_report(report_id)

    assert retrieved == sample_report


def test_missing_report(isolated_db):

    assert history.get_report(99999) is None


def test_report_list(isolated_db, sample_report):

    report_id = history.save_report(sample_report)

    reports = history.list_reports()

    assert len(reports) == 1
    assert reports[0]["id"] == report_id
    assert reports[0]["supplier_id"] == "SUP-002"
    assert reports[0]["product_id"] == "BX-200"
    assert reports[0]["total_shortage"] == 50
    assert reports[0]["affected_orders"] == 2


def test_multiple_reports(isolated_db, sample_report):

    first_id = history.save_report(sample_report)
    second_id = history.save_report(sample_report)

    reports = history.list_reports()

    assert first_id != second_id
    assert len(reports) == 2
    assert reports[0]["id"] == second_id
    assert reports[1]["id"] == first_id


def test_persistence_after_reinitialization(
    isolated_db,
    sample_report
):

    report_id = history.save_report(sample_report)

    history.initialize_db()

    assert history.get_report(report_id) == sample_report


def test_history_limit(isolated_db, sample_report):

    for _ in range(5):
        history.save_report(sample_report)

    reports = history.list_reports(limit=2)

    assert len(reports) == 2
