"""Tables must stay readable at 375px: scroll sideways, never squeeze a column."""

import pandas as pd

from app.tabs import scenario_controls, sop_view


def _find(node, match):
    if match(node):
        return node
    children = getattr(node, "children", None)
    for child in children if isinstance(children, (list, tuple)) else [children]:
        if child is not None and not isinstance(child, str):
            found = _find(child, match)
            if found is not None:
                return found
    return None


def test_product_column_keeps_its_width_and_the_grid_can_scroll():
    grid = _find(sop_view.layout(), lambda n: getattr(n, "id", None) == "sop-grid")
    product = next(c for c in grid.columnDefs if c["field"] == "product_name")
    assert product["minWidth"] >= 180
    assert not grid.dashGridOptions.get("suppressHorizontalScroll")


def test_urgent_table_sits_in_the_scroll_wrapper():
    sop = pd.DataFrame([{
        "sku": "CHP-AS-001", "product_name": "Sauce", "stockout_date": "2025-12-06",
        "decision_deadline": "2025-09-27", "days_until_deadline": -35,
        "deadline_flag": "PAST_DUE", "shared_line_conflict": False,
    }])
    results = scenario_controls._build_results(sop, sop, 0.0, 0, 0)
    wrapper = _find(
        results, lambda n: getattr(n, "className", None) == "urgent-table-scroll"
    )
    assert type(wrapper.children).__name__ == "Table"
