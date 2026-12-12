"""OOS correction module.

Public API:
    detect_oos_periods(df)  -> df with added `is_oos` column
    correct_velocity(df)    -> df with added `true_demand` and `insufficient_data` columns

Expected input DataFrame columns:
    sku, store_id, week_ending, units_sold, is_authorized, is_promo

`is_authorized` must already be computed by the caller (from distribution_log) —
this module performs no database access.

Institutional learnings applied here:
- OOS guard clause: authorized-but-zero is OOS; unauthorized-and-zero is NOT.
  (See competitive-shelf-intelligence/docs/solutions/logic-errors/
   price-convention-mismatch-oos-guard-clause-2026-05-28.md)
- Aggregate channels (UNFI-AGG, KEHE-AGG, DTC-AGG) are NEVER flagged OOS.
  Their lumpy bulk cycles produce zero-sale weeks that are not stockouts.

OOS encoding in this dataset:
- Stockouts are encoded as MISSING rows — an authorized store simply has no
  scan_data row for that week. The data contains no zero-sales rows. So OOS
  detection is gap-based: detect_oos_periods reconstructs each (sku, store)
  weekly calendar and inserts a synthetic OOS row for every authorized week
  with no scan row. correct_velocity then fills its true_demand from the
  surrounding weeks (the correction math itself is unchanged).
"""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

_AGGREGATE_STORES = frozenset({"UNFI-AGG", "KEHE-AGG", "DTC-AGG"})


# ---------------------------------------------------------------------------
# Public: detect_oos_periods
# ---------------------------------------------------------------------------

def detect_oos_periods(df: pd.DataFrame) -> pd.DataFrame:
    """Add a boolean `is_oos` column, inserting a row for each OOS (gap) week.

    Stockouts in this dataset are encoded as MISSING rows: an authorized store
    has no scan_data row for the stocked-out week (the data has no zero-sales
    rows). Detection is therefore gap-based:

      1. Build the global weekly calendar (every week_ending present in the data).
      2. For each physical (sku, store_id) pair, take its authorized window
         (first..last week where is_authorized is True).
      3. Any calendar week inside that window with no scan row is OOS. A synthetic
         row is inserted for it: units_sold=0, is_authorized=True, is_promo=False,
         is_oos=True — so correct_velocity can fill its true_demand.

    Existing scan rows are never OOS (the data carries no zero-sales rows).
    Aggregate channels (UNFI-AGG, …) are never gap-filled — their lumpy bulk
    cycles legitimately skip weeks.

    Unlike the previous zero-based detector, this GROWS the row count by the
    number of gap (OOS) weeks. `week_ending` is normalised to datetime64.
    """
    try:
        df = df.copy()
        df["is_oos"] = False
        if df.empty:
            return df

        df["week_ending"] = pd.to_datetime(df["week_ending"])
        weeks = sorted(df["week_ending"].unique())        # global weekly calendar
        pos_of = {w: i for i, w in enumerate(weeks)}
        df["_pos"] = df["week_ending"].map(pos_of)

        is_agg = df["store_id"].isin(_AGGREGATE_STORES)
        gap_rows: list[tuple] = []
        for (sku, store), grp in df[~is_agg].groupby(["sku", "store_id"], sort=False):
            auth = grp[grp["is_authorized"].astype(bool)]
            if auth.empty:
                continue
            lo, hi = int(auth["_pos"].min()), int(auth["_pos"].max())
            present = set(grp["_pos"].tolist())
            gap_rows.extend(
                (sku, store, weeks[p]) for p in range(lo, hi + 1) if p not in present
            )

        df = df.drop(columns=["_pos"])
        if gap_rows:
            gd = pd.DataFrame(gap_rows, columns=["sku", "store_id", "week_ending"])
            gd["units_sold"] = 0.0
            gd["is_authorized"] = True
            gd["is_promo"] = False
            gd["is_oos"] = True
            # carry any remaining columns (e.g. dollars_sold) as NA so concat aligns
            for col in df.columns:
                if col not in gd.columns:
                    gd[col] = pd.NA
            df = pd.concat([df, gd[df.columns]], ignore_index=True)

        return df
    except Exception:
        # Fail closed: is_oos=False everywhere would silently skip the correction.
        logger.exception("detect_oos_periods failed")
        raise


# ---------------------------------------------------------------------------
# Public: correct_velocity
# ---------------------------------------------------------------------------

