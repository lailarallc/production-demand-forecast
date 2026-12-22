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
