
import json
from datetime import date

from graph_db import run_query


VERSION_QUERY = """
MATCH (s:Supplier)-[:SUPPLIES]->(p:Product)
MATCH (p)-[:HAS_VERSION]->(v:PackVersion)

WHERE s.id = $supplier_id
  AND p.id = $product_id

RETURN v.id AS version_id,
       v.units_per_case AS pack_size,
       v.effective_date AS effective_date
"""


def validate_proposed_change(
    supplier_id: str,
    product_id: str,
    old_pack_size: int,
    new_pack_size: int,
    effective_date: str
) -> dict:

    # Step 1: Validate packaging quantities

    if old_pack_size <= 0 or new_pack_size <= 0:
        raise ValueError(
            "Packaging quantities must be positive."
        )

    if old_pack_size == new_pack_size:
        raise ValueError(
            "Proposed packaging must differ "
            "from existing packaging."
        )

    # Step 2: Validate the proposed effective date

    proposed_date = date.fromisoformat(
        effective_date
    )

    # Step 3: Retrieve packaging history from Relate

    versions = run_query(
        VERSION_QUERY,
        {
            "supplier_id": supplier_id,
            "product_id": product_id
        }
    )

    if not versions:
        raise ValueError(
            "Supplier or product not found in Relate."
        )

    # Step 4: Handle undated baseline versions

    undated_versions = [
        version
        for version in versions
        if version["effective_date"] is None
    ]

    if len(undated_versions) > 1:
        raise ValueError(
            "Multiple undated packaging versions. "
            "Manual review required."
        )

    # Normalize dates without modifying Relate

    versions = [
        {
            **version,
            "effective_date": (
                version["effective_date"]
                if version["effective_date"] is not None
                else date.min.isoformat()
            )
        }
        for version in versions
    ]

    # Step 5: Find versions preceding the proposal

    eligible_versions = [
        version
        for version in versions
        if date.fromisoformat(
            version["effective_date"]
        ) < proposed_date
    ]

    if not eligible_versions:
        raise ValueError(
            "No applicable previous packaging version."
        )

    # Step 6: Identify the latest applicable version

    latest_date = max(
        date.fromisoformat(version["effective_date"])
        for version in eligible_versions
    )

    latest_versions = [
        version
        for version in eligible_versions
        if date.fromisoformat(
            version["effective_date"]
        ) == latest_date
    ]

    if len(latest_versions) != 1:
        raise ValueError(
            "Ambiguous packaging history. "
            "Manual review required."
        )

    current_version = latest_versions[0]

    # Step 7: Validate the previous packaging quantity

    if current_version["pack_size"] != old_pack_size:
        raise ValueError(
            "Previous packaging quantity does not "
            "match the applicable graph version."
        )

    # Step 8: Detect conflicting scheduled changes

    conflicting_versions = [
        version
        for version in versions
        if date.fromisoformat(
            version["effective_date"]
        ) >= proposed_date
    ]

    if conflicting_versions:
        raise ValueError(
            "Existing packaging schedule conflicts "
            "with proposed change. Manual review required."
        )

    # Step 9: Return validated simulation metadata

    return {
        "supplier_id": supplier_id,
        "product_id": product_id,
        "verified_version_id": (
            current_version["version_id"]
        ),
        "old_pack_size": old_pack_size,
        "proposed_pack_size": new_pack_size,
        "effective_date": effective_date,
        "status": "PENDING_APPROVAL",
        "simulation_only": True,
        "graph_modified": False
    }


if __name__ == "__main__":

    result = validate_proposed_change(
        supplier_id="SUP-002",
        product_id="BX-200",
        old_pack_size=10,
        new_pack_size=8,
        effective_date="2026-12-19"
    )

    print(json.dumps(result, indent=2))
