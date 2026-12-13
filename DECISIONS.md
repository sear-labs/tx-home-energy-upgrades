# Decisions

Lines dated before 2026-12-12 were carried over from `CLAUDE.md` and the README when this log was
started; each date is the one the record gives for the decision, or else when it was recorded there. "Not recorded" means the record does
not say who decided.

2026-12-07 — Tool #3 of the North Texas screening tools is the savings and bill engine, a library (Archetype C); renamed from tx-measure-savings — it predicts savings, while tool #1 (bldg-energy-savings-verify) measures them — Jones
2026-12-07 — Output contract: baseline and post values; annual, monthly and month-hour; weather year with HDD/CDD; a quality column of "measured", "estimated" or "simulated"; bills with fixed charges apart from energy charges; kept stable under SemVer — the calculator and tool #5 build on it — not recorded
2026-12-07 — Annual values are ResStock county means; hourly shapes come from the climate-zone aggregate (DFW is 3A) — ResStock publishes no county time series — not recorded
2026-12-07 — No tariff values ship in the package; a plan carries its own source — reason not recorded — not recorded
2026-12-07 — Hold back the Green Warriors pilot's figures, aggregates included, from this repository; republished with fresh history to drop them from old commits — reason not recorded; decided before the repository went public — Jones
2026-12-07 — Default electricity price is EIA's Texas residential 12-month average, 16.0 ¢/kWh; the Power to Choose median, 13.0 ¢, is the "shopping around" option — reason not recorded — Jones
2026-12-07 — Repository made public — reason not recorded — Jones
2026-12-13 — Project type: PI-led; Jones is first author — the tools are the PI's idea, carried through by the PI with AI tools — Jones
2026-12-13 — Reverses 2026-12-07: the Green Warriors pilot's published aggregates go in the repository: the Final Impact Report's −10.0% (7 homes, Jan–Sep year over year, not weather-normalized) and the re-analysis's −12% (6 homes, full year, weather-normalized), labelled side by side; the winter and summer figures wait for Jones's confirmation — the report is public now — Jones
2026-12-13 — The Green Warriors winter −32% and summer +10% (six homes pooled, from the NTXCEG talk) go in the repository, labelled as pooled and with the note that one all-electric home drives the winter drop — reason not recorded; asked by the Green Warriors chat, answered "Yes" — Jones
