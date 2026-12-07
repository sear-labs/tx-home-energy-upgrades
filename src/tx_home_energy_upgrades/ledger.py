"""Melt the engine's wide tables into the RAID ledger's long format, so they
join with metered data (sear-labs/raid-ledger-baseline, ledger.py ENERGY_COLS).
"""
from __future__ import annotations

import pandas as pd

ENERGY_COLS = ["event_id", "device_id", "seq", "datetime_utc", "source_type", "source_id", "metric",
               "value", "unit", "quality", "notes"]
QUALITY = ("measured", "estimated", "simulated")
VALUE_COLS = {
    "elec_kwh_baseline": "kWh", "elec_kwh_post": "kWh", "elec_kwh_savings": "kWh",
    "gas_therm_baseline": "therm", "gas_therm_post": "therm", "gas_therm_savings": "therm",
    "pv_kwh": "kWh", "used_on_site_kwh": "kWh", "export_kwh": "kWh",
}


def to_ledger(table: pd.DataFrame, event_id: str, source_id: str = "resstock_2025_r1_amy2018") -> pd.DataFrame:
    """One row per value. Monthly rows are stamped at the first of the month
    (2018, the AMY weather year); annual rows at 2018-01-01."""
    bad = set(table["quality"]) - set(QUALITY)
    if bad:
        raise ValueError(f"quality must be one of {QUALITY}, got {bad}")
    cols = [c for c in VALUE_COLS if c in table]
    long = table.melt(id_vars=[c for c in table if c not in cols], value_vars=cols, var_name="metric")
    month = long["month"] if "month" in long else 1
    hour = long["hour"] if "hour" in long else 0
    t = pd.to_datetime(pd.DataFrame({"year": 2018, "month": month, "day": 1, "hour": hour}))
    prefix = long["measure"] + "|" + long["housing_type"] + "|" + long["county"] + "|"
    out = pd.DataFrame({
        "event_id": event_id, "device_id": None, "seq": range(len(long)),
        "datetime_utc": t.dt.strftime("%Y-%m-%dT%H:%M:%SZ"), "source_type": "model", "source_id": source_id,
        "metric": prefix + long["metric"], "value": long["value"], "unit": long["metric"].map(VALUE_COLS),
        "quality": long["quality"], "notes": long["notes"],
    })
    return out[ENERGY_COLS]
