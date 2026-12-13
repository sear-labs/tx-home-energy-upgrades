"""ResStock's seasonal electricity savings for weatherization in Dallas
County single-family homes, for comparison with measured pilot results.

Writes results/tables/resstock_seasonal_dallas.csv (ResStock) and
results/tables/green_warriors_measured.csv (the pilot's published annual,
winter and summer figures, aggregates only; published on Jones's word, 2026-12-13).
"""
from pathlib import Path

import pandas as pd

from tx_home_energy_upgrades import savings_table

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "tables"

REPORT = ("Green Warriors 2024 — South Dallas Weatherization Proof of Concept Pilot: Final Impact Report. SEAR Lab, UT Arlington, for the City of Dallas Office of Environmental Quality and Sustainability, with Green Warriors and Southern Dallas Progress CDC; April 2026. Posted by the City of Dallas with the "
          "Environmental Commission meeting of 10 June 2026 (" + "https://cityofdallas.legistar.com/View.ashx?M=AO&ID=177819&GUID=48f9c314-f9c1-4438-8ee0-1d333438bc29&N=UHJlc2VudGF0aW9uIGE6IEdyZWVuIFdhcnJpb3JzIFJlcG9ydA%3d%3d&G=FA9AD36F-9FB5-4633-8A99-4487E4A1114C" + "); page numbers are the April 2026 report's")
TALK = "SEAR Lab re-analysis, presented at NTXCEG, 14 Nov 2026 (GW scaling talk, slide 9)"
TALK_SEASONAL = ("Jones, E. C., Green Warriors scaling talk, North Texas Clean Energy Group (NTXCEG), 14 Nov 2026, "
                 "slide 9; reproduced by SEAR Lab re-analysis, 13 Dec 2026. Not in the April 2026 Final Impact Report")
POOLED = ("pooled: change in the six occupied homes' combined kWh, not a mean of per-home changes; "
          "before Aug 2023-Jul 2024 (bills and smart meter), after Nov 2024-Oct 2025 (smart meter), "
          "a degree-day model fitted to each period and both evaluated on the same weather; "
          "the slide's weather year is unknown (original script lost)")

# The pilot's measured electricity change, as published. Two different measures of the same pilot:
# keep both, labelled; never present the re-analysis as the report's figure.
MEASURED = [
    {"figure": "report", "elec_change": -0.100, "homes": 7,
     "period": "Jan-Sep 2024 vs Jan-Sep 2025 (9 months)", "weather_normalized": False,
     "metric": "change in the homes' total kWh (61,922 to 55,756)", "source": REPORT + ", p. 2 and Table 3"},
    {"figure": "report_excluding_two_outliers", "elec_change": -0.073, "homes": 5,
     "period": "Jan-Sep 2024 vs Jan-Sep 2025 (9 months)", "weather_normalized": False,
     "metric": "change in the homes' total kWh (52,566 to 48,722); one likely vacant home and one at +18% left out",
     "source": REPORT + ", Table 3"},
    {"figure": "reanalysis", "elec_change": -0.12, "homes": 6,
     "period": "Aug 2023-Jul 2024 vs Nov 2024-Oct 2025 (full years)", "weather_normalized": True,
     "metric": "mean of the six occupied homes' own percentage changes, each home fitted to DFW weather",
     "source": TALK},
    {"figure": "reanalysis_winter_djf", "elec_change": -0.32, "homes": 6,
     "period": "Dec-Feb, before vs after", "weather_normalized": True,
     "metric": POOLED + ". The 2026-12-13 rebuild gives -31% to -36% by weather year. One all-electric home "
               "drives most of the drop; averaged home by home, winter changes only about -1% to -10%",
     "source": TALK_SEASONAL},
    {"figure": "reanalysis_summer_jja", "elec_change": 0.10, "homes": 6,
     "period": "Jun-Aug, before vs after", "weather_normalized": True,
     "metric": POOLED + ". The 2026-12-13 rebuild gives +5% to +12.5% by weather year. Likely more cooling in a "
               "hotter after-period summer that the model does not fully remove; uncertain",
     "source": TALK_SEASONAL},
]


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
    pd.DataFrame(MEASURED).to_csv(OUT / "green_warriors_measured.csv", index=False)
    return t


if __name__ == "__main__":
    main()
