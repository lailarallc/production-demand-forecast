"""The S&OP grid lists the most urgent SKU first and tags every deadline flag."""

import pathlib

import pandas as pd

from app.tabs import sop_view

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
    flag = next(c for c in sop_view._COLUMN_DEFS if c.get("field") == "deadline_flag")
    script = (ASSETS / "dashAgGridComponentFunctions.js").read_text("utf-8")
    assert f"dagcomponentfuncs.{flag['cellRenderer']} =" in script


def test_every_flag_has_a_tag_style():
    css = (ASSETS / "flag-tags.css").read_text("utf-8")
    for flag in ("PAST_DUE", "CRITICAL", "WARNING", "OK"):
        assert f"[data-flag='{flag}']" in css
