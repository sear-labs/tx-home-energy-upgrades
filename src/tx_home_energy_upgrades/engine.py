"""Savings per measure x housing type x county: baseline and post-upgrade
electricity (kWh) and natural gas (therms), annual, monthly and as a 24 x 12
month-hour profile, from NREL ResStock 2025 Release 1 (AMY2018).

Annual values are weighted means over the county's ResStock dwellings of the
housing type to which the upgrade applies. Monthly and month-hour values
spread each annual value with the climate zone's aggregate shape for the same
housing type and upgrade (ResStock publishes no county time series), so they
are county totals with a regional shape.

Every value carries quality "simulated" (the RAID ledger vocabulary).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import sources
from .measures import upgrade_id

KWH_PER_THERM = 29.3071
ELEC = "out.electricity.total.energy_consumption..kwh"
GAS = "out.natural_gas.total.energy_consumption..kwh"
QUALITY_SIMULATED = "simulated"


def county_gisjoin(county: str) -> str:
    """'Dallas', 'Dallas County', '48113' or 'G4801130' -> 'G4801130'."""
    c = str(county).strip()
    if c.upper().startswith("G") and len(c) == 8:
        return c.upper()
    if c.isdigit() and len(c) == 5:
        return f"G{c[:2]}0{c[2:]}0"
    raise ValueError("pass a 5-digit FIPS code or a GISJOIN; names are resolved by resolve_county()")


def resolve_county(annual: pd.DataFrame, county: str) -> str:
    """GISJOIN for a county given by name, FIPS or GISJOIN."""
    c = str(county).strip()
    try:
        return county_gisjoin(c)
    except ValueError:
        name = c if c.lower().endswith("county") else f"{c} County"
        hits = annual.loc[annual["in.county_name"].str.lower().str.startswith(name.lower()), "in.county"].unique()
        if len(hits) != 1:
            raise ValueError(f"county {county!r} matched {list(hits)}") from None
        return hits[0]


def _wmean(x: pd.Series, w: pd.Series) -> float:
    return float((x * w).sum() / w.sum()) if w.sum() > 0 else float("nan")


def annual_savings(base: pd.DataFrame, upg: pd.DataFrame, gisjoin: str, housing_type: str,
                   heating_fuel: str | None = None, min_samples: int = 30) -> dict:
    """Weighted mean baseline and post-upgrade energy for one county and housing
    type. Falls back to the county's climate zone (within the state) when fewer
    than min_samples applicable dwellings are in the county."""
    rtype = sources.HOUSING_TYPES[housing_type][0]
    m = base.merge(upg[["bldg_id", "applicability", ELEC, GAS]], on="bldg_id", suffixes=("", "_post"))
    m = m[(m["in.geometry_building_type_recs"] == rtype) & m["applicability_post"]]
    if heating_fuel:
        m = m[m["in.heating_fuel"] == heating_fuel]
    sel, scope = m[m["in.county"] == gisjoin], "county"
    zone = None
    in_county = base.loc[base["in.county"] == gisjoin, "in.ashrae_iecc_climate_zone_2004"]
    if len(in_county):
        zone = in_county.mode().iloc[0]
    if len(sel) < min_samples:
        if zone is None:
            raise ValueError(f"no ResStock dwellings in {gisjoin}")
        sel, scope = m[m["in.ashrae_iecc_climate_zone_2004"] == zone], f"climate zone {zone} (county had {len(sel)})"
    all_type = base[(base["in.county"] == gisjoin) & (base["in.geometry_building_type_recs"] == rtype)]
    if heating_fuel:
        all_type = all_type[all_type["in.heating_fuel"] == heating_fuel]
    w = sel["weight"]
    out = {
        "elec_kwh_baseline": _wmean(sel[ELEC], w),
        "elec_kwh_post": _wmean(sel[f"{ELEC}_post"], w),
        "gas_therm_baseline": _wmean(sel[GAS], w) / KWH_PER_THERM,
        "gas_therm_post": _wmean(sel[f"{GAS}_post"], w) / KWH_PER_THERM,
        "n_samples": int(len(sel)),
        "dwellings_represented": float(w.sum()),
        "applicability_share": float(len(m[m["in.county"] == gisjoin]) / max(len(all_type), 1)),
        "sample_scope": scope,
        "climate_zone": zone,
    }
    return out


def shape_shares(zone: str, housing_type: str, upgrade: int) -> dict[str, pd.DataFrame]:
    """Monthly (12) and month-hour (12 x 24) shares of annual energy, hour-beginning
    local standard time, for the baseline (upgrade 0) and the upgrade."""
    out = {}
    for label, up in [("baseline", 0), ("post", upgrade)]:
        d = sources.climate_zone_shape(zone, housing_type, up)
        t = pd.to_datetime(d["timestamp"]) - pd.Timedelta(minutes=15)
        d = d.assign(month=t.dt.month, hour=t.dt.hour)
        for col, fuel in [(ELEC, "elec"), (GAS, "gas")]:
            tot = d[col].sum()
            mh = d.groupby(["month", "hour"])[col].sum().unstack("hour").reindex(index=range(1, 13), columns=range(24))
            out[f"{label}_{fuel}"] = (mh / tot if tot > 0 else mh * 0.0).fillna(0.0)
    return out


def _shares_from_frames(frames: list[tuple[pd.DataFrame, float]]) -> dict[str, pd.DataFrame]:
    """Weighted month-hour shares from (15-minute frame, weight) pairs."""
    out = {}
    for col, fuel in [(ELEC, "elec"), (GAS, "gas")]:
        acc = None
        for d, w in frames:
            t = pd.to_datetime(d["timestamp"]) - pd.Timedelta(minutes=15)
            mh = d.groupby([t.dt.month.rename("month"), t.dt.hour.rename("hour")])[col].sum() * w
            acc = mh if acc is None else acc.add(mh, fill_value=0.0)
        tab = acc.unstack("hour").reindex(index=range(1, 13), columns=range(24)).fillna(0.0)
        tot = tab.values.sum()
        out[fuel] = tab / tot if tot > 0 else tab * 0.0
    return out


def sample_shape_shares(base: pd.DataFrame, upg: pd.DataFrame, gisjoin: str, housing_type: str, upgrade: int,
                        heating_fuel: str | None, state: str = "TX", n: int = 40, seed: int = 0) -> dict:
    """Month-hour shares from a weighted random sample of the county's own
    applicable ResStock dwellings (heating-fuel specific), downloading each
    dwelling's baseline and upgrade time series."""
    rtype = sources.HOUSING_TYPES[housing_type][0]
    m = base.merge(upg[["bldg_id", "applicability"]], on="bldg_id", suffixes=("", "_post"))
    m = m[(m["in.county"] == gisjoin) & (m["in.geometry_building_type_recs"] == rtype) & m["applicability_post"]]
    if heating_fuel:
        m = m[m["in.heating_fuel"] == heating_fuel]
    if len(m) == 0:
        raise ValueError("no dwellings to sample")
    pick = m.sample(n=min(n, len(m)), weights="weight", random_state=seed)
    out = {}
    for label, up in [("baseline", 0), ("post", upgrade)]:
        frames = [(sources.building_timeseries(state, int(b), up), 1.0) for b in pick["bldg_id"]]
        sh = _shares_from_frames(frames)
        out[f"{label}_elec"], out[f"{label}_gas"] = sh["elec"], sh["gas"]
    out["n_shape_samples"] = len(pick)
    return out


