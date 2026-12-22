"""Tables must stay readable at 375px, with no column squeezed."""

import pathlib

import pandas as pd

from app.tabs import scenario_controls, sop_view

ASSETS = pathlib.Path(__file__).parent.parent / "app/assets"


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
    product = next(c for c in grid.columnDefs if c.get("field") == "product_name")
    assert product["minWidth"] >= 180
    assert not grid.dashGridOptions.get("suppressHorizontalScroll")


def test_urgent_table_labels_every_cell_so_phones_can_stack_it():
    sop = pd.DataFrame([{
        "sku": "CHP-AS-001", "product_name": "Sauce", "stockout_date": "2025-12-06",
        "decision_deadline": "2025-09-27", "days_until_deadline": -35,
        "deadline_flag": "PAST_DUE", "shared_line_conflict": False,
    }])
    results = scenario_controls._build_results(sop, sop, 0.1, 0, 0)
    table = _find(
        results, lambda n: getattr(n, "className", None) == "stacked-table"
    )
    head, body = table.children
    headers = [th.children for th in head.children.children]
    labels = [getattr(td, "data-label", None) for td in body.children[0].children]
    assert labels == [None if h == "Product" else h for h in headers]


def test_narrow_grids_have_a_stacked_column_with_a_renderer():
    stacked = next(c for c in sop_view._COLUMN_DEFS if c.get("colId") == "stacked")
    assert stacked["hide"], "wide grids must not show it"
    script = (ASSETS / "dashAgGridComponentFunctions.js").read_text("utf-8")
    assert f"dagcomponentfuncs.{stacked['cellRenderer']} =" in script
    assert "'stacked'" in (ASSETS / "grid-stack.js").read_text("utf-8")
