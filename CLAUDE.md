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
- **No pilot figures in this repo, aggregates included** (Jones, 2026-12-07,
  before going public). They live in gitignored `data/raw/green_warriors_aggregates.json`.
  The repo was republished with fresh history to drop them from old commits.

**Four-axes answers (standard Part 2c):** actively developed, one writer
for now, not in a syncing folder, published to `sear-labs` (public since 2026-12-07, fresh history).
