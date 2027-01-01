"""The CSV holds the table as the grid shows it, and it is the page's only download."""

import csv
import io

from app.tabs import sop_view


def _row(sku, **extra):
    shown = [c["field"] for c in sop_view._COLUMN_DEFS if not c.get("hide")]
    return {**{f: f"{sku}-{f}" for f in shown}, "sku": sku, "product_name": 'Sauce, "hot"', **extra}


def test_csv_keeps_the_grid_columns_headings_and_order():
    rows = [_row("B", not_shown=1), _row("A", not_shown=2)]
    got = list(csv.reader(io.StringIO(sop_view.sop_csv(rows))))
    assert got[0] == [c["headerName"] for c in sop_view._COLUMN_DEFS if not c.get("hide")]
    assert [r[0] for r in got[1:]] == ["B", "A"]
    assert got[1][1] == 'Sauce, "hot"'


def test_layout_offers_the_csv_and_no_excel_or_pdf():
    page = str(sop_view.layout())
    assert "sop-export-csv-btn" in page
    assert "xlsx" not in page and ".pdf" not in page
