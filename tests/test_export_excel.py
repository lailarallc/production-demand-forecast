"""The Excel download follows the design system's header rule and keeps its row fills."""

import io

import openpyxl
import pandas as pd

from app.constants import CHICAGO, SURFACE_FAIL, SURFACE_PASS, SURFACE_WARN
from app.data import export_sop_excel


def _rgb(color):
    return color.lstrip("#").lower()


def test_headers_use_the_design_system_font_and_rows_keep_their_fills():
    flags = {"PAST_DUE": SURFACE_FAIL, "CRITICAL": SURFACE_FAIL,
             "WARNING": SURFACE_WARN, "OK": SURFACE_PASS}
    sop = pd.DataFrame({"sku": list("ABCD"), "deadline_flag": list(flags)})
    brief, params = openpyxl.load_workbook(io.BytesIO(export_sop_excel(sop)))

    for cell in [*brief[1], *params[1]]:
        assert (cell.font.name, cell.font.sz, cell.font.b) == ("Source Sans Pro", 11, True)
    for cell in brief[1]:
        assert cell.font.color.rgb[-6:].lower() == "ffffff"
        assert cell.fill.fgColor.rgb[-6:].lower() == _rgb(CHICAGO)
    for row, fill in zip(brief.iter_rows(min_row=2, max_row=5), flags.values(), strict=True):
        assert {c.fill.fgColor.rgb[-6:].lower() for c in row} == {_rgb(fill)}


def test_layout_freezes_headers_fits_names_and_aligns_headers_with_their_columns():
    longest = "Cinderhaven Small-Batch Tomato Sauce"
    sop = pd.DataFrame({
        "sku": ["A", "B"], "product_name": ["Salsa", longest], "deadline_flag": "OK",
        "weekly_forecast_mean": 100.4, "current_inventory": 5, "days_until_deadline": 7,
        "stockout_date": pd.Timestamp("2025-12-06"),
        "decision_deadline": pd.Timestamp("2025-09-27"),
    })
    brief, params = openpyxl.load_workbook(io.BytesIO(export_sop_excel(sop)))

    assert (brief.freeze_panes, params.freeze_panes) == ("A2", "A2")
    assert brief.sheet_properties.tabColor.rgb[-6:].lower() == _rgb(CHICAGO)
    assert params.sheet_properties.tabColor is None
    assert brief.column_dimensions["B"].width > len(longest)
    for head, value in zip(brief[1], brief[2], strict=True):
        right = value.is_date or isinstance(value.value, (int, float))
        assert head.alignment.horizontal == ("right" if right else "left"), head.value


def test_scenario_sheet_columns_fit_their_longest_value():
    sop = pd.DataFrame({"sku": ["A"], "deadline_flag": ["OK"]})
    _, params = openpyxl.load_workbook(io.BytesIO(export_sop_excel(sop)))
    for col in params.columns:
        longest = max(len(str(cell.value)) for cell in col)
        assert params.column_dimensions[col[0].column_letter].width > longest