def degree_days(gisjoin: str, year: int = 2018, base_f: float = 65.0) -> dict:
    """Annual heating and cooling degree-days (deg F, from hourly dry bulb)."""
    w = sources.county_weather(gisjoin, year)
    tf = w["Dry Bulb Temperature [°C]"] * 9 / 5 + 32
    daily = tf.groupby(np.arange(len(tf)) // 24).mean()
    return {"hdd": float((base_f - daily).clip(lower=0).sum()), "cdd": float((daily - base_f).clip(lower=0).sum()),
            "base_f": base_f}


def savings_table(measure: str, housing_type: str, county: str, state: str = "TX",
                  heating_fuel: str | None = None, min_samples: int = 30, shape: str = "climate_zone",
                  shape_sample: int = 40) -> dict[str, pd.DataFrame]:
    """The engine's output for one measure x housing type x county.

    Returns {"annual": 1 row, "monthly": 12 rows, "month_hour": 288 rows}, each
    wide with baseline, post and savings columns, plus quality, weather and
    notes columns.

    shape="climate_zone" (default) spreads annual values with the climate
    zone's aggregate shape for the housing type (all heating fuels). shape=
    "sample" builds the shape from a weighted sample of shape_sample of the
    county's own applicable dwellings, matching heating_fuel; it downloads
    about 11 MB per sampled dwelling."""
    up = upgrade_id(measure)
    base = sources.annual_results(state, 0)
    upg = sources.annual_results(state, up)
    g = resolve_county(base, county)
    a = annual_savings(base, upg, g, housing_type, heating_fuel, min_samples)
    dd = degree_days(g)
    if shape == "sample":
        sh = sample_shape_shares(base, upg, g, housing_type, up, heating_fuel, state, shape_sample)
        shape_note = f"a weighted sample of {sh['n_shape_samples']} of the county's own dwellings (same fuel)"
    elif shape == "climate_zone":
        sh = shape_shares(a["climate_zone"], housing_type, up)
        shape_note = f"the climate zone {a['climate_zone']} aggregate shape (all heating fuels)"
    else:
        raise ValueError("shape must be 'climate_zone' or 'sample'")
    meta = {"measure": measure, "resstock_release": sources.DATASET, "upgrade": up,
            "housing_type": housing_type, "county": g,
            "heating_fuel": heating_fuel or "all", "weather_year": "AMY2018", "hdd65": round(dd["hdd"]),
            "cdd65": round(dd["cdd"]), "quality": QUALITY_SIMULATED,
            "notes": (f"{sources.DATASET} upgrade {up}; annual = weighted mean of {a['n_samples']} applicable "
                      f"dwellings ({a['sample_scope']}); monthly and hourly use {shape_note}")}
    annual = pd.DataFrame([{**meta, **{k: v for k, v in a.items() if k not in ("climate_zone",)}}])
    for fuel, unit in [("elec", "kwh"), ("gas", "therm")]:
        annual[f"{fuel}_{unit}_savings"] = annual[f"{fuel}_{unit}_baseline"] - annual[f"{fuel}_{unit}_post"]
        annual[f"{fuel}_pct_change"] = annual[f"{fuel}_{unit}_post"] / annual[f"{fuel}_{unit}_baseline"] - 1

    cells = []
    for month in range(1, 13):
        for hour in range(24):
            row = {"month": month, "hour": hour}
            for fuel, unit in [("elec", "kwh"), ("gas", "therm")]:
                for label in ("baseline", "post"):
                    row[f"{fuel}_{unit}_{label}"] = a[f"{fuel}_{unit}_{label}"] * sh[f"{label}_{fuel}"].loc[month, hour]
            cells.append(row)
    mh = pd.DataFrame(cells)
    monthly = mh.drop(columns="hour").groupby("month", as_index=False).sum()
    for t in (mh, monthly):
        for fuel, unit in [("elec", "kwh"), ("gas", "therm")]:
            t[f"{fuel}_{unit}_savings"] = t[f"{fuel}_{unit}_baseline"] - t[f"{fuel}_{unit}_post"]
        for k, v in meta.items():
            t[k] = v
    return {"annual": annual, "monthly": monthly, "month_hour": mh}
