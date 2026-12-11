
import json

from extractor import extract_notice
from graph_db import run_query
from impact_engine import analyze_impact
from report_generator import generate_executive_report


def process_notice(notice_text: str) -> dict:

    # Step 1: Extract supplier information using Qwen3
    notice = extract_notice(notice_text)

    data = notice.model_dump(mode="json")

    print("\n[1] Supplier notice extracted successfully")

    
    # Step 2: Find supplier and product history in Relate
    verification_query = """
    MATCH (s:Supplier)-[:SUPPLIES]->(p:Product)
    MATCH (p)-[:HAS_VERSION]->(new:PackVersion)
    MATCH (new)-[:SUPERSEDES]->(old:PackVersion)

    WHERE s.id = $supplier_id
      AND p.id = $product_id

    RETURN s.id AS supplier_id,
           p.id AS product_id,
           old.id AS old_version_id,
           new.id AS new_version_id,
           old.units_per_case AS old_pack_size,
           new.units_per_case AS new_pack_size,
           new.effective_date AS effective_date
    """

    rows = run_query(
        verification_query,
        {
            "supplier_id": data["supplier_id"],
            "product_id": data["product_id"]
        }
    )

    # Step 3: Match the exact packaging change
    matching_rows = [
        row for row in rows
        if (
            row["old_pack_size"] == data["old_pack_size"]
            and row["new_pack_size"] == data["new_pack_size"]
            and row["effective_date"] == data["effective_date"]
        )
    ]

    if not matching_rows:
        raise ValueError(
            "Supplier notice does not match any "
            "recorded packaging version change."
        )

    if len(matching_rows) > 1:
        raise ValueError(
            "Multiple matching packaging changes found. "
            "Manual verification required."
        )

    graph = matching_rows[0]

    print("[2] Exact packaging change verified against Relate")



    # Step 5: Run graph impact and recovery analysis
    impact = analyze_impact(
    supplier_id=data["supplier_id"],
    product_id=data["product_id"],
    old_pack_size=data["old_pack_size"],
    new_pack_size=data["new_pack_size"],
    effective_date=data["effective_date"]
)
    print("[3] Graph impact analysis completed")
    print("[4] Recovery recommendations generated")

    executive_report = generate_executive_report(
    notice=data,
    impact=impact
)

    print("[5] Executive report generated")

    return {
        "notice": data,
        "graph_verified": True,
        "impact_report": impact,
        "executive_report": executive_report
    }


if __name__ == "__main__":

    print("\n===== PACKSHIFT AI =====")

    notice = input(
        "\nPaste supplier notice: "
    )

    try:
        report = process_notice(notice)

        print("\n===== IMPACT REPORT =====")

        print(json.dumps(report, indent=2))

    except Exception as error:
        print("\nProcessing failed:")
        print(error)
