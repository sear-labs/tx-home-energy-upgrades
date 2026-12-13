# tx-home-energy-upgrades conventions

The portable standard governs this repo. Read it before working here:
https://github.com/sear-labs/code-standard    canonical - same from any machine

# Part 11 - This project specifically

**Archetype C** (library). Tool #3 of the North Texas screening tools (Jones,
2026-12-07): the savings and bill engine. The Green Warriors chat builds the
user-facing calculator, Texas TRM deemed savings and pilot calibration on top
of it; `tx-energy-burden-screen` (#5) imports it. Renamed from tx-measure-savings
(Jones, 2026-12-07): it predicts; tool #1 (bldg-energy-savings-verify) measures.

**Output contract (agreed with the Green Warriors chat, 2026-12-07):**
baseline and post values, not just savings; annual, monthly (12) and
month-hour (24 x 12); weather year with HDD/CDD; a `quality` column using
exactly "measured" / "estimated" / "simulated" (RAID ledger,
sear-labs/raid-ledger-baseline ledger.py); bills with fixed charges separate
from energy charges. Keep this contract stable: SemVer, CHANGELOG.

**Decisions:**

- ResStock publishes no county time series: annual values are county means,
  shapes come from the climate-zone aggregate (DFW is 3A). Say so in `notes`.
- No tariff values ship in the package. A plan carries its own source.
- The Green Warriors pilot is "the Green Warriors pilot (City of Dallas OEQS
  sponsor, Southern Dallas Progress CDC delivery partner)". Use only its
  published aggregates, never household data.
- **The pilot's published aggregates may be committed** (Jones, 2026-12-13: the
  report is public now; "be sure to get the right ones from GW"). This reverses the
  2026-12-07 holdback. Carry the report's −10.0% (7 homes, Jan–Sep year over year,
  not weather-normalized) and the re-analysis's −12% (6 homes, full year,
  weather-normalized) side by side, labelled; never call 12% the report's figure.
  The winter −32% / summer +10% are published too (Jones, 2026-12-13, "Yes",
  relayed by the Green Warriors chat). They are POOLED six-home kWh, unlike the
  per-home −12%; keep the note that one all-electric home drives the winter drop
  and that the summer rise is uncertain. Figures and citations came from the
  Green Warriors chat.

**Four-axes answers (standard Part 2c):** actively developed, one writer
for now, not in a syncing folder, published to `sear-labs` (public since 2026-12-07, fresh history).
