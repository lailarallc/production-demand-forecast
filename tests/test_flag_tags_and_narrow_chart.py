"""Flags are tags on plain rows; the phone chart keeps the data and overlaps nothing."""

import pandas as pd
import pytest

from app.tabs import scenario_controls, sop_view

FLAGS = ["PAST_DUE", "CRITICAL", "WARNING", "OK"]


def _rows(show_baseline):
    ranked = pd.DataFrame([{
        "sku": f"S{i}", "product_name": "Sauce", "stockout_date": "2025-12-06",
        "decision_deadline": "2025-09-27", "days_until_deadline": i,
        "deadline_flag": f, "baseline_flag": f,
    } for i, f in enumerate(FLAGS)])
    table = scenario_controls._urgent_table(ranked, show_baseline=show_baseline)
    return table.children[1].children


@pytest.mark.parametrize("show_baseline", [False, True])
def test_urgent_rows_are_plain_and_every_flag_is_a_tag(show_baseline):
    for flag, row in zip(FLAGS, _rows(show_baseline)):
        assert row.style["backgroundColor"] == "#ffffff"
        tags = [c.children for c in row.children[5:]]
        assert len(tags) == 1 + show_baseline
        for tag in tags:
            assert (tag.className, getattr(tag, "data-flag")) == ("flag-tag", flag)


@pytest.fixture
def charts(monkeypatch):
    weeks = pd.date_range("2025-11-08", periods=12, freq="7D")
    monkeypatch.setattr("app.data.get_forecast", lambda **k: pd.DataFrame({
        "sku": "S1", "week_ending": weeks, "forecast_units": 100.0, "is_projected": True}))
    monkeypatch.setattr("app.data.get_sku_inventory", lambda: pd.DataFrame(
        {"sku": ["S1"], "on_hand_units": [350.0]}))
    monkeypatch.setattr("app.data.get_production_schedule", pd.DataFrame)

    def build(**dates):
        panel = sop_view._build_detail_panel({"sku": "S1", **dates}, {})
        wide, narrow = panel.children[1].children
        assert (wide.className, narrow.className) == ("chart-wide", "chart-narrow")
        return wide.figure, narrow.figure
    return build


def test_narrow_chart_keeps_every_point_and_drops_only_the_number_labels(charts):
    wide, narrow = charts(stockout_date="2025-11-29", decision_deadline="2025-09-20")
    for a, b in zip(wide.data, narrow.data, strict=True):
        assert (list(a.x), list(a.y), a.name) == (list(b.x), list(b.y), b.name)
    assert wide.data[1].text and narrow.data[1].text is None
    assert "text" not in narrow.data[1].mode
    assert narrow.layout.legend.y < 0


def test_narrow_chart_labels_sit_above_the_plot_on_separate_rows(charts):
    _, narrow = charts(stockout_date="2025-11-29", decision_deadline="2025-11-22")
    labels = {a.text: a for a in narrow.layout.annotations}
    assert all(a.yanchor == "bottom" and a.yshift > 0 for a in labels.values())
    assert labels["Decision Deadline"].yshift - labels["Stockout"].yshift >= 26


def test_narrow_chart_works_without_a_stockout(charts):
    _, narrow = charts()
    assert not narrow.layout.annotations
