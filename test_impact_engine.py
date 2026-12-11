
import pytest

from impact_engine import analyze_impact
from pipeline import process_notice


def test_supplier_one():
    report = analyze_impact(
        "SUP-001", "BX-100", 24, 18, "2026-12-15"
    )

    assert report["affected_orders"] == 2
    assert report["total_shortage"] == 180
    assert report["total_additional_cases"] == 11


def test_supplier_two():
    report = analyze_impact(
        "SUP-002", "BX-200", 12, 10, "2026-12-18"
    )

    assert report["affected_orders"] == 2
    assert report["total_shortage"] == 50
    assert report["total_additional_cases"] == 5


def test_wrong_old_pack_size():
    with pytest.raises(ValueError):
        process_notice(
            "Supplier SUP-002 announces that product BX-200 "
            "will change from 14 units per case to 10 units "
            "per case, effective December 18, 2026."
        )


def test_wrong_new_pack_size():
    with pytest.raises(ValueError):
        process_notice(
            "Supplier SUP-002 announces that product BX-200 "
            "will change from 12 units per case to 8 units "
            "per case, effective December 18, 2026."
        )


def test_wrong_effective_date():
    with pytest.raises(ValueError):
        process_notice(
            "Supplier SUP-002 announces that product BX-200 "
            "will change from 12 units per case to 10 units "
            "per case, effective December 19, 2026."
        )


def test_unknown_supplier():
    with pytest.raises(ValueError):
        process_notice(
            "Supplier SUP-999 announces that product BX-200 "
            "will change from 12 units per case to 10 units "
            "per case, effective December 18, 2026."
        )


def test_impact_explanation_and_evidence_path():

    report = analyze_impact(
        "SUP-001",
        "BX-100",
        24,
        18,
        "2026-12-15"
    )

    detail = report["details"][0]

    assert detail["supplier"] == "Precision Packaging"

    assert detail["order_id"] == "PO-101"

    assert detail["customer"] == "Alpha Retail"

    assert detail["expected_units_before_change"] == 240

    assert detail["projected_units_after_change"] == 180

    assert detail["shortage"] == 60

    assert "60 units" in detail["explanation"]

    assert detail["impact_path"] == [
        "Precision Packaging",
        "Packaging Box",
        "PO-101",
        "BATCH-001",
        "Alpha Retail"
    ]
