
import json

from graph_db import run_query
from recovery import recommend_recovery


IMPACT_QUERY = """
MATCH (s:Supplier)-[:SUPPLIES]->(p:Product)
MATCH (p)-[:HAS_VERSION]->(new:PackVersion)
MATCH (new)-[:SUPERSEDES]->(old:PackVersion)
MATCH (o:PurchaseOrder)-[:ORDERS]->(p)
MATCH (o)-[:ORDERED_FROM]->(s)
MATCH (o)-[:EXPECTS_PACK]->(old)
MATCH (o)-[:FEEDS]->(b:ProductionBatch)
MATCH (b)-[:FULFILLS]->(c:CustomerOrder)

WHERE s.id = $supplier_id
  AND p.id = $product_id
  AND new.units_per_case = $new_pack_size
  AND old.units_per_case = $old_pack_size
  AND new.effective_date = $effective_date
  AND o.status = 'OPEN'
  AND o.delivery_date >= new.effective_date
  AND o.cases * new.units_per_case < b.required_units

RETURN s.id AS supplier_id,
       s.name AS supplier,
       p.id AS product_id,
       p.name AS product,
       old.id AS old_version_id,
       new.id AS new_version_id,
       old.units_per_case AS old_pack,
       new.units_per_case AS new_pack,
       new.effective_date AS effective_date,
       o.id AS order_id,
       o.delivery_date AS delivery_date,
       o.cases AS cases,
       b.id AS batch_id,
       b.required_units AS required,
       c.id AS customer_order_id,
       c.customer AS customer,
       c.due_date AS deadline
"""


def analyze_impact(
    supplier_id: str,
    product_id: str,
    old_pack_size: int,
    new_pack_size: int,
    effective_date: str
) -> dict:

    rows = run_query(
        IMPACT_QUERY,
        {
            "supplier_id": supplier_id,
            "product_id": product_id,
            "old_pack_size": old_pack_size,
            "new_pack_size": new_pack_size,
            "effective_date": effective_date
        }
    )

    results = []

    for row in rows:

        recovery = recommend_recovery(
            required_units=row["required"],
            current_cases=row["cases"],
            new_pack_size=row["new_pack"]
        )
        expected_units = row["cases"] * row["old_pack"]

        projected_units = row["cases"] * row["new_pack"]

        shortage = row["required"] - projected_units

        explanation = (
            f"Supplier {row['supplier']} changed product "
            f"{row['product']} from {row['old_pack']} to "
            f"{row['new_pack']} units per case. "
            f"Purchase order {row['order_id']} supplies "
            f"production batch {row['batch_id']}, which "
            f"fulfils customer order {row['customer_order_id']} "
            f"for {row['customer']}. The order originally "
            f"represented {expected_units} units, but now "
            f"projects {projected_units} units against "
            f"a requirement of {row['required']}. "
            f"The resulting shortage is {shortage} units."
        )
        results.append({
            **row,
            **recovery,
            "expected_units_before_change": expected_units,
            "projected_units_after_change": projected_units,
            "explanation": explanation,
            "impact_path": [
                row["supplier"],
                row["product"],
                row["order_id"],
                row["batch_id"],
                row["customer"]
            ]
        })

    return {
        "affected_orders": len({
            r["order_id"] for r in results
        }),
        "affected_batches": len({
            r["batch_id"] for r in results
        }),
        "affected_customer_orders": len({
            r["customer_order_id"] for r in results
        }),
        "total_shortage": sum(
            r["shortage"] for r in results
        ),
        "total_additional_cases": sum(
            r["additional_cases"] for r in results
        ),
        "total_excess_units": sum(
            r["excess_units"] for r in results
        ),
        "details": results
    }


if __name__ == "__main__":

    report = analyze_impact(
        supplier_id="SUP-001",
        product_id="BX-100",
        old_pack_size=24,
        new_pack_size=18,
        effective_date="2026-12-15"
    )

    print(json.dumps(report, indent=2))
