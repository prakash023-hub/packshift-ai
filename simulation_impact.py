
import json

from graph_db import run_query
from recovery import recommend_recovery
from simulation_engine import validate_proposed_change


SIMULATION_QUERY = """
MATCH (s:Supplier)-[:SUPPLIES]->(p:Product)
MATCH (o:PurchaseOrder)-[:ORDERS]->(p)
MATCH (o)-[:ORDERED_FROM]->(s)
MATCH (o)-[:EXPECTS_PACK]->(v:PackVersion)
MATCH (o)-[:FEEDS]->(b:ProductionBatch)
MATCH (b)-[:FULFILLS]->(c:CustomerOrder)

WHERE s.id = $supplier_id
  AND p.id = $product_id
  AND o.status = 'OPEN'
  AND o.delivery_date >= $effective_date

RETURN s.id AS supplier_id,
       s.name AS supplier,
       p.id AS product_id,
       p.name AS product,
       v.id AS expected_version_id,
       v.units_per_case AS expected_pack,
       o.id AS order_id,
       o.delivery_date AS delivery_date,
       o.cases AS cases,
       b.id AS batch_id,
       b.required_units AS required,
       c.id AS customer_order_id,
       c.customer AS customer,
       c.due_date AS deadline
"""


def simulate_change(
    supplier_id: str,
    product_id: str,
    old_pack_size: int,
    new_pack_size: int,
    effective_date: str
) -> dict:

    validation = validate_proposed_change(
        supplier_id=supplier_id,
        product_id=product_id,
        old_pack_size=old_pack_size,
        new_pack_size=new_pack_size,
        effective_date=effective_date
    )

    rows = run_query(
        SIMULATION_QUERY,
        {
            "supplier_id": supplier_id,
            "product_id": product_id,
            "effective_date": effective_date
        }
    )

    results = []

    # Reject shared dependencies until allocation
    # rules are available.

    for key in ["order_id", "batch_id"]:

        ids = [row[key] for row in rows]

        if len(ids) != len(set(ids)):
            raise ValueError(
                "Shared dependencies detected. "
                "Manual allocation review required."
            )

    for row in rows:

        current_units = (
            row["cases"] * old_pack_size
        )

        projected_units = (
            row["cases"] * new_pack_size
        )

        baseline_shortage = max(
            0,
            row["required"] - current_units
        )

        proposed_shortage = max(
            0,
            row["required"] - projected_units
        )

        recovery = recommend_recovery(
            required_units=row["required"],
            current_cases=row["cases"],
            new_pack_size=new_pack_size
        )

        results.append({
            **row,
            **recovery,
            "old_pack": old_pack_size,
            "new_pack": new_pack_size,
            "old_version_id": validation[
                "verified_version_id"
            ],
            "new_version_id": None,
            "effective_date": effective_date,
            "baseline_units": current_units,
            "projected_units": projected_units,
            "baseline_shortage": baseline_shortage,
            "shortage": proposed_shortage,
            "shortage_change": (
                proposed_shortage - baseline_shortage
            ),
            "impact_path": [
                row["supplier"],
                row["product"],
                row["order_id"],
                row["batch_id"],
                row["customer"]
            ]
        })

    return {
        **validation,

        "evaluated_orders": len({
            r["order_id"] for r in results
        }),

        "affected_orders": len({
            r["order_id"]
            for r in results
            if r["shortage"] > 0
        }),

        "baseline_shortage": sum(
            r["baseline_shortage"]
            for r in results
        ),

        "total_shortage": sum(
            r["shortage"]
            for r in results
        ),

        "net_shortage_change": sum(
            r["shortage_change"]
            for r in results
        ),

        "total_additional_cases": sum(
            r["additional_cases"]
            for r in results
        ),

        "total_excess_units": sum(
            r["excess_units"]
            for r in results
        ),

        "requires_human_approval": True,

        "details": results
    }


if __name__ == "__main__":

    report = simulate_change(
        supplier_id="SUP-002",
        product_id="BX-200",
        old_pack_size=10,
        new_pack_size=8,
        effective_date="2026-12-19"
    )

    print(json.dumps(report, indent=2))