def correct_velocity(df: pd.DataFrame) -> pd.DataFrame:
    """Add `true_demand` and `insufficient_data` columns to the scan DataFrame.

    For non-OOS rows: true_demand = units_sold.
    For OOS rows:
        base        = median(units_neighbor / S(woy_neighbor))  # deseasonalized
        true_demand = base * S(woy_oos)                         # reseasonalized

    Neighbors: the 3 non-OOS, non-promo weeks immediately before and 3 after the
    OOS block for the same (sku, store_id) pair. Uses fewer than 3 if history is
    short. Each neighbor is DESEASONALIZED by its own week-of-year factor before
    the median is taken — the nearest weeks are already seasonally local, so
    multiplying their raw median by the OOS week's seasonal index would apply the
    season twice. Deseasonalizing first, then reseasonalizing for the OOS week's
    week-of-year, applies the seasonal factor exactly once.

    Seasonal index: per-SKU mean `units_sold` by ISO week-of-year (over
    non-OOS, non-promo weeks) divided by overall per-SKU non-OOS mean.

    Edge cases:
    - Fewer than 3 pre- or post-OOS weeks → use what is available (min 1).
    - All-OOS (sku, store_id) → true_demand = 0, insufficient_data = True.
    - Aggregate channels pass through unchanged (is_oos always False for them).

    The row count is always preserved.
    """
    try:
        df = df.copy()
        df["true_demand"] = df["units_sold"].astype(float)
        df["insufficient_data"] = False

        # Seasonal index per SKU (over non-OOS, non-promo weeks globally)
        seasonal_idx = _compute_seasonal_index(df)

        # Process each (sku, store_id) group independently
        groups = df.groupby(["sku", "store_id"], sort=False)
        corrected_parts: list[pd.DataFrame] = []
        for (sku, store_id), group in groups:
            corrected_parts.append(
                _correct_group(group, seasonal_idx.get(sku, {}))
            )

        result = pd.concat(corrected_parts).sort_index()
        return result
    except Exception:
        # Fail closed: true_demand = units_sold is the suppressed velocity this
        # tool exists to correct.
        logger.exception("correct_velocity failed")
        raise


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _compute_seasonal_index(df: pd.DataFrame) -> dict[str, dict[int, float]]:
    """Build a {sku: {week_of_year: multiplier}} seasonal index.

    Computed over non-OOS, non-promo, non-aggregate rows only.
    Returns {} for SKUs where no clean weeks exist.
    """
    clean_mask = (
        (~df.get("is_oos", pd.Series(False, index=df.index)).astype(bool))
        & (~df.get("is_promo", pd.Series(False, index=df.index)).astype(bool))
        & (~df["store_id"].isin(_AGGREGATE_STORES))
        & (df["units_sold"] > 0)
    )
    clean = df[clean_mask].copy()
    if clean.empty:
        return {}

    clean["_woy"] = pd.to_datetime(clean["week_ending"]).dt.isocalendar().week.astype(int)

    result: dict[str, dict[int, float]] = {}
    for sku, sku_df in clean.groupby("sku", sort=False):
        overall_mean = sku_df["units_sold"].mean()
        if overall_mean == 0:
            continue
        woy_mean = sku_df.groupby("_woy")["units_sold"].mean()
        result[sku] = (woy_mean / overall_mean).to_dict()
    return result


def _correct_group(
    group: pd.DataFrame,
    seasonal_index: dict[int, float],
) -> pd.DataFrame:
    """Correct a single (sku, store_id) group in place.

    Returns the modified group with true_demand and insufficient_data filled.
    """
    group = group.copy().sort_values("week_ending")
    oos_mask = group["is_oos"].astype(bool)

    if not oos_mask.any():
        # No OOS periods — passthrough
        group["true_demand"] = group["units_sold"].astype(float)
        group["insufficient_data"] = False
        return group

    non_oos_idx = group.index[~oos_mask].tolist()

    if not non_oos_idx:
        # All weeks are OOS — cannot correct
        group["true_demand"] = 0.0
        group["insufficient_data"] = True
        return group

    # For neighbor selection, exclude promo weeks to avoid inflating the rolling
    # median with promo-elevated sales. Fall back to all non-OOS weeks only when
    # every non-OOS week is a promo week (rare; ensures we always have neighbors).
    promo_mask = group.get("is_promo", pd.Series(False, index=group.index)).astype(bool)
    non_oos_non_promo_idx = group.index[~oos_mask & ~promo_mask].tolist()
    neighbor_pool = non_oos_non_promo_idx if non_oos_non_promo_idx else non_oos_idx

    # Pre-compute position lookups once (O(n)) rather than inside the OOS loop (O(n²)).
    # neighbor_positions is invariant across OOS rows — compute it once outside the loop.
    positions = list(group.index)
    pos_of = {idx: i for i, idx in enumerate(positions)}
    neighbor_positions = [pos_of[i] for i in neighbor_pool]

    # For each OOS row, find 3 closest non-OOS, non-promo weeks before and after
    for idx in group.index[oos_mask]:
        pos = pos_of[idx]
        before = [positions[p] for p in neighbor_positions if p < pos]
        after  = [positions[p] for p in neighbor_positions if p > pos]

        neighbor_idx = before[-3:] + after[:3]
        if not neighbor_idx:
            group.at[idx, "true_demand"] = 0.0
            group.at[idx, "insufficient_data"] = True
            continue

        # Deseasonalize each neighbor by ITS OWN week-of-year factor before
        # taking the median. The nearest weeks are already seasonally local, so
        # multiplying their raw median by the OOS week's seasonal index again
        # would double-count the season. Deseasonalize → median → reseasonalize
        # for the OOS week applies the seasonal factor exactly once.
        deseasonalized = []
        for nidx in neighbor_idx:
            n_units = float(group.at[nidx, "units_sold"])
            n_woy = int(pd.Timestamp(group.at[nidx, "week_ending"]).isocalendar().week)
            n_s = seasonal_index.get(n_woy, 1.0)
            if not n_s or n_s <= 0:
                n_s = 1.0
            deseasonalized.append(n_units / n_s)

        base_level = float(np.median(deseasonalized))

        woy = int(pd.Timestamp(group.at[idx, "week_ending"]).isocalendar().week)
        s_idx = seasonal_index.get(woy, 1.0)

        group.at[idx, "true_demand"] = max(0.0, base_level * s_idx)
        group.at[idx, "insufficient_data"] = False

    return group
