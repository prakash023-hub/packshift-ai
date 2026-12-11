# 📦 PackShift AI

### Predict the ripple effects of supplier packaging changes before they disrupt your supply chain.

**Built for the Relate by Neo4j Hackathon 2026**

![Relate](https://img.shields.io/badge/Relate-Graph_Database-008CC1)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Tests](https://img.shields.io/badge/Tests-51%20Passed-brightgreen)
![Benchmark](https://img.shields.io/badge/Median_Latency-16.79ms-brightgreen)
![AI](https://img.shields.io/badge/AI-Local_Qwen3-purple)
![Safety](https://img.shields.io/badge/Human_Review-Required-orange)

## 🎬 Project Demonstration

[![Watch PackShift AI Demo](https://img.youtube.com/vi/M4Auek2opoU/0.jpg)](https://youtu.be/M4Auek2opoU)

▶️ [Watch the PackShift AI demonstration on YouTube](https://youtu.be/M4Auek2opoU)

The demonstration showcases supplier notice extraction,
Relate graph intelligence, downstream impact analysis,
predictive simulation, and engineering validation.

## The Problem

A supplier changes its packaging from 12 units per case to 10.

The purchase order still requests the same number of cases. Production still expects the original quantity. Customers still expect their deliveries on time.

A seemingly minor packaging change can create material shortages that propagate across purchasing, manufacturing and customer commitments.

PackShift AI transforms these disconnected operational dependencies into actionable, explainable supply-chain intelligence.

## The Solution

PackShift AI is a local-first decision-support application that combines structured AI extraction, temporal graph reasoning and deterministic recovery calculations.

It enables procurement teams, production planners and supply-chain managers to answer:

- Which purchase orders are affected?
- Which production batches are exposed?
- Which customer commitments are at risk?
- How many additional cases are needed?
- What happens if a supplier proposes another packaging change?
- What evidence supports the recommendation?

Unlike a conventional chatbot, PackShift grounds its analysis in actual graph relationships within the provided demonstration dataset.

## Why Relate?

Relate is the connected-context engine of PackShift AI.

It is used to retrieve packaging version history, validate supplier-product relationships and traverse downstream business dependencies.

The application uses Relate through its local CLI, with parameterized Cypher queries and read-only database access.

### Graph Data Model

```mermaid
flowchart LR
    S[Supplier] -->|SUPPLIES| P[Product]
    P -->|HAS_VERSION| V1[Previous Version]
    P -->|HAS_VERSION| V2[Recorded Version]
    V2 -->|SUPERSEDES| V1
    PO[Purchase Order] -->|ORDERS| P
    PO -->|ORDERED_FROM| S
    PO -->|EXPECTS_PACK| V1
    PO -->|FEEDS| B[Production Batch]
    B -->|FULFILLS| C[Customer Order]
```

The graph preserves both historical packaging context and downstream dependencies.

Relate is not an optional storage integration. Removing it would remove the application's ability to validate packaging history and discover affected business relationships.

## Core Features

### 1. AI-powered Supplier Notice Analysis

A local Qwen3 model extracts structured information from natural-language supplier announcements.

Pydantic validates the extracted fields before the application queries Relate.

### 2. Temporal Packaging Verification

Supplier notices are checked against recorded packaging version transitions and effective dates.

Unknown entities, incompatible packaging values and ambiguous matches are rejected.

### 3. Multi-hop Impact Analysis

PackShift follows connected procurement, production and customer relationships to identify downstream shortages.

Closed purchase orders and orders delivered before the applicable change are excluded.

### 4. Predictive What-if Simulation

Previously unseen packaging changes can be evaluated through a separate simulation workflow.

The simulator compares the applicable recorded packaging version against a proposed future version without modifying the source graph.

### 5. Deterministic Recovery Recommendations

Recovery calculations identify the additional whole cases required to satisfy production requirements.

The application reports residual excess units after rounding to whole cases.

### 6. Explainable Graph Intelligence

Every evaluated order is associated with a graph-derived evidence path connecting the supplier, product, purchase order, production batch and customer commitment.

Graphviz visualizations make these dependencies visible to users.

### 7. Persistent Report History

Verified historical analyses are stored in SQLite and can be retrieved through FastAPI and the Streamlit dashboard.

Both historical analyses and simulations support JSON export.

### 8. Human Oversight

PackShift provides recommendations, not autonomous procurement execution.

Proposed changes remain simulations pending human review.

## System Architecture

```mermaid
flowchart TD
    UI[Streamlit Dashboard] --> API[FastAPI]

    API --> NLP[Supplier Notice Pipeline]
    API --> SIM[Proposed Change Simulator]

    NLP --> LLM[Qwen3 via Ollama]
    LLM --> VAL[Pydantic Validation]
    VAL --> GRAPH[Relate CLI]

    SIM --> GRAPH

    GRAPH --> IMPACT[Impact Analysis]
    IMPACT --> REC[Deterministic Recovery Engine]

    REC --> REPORT[Reports and Evidence Paths]
    REPORT --> UI

    NLP --> DB[(SQLite Report History)]
    DB --> API
```

### Design Principles

- Local-first execution.
- No paid LLM API dependency.
- Parameterized graph queries.
- Deterministic numerical calculations.
- Explicit separation between verified and hypothetical changes.
- Human review before operational decisions.

## Judge's Quick Evaluation

The repository includes a synthetic supply-chain graph with two suppliers and associated packaging versions, purchase orders, production batches and customer orders.

### Scenario A — Recorded Packaging Change

Paste the following notice into the dashboard:

> Supplier SUP-002 announces that product BX-200 will change from 12 units per case to 10 units per case, effective December 18, 2026.

Click **Analyze Supplier Impact**.

Expected results:

| Metric | Result |
|---|---:|
| Affected purchase orders | 2 |
| Affected production batches | 2 |
| Affected customer orders | 2 |
| Total shortage | 50 units |
| Additional cases recommended | 5 |
| Excess after recovery | 0 units |

The report can be reopened through Historical Report Management and explored through the dependency graph.

### Scenario B — Previously Unseen Packaging Change

Open the Predictive Packaging Change Simulator.

| Input | Value |
|---|---|
| Supplier ID | SUP-002 |
| Product ID | BX-200 |
| Current units per case | 10 |
| Proposed units per case | 8 |
| Proposed effective date | 2026-12-19 |

Click **Run Impact Simulation**.

| Metric | Baseline | Proposed |
|---|---:|---:|
| Units per case | 10 | 8 |
| Available units | 250 | 200 |
| Required units | 300 | 300 |
| Total shortage | 50 | 100 |
| Additional cases required | 5 | 13 |

The proposed change increases the projected shortage by 50 units.

The simulation also reports four excess units after recovery due to whole-case rounding.

### Scenario C — Safe Rejection

Change the supplier ID to SUP-999.

The simulator should reject the request because the supplier-product relationship cannot be validated against Relate.

## Installation

### Prerequisites

- Python 3.12
- Relate CLI v1.6.0, the version used during development
- Ollama
- Qwen3 1.7B
- Git

Official resources:

- Relate: https://relatedb.ai/
- Ollama: https://ollama.com/
- Python: https://www.python.org/

Install Relate and Ollama using their official platform-specific instructions.

Verify Relate:

```bash
relate --version
```

If Relate is not available on your PATH, specify its executable location:

```bash
export RELATE_BIN="$HOME/.local/bin/relate"
```

### Python Environment

From the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt
```

On Windows, use the corresponding virtual-environment activation command.

### Local AI Model

```bash
ollama pull qwen3:1.7b
```

Ensure Ollama is running. If necessary, start it in a separate terminal:

```bash
ollama serve
```

No paid API key is required.

### Verify Graph Connectivity

```bash
python graph_db.py
```

Expected supplier records:

- SUP-001 — Precision Packaging
- SUP-002 — Delta Packaging

### Start Backend

```bash
python -m uvicorn main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### Start Dashboard

In another terminal, activate the virtual environment and execute:

```bash
python -m streamlit run dashboard.py
```

Open:

http://localhost:8501

The SQLite history database is initialized automatically when the API starts.

## API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Application status |
| GET | /health | Basic service liveness |
| POST | /process-notice | Analyze a recorded supplier change |
| POST | /simulate-change | Evaluate a proposed packaging change |
| GET | /reports | Retrieve saved report summaries |
| GET | /reports/{report_id} | Retrieve a historical report |

### Example Simulation Request

```bash
curl -X POST http://127.0.0.1:8000/simulate-change \
  -H "Content-Type: application/json" \
  -d '{
    "supplier_id": "SUP-002",
    "product_id": "BX-200",
    "old_pack_size": 10,
    "new_pack_size": 8,
    "effective_date": "2026-12-19"
  }'
```

The response contains simulation metadata, order-level calculations, recovery recommendations and graph-derived evidence paths.

## Engineering Validation

PackShift passed its complete 51-test regression suite during development.

| Test category | Passed |
|---|---:|
| Core API | 5/5 |
| Graph impact and validation | 7/7 |
| SQLite persistence | 9/9 |
| Simulation engine | 15/15 |
| Simulation API | 10/10 |
| Playwright browser workflows | 5/5 |
| **Total** | **51/51** |

Latest recorded full-suite execution: 16.05 seconds.

Two non-blocking dependency deprecation warnings were present.

### Run Automated Tests

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
```

Ensure Ollama, FastAPI and Streamlit are running for the complete suite.

```bash
python -m pytest -q
```

Run backend tests independently:

```bash
python -m pytest -q --ignore=test_dashboard.py
```

Run browser tests:

```bash
python -m pytest -v test_dashboard.py --browser chromium
```

## Performance Benchmark

A controlled local benchmark evaluated 30 consecutive executions of the deterministic predictive simulation engine after warm-up.

Hardware: Apple M1 MacBook Air, 8 GB RAM.

| Metric | Measured result |
|---|---:|
| Correct executions | 30/30 |
| Scenario consistency | 100% |
| Mean latency | 19.54 ms |
| Median latency | 16.79 ms |
| P95 latency | 27.16 ms |
| Minimum latency | 16.18 ms |
| Maximum latency | 74.48 ms |

These measurements include graph queries and simulation calculations for the supplied synthetic dataset.

They do not include LLM extraction, browser rendering or large-scale production workloads.

Reproduce the benchmark:

```bash
python benchmark.py
```

Raw measurements:

[evidence/benchmark_results.json](evidence/benchmark_results.json)

## Industry Relevance

GS1 publishes guidance on changes to packaging quantities and the associated product identification requirements.

These standards provide industry context for maintaining packaging versions and evaluating the consequences of supplier changes.

- [GS1 New Zealand — Pack Size Change Guidance](https://support.gs1nz.org/hc/en-us/articles/216411897-How-to-do-a-Pack-Size-Change)
- [GS1 Global — GTIN Management Standard](https://ref.gs1.org/standards/gtin-management/)

Additional documentation:

[evidence/industry_sources.md](evidence/industry_sources.md)

PackShift is inspired by real operational problems but currently uses synthetic demonstration data.

## Technology Stack

| Technology | Responsibility |
|---|---|
| Relate by Neo4j | Local graph storage and connected-context queries |
| Cypher | Temporal validation and multi-hop traversal |
| Ollama + Qwen3 1.7B | Local structured notice extraction |
| Pydantic | Input and schema validation |
| Python | Business rules and deterministic recovery |
| FastAPI | Application API |
| Streamlit | Interactive dashboard |
| SQLite | Historical report persistence |
| Graphviz | Dependency visualization |
| Pytest | Automated engineering validation |
| Playwright | Browser workflow testing |

## Repository Structure

```text
packshift-ai/
├── main.py
├── dashboard.py
├── extractor.py
├── graph_db.py
├── pipeline.py
├── impact_engine.py
├── recovery.py
├── report_generator.py
├── history.py
├── graph_visualizer.py
├── simulation_engine.py
├── simulation_impact.py
├── benchmark.py
├── requirements.txt
├── requirements-dev.txt
├── data/
│   └── packshift.rl
├── evidence/
│   ├── benchmark_results.json
│   └── industry_sources.md
├── test_api.py
├── test_dashboard.py
├── test_history.py
├── test_impact_engine.py
├── test_simulation.py
└── test_simulation_api.py
```

## Responsible AI and Operational Safety

PackShift separates language interpretation from numerical decision-making.

The LLM extracts structured notice information. Relate provides connected business context. Deterministic Python logic calculates shortages and recovery quantities.

Key safeguards include:

- Read-only Relate access.
- Parameterized query values.
- Structured input validation.
- Packaging version verification.
- Conflicting schedule detection.
- Explicit simulation-only metadata.
- Human approval requirements.
- Separate persistence of historical analyses.

The application does not automatically issue purchase orders, modify supplier contracts or approve operational changes.

## Limitations

- The supplied dataset is synthetic.
- The benchmark evaluates one controlled simulation scenario.
- Comprehensive LLM extraction accuracy has not yet been measured.
- Shared inventory and complex allocation relationships are not fully supported.
- Recovery recommendations assume additional supply is available.
- An undated original packaging version is treated as the baseline.
- Conflicting future packaging schedules are rejected conservatively.
- Enterprise authentication, authorization and ERP integrations are outside the current prototype.
- Production-scale graph performance remains unverified.

## Future Direction

- ERP and procurement-system integration.
- Supplier capacity and lead-time modelling.
- Cost-aware recovery optimization.
- Multi-product and shared inventory allocation.
- Document ingestion from real supplier notifications.
- Approval workflows and controlled graph version updates.

## AI Development Disclosure

This project was developed with AI-assisted coding, debugging, testing and documentation support from ChatGPT.

Qwen3 is used as the application's local language model for structured supplier notice extraction.

The developer executed the application, tested its functionality and reviewed the reported results.

## Author

**Prakash Raj K**

Built for the Relate by Neo4j Hackathon 2026.

---

**PackShift AI — From a small packaging change to a complete picture of downstream business impact.**