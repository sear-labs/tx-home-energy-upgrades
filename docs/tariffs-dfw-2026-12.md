# DFW residential energy tariffs, December 2026

**Machine-readable, dated:** `docs/tariffs-dfw.json` (version 2) holds every rate as periods with effective-from and effective-to dates, including Oncor's January 2027 rate (Rider IS ends after December 2026). `tariffs-dfw-2026-12.json` is the earlier single-value version.

Compiled 2026-12-07 for the home energy calculator. Every figure was read from the
document cited unless it is marked *derived* (worked out here from cited figures) or
*secondary*. "Tariff" means a rate on file with a regulator. "Typical" means a market or
average price.

## 1. Oncor Electric Delivery: residential delivery (TDU) charges

Rate Schedule 6.1.1.1.1 *Residential Service*, Tariff for Retail Delivery Service. Oncor
bills these to the retail electric provider, which passes them through. Base rates come from
the Docket 58306 base rate case: the PUCT order was issued 2026-04-17 and the rates took
effect 2026-06-01.

| Component | Value | Unit | Effective | Kind |
|---|---|---|---|---|
| Customer charge | 1.48 | $/month | 2026-06-01 | tariff |
| Metering charge | 2.58 | $/month | 2026-06-01 | tariff |
| **Fixed total** | **4.06** | $/month | | tariff |
| Distribution system charge | 0.036043 | $/kWh | 2026-06-01 | tariff |
| Rider TCRF (transmission cost recovery) | 0.021669 | $/kWh | 2026-10-04 | tariff |
| Rider DCRF (distribution cost recovery) | 0.005755 | $/kWh | 2026-10-04 | tariff |
| Rider IS (interim surcharge, Docket 58306; ends Dec 2026) | 0.003633 | $/kWh | 2026-08-01 | tariff |
| Rider EECRF (energy efficiency) | 0.001487 | $/kWh | 2026-03-01 | tariff |
| Rider RCE (rate case expense, Docket 58306; about 1 year) | 0.000086 | $/kWh | 2026-06-01 | tariff |
| Rider NDC (nuclear decommissioning) | 0.000000 | $/kWh | 2025-12-15 | tariff |
| **Per-kWh total, Oct–Nov 2026** | **0.068673** | $/kWh | 2026-10-04 | tariff |
| Rider MG (mobile generation, billed in December only) | 0.001027 | $/kWh | Dec 1 row | tariff |
| **Per-kWh total, December 2026** | **0.069700** | $/kWh | 2026-12-01 | tariff |
| TDU charges on a 1,000 kWh bill, December 2026 | 73.76 | $/month | 2026-12-01 | tariff (PUCT report) |
| Per-kWh total after Rider IS ends (Jan 2027), other riders unchanged | 0.065040 | $/kWh | projection | *derived* |

Notes:

- The base schedule has no separate per-kWh transmission system charge. Transmission cost
  above the level set in base rates is recovered through Rider TCRF.
- The PUCT's monthly report "as of December 1, 2026" gives Oncor residential as $1.48 +
  $2.58 + 6.9700 ¢/kWh, and $73.76 on a 1,000 kWh bill. That equals the Oct 4 total plus
  Rider MG at 0.001027, so the components and the PUCT figure agree.
- **Recent and pending changes.** The new base rates started 2026-06-01. They cut the fixed
  charge from $4.23 to $4.06 (the earlier figure is *secondary*). The TCRF was 0.019046 from
  2026-08-01 and moved to 0.021669 on 2026-10-04. The DCRF was zero from 2026-06-01 and moved
  to 0.005755 on 2026-10-04. Rider IS lasts "through December 2026". The EECRF resets each
  March 1, and the TCRF and DCRF are updated periodically, so expect changes in 2027. Docket
  56211, named in the request, is CenterPoint Houston's rate case, not Oncor's. Oncor's rate
  case is Docket 58306.

## 2. Typical retail electricity price (Oncor area / Texas)

| Measure | Value | Unit | Period | Includes TDU? | Kind |
|---|---|---|---|---|---|
| EIA Texas residential average price, latest month | 15.91 | ¢/kWh | Sep 2026 (preliminary) | yes (all-in revenue / sales) | typical |
| EIA Texas residential, same month a year earlier | 15.77 | ¢/kWh | Sep 2025 | yes | typical |
| EIA Texas residential, latest 12 months (revenue / sales) | 16.00 | ¢/kWh | Oct 2025–Sep 2026 | yes | typical, *derived* from EIA-861M |
| EIA Texas residential, year to date | 16.01 | ¢/kWh | Jan–Sep 2026 | yes | typical |
| Power to Choose, Oncor, median of fixed-rate 12-month offers at 1,000 kWh (n = 90 plans, 39 retailers; prepaid and time-of-use excluded) | 13.0 | ¢/kWh | listings read 2026-12-07 | yes (EFL average price includes TDU pass-through) | typical |
| same, interquartile range | 12.1–13.5 | ¢/kWh | 2026-12-07 | yes | typical |
| same, excluding plans with usage credits or minimum-usage fees (n = 70) | 13.0 (IQR 12.3–13.6) | ¢/kWh | 2026-12-07 | yes | typical |
| Implied energy-only part (PTC median minus Dec 2026 Oncor TDU at 1,000 kWh, 7.376 ¢) | ~5.6 | ¢/kWh | Dec 2026 | no | typical, *derived* |

Notes:

- EIA is a statewide figure. It includes co-ops, municipal utilities and non-ERCOT areas as
  well as competitive-area customers, and it is a realised average over all plan types,
  including older contracts and variable plans. The 12-month figure is total residential
  revenue divided by total sales for TX in the EIA-861M file. The Jan–Sep 2026 months are
  preliminary.
- The Power to Choose figure comes from the site's public CSV export (all plans, filtered to
  the Oncor TDU). No ZIP code, personal data or account was needed. The `kwh1000` field is
  the EFL average price at 1,000 kWh. It includes Oncor's charges, and it can be pulled down
  by bill credits that apply at exactly 1,000 kWh (the lowest was 6.3 ¢). The median is
  robust to these, as the row without credit plans shows.
- For a calculator: about 13 ¢/kWh is a defensible *new-contract* price, and 16 ¢/kWh is
  what Texas households actually paid on average over the past 12 months.

## 3. Atmos Energy Mid-Tex Division: residential gas (Rate R)

Mid-Tex has four Rate R tariffs, by jurisdiction. Most DFW suburbs are **RRM cities**
(Fort Worth, Arlington, Plano, Irving, Frisco, Carrollton, Mesquite, Lewisville and others;
see the RRM schedule's Exhibit A). The City of Dallas has its own rates (Rider DARR). ATM
cities are mostly outside the core metro. In the DFW area they include Balch Springs, Heath,
Princeton, Granbury, Sanger and Hickory Creek.

| Rate R | Customer charge | CEE surcharge | IRA | Total fixed $/mo | Consumption $/Ccf | Effective | RRC tariff no. | Kind |
|---|---|---|---|---|---|---|---|---|
| RRM cities | 24.35 | 0.05 | – | **24.40** | **1.03839** | bills on/after 2026-10-01 | 31465 | tariff |
| City of Dallas | 37.50 | 0.05 | – | **37.55** | **0.70921** | bills on/after 2026-07-01 | 29899 | tariff |
| ATM cities | 25.00 | 0.05 | 10.59 | **35.64** | **0.78025** | services on/after 2026-07-01 | 33012 | tariff |
| Unincorporated | 35.50 | 0.05 | 10.72 | **46.27** | **0.49289** | services on/after 2026-07-01 | 29849 | tariff |

Riders:

| Rider | Value | Unit | Effective | Kind |
|---|---|---|---|---|
| Rider GCR, residential total (gas cost + pipeline cost + CRR), latest month | 1.13015 | $/Ccf | Dec 2026 bills | tariff (monthly factor) |
| Rider GCR, residential, 12-month simple average | 1.14587 | $/Ccf | Jan–Dec 2026 | *derived* from Atmos 13-month history |
| Rider GCR, residential, 12-month simple average | 1.13635 | $/Ccf | Dec 2025–Nov 2026 | *derived* |
| of which Customer Rate Relief (CRR, Winter Storm Uri securitisation), non-taxable | 0.1130 | $/Ccf | since 2026-10-01 (0.2140 Jun–Sep 2026; 0.1200 before) | tariff |
| Rider SUR, RRM cities: FIN48 refund | −0.14 | $/month | bills on/after 2026-11-01, 12 months | tariff |
| Rider SUR, RRM cities: MAOP hydrostatic testing | +0.30 | $/month | bills on/after 2026-11-01, about 12 months | tariff |
| Rider SUR, Dallas: FIN48 refund | −0.15 | $/month | bills on/after 2026-06-01, 12 months | tariff |
| Rider SUR, Dallas: rate case expense | +0.01 | $/month | bills on/after 2025-08-01, about 36 months | tariff |
| Rider WNA | ± per bill, heating season only (city-specific heat/base-load factors) | – | – | tariff (formula) |
| Rider FF (franchise fee) | city-specific, passed through; not in unincorporated areas | – | – | tariff (pass-through) |
| Rider TAX (state gross receipts and other taxes) | city-specific | – | bills on/after 2026-06-01 | tariff (pass-through) |

Monthly Rider GCR, residential $/Ccf (Atmos 13-month history): Dec-25 1.01589, Jan-26
1.01419, Feb 1.16939, Mar 1.12729, Apr 1.13689, May 1.12289, Jun 1.22089, Jul 1.21540,
Aug 1.21520, Sep 1.21590, Oct 1.09025, Nov 1.09205, Dec-26 1.13015.

The 12-month averages are unweighted. A usage-weighted average would lean toward the
winter months.

A typical bill (*derived*), at Atmos's own average residential use of 40.7 Ccf/month (from
the 2026 RRM public notice), before franchise fee, gross receipts tax and WNA, at the
December 2026 GCR:

- RRM city: 24.40 + 40.7 × (1.03839 + 1.13015) + 0.16 = **$112.82/month** (2.17 $/Ccf all-in
  volumetric).
- Dallas: 37.55 + 40.7 × (0.70921 + 1.13015) − 0.14 = **$112.27/month**.

1 Mcf = 10 Ccf. Converting Ccf to therms needs Atmos's BTU factor, which was not collected
here.

## Citations

1. Oncor Electric Delivery Company LLC, *Tariff for Retail Delivery Service*: Table of
   Contents rev. 22 (eff. 2026-06-01); Sheet 1.1 Residential Service rev. 11 (eff.
   2026-06-01); Rider NDC rev. 4 (eff. 2025-12-15); Rider TCRF rev. 53 (eff. 2026-10-04);
   Rider EECRF rev. 20 (eff. 2026-03-01); Rider DCRF rev. 12 (eff. 2026-10-04); Rider RCE
   rev. 6 (eff. 2026-06-01); Rider MG rev. 2 (eff. 2026-06-01); Rider IS rev. 1 (eff.
   2026-08-01). Read 2026-12-07.
   https://www.oncor.com/content/dam/oncorwww/documents/about-us/regulatory/tariff-and-rate-schedules/Tariff%20for%20Retail%20Delivery%20Service.pdf.coredownload.pdf
   (the PUCT's TDU rates page links this same file as Oncor's tariff of service).
2. Public Utility Commission of Texas, *Transmission and Distribution Utility Rates*,
   "Residential as of December 01, 2026". https://www.puc.texas.gov/industry/electric/rates/tdr.aspx
   ; and *Oncor Electric Delivery Company LLC – PUCT Monthly Report, As of December 1,
   2026*. https://ftp.puc.texas.gov/public/puct-info/industry/electric/rates/tdr/tdu/Oncor_Rate_Report.pdf
3. Oncor Electric Delivery, news release *Oncor Reports First Quarter 2026 Results*,
   2026-05-07 (PUCT order in Docket 58306 issued 2026-04-17). This is the utility's own
   statement, not the order.
   https://www.oncor.com/content/oncorwww/wire/en/home/newsroom/oncor-reports-first-quarter-2026-results.html
