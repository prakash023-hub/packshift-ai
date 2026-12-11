
from datetime import datetime


def generate_executive_report(
    notice: dict,
    impact: dict
) -> dict:

    details = impact["details"]

    affected_customers = list({
        row["customer"] for row in details
    })

    affected_purchase_orders = list({
        row["order_id"] for row in details
    })

    executive_summary = {
        "supplier_id": notice["supplier_id"],
        "product_id": notice["product_id"],
        "packaging_change": (
            f'{notice["old_pack_size"]} → '
            f'{notice["new_pack_size"]} units per case'
        ),
        "effective_date": notice["effective_date"],
        "affected_orders": impact["affected_orders"],
        "affected_customers": len(affected_customers),
        "affected_batches": impact["affected_batches"],
        "total_shortage": impact["total_shortage"],
        "additional_cases_recommended": (
            impact["total_additional_cases"]
        ),
        "total_excess_units": impact["total_excess_units"]
    }

    actions = [
        "Review affected purchase orders.",
        "Confirm additional supply availability with supplier.",
        "Validate production and customer delivery deadlines.",
        "Obtain human approval before changing purchase orders."
    ]

    return {
        "report_title": "PackShift AI - Supplier Impact Report",
        "generated_at": datetime.now().astimezone().isoformat(),
        "executive_summary": executive_summary,
        "affected_customers": affected_customers,
        "affected_purchase_orders": affected_purchase_orders,
        "detailed_impacts": details,
        "recommended_actions": actions,
        "requires_human_approval": True
    }
