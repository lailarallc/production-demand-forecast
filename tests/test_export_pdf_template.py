"""The Decision Brief PDF template renders no em or en dashes.

app/data.py::export_sop_pdf renders app/templates/export_pdf.html with Jinja2
and hands the HTML to WeasyPrint. WeasyPrint is not needed here: the visible
text is fixed once the template renders. Comments (HTML and CSS) are not
rendered into the PDF, so they are stripped before the check.
"""

import pathlib
import re

from jinja2 import Environment, FileSystemLoader

TEMPLATES = pathlib.Path(__file__).parent.parent / "app" / "templates"

DASH_PATTERNS = [
    "–", "—",
    "&mdash;", "&ndash;",
    "&#8212;", "&#8211;", "&#x2014;", "&#x2013;",
]


def _render(**overrides):
    # Mirrors the keyword arguments export_sop_pdf passes to tmpl.render.
    context = dict(
        generated_at="2026-12-12 09:30",
        scenario_label="Scenario: promo +20%, +50 doors",
        total_skus=2,
        need_action=1,
        critical_conflicts=1,
        sop_rows=[
            {
                "sku": "CH-001", "product_name": "Smoked Tomato Jam",
                "product_line": "Preserves", "weekly_forecast_mean": "412",
                "stockout_label": "3 Feb 2027", "deadline_label": "9 Dec 2026",
                "days_left": "-3", "deadline_flag": "PAST_DUE",
                "shared_line_conflict": True, "line_abbrev": "PRS",
                "css_class": "past-due",
            },
            {
                "sku": "CH-002", "product_name": "Fig Mostarda",
                "product_line": "Condiments", "weekly_forecast_mean": "118",
                "stockout_label": "n/a", "deadline_label": "n/a",
                "days_left": "n/a", "deadline_flag": "OK",
                "shared_line_conflict": False, "line_abbrev": "CND",
                "css_class": "ok",
            },
        ],
        hero_svg=None,
    )
    context.update(overrides)
    env = Environment(loader=FileSystemLoader(str(TEMPLATES)), autoescape=True)
    return env.get_template("export_pdf.html").render(**context)


def _strip_comments(html):
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    return re.sub(r"/\*.*?\*/", "", html, flags=re.S)


def test_rendered_brief_has_no_em_or_en_dash_when_scenario_applied():
    visible = _strip_comments(_render())
    found = {p: visible.count(p) for p in DASH_PATTERNS if p in visible}
    assert found == {}


def test_rendered_brief_has_no_em_or_en_dash_when_baseline():
    visible = _strip_comments(_render(scenario_label="Baseline"))
    assert not any(p in visible for p in DASH_PATTERNS)


def test_header_subtitle_uses_pipe_separator():
    html = _render(scenario_label="Baseline")
    assert "Cinderhaven Provisions LLC | Generated 2026-12-12 09:30 | Baseline" in html
