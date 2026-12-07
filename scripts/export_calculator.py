"""Precomputed engine results for a static web calculator:
python scripts/export_calculator.py  ->  results/web/calculator.json

- annual: every Texas county x housing type x heating fuel x measure, the same
  numbers savings_table()["annual"] gives (checked against it below);
- monthly: 12-value arrays for the NCTCOG counties, from the climate zone's
  aggregate shape (all heating fuels; see the README on why that misleads for
  gas-heated homes' seasonal pattern);
- solar (optional, --solar): PVWatts kWh per kW-DC by month for the NCTCOG
  counties, and self-consumption shares for a few example systems.

Sample rule (the engine's): a county with fewer than 30 applicable ResStock
dwellings of that housing type and fuel uses its climate zone within Texas;
`scope` says which. Rows whose final sample is still under 30 are flagged
`low_sample`; combinations with no dwellings at all are left out.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("TX_HOME_ENERGY_UPGRADES_CACHE", str(ROOT / "data" / "raw" / "external"))

from tx_home_energy_upgrades import savings_table, sources  # noqa: E402
from tx_home_energy_upgrades.engine import ELEC, GAS, KWH_PER_THERM, shape_shares  # noqa: E402
from tx_home_energy_upgrades.measures import MEASURES  # noqa: E402

OUT = ROOT / "results" / "web" / "calculator.json"
SHOW = [("weatherization", "Weatherization (air sealing, attic insulation, duct sealing)"),
        ("heat_pump", "Heat pump (ducted, cold-climate)"),
        ("heat_pump_water_heater", "Heat pump water heater"),
        ("windows", "ENERGY STAR windows"),
        ("ev_level2", "Electric vehicle with Level 2 charging (adds load)")]
HOUSING = [("single_family_detached", "Single-family detached"), ("single_family_attached", "Single-family attached"),
           ("multifamily_2_4", "Apartment, 2-4 units"), ("multifamily_5plus", "Apartment, 5+ units"),
           ("mobile_home", "Mobile home")]
FUELS = [("Natural Gas", "Gas heat"), ("Electricity", "Electric heat")]
NCTCOG = {"Collin": "085", "Dallas": "113", "Denton": "121", "Ellis": "139", "Erath": "143", "Hood": "221",
          "Hunt": "231", "Johnson": "251", "Kaufman": "257", "Navarro": "349", "Palo Pinto": "363", "Parker": "367",
          "Rockwall": "397", "Somervell": "425", "Tarrant": "439", "Wise": "497"}
MIN_N = 30


def _wsum(d: pd.DataFrame, by: str) -> pd.DataFrame:
    w = d["weight"]
    g = pd.DataFrame({by: d[by], "w": w, "e0": d[ELEC] * w, "e1": d[f"{ELEC}_post"] * w,
                      "g0": d[GAS] * w, "g1": d[f"{GAS}_post"] * w}).groupby(by)
    s = g.sum()
    s["n"] = g.size()
    return s


def annual_rows(base: pd.DataFrame, county_names: dict[str, str]) -> list[dict]:
    zone_of = base.groupby("in.county")["in.ashrae_iecc_climate_zone_2004"].agg(lambda x: x.mode().iloc[0])
    rows = []
    for measure, _ in SHOW:
        up = MEASURES[measure][0]
        upg = sources.annual_results("TX", up)
        m = base.merge(upg[["bldg_id", "applicability", ELEC, GAS]], on="bldg_id", suffixes=("", "_post"))
        m = m[m["applicability_post"]]
        for housing, _ in HOUSING:
            rtype = sources.HOUSING_TYPES[housing][0]
            for fuel, _ in FUELS:
                sel = m[(m["in.geometry_building_type_recs"] == rtype) & (m["in.heating_fuel"] == fuel)]
                by_c, by_z = _wsum(sel, "in.county"), _wsum(sel, "in.ashrae_iecc_climate_zone_2004")
                for g, zone in zone_of.items():
                    nc = int(by_c.n.get(g, 0))
                    if nc >= MIN_N:
                        s, scope = by_c.loc[g], "county"
                    elif zone in by_z.index:
                        s, scope = by_z.loc[zone], f"climate zone {zone} (county had {nc})"
                    else:
                        continue
                    w = s.w
                    rows.append({"fips": g[1:3] + g[4:7], "county": county_names.get(g[1:3] + g[4:7]),
                                 "housing": housing, "fuel": fuel, "measure": measure, "resstock_upgrade": up,
                                 "base_kwh": round(s.e0 / w, 1), "post_kwh": round(s.e1 / w, 1),
                                 "base_therms": round(s.g0 / w / KWH_PER_THERM, 2),
                                 "post_therms": round(s.g1 / w / KWH_PER_THERM, 2),
                                 "n": int(s.n), "scope": scope, "low_sample": bool(s.n < MIN_N),
                                 "climate_zone": zone, "quality": "simulated"})
        print(measure, len(rows), flush=True)
    return rows


def monthly_arrays(rows: list[dict]) -> list[dict]:
    out, cache = [], {}
    nct = set("48" + f for f in NCTCOG.values())
    for r in rows:
        if r["fips"] not in nct:
            continue
        key = (r["climate_zone"], r["housing"], r["resstock_upgrade"])
        if key not in cache:
            cache[key] = shape_shares(*key)
        sh = cache[key]
        rec = {k: r[k] for k in ("fips", "housing", "fuel", "measure")}
        for label, col in (("base", "baseline"), ("post", "post")):
            rec[f"{label}_kwh"] = [round(r[f"{label}_kwh"] * v, 1) for v in sh[f"{col}_elec"].sum(axis=1)]
            rec[f"{label}_therms"] = [round(r[f"{label}_therms"] * v, 2) for v in sh[f"{col}_gas"].sum(axis=1)]
        out.append(rec)
    return out


def check(rows: list[dict]) -> None:
    """The vectorised annual rows must equal savings_table for a few cases."""
    for measure, housing, fuel, fips in [("weatherization", "single_family_detached", "Natural Gas", "48113"),
                                         ("heat_pump", "single_family_detached", "Natural Gas", "48113"),
                                         ("weatherization", "mobile_home", "Electricity", "48425")]:
        a = savings_table(measure, housing, fips, heating_fuel=fuel)["annual"].iloc[0]
        r = next(x for x in rows if (x["measure"], x["housing"], x["fuel"], x["fips"]) == (measure, housing, fuel, fips))
        assert abs(r["base_kwh"] - a.elec_kwh_baseline) < 0.1 and abs(r["post_therms"] - a.gas_therm_post) < 0.01, (r, a)
        assert r["n"] == a.n_samples, (r["n"], a.n_samples)
    print("annual rows match savings_table")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-monthly", action="store_true")
    args = ap.parse_args()
    base = sources.annual_results("TX", 0)
    names = {}
    tracts = ROOT.parent / "tx-energy-burden-screen" / "results" / "tables" / "tracts.csv"   # county names
    if tracts.exists():
        t = pd.read_csv(tracts, usecols=["tract", "county"], dtype=str)
        names = dict(zip(t.tract.str[:5], t.county))
    rows = annual_rows(base, names)
    check(rows)
    doc = {
        "about": ("Predicted savings, NREL ResStock 2025 Release 1 (AMY2018), weighted means of applicable dwellings. "
                  "Average homes, not a prediction for any one home. Produced by tx-home-energy-upgrades."),
        "resstock_release": sources.DATASET,
        "sample_rule": f"county with fewer than {MIN_N} applicable dwellings uses its climate zone (scope says so); "
                       "low_sample marks a final sample under 30; combinations with none are left out",
        "measures": [{"key": k, "label": lab, "resstock_upgrade": MEASURES[k][0]} for k, lab in SHOW],
        "housing_types": [{"key": k, "label": lab} for k, lab in HOUSING],
        "fuels": [{"key": k, "label": lab} for k, lab in FUELS],
        "units": {"kwh": "kWh per year", "therms": "therms per year (Atmos bills in Ccf: Ccf = therms / 1.037)"},
        "annual": rows,
    }
    if not args.no_monthly:
        doc["monthly_note"] = ("NCTCOG counties only. Monthly values spread each annual figure with the climate "
                               "zone's aggregate shape for the housing type, all heating fuels, so a gas-heated "
                               "home's seasonal split is approximate.")
        doc["monthly"] = monthly_arrays(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, separators=(",", ":"), allow_nan=False))
    print(OUT, OUT.stat().st_size // 1024, "KB", len(rows), "annual rows", len(doc.get("monthly", [])), "monthly")


if __name__ == "__main__":
    main()
