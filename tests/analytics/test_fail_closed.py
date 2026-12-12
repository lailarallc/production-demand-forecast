"""The public analytics functions fail closed.

Each one used to catch any exception and return a quiet default: every SKU
flagged "OK", no shared-line conflicts, no OOS weeks, uncorrected velocity, or an
empty forecast. A bug then looked like a healthy plan. They now log and re-raise,
so the data layer shows "no data" and the precompute script aborts before it
writes a snapshot.

Covered: detect_oos_periods, correct_velocity, build_rolling_forecast,
compute_stockout_date, compute_decision_deadline, detect_shared_line_conflicts.
"""

from __future__ import annotations

import pandas as pd
import pytest

from app.analytics.capacity import (
    compute_decision_deadline,
    compute_stockout_date,
    detect_shared_line_conflicts,
)
from app.analytics.forecast import build_rolling_forecast
from app.analytics.oos_correction import correct_velocity, detect_oos_periods

_AS_OF = pd.Timestamp("2025-11-01")
# A frame with none of the columns any analytics function needs.
_BROKEN = pd.DataFrame({"unexpected": [1, 2, 3]})


def test_detect_oos_periods_raises_when_input_is_malformed():
    with pytest.raises(KeyError):
        detect_oos_periods(_BROKEN)


def test_correct_velocity_raises_when_input_is_malformed():
    # units_sold present, grouping keys absent: the old handler returned
    # true_demand = units_sold, the uncorrected velocity.
    with pytest.raises(KeyError):
        correct_velocity(pd.DataFrame({"units_sold": [1.0, 0.0, 2.0]}))


def test_build_rolling_forecast_raises_when_input_is_malformed():
    with pytest.raises(KeyError):
        build_rolling_forecast(_BROKEN, forecast_from_week="2025-11-01")


def test_compute_stockout_date_raises_when_input_is_malformed():
    with pytest.raises(KeyError):
        compute_stockout_date(_BROKEN, pd.DataFrame(), pd.DataFrame())


def test_decision_deadline_raises_when_lead_time_missing():
    sop = pd.DataFrame({"sku": ["A"], "stockout_date": [pd.Timestamp("2025-12-01")]})
    # sku_config without lead_time_weeks: the old handler returned deadline_flag "OK".
    config = pd.DataFrame({"sku": ["A"]})
    with pytest.raises(KeyError):
        compute_decision_deadline(sop, config, as_of_date=_AS_OF)


def test_shared_line_conflicts_raises_when_flag_missing():
    sop = pd.DataFrame({"sku": ["A"]})  # no deadline_flag column
    config = pd.DataFrame({"sku": ["A"], "line_id": ["L1"]})
    with pytest.raises(KeyError):
        detect_shared_line_conflicts(sop, config)


def _patch_live_sop_inputs(monkeypatch, data_module, config):
    monkeypatch.setattr(data_module, "_LIVE_COMPUTE", True)
    weeks = pd.date_range("2025-11-08", periods=12, freq="7D")
    forecast = pd.DataFrame({
        "sku": "A", "week_ending": weeks, "forecast_units": 10.0,
        "is_projected": True, "forecast_method": "stl",
    })
    monkeypatch.setattr(data_module, "get_forecast", lambda **kw: forecast)
    monkeypatch.setattr(data_module, "get_sku_inventory",
                        lambda: pd.DataFrame({"sku": ["A"], "on_hand_units": [5.0]}))
    monkeypatch.setattr(data_module, "get_production_schedule", lambda: pd.DataFrame(
        columns=["sku", "line_id", "scheduled_week", "quantity_units", "status"]))
    monkeypatch.setattr(data_module, "get_sku_config", lambda: config)


def test_sop_summary_is_empty_when_deadline_step_fails(monkeypatch, caplog):
    """Live path: a capacity failure yields an empty summary, never all-OK rows."""
    from app import data as data_module

    good = pd.DataFrame({"sku": ["A"], "line_id": ["L1"], "product_name": ["x"],
                         "product_line": ["y"], "lead_time_weeks": [4]})
    # Control: the same inputs with lead_time_weeks present produce a row.
    _patch_live_sop_inputs(monkeypatch, data_module, good)
    assert len(data_module.get_sop_summary.__wrapped__(0.0, 0, 0)) == 1

    # Config missing lead_time_weeks makes compute_decision_deadline fail.
    _patch_live_sop_inputs(monkeypatch, data_module, good.drop(columns=["lead_time_weeks"]))
    with caplog.at_level("ERROR"):
        result = data_module.get_sop_summary.__wrapped__(0.0, 0, 0)
    assert result.empty
    assert "compute_decision_deadline failed" in caplog.text


def _boom(*args, **kwargs):
    raise RuntimeError("analytics failure")


def test_get_true_demand_is_empty_when_oos_correction_fails(monkeypatch):
    from app import data as data_module

    scan = pd.DataFrame({"sku": ["A"], "store_id": ["S1"],
                         "week_ending": [pd.Timestamp("2025-11-01")], "units_sold": [3.0]})
    monkeypatch.setattr(data_module, "get_scan_data", lambda sku=None: scan)
    monkeypatch.setattr(data_module, "correct_velocity", _boom)
    assert data_module.get_true_demand.__wrapped__().empty


def test_get_forecast_is_empty_when_forecast_engine_fails(monkeypatch):
    from app import data as data_module

    monkeypatch.setattr(data_module, "_LIVE_COMPUTE", True)
    demand = pd.DataFrame({"sku": ["A"], "store_id": ["S1"],
                           "week_ending": [pd.Timestamp("2025-11-01")], "true_demand": [3.0]})
    monkeypatch.setattr(data_module, "get_true_demand", lambda sku=None: demand)
    monkeypatch.setattr(data_module, "build_rolling_forecast", _boom)
    assert data_module.get_forecast.__wrapped__().empty
