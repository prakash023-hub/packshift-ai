
import pytest

from simulation_engine import validate_proposed_change
from simulation_impact import simulate_change


@pytest.fixture
def valid_proposal():

    return {
        "supplier_id": "SUP-002",
        "product_id": "BX-200",
        "old_pack_size": 10,
        "new_pack_size": 8,
        "effective_date": "2026-12-19"
    }


def test_valid_proposed_change(valid_proposal):

    result = validate_proposed_change(
        **valid_proposal
    )

    assert result["verified_version_id"] == (
        "SUP-002-BX-200-V2"
    )

    assert result["status"] == "PENDING_APPROVAL"
    assert result["simulation_only"] is True
    assert result["graph_modified"] is False


def test_simulation_shortage(valid_proposal):

    result = simulate_change(**valid_proposal)

    assert result["evaluated_orders"] == 2
    assert result["affected_orders"] == 2
    assert result["baseline_shortage"] == 50
    assert result["total_shortage"] == 100
    assert result["net_shortage_change"] == 50


def test_simulation_recovery(valid_proposal):

    result = simulate_change(**valid_proposal)

    assert result["total_additional_cases"] == 13
    assert result["total_excess_units"] == 4
    assert result["requires_human_approval"] is True


def test_unknown_supplier(valid_proposal):

    valid_proposal["supplier_id"] = "SUP-999"

    with pytest.raises(
        ValueError,
        match="Supplier or product not found"
    ):
        validate_proposed_change(**valid_proposal)


def test_unknown_product(valid_proposal):

    valid_proposal["product_id"] = "BX-999"

    with pytest.raises(
        ValueError,
        match="Supplier or product not found"
    ):
        validate_proposed_change(**valid_proposal)


def test_wrong_previous_pack(valid_proposal):

    valid_proposal["old_pack_size"] = 12

    with pytest.raises(
        ValueError,
        match="Previous packaging quantity"
    ):
        validate_proposed_change(**valid_proposal)


@pytest.mark.parametrize("quantity", [0, -1, -10])
def test_invalid_pack_quantity(
    valid_proposal,
    quantity
):

    valid_proposal["new_pack_size"] = quantity

    with pytest.raises(
        ValueError,
        match="Packaging quantities must be positive"
    ):
        validate_proposed_change(**valid_proposal)


def test_unchanged_packaging(valid_proposal):

    valid_proposal["new_pack_size"] = 10

    with pytest.raises(
        ValueError,
        match="Proposed packaging must differ"
    ):
        validate_proposed_change(**valid_proposal)


def test_invalid_date(valid_proposal):

    valid_proposal["effective_date"] = "2026-13-40"

    with pytest.raises(ValueError):
        validate_proposed_change(**valid_proposal)


def test_conflicting_schedule(valid_proposal):

    valid_proposal["old_pack_size"] = 12
    valid_proposal["effective_date"] = "2026-12-17"

    with pytest.raises(
        ValueError,
        match="Existing packaging schedule conflicts"
    ):
        validate_proposed_change(**valid_proposal)


def test_no_eligible_orders(valid_proposal):

    valid_proposal["effective_date"] = "2027-12-19"

    result = simulate_change(**valid_proposal)

    assert result["evaluated_orders"] == 0
    assert result["affected_orders"] == 0
    assert result["total_shortage"] == 0
    assert result["details"] == []


def test_increased_packaging(valid_proposal):

    valid_proposal["new_pack_size"] = 12

    result = simulate_change(**valid_proposal)

    assert result["baseline_shortage"] == 50
    assert result["total_shortage"] == 0
    assert result["affected_orders"] == 0
    assert result["total_additional_cases"] == 0
    assert result["net_shortage_change"] == -50


def test_order_level_calculations(valid_proposal):

    result = simulate_change(**valid_proposal)

    orders = {
        row["order_id"]: row
        for row in result["details"]
    }

    assert orders["PO-201"]["shortage"] == 40
    assert orders["PO-201"]["additional_cases"] == 5

    assert orders["PO-202"]["shortage"] == 60
    assert orders["PO-202"]["additional_cases"] == 8

    assert orders["PO-202"]["excess_units"] == 4
