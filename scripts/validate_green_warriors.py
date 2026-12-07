"""ResStock's seasonal electricity savings for weatherization in Dallas
County single-family homes, for comparison with measured pilot results.

Writes results/tables/resstock_seasonal_dallas.csv (ResStock only; committed).

Pilot figures are never committed (Jones, 2026-12-07). If a local, gitignored
data/raw/green_warriors_aggregates.json exists ({"annual", "winter_djf",
"summer_jja"} as fractional changes), the comparison is also written to
data/processed/validation_green_warriors.csv, which is gitignored too.
"""
import json
from pathlib import Path

import pandas as pd

from tx_home_energy_upgrades import savings_table

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "tables"
LOCAL = ROOT / "data" / "raw" / "green_warriors_aggregates.json"


def main() -> pd.DataFrame:
    rows = []
    cases = [(m, fuel, shape) for m in ["weatherization", "air_sealing", "attic_insulation"]
             for fuel, shape in [("Natural Gas", "sample"), ("Natural Gas", "climate_zone"), (None, "climate_zone")]]
    for measure, fuel, shape in cases:
            r = savings_table(measure, "single_family_detached", "Dallas", heating_fuel=fuel, shape=shape,
                              shape_sample=30)
            a, m = r["annual"].iloc[0], r["monthly"]

            def pct(months, m=m):
                sel = m.month.isin(months)
                return m.loc[sel, "elec_kwh_post"].sum() / m.loc[sel, "elec_kwh_baseline"].sum() - 1

            rows.append({"measure": measure, "resstock_release": a.resstock_release, "upgrade": int(a.upgrade),
                         "heating_fuel": fuel or "all", "monthly_shape": shape,
                         "n_samples": int(a.n_samples), "elec_kwh_baseline": round(a.elec_kwh_baseline),
                         "resstock_annual": round(a.elec_pct_change, 3),
                         "resstock_winter_djf": round(pct([12, 1, 2]), 3),
                         "resstock_summer_jja": round(pct([6, 7, 8]), 3)})
    t = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "resstock_seasonal_dallas.csv", index=False)
    print(t.to_string(index=False))
    if LOCAL.exists():
        m = json.loads(LOCAL.read_text())
        v = t.assign(**{f"measured_{k}": m[k] for k in ("annual", "winter_djf", "summer_jja")})
        (ROOT / "data" / "processed").mkdir(parents=True, exist_ok=True)
        v.to_csv(ROOT / "data" / "processed" / "validation_green_warriors.csv", index=False)
        print("comparison written to data/processed/ (local only)")
    return t


if __name__ == "__main__":
    main()
