import streamlit as st
import requests
import pandas as pd
import json
from graph_visualizer import build_impact_graph

API_URL = "http://127.0.0.1:8000/process-notice"

st.set_page_config(
    page_title="PackShift AI",
    page_icon="📦",
    layout="wide"
)

st.title("📦 PackShift AI")
st.caption("AI-Powered Supplier Change Impact Intelligence")

st.divider()

st.subheader("Supplier Notice Analysis")

notice_text = st.text_area(
    "Paste supplier announcement",
    height=130,
    placeholder="Example: Supplier SUP-002 announces..."
)

if st.button("Analyze Supplier Impact", type="primary"):

    if not notice_text.strip():
        st.warning("Please enter a supplier notice.")

    else:
        try:
            with st.spinner(
                "Analyzing supplier change and supply-chain impact..."
            ):
                response = requests.post(
                    API_URL,
                    json={"notice_text": notice_text},
                    timeout=180
                )

            if response.status_code == 200:
                result = response.json()["report"]

                st.session_state["report"] = result

                st.success("Impact analysis completed!")

            else:
                st.error(
                    f"API Error {response.status_code}: "
                    f"{response.text}"
                )

        except requests.exceptions.ConnectionError:
            st.error(
                "Cannot connect to PackShift API. "
                "Please start FastAPI."
            )

        except requests.exceptions.Timeout:
            st.error("Request timed out. Check the API server.")

        except requests.exceptions.RequestException as error:
            st.error(f"Request failed: {error}")


# Display report only when one exists

