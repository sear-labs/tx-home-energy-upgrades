# Changelog

## Unreleased

- The Green Warriors pilot's published electricity change is now in the repository (`results/tables/green_warriors_measured.csv`, README): the Final Impact Report's −10.0% and the SEAR Lab re-analysis's −12%, labelled; and the talk's winter −32% and summer +10% (six homes pooled), with the note that one all-electric home drives the winter drop.

## 0.4.0 (2026-12-07)

- `solar_table()`: rooftop PV from NREL PVWatts v8 netted hourly against the engine's load, with an optional self-consumption battery. Returns PV output, energy used on site, exports and grid purchases.
- `ElectricPlan.export_credit_per_kwh`; bills credit exported solar.
- `propane_cylinders()`, `gasoline()`, `household_table()`: user-entered household energy outside the building, quality `estimated`.

## 0.3.0 (2026-12-07)

- **Renamed** from `tx-measure-savings` to `tx-home-energy-upgrades`, both the repository and the package (`import tx_home_energy_upgrades`). There are no API changes. The cache variable is now `TX_HOME_ENERGY_UPGRADES_CACHE`, and the old name still works. Tag `v0.2.0` keeps the old name.

## 0.2.0 (2026-12-07)

- `savings_table(..., shape="sample")`: monthly and hourly shapes from a weighted sample of the county's own dwellings with the same heating fuel, built from ResStock per-building time series.
- A `resstock_release` column on every table, so upgrade numbers cannot be read against another release.
- Validation re-run with fuel-specific shapes. Gas-heated Dallas homes save electricity mostly in summer in ResStock; the all-fuel shape had shown winter savings.

## 0.1.0 (2026-12-07)

- First version. `savings_table()` for nine measures (ResStock 2025 R1 upgrades) by housing type and Texas county: annual, monthly and month-hour baseline, post and savings, with weather year, HDD/CDD, quality and notes.
- `ElectricPlan`, `GasPlan` and bill functions, with fixed and energy charges kept separate and time-of-use support.
- `to_ledger()` converts tables to the RAID ledger long format.
- Seasonal ResStock savings for Dallas County (`scripts/validate_green_warriors.py`); pilot figures stay local.