4. U.S. EIA, *Electric Power Monthly*, Table 5.6.A (September 2026 and 2025) and Table 5.6.B
   (year to date through September 2026), released 2026-11-24.
   https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_6_a ;
   https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_6_b
5. U.S. EIA, Form EIA-861M *Sales and revenue* data file (state, monthly, through September
   2026). https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx
6. PUCT / Power to Choose, plan listings CSV export, read 2026-12-07.
   http://www.powertochoose.org/en-us/Plan/ExportToCsv
7. Atmos Energy Corporation, *Mid-Tex Division Tariff for Gas Service*, "This document last
   updated December 1, 2026" (Rate R pp. 12, 31, 49, 62; Rider SUR pp. 29–30, 75–76; Rider
   GCR pp. 79–81, eff. 2025-08-01; Rider TAX p. 89; Rider FF p. 83; RRM Exhibit A p. 24).
   This is Atmos's website copy: the disclaimer says the official tariffs are on file with
   the regulators.
   https://www.atmosenergy.com/static/213ad86748a39059f74ba94ea463e3da/Mid-Tex%20Tariffs%20-December%201,%202026.pdf
   (index: https://www.atmosenergy.com/utility-operationsrates/tariffs-mid-tex/)
8. Atmos Energy, *Mid-Tex Division Gas Cost Recovery (GCR) Thirteen Month History*,
   December 2026.
   https://www.atmosenergy.com/static/888e36579aac6d89338ac7d1b15142dc/Mid-Tex%20GCR%20Rates%20-%20December%202026.pdf
9. Atmos Energy, *Public Notice of Proposed Rate Change* (Mid-Tex RRM filed 2026-04-01;
   current vs proposed rates; average residential use 40.7 Ccf).
   https://www.atmosenergy.com/static/149c22ea588a891a3a0a85426d9b4960/Mid-Tex%20Cities%20RRM_2026.pdf

## Checks

- **Atmos tariffs were not cross-checked against the RRC's filed copies.** Atmos's own
  disclaimer says its web copy may differ from the official tariffs. Confirm RRC tariff
  numbers 31465, 29899, 33012 and 29849 in the RRC gas tariff system.
- **The RRM consumption charge rose sharply on 2026-10-01**, from $0.74748 to $1.03839/Ccf
  (proposed: $1.07465). The figure was checked in the PDF's text layer, but no city ordinance
  approving the 2026 RRM settlement was read.
- **Dallas DARR effective date:** the tariff says bills on/after 2026-07-01. A Dallas staff
  briefing (secondary, not read) described a settlement effective 2026-06-01.
- **The Oncor PUCT order was not read.** The order date (2026-04-17) is from Oncor's news
  release. The June 1, 2026 effective date is in the tariff itself.
- **Oncor Rider MG:** the tariff table's latest row is "Dec 1, 2025" at 0.001027, and Rider
  MG applies each December. The PUCT December 2026 total (6.9700 ¢) shows that factor in
  force for December 2026. No separate December 2026 MG filing was found.
- **The 2027 Oncor riders are not known.** Rider IS ends with December 2026. TCRF, DCRF and
  EECRF updates (EECRF each March 1) will move the per-kWh total.
- **The pre-June 2026 Oncor fixed charge ($4.23) is secondary** (retailer blog posts); it was
  not read from the superseded tariff.
- Franchise fee and gross receipts tax rates vary by city and were not collected. WNA
  factors were not collected.
- The Power to Choose median is a snapshot of one day's listings, not weighted by
  enrolment.
- The 12-month GCR averages are unweighted.

## Spot-check (2026-12-07)

Re-read from the cited documents after compilation: the PUCT Oncor monthly report
(customer $1.48, metering $2.58, $0.069700/kWh, $73.76 at 1,000 kWh); the Atmos Mid-Tex
tariff book of 2026-12-01 (RRM cities $24.35 + $0.05 and $1.03839/Ccf; Dallas $37.55 and
$0.70921/Ccf); the Atmos December 2026 GCR ($1.13015/Ccf, CRR $0.1130/Ccf). All matched.
