# tx-home-energy-upgrades

Predicted energy savings and bill changes from home energy upgrades (heat pump, weatherization, windows, heat pump water heater, EV Level 2 charging), by housing type and Texas county, from NREL ResStock 2025 Release 1 (AMY2018).

It is a library, imported by:
- the measure savings and bill calculator, built by the Green Warriors chat;
- the neighbourhood and multifamily targeting screen (`tx-energy-burden-screen`).

Status: **0.4.0, under development.** Renamed from `tx-measure-savings` in 0.3.0. It predicts savings; the measured-savings tool is `bldg-energy-savings-verify`.

0.4.0 added two things:
- rooftop solar and a home battery;
- user-entered estimates of household energy outside the building: propane cylinders and gasoline.

## Install

    pip install -e ".[dev]"

## Use

```python
from tx_home_energy_upgrades import savings_table, ElectricPlan, annual_bill_change

r = savings_table("weatherization", "single_family_detached", "Dallas", heating_fuel="Natural Gas")
r["annual"]       # 1 row: baseline, post and savings (kWh, therms), % change, samples, HDD/CDD, quality, notes
r["monthly"]      # 12 rows
r["month_hour"]   # 288 rows (month x hour of day; values sum to the annual total)

plan = ElectricPlan("my checked plan", {"REP base": 0.0, "TDU customer and metering": 0.0},
                    energy_per_kwh=0.0, source="tariff and date you checked")
annual_bill_change(r["month_hour"], plan, "elec")   # fixed and energy charges kept separate
```

- **Measures:** see `tx_home_energy_upgrades.MEASURES`; each maps to a ResStock upgrade number.
- **Housing types:** `single_family_detached`, `single_family_attached`, `multifamily_2_4`, `multifamily_5plus`, `mobile_home`.
- **Counties:** by name, 5-digit FIPS or GISJOIN.

### Solar, battery and household estimates

```python
from tx_home_energy_upgrades import solar_table, propane_cylinders, gasoline, household_table

s = solar_table(r["month_hour"], lat=32.77, lon=-96.78, kw_dc=6, battery_kwh=13.5)   # stacks on the measure
s["annual"]       # baseline grid kWh, PV output, used on site, exported, grid kWh after, self-consumption share
annual_bill_change(s["month_hour"], plan, "elec")   # export priced at plan.export_credit_per_kwh

household_table(propane_cylinders(6), gasoline(miles_per_week=250, mpg=25))
```

- **Solar:** hourly output from NREL PVWatts v8 (typical-year NSRDB weather). It needs `NREL_API_KEY`, and results are cached.
  - It is netted hour by hour against the engine's load, by default the post-upgrade load, so solar stacks on a measure.
  - The load is spread evenly over each month's days, so on-site use is somewhat overstated.
- **Battery:** self-consumption dispatch.
  - It charges from solar surplus and discharges when solar falls short.
  - It never charges from the grid and keeps 20% in reserve for outages.
  - By default it is a 2-hour battery (kW = kWh / 2).
- **Export credit:** set per plan. Many Texas retail plans pay none, which makes a battery worth more.
- **Propane cylinders and gasoline:** values the user enters (refills a year; gallons a week, or miles and mpg), converted with EIA heat contents.
  - Every value is labelled `estimated`.
  - They are household energy and cost, not building savings: upgrades don't change them.
  - Home energy burden in `tx-energy-burden-screen` stays home-only (Jones, 2026-12-07).
- **Example:** a gas-heated single-family home in Dallas after weatherization, with 6 kW of panels.
  - The panels make about 9,000 kWh a year.
  - Without a battery, 59% of it is used at home. A 13.5 kWh battery raises that to 90%, an upper bound given the averaged load.

## How the numbers are made

- **Annual:** the weighted mean over the county's ResStock dwellings of that housing type (optionally one heating fuel) to which the upgrade applies. Fewer than 30 such dwellings falls back to the county's climate zone, and `sample_scope` says so.
- **Monthly and hourly:** each annual value is spread with a shape.
  - **`shape="climate_zone"` (default):** the climate zone's aggregate for the housing type and upgrade, all heating fuels. ResStock publishes no county time series.
  - **`shape="sample"`:** a weighted sample (default 40) of the county's own applicable dwellings with the same heating fuel. It downloads about 11 MB per dwelling. Use it whenever heating fuel matters.
- **Weather:** AMY2018. HDD and CDD (base 65 °F) come from the county weather file ResStock used.
- **Quality:** every value is `simulated`, the vocabulary of the lab's RAID ledger. `to_ledger()` converts a table to the ledger's long format.
- **Bills:** no tariff values ship with the package. Pass a plan built from a tariff you have checked. A gas customer charge counts as saved only when gas service is removed.

## Seasonal savings, Dallas County

`python scripts/validate_green_warriors.py` writes `results/tables/resstock_seasonal_dallas.csv`: ResStock's annual, winter and summer electricity change for weatherization measures in Dallas County single-family homes. It also writes `results/tables/green_warriors_measured.csv`, the Green Warriors pilot's published electricity change, aggregates only. The two measures below come from the same South Dallas pilot but are not the same number, so both are kept and labelled.

