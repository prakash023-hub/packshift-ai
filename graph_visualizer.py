
import graphviz


def build_impact_graph(details: list):

    graph = graphviz.Digraph(
        "PackShift Supply Chain Impact"
    )

    graph.attr(
        rankdir="TB",
        bgcolor="transparent"
    )

    graph.attr(
        "node",
        shape="box",
        style="rounded,filled",
        fontcolor="white",
        fontname="Helvetica"
    )

    for row in details:

        supplier_id = row["supplier_id"]
        product_id = row["product_id"]
        order_id = row["order_id"]
        batch_id = row["batch_id"]
        customer_id = row["customer_order_id"]

        graph.node(
            supplier_id,
            f"{row['supplier']}\n{supplier_id}",
            fillcolor="#2563EB"
        )

        graph.node(
            product_id,
            f"{row['product']}\n"
            f"{row['old_pack']} -> {row['new_pack']} units",
            fillcolor="#7C3AED"
        )

        graph.node(
            order_id,
            f"{order_id}\n"
            f"Shortage: {row['shortage']} units",
            fillcolor="#DC2626"
        )

        graph.node(
            batch_id,
            f"{batch_id}\nProduction at risk",
            fillcolor="#B45309"
        )

        graph.node(
            customer_id,
            f"{row['customer']}\n"
            f"Due: {row['deadline']}",
            fillcolor="#0D9488"
        )

    edges = set()
    graph.attr(
    "edge",
    color="#94A3B8",
    fontcolor="#CBD5E1",
    penwidth="1.8",
    fontsize="11"
)

    for row in details:

        edges.update([
            (
                row["supplier_id"],
                row["product_id"],
                "SUPPLIES"
            ),
            (
                row["order_id"],
                row["product_id"],
                "ORDERS"
            ),
            (
                row["order_id"],
                row["supplier_id"],
                "ORDERED_FROM"
            ),
            (
                row["order_id"],
                row["batch_id"],
                "FEEDS"
            ),
            (
                row["batch_id"],
                row["customer_order_id"],
                "FULFILLS"
            )
        ])

    for source, target, relationship in sorted(edges):

        graph.edge(
            source,
            target,
            label=relationship
        )

    return graph
