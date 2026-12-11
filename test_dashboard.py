
from playwright.sync_api import Page, expect


BASE_URL = "http://localhost:8501"


def test_dashboard_loads(page: Page):

    page.goto(BASE_URL)

    expect(
        page.get_by_role(
            "heading",
            name="Predictive Packaging Change Simulator"
        )
    ).to_be_visible(timeout=30000)


def test_simulation_form_visible(page: Page):

    page.goto(BASE_URL)

    expect(
        page.get_by_role(
            "button",
            name="Run Impact Simulation"
        )
    ).to_be_visible(timeout=30000)


def test_successful_simulation(page: Page):

    page.goto(BASE_URL)

    page.get_by_role(
        "button",
        name="Run Impact Simulation"
    ).click(timeout=30000)

    expect(
        page.get_by_text(
            "Impact simulation completed.",
            exact=True
        )
    ).to_be_visible(timeout=60000)

    expect(
        page.get_by_role(
            "heading",
            name="Predictive Impact Results"
        )
    ).to_be_visible()

    expect(
        page.get_by_role(
            "heading",
            name="Order-level Impact Comparison"
        )
    ).to_be_visible()


def test_simulation_graph(page: Page):

    page.goto(BASE_URL)

    page.get_by_role(
        "button",
        name="Run Impact Simulation"
    ).click(timeout=30000)

    expect(
        page.get_by_role(
            "heading",
            name="Simulated Dependency Graph"
        )
    ).to_be_visible(timeout=60000)


def test_human_approval_warning(page: Page):

    page.goto(BASE_URL)

    page.get_by_role(
        "button",
        name="Run Impact Simulation"
    ).click(timeout=30000)

    expect(
        page.get_by_text(
            "SIMULATION ONLY — Human approval required.",
            exact=False
        )
    ).to_be_visible(timeout=60000)