| Measured (Green Warriors pilot) | Homes | Period | Weather-normalized | Electricity |
|---|---:|---|---|---:|
| [Final Impact Report](https://cityofdallas.legistar.com/View.ashx?M=AO&ID=177819&GUID=48f9c314-f9c1-4438-8ee0-1d333438bc29&N=UHJlc2VudGF0aW9uIGE6IEdyZWVuIFdhcnJpb3JzIFJlcG9ydA%3d%3d&G=FA9AD36F-9FB5-4633-8A99-4487E4A1114C) (April 2026), p. 2 and Table 3 | 7 | Jan–Sep 2024 vs Jan–Sep 2025 | no | −10.0% |
| Same, two outlier homes left out | 5 | same | no | −7.3% |
| SEAR Lab re-analysis, NTXCEG talk (14 Nov 2026) | 6 occupied | full year before vs after | yes | −12% |
| Same talk, winter (Dec–Feb), six homes **pooled** | 6 occupied | winter before vs after | yes | −32% |
| Same talk, summer (Jun–Aug), six homes **pooled** | 6 occupied | summer before vs after | yes | +10% |

The report is the City of Dallas's posted copy (Environmental Commission, 10 June 2026); page and table numbers are from the April 2026 report and have not been checked against the City's copy. The report's figure covers nine months and is not adjusted for weather; 2025 was about 2 °F cooler. The re-analysis figure is the average of the six homes' own weather-normalized changes, not their combined kWh (a 2026-12-13 rebuild of the analysis gives −9.5% to −12.2% by weather year). The winter and summer figures are the other kind: the six homes' combined kWh. They come from the talk, not the report; the talk's weather year is unknown, and the rebuild gives −31% to −36% for winter and +5% to +12.5% for summer. **One all-electric home drives most of the winter drop**: averaged home by home, winter changes only about −1% to −10%. The summer rise is likely more cooling in a hotter summer after the retrofit that the model does not fully remove, so treat it as uncertain.

ResStock, Dallas County, gas-heated single-family. The monthly shape comes from 30 of the county's own gas-heated dwellings (`shape="sample"`):

| Upgrade | Annual | Winter (DJF) | Summer (JJA) |
|---|---:|---:|---:|
| Air sealing (11) | −6.1% | −1.2% | −9.0% |
| Attic insulation (12) | −3.4% | −0.2% | −4.8% |
| Air sealing + attic + duct sealing (15) | −17.6% | +3.1% | −26.8% |

- **ResStock puts gas-heated homes' electricity savings in summer, from less air conditioning.**
- **The default all-fuel shape is misleading here:** it shows winter savings of −11% to −22%, because the climate zone aggregate mixes in electrically heated homes.
- Upgrade numbers belong to ResStock 2025 Release 1. Other releases number their packages differently, so every table carries `resstock_release`.

## Web calculator export

`python scripts/export_calculator.py` writes `results/web/calculator.json` for a static calculator page:
- **Annual:** every Texas county × housing type × heating fuel × measure (12,580 rows), checked against `savings_table`. Counties with fewer than 30 dwellings use their climate zone (`scope`); `low_sample` marks a final sample under 30.
- **Monthly:** 12-value arrays for the 16 NCTCOG counties, spread with the climate zone's all-fuel shape.
- **Solar:** `python scripts/export_solar.py` writes `results/web/solar_nctcog.json`: PVWatts kWh per kW-DC by month for each NCTCOG county, and 4, 6, 8 and 10 kW examples (no battery or 13.5 kWh) against single-family loads before and after each measure.
- **Tariff defaults:** `docs/tariffs-dfw-2026-12.json` (Oncor, retail, Atmos Mid-Tex), each cited and dated. The default electricity price is EIA's Texas residential 12-month average, 16.0¢/kWh (Jones, 2026-12-07); the Power to Choose median, 13.0¢, is the "shopping around" option.

## Data

Downloads cache to `$TX_HOME_ENERGY_UPGRADES_CACHE` (default `~/.cache/tx-home-energy-upgrades`), about 40–80 MB per upgrade per state plus about 65 MB per shape file. Inputs are never modified.

Deliberately committed: `results/tables/` (small validation outputs).

## Tests

`pytest` runs offline on synthetic data. `RUN_NETWORK_TESTS=1 pytest` also downloads ResStock and runs one end-to-end case.

## Licence

MIT. ResStock data: NREL, End-Use Load Profiles for the U.S. Building Stock, ResStock 2025 Release 1 (Open Energy Data Initiative).

## Contributions

Jones: Conceptualization, Methodology, Software, Formal analysis, Data curation, Validation, Resources, Writing – original draft, Writing – review & editing, Supervision, Project administration.
AI tools: Claude Opus 5.5 (Anthropic) — wrote the code, gathered and checked the data sources, ran the analysis and drafted the documentation; directed and reviewed by Jones.