if "report" in st.session_state:

    report = st.session_state["report"]

    impact = report["impact_report"]

    executive = report["executive_report"]

    summary = executive["executive_summary"]

    details = impact.get("details", [])

    st.divider()

    st.header("Executive Impact Dashboard")

    # Supplier and product information

    if details:

        supplier = details[0]["supplier"]
        product = details[0]["product"]

        st.subheader(f"Supplier: {supplier}")

        st.caption(
            f"Supplier ID: {summary['supplier_id']}"
        )

        st.write(f"Product: {product}")

        st.caption(
            f"Product ID: {summary['product_id']}"
        )

    st.write(
        f"Packaging change: {summary['packaging_change']}"
    )

    st.write(
        f"Effective date: {summary['effective_date']}"
    )

    # KPI metrics

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Affected Orders",
        summary["affected_orders"]
    )

    col2.metric(
        "Shortage Units",
        summary["total_shortage"]
    )

    col3.metric(
        "Additional Cases",
        summary["additional_cases_recommended"]
    )

    col4.metric(
        "Affected Customers",
        summary["affected_customers"]
    )

    st.divider()

    # Purchase order details

    st.header("Affected Purchase Orders")

    if details:

        df = pd.DataFrame(details)

        display_columns = [
            "order_id",
            "batch_id",
            "customer",
            "required",
            "projected_units",
            "shortage",
            "additional_cases",
            "deadline"
        ]

        st.dataframe(
            df[display_columns],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No affected purchase orders found.")

    st.divider()

    # Explainability

    st.header("Impact Explanations")

    for item in details:

        with st.expander(
            f"{item['order_id']} — {item['customer']}"
        ):

            st.write(item["explanation"])

            st.write("**Evidence path**")

            st.write(
                " → ".join(item["impact_path"])
            )

            st.write(
                f"Shortage: {item['shortage']} units"
            )

            st.write(
                f"Additional cases recommended: "
                f"{item['additional_cases']}"
            )

            st.write(
                f"Customer deadline: {item['deadline']}"
            )

    st.divider()

    # Recommended actions

    st.header("Recommended Actions")

    for index, action in enumerate(
        executive["recommended_actions"],
        start=1
    ):
        st.write(f"{index}. {action}")

    st.warning(
        "Recovery recommendations require human review. "
        "Additional supply availability has not been confirmed."
    )

    st.divider()

    # Export

    st.header("Export Report")

    report_json = json.dumps(
        report,
        indent=2,
        ensure_ascii=False
    )

    st.download_button(
        label="Download Impact Report (JSON)",
        data=report_json,
        file_name="packshift_impact_report.json",
        mime="application/json"
    )

# ==========================================
# REPORT HISTORY
# ==========================================

st.divider()

st.header("📚 Historical Report Management")

st.write(
    "View and retrieve previously generated supplier impact reports."
)

if st.button("🔄 Refresh Report History"):

    try:
        response = requests.get(
            "http://127.0.0.1:8000/reports",
            timeout=30
        )

        response.raise_for_status()

        st.session_state["history_reports"] = (
            response.json()["reports"]
        )

        st.success("Report history refreshed!")

    except requests.exceptions.RequestException as error:
        st.error(f"Unable to retrieve history: {error}")


reports = st.session_state.get("history_reports", [])

if reports:

    history_df = pd.DataFrame(reports)

    st.subheader("Saved Reports")

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    report_ids = [
        item["id"] for item in reports
    ]

    selected_id = st.selectbox(
        "Select a report to open",
        report_ids
    )

    if st.button("📂 Open Selected Report"):

        try:
            response = requests.get(
                f"http://127.0.0.1:8000/reports/{selected_id}",
                timeout=30
            )

            response.raise_for_status()

            st.session_state["historical_report"] = (
                response.json()
            )

            st.success(
                f"Report #{selected_id} retrieved successfully!"
            )

        except requests.exceptions.RequestException as error:
            st.error(f"Unable to open report: {error}")

else:

    st.info(
        "No reports loaded. Click Refresh Report History."
    )


# Display selected historical report

if "historical_report" in st.session_state:

    historical = st.session_state["historical_report"]

    historical_impact = historical["impact_report"]

    historical_executive = historical["executive_report"]

    historical_summary = (
        historical_executive["executive_summary"]
    )

    st.divider()

    st.subheader("Historical Report Details")

    st.write(
        f"Supplier: {historical_summary['supplier_id']}"
    )

    st.write(
        f"Product: {historical_summary['product_id']}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Affected Orders",
        historical_summary["affected_orders"]
    )

    col2.metric(
        "Total Shortage",
        historical_summary["total_shortage"]
    )

    col3.metric(
        "Additional Cases",
        historical_summary["additional_cases_recommended"]
    )

    st.subheader("Historical Order Details")

    historical_details = pd.DataFrame(
        historical_impact["details"]
    )

    st.dataframe(
        historical_details,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Historical Report",
        data=json.dumps(
            historical,
            indent=2,
            ensure_ascii=False
        ),
        file_name=f"packshift_report_{selected_id}.json",
        mime="application/json"
    )

# ==========================================
# SUPPLY CHAIN GRAPH INTELLIGENCE
# ==========================================

st.divider()

st.header("Supply Chain Impact Graph")

graph_source = st.radio(
    "Select report source",
    ["Latest Analysis", "Historical Report"],
    horizontal=True
)

if graph_source == "Latest Analysis":
    graph_report = st.session_state.get("report")
else:
    graph_report = st.session_state.get(
        "historical_report"
    )

if graph_report:

    graph_details = graph_report.get(
        "impact_report", {}
    ).get("details", [])

    if graph_details:

        st.caption(
            "Graph-derived supply chain dependencies"
        )

        impact_graph = build_impact_graph(
            graph_details
        )

        st.graphviz_chart(impact_graph)

        st.info(
            "This graph shows affected suppliers, "
            "products, purchase orders, production "
            "batches and customer commitments."
        )

    else:
        st.info("No affected dependencies found.")

else:
    st.info(
        "Generate an analysis or open a saved "
        "historical report to visualize its graph."
    )

# ==========================================
# PROPOSED PACKAGING CHANGE SIMULATOR
# ==========================================

st.divider()

st.header("Predictive Packaging Change Simulator")

st.caption(
    "Evaluate proposed supplier packaging changes "
    "before making operational decisions."
)

with st.form("simulation_form"):

    col1, col2 = st.columns(2)

    with col1:

        sim_supplier = st.text_input(
            "Supplier ID",
            value="SUP-002"
        )

        sim_old_pack = st.number_input(
            "Current units per case",
            min_value=1,
            value=10,
            step=1
        )

    with col2:

        sim_product = st.text_input(
            "Product ID",
            value="BX-200"
        )

        sim_new_pack = st.number_input(
            "Proposed units per case",
            min_value=1,
            value=8,
            step=1
        )

    from datetime import date

    sim_date = st.date_input(
        "Proposed effective date",
        value=date(2026, 12, 19)
    )

    submitted = st.form_submit_button(
        "Run Impact Simulation"
    )


if submitted:

    # Clear previous results to avoid displaying
    # an outdated simulation after a failed request.

    st.session_state.pop(
        "simulation_report",
        None
    )

    payload = {
        "supplier_id": sim_supplier.strip(),
        "product_id": sim_product.strip(),
        "old_pack_size": int(sim_old_pack),
        "new_pack_size": int(sim_new_pack),
        "effective_date": sim_date.isoformat()
    }

    try:

        with st.spinner(
            "Analyzing supply chain dependencies..."
        ):

            response = requests.post(
                "http://127.0.0.1:8000/simulate-change",
                json=payload,
                timeout=60
            )

        if response.status_code == 200:

            st.session_state["simulation_report"] = (
                response.json()["report"]
            )

            st.success(
                "Impact simulation completed."
            )

        else:

            error = response.json().get(
                "detail",
                "Simulation failed."
            )

            st.error(error)

    except requests.exceptions.RequestException:

        st.error(
            "Unable to connect to PackShift API. "
            "Please verify that FastAPI is running."
        )


simulation = st.session_state.get(
    "simulation_report"
)

if simulation:

    st.subheader("Predictive Impact Results")

    st.caption(
        f"Supplier: {simulation['supplier_id']} | "
        f"Product: {simulation['product_id']} | "
        f"Effective date: {simulation['effective_date']}"
    )

    st.write(
        f"Packaging change: "
        f"{simulation['old_pack_size']} to "
        f"{simulation['proposed_pack_size']} "
        f"units per case"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Baseline shortage",
        simulation["baseline_shortage"]
    )

    col2.metric(
        "Proposed shortage",
        simulation["total_shortage"],
        delta=simulation["net_shortage_change"],
        delta_color="inverse"
    )

    col3.metric(
        "Additional cases",
        simulation["total_additional_cases"]
    )

    col4.metric(
        "Excess after recovery",
        simulation["total_excess_units"]
    )

    st.write(
        f"Evaluated purchase orders: "
        f"{simulation['evaluated_orders']}"
    )

    st.write(
        f"Orders with projected shortages: "
        f"{simulation['affected_orders']}"
    )

    details = simulation["details"]

    if details:

        st.subheader("Order-level Impact Comparison")

        comparison = pd.DataFrame(details)

        st.dataframe(
            comparison[[
                "order_id",
                "customer",
                "required_units",
                "baseline_units",
                "projected_units",
                "baseline_shortage",
                "shortage",
                "additional_cases"
            ]],
            hide_index=True
        )

        st.subheader("Shortage Comparison")

        chart_data = comparison.set_index(
            "order_id"
        )[[
            "baseline_shortage",
            "shortage"
        ]].rename(columns={
            "baseline_shortage": "Baseline",
            "shortage": "Proposed"
        })

        st.bar_chart(chart_data)

        st.subheader("Simulated Dependency Graph")

        st.graphviz_chart(
            build_impact_graph(details)
        )

    else:

        st.info(
            "No eligible open orders were found."
        )

    st.warning(
        "SIMULATION ONLY — Human approval required. "
        "No purchase orders or packaging versions "
        "have been changed by this simulation."
    )

    st.caption(
        "Recovery estimates assume additional supply "
        "is available and eligible orders receive the "
        "packaging applicable on their delivery date."
    )

    st.download_button(
        "Download Simulation Report",
        data=json.dumps(simulation, indent=2),
        file_name="packshift_simulation.json",
        mime="application/json"
    )
