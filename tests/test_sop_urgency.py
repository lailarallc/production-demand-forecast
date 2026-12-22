"""The S&OP grid lists the most urgent SKU first and tags every deadline flag."""

import pathlib

import pandas as pd
import pytest

from app.tabs import scenario_controls, sop_view

ASSETS = pathlib.Path(__file__).parent.parent / "app/assets"


def test_past_due_first_ties_by_sku_and_no_deadline_last():
    sop = pd.DataFrame({
        "sku": ["A", "E", "D", "C", "B"],
        "days_until_deadline": [None, 7, -21, -42, -21],
    })
    out = sop_view._sort_by_urgency(sop)
    assert list(out["sku"]) == ["C", "B", "D", "E", "A"]
    assert list(out.columns) == list(sop.columns)


def test_flag_column_uses_a_renderer_that_exists():
    flag = next(c for c in sop_view._COLUMN_DEFS if c["field"] == "deadline_flag")
    script = (ASSETS / "dashAgGridComponentFunctions.js").read_text("utf-8")
    assert f"dagcomponentfuncs.{flag['cellRenderer']} =" in script


def test_every_flag_has_a_tag_style():
    css = (ASSETS / "flag-tags.css").read_text("utf-8")
    for flag in ("PAST_DUE", "CRITICAL", "WARNING", "OK"):
        assert f"[data-flag='{flag}']" in css


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize("doors", [0, 500])
def test_most_urgent_table_breaks_ties_by_sku_whatever_the_row_order(seed, doors):
    """Nine SKUs tie for the last two places, as they do live with 500 new doors."""
    sop = pd.DataFrame({
        "sku": [f"T{i}" for i in range(1, 10)] + ["Z4", "Z3", "Z2", "Z1"],
        "days_until_deadline": [-56] * 9 + [-63, -63, -70, -77],
        "deadline_flag": "PAST_DUE", "shared_line_conflict": False,
        "stockout_date": "2025-11-15", "decision_deadline": "2025-09-06",
        "product_name": "Sauce",
    }).sample(frac=1, random_state=seed)
    results = scenario_controls._build_results(sop, sop, 0.0, doors, 0)
    table = next(c for c in results.children
                 if getattr(c, "className", None) == "stacked-table")
    shown = [row.children[0].children for row in table.children[1].children]
    assert shown == ["Z1", "Z2", "Z3", "Z4", "T1", "T2"]


def test_grid_uses_the_design_system_colours():
    css = (ASSETS / "grid-overrides.css").read_text("utf-8")
    for name, token in (("selected-row-background-color", "--ll-chicago-85"),
                        ("row-hover-color", "--ll-chicago-95"),
                        ("odd-row-background-color", "--ll-canvas"),
                        ("header-background-color", "--ll-chicago-20"),
                        ("header-foreground-color", "--ll-paper")):
        assert f"--ag-{name}: var({token})" in css
