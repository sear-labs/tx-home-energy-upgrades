"""Rooftop solar and a home battery, against a home's hourly load.

PV output: NREL PVWatts v8 (hourly, typical meteorological year from the
NSRDB), called with the key in NREL_API_KEY (environment, else the Windows
user registry), sent in a header and never logged. Results are cached.

Load: the engine's month-hour table (288 rows; each row is a month's total
for that hour of day). It is spread evenly over the days of each month to
make 8,760 hours, so day-to-day swings within a month are lost; on-site use
is somewhat overstated for that reason (noted in every table).

Battery: self-consumption dispatch. Charge from solar surplus, discharge to
the home when solar falls short; no grid charging, no export from the battery.
"""
from __future__ import annotations

import hashlib
import json
import os

import numpy as np
import pandas as pd
import requests

from .sources import cache_dir

PVWATTS = "https://developer.nlr.gov/api/pvwatts/v8.json"
DAYS = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])


def _api_key() -> str:
    k = os.environ.get("NREL_API_KEY")
    if not k and os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            k = winreg.QueryValueEx(h, "NREL_API_KEY")[0]
    if not k:
        raise RuntimeError("NREL_API_KEY is not set")
    return k


def pvwatts_hourly(lat: float, lon: float, kw_dc: float = 1.0, tilt: float = 20.0, azimuth: float = 180.0,
                   losses: float = 14.0, array_type: int = 1, module_type: int = 0) -> pd.Series:
    """Hourly AC output (kWh, 8,760 values) from PVWatts v8. array_type 1 is a
    fixed roof mount; losses 14% is the PVWatts default."""
    params = {"system_capacity": kw_dc, "module_type": module_type, "losses": losses, "array_type": array_type,
              "tilt": tilt, "azimuth": azimuth, "lat": round(lat, 3), "lon": round(lon, 3),
              "timeframe": "hourly", "dataset": "nsrdb"}
    h = hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest()[:12]
    path = cache_dir() / "pvwatts" / f"pvwatts_{h}.json"
    if path.exists():
        js = json.loads(path.read_text())
    else:
        r = requests.get(PVWATTS, params=params, headers={"X-Api-Key": _api_key()}, timeout=120)
        r.raise_for_status()
        js = r.json()
        if js.get("errors"):
            raise RuntimeError(f"PVWatts: {js['errors']}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"inputs": js.get("inputs"), "station_info": js.get("station_info"),
                                    "outputs": {"ac": js["outputs"]["ac"]}, "version": js.get("version")}))
    return pd.Series(np.asarray(js["outputs"]["ac"], dtype=float) / 1000.0, name="pv_kwh")   # W -> kWh per hour


def load_8760(month_hour: pd.DataFrame, column: str = "elec_kwh_post") -> np.ndarray:
    """Spread a month-hour table (month 1-12, hour 0-23, monthly totals) over the days of a non-leap year."""
    mh = month_hour.set_index(["month", "hour"])[column]
    out = []
    for m in range(1, 13):
        per_day = np.array([mh.loc[(m, h)] for h in range(24)]) / DAYS[m - 1]
        out.append(np.tile(per_day, DAYS[m - 1]))
    return np.concatenate(out)


def dispatch(load: np.ndarray, pv: np.ndarray, battery_kwh: float = 0.0, battery_kw: float = 0.0,
             round_trip: float = 0.90, reserve: float = 0.20) -> dict[str, np.ndarray]:
    """Hourly self-consumption dispatch. The battery keeps `reserve` of its
    capacity for outages; round-trip losses are taken on charge."""
    n = len(load)
    imp, exp, used, soc_s = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    soc, floor = battery_kwh, battery_kwh * reserve
    for i in range(n):
        direct = min(load[i], pv[i])
        surplus, short = pv[i] - direct, load[i] - direct
        if surplus > 0 and battery_kwh > 0:
            c = min(surplus, battery_kw, (battery_kwh - soc) / round_trip)
            soc += c * round_trip
            surplus -= c
        if short > 0 and battery_kwh > 0:
            d = min(short, battery_kw, soc - floor)
            d = max(d, 0.0)
            soc -= d
            short -= d
            direct += d
        imp[i], exp[i], used[i], soc_s[i] = short, surplus, direct, soc
    return {"grid_import": imp, "export": exp, "used_on_site": used, "soc": soc_s}


def _month_hour(x: np.ndarray) -> pd.DataFrame:
    idx = pd.date_range("2018-01-01", periods=8760, freq="h")
    return pd.DataFrame({"month": idx.month, "hour": idx.hour, "v": x}).groupby(["month", "hour"]).v.sum().reset_index()


def solar_table(month_hour: pd.DataFrame, lat: float, lon: float, kw_dc: float, battery_kwh: float = 0.0,
                battery_kw: float | None = None, load_column: str = "elec_kwh_post", **pv_kwargs) -> dict:
    """Solar (and optional battery) against a home's load. `month_hour` is the
    engine's table; by default the post-upgrade load, so solar stacks on a
    measure. Returns {"annual", "month_hour"} with baseline (grid purchases
    without solar), PV output, energy used on site, export and grid purchases.
    """
    load = load_8760(month_hour, load_column)
    pv = pvwatts_hourly(lat, lon, kw_dc, **pv_kwargs).values
    bk = battery_kw if battery_kw is not None else battery_kwh / 2.0      # 2-hour battery by default
    d = dispatch(load, pv, battery_kwh, bk)
    mh = _month_hour(load).rename(columns={"v": "elec_kwh_baseline"})
    for k, arr in (("pv_kwh", pv), ("used_on_site_kwh", d["used_on_site"]), ("export_kwh", d["export"]),
                   ("elec_kwh_post", d["grid_import"])):
        mh[k] = _month_hour(arr).v.values
    mh["elec_kwh_savings"] = mh.elec_kwh_baseline - mh.elec_kwh_post
    note = (f"PVWatts v8 {kw_dc} kWdc at ({lat:.3f}, {lon:.3f}); battery {battery_kwh} kWh / {bk} kW, "
            "self-consumption, 20% reserve; load spread evenly over each month's days, so on-site use is "
            "somewhat overstated")
    mh = mh.assign(quality="simulated", notes=note)
    a = mh[["elec_kwh_baseline", "pv_kwh", "used_on_site_kwh", "export_kwh", "elec_kwh_post",
            "elec_kwh_savings"]].sum().to_frame().T
    a["self_consumption_share"] = a.used_on_site_kwh / a.pv_kwh
    if battery_kwh > 0:
        crit = load.mean()
        a["battery_backup_hours_at_average_load"] = battery_kwh / crit if crit > 0 else np.nan
    a = a.assign(quality="simulated", notes=note)
    return {"annual": a, "month_hour": mh}
