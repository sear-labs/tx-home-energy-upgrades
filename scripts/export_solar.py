"""Rooftop solar for the web calculator (NCTCOG counties):
python scripts/export_solar.py  ->  results/web/solar_nctcog.json

- pv_kwh_per_kw_month: NREL PVWatts v8 output per kW-DC by month at each
  county's internal point (Census gazetteer), fixed roof mount, 20 degree tilt,
  south-facing, 14% losses (PVWatts defaults otherwise).
- examples: 4, 6, 8 and 10 kW systems against single-family detached homes, gas or
  electric heat, with no upgrade or after each measure, with no battery or a
  13.5 kWh battery: PV output, energy used at home, export, and the
  self-consumption share. Loads are the engine's month-hour tables spread
  evenly over each month's days, so on-site use is somewhat overstated.

Needs NREL_API_KEY (about 80 PVWatts calls; results are cached).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("TX_HOME_ENERGY_UPGRADES_CACHE", str(ROOT / "data" / "raw" / "external"))

from tx_home_energy_upgrades import savings_table, solar_table  # noqa: E402
from tx_home_energy_upgrades.solar import _month_hour, pvwatts_hourly  # noqa: E402

OUT = ROOT / "results" / "web" / "solar_nctcog.json"
GAZ = ROOT / "data" / "raw" / "external" / "census" / "2023_Gaz_counties_national.txt"
NCTCOG = ["085", "113", "121", "139", "143", "221", "231", "251", "257", "349", "363", "367", "397", "425", "439", "497"]
MEASURES = ["weatherization", "heat_pump", "heat_pump_water_heater", "windows", "ev_level2"]
SIZES, BATTERIES = [4.0, 6.0, 8.0, 10.0], [0.0, 13.5]


def main() -> None:
    g = pd.read_csv(GAZ, sep="\t", dtype={"GEOID": str})
    g.columns = [c.strip() for c in g.columns]
    g = g[g.GEOID.isin(["48" + c for c in NCTCOG])]
    counties, examples = [], []
    for r in g.itertuples():
        lat, lon = float(r.INTPTLAT), float(r.INTPTLONG)
        pv1 = pvwatts_hourly(lat, lon, 1.0).values
        monthly = _month_hour(pv1).groupby("month").v.sum().round(1).tolist()
        counties.append({"fips": r.GEOID, "county": r.NAME.replace(" County", ""), "lat": round(lat, 4),
                         "lon": round(lon, 4), "pv_kwh_per_kw_month": monthly,
                         "pv_kwh_per_kw_year": round(sum(monthly), 1)})
        for fuel in ("Natural Gas", "Electricity"):
            for measure in MEASURES:
                mh = savings_table(measure, "single_family_detached", r.GEOID, heating_fuel=fuel)["month_hour"]
                loads = [("none", "elec_kwh_baseline"), (measure, "elec_kwh_post")]
                for upgrade, col in loads:
                    if upgrade == "none" and measure != MEASURES[0]:
                        continue                      # the no-upgrade load is the same for every measure
                    for kw, bat in [(k, b) for k in SIZES for b in BATTERIES]:
                        a = solar_table(mh, lat, lon, kw, battery_kwh=bat, load_column=col)["annual"].iloc[0]
                        examples.append({"fips": r.GEOID, "housing": "single_family_detached", "fuel": fuel,
                                         "upgrade": upgrade, "kw_dc": kw, "battery_kwh": bat,
                                         "load_kwh": round(a.elec_kwh_baseline, 1), "pv_kwh": round(a.pv_kwh, 1),
                                         "used_on_site_kwh": round(a.used_on_site_kwh, 1),
                                         "export_kwh": round(a.export_kwh, 1),
                                         "grid_kwh_after": round(a.elec_kwh_post, 1),
                                         "self_consumption_share": round(a.self_consumption_share, 3)})
        print(r.NAME, flush=True)
    doc = {
        "about": ("Rooftop solar, NREL PVWatts v8 (typical-year NSRDB weather), against NREL ResStock 2025 R1 "
                  "average-home loads. Produced by tx-home-energy-upgrades."),
        "pv_settings": {"array": "fixed roof mount", "tilt_deg": 20, "azimuth_deg": 180, "losses_pct": 14,
                        "location": "county internal point, Census 2023 gazetteer"},
        "battery": ("self-consumption: charges from solar surplus, discharges when solar falls short, never charges "
                    "from the grid, keeps 20% in reserve, 2-hour (kW = kWh / 2), 90% round trip"),
        "caveat": ("Loads are spread evenly over each month's days, so energy used at home is somewhat overstated. "
                   "Exported energy earns only what your plan pays for it, often nothing in Texas."),
        "counties": counties,
        "examples": examples,
    }
    OUT.write_text(json.dumps(doc, separators=(",", ":"), allow_nan=False))
    print(OUT, OUT.stat().st_size // 1024, "KB", len(counties), "counties", len(examples), "examples")


if __name__ == "__main__":
    main()
