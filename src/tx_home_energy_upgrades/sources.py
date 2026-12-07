"""Download and cache the public inputs: NREL ResStock 2025 Release 1 (AMY2018)
per-building annual results, climate-zone time-series aggregates, and county
weather. Downloads go to a cache directory and are never modified.

Cache: $TX_HOME_ENERGY_UPGRADES_CACHE (or the pre-0.3 name $TX_MEASURE_SAVINGS_CACHE),
else ~/.cache/tx-home-energy-upgrades.
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import requests

OEDI = ("https://oedi-data-lake.s3.amazonaws.com/nrel-pds-building-stock/"
        "end-use-load-profiles-for-us-building-stock/2025/resstock_amy2018_release_1")
DATASET = "resstock_2025_r1_amy2018"

ANNUAL_COLS = [
    "bldg_id", "weight", "applicability", "in.county", "in.county_name",
    "in.geometry_building_type_recs", "in.heating_fuel", "in.vintage",
    "in.ashrae_iecc_climate_zone_2004",
    "out.electricity.total.energy_consumption..kwh",
    "out.natural_gas.total.energy_consumption..kwh",
]
SHAPE_COLS = ["timestamp", "units_represented",
              "out.electricity.total.energy_consumption..kwh",
              "out.natural_gas.total.energy_consumption..kwh"]

# ResStock building types and the slugs used in aggregate file names
HOUSING_TYPES = {
    "single_family_detached": ("Single-Family Detached", "single-family_detached"),
    "single_family_attached": ("Single-Family Attached", "single-family_attached"),
    "multifamily_2_4": ("Multi-Family with 2 - 4 Units", "multi-family_with_2_-_4_units"),
    "multifamily_5plus": ("Multi-Family with 5+ Units", "multi-family_with_5plus_units"),
    "mobile_home": ("Mobile Home", "mobile_home"),
}


def cache_dir() -> Path:
    d = Path(os.environ.get("TX_HOME_ENERGY_UPGRADES_CACHE") or os.environ.get("TX_MEASURE_SAVINGS_CACHE")
             or Path.home() / ".cache" / "tx-home-energy-upgrades")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _download(url: str, dest: Path) -> Path:
    if dest.exists():
        return dest
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, stream=True, timeout=300) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    tmp.replace(dest)
    return dest


def upgrades_lookup() -> dict[int, str]:
    """ResStock upgrade id -> name."""
    path = _download(f"{OEDI}/upgrades_lookup.json", cache_dir() / f"{DATASET}_upgrades_lookup.json")
    return {int(k): v for k, v in pd.read_json(path, typ="series").items()}


def annual_results(state: str, upgrade: int) -> pd.DataFrame:
    """Per-building annual results for one state and upgrade (ANNUAL_COLS)."""
    s = state.upper()
    url = f"{OEDI}/metadata_and_annual_results/by_state/full/parquet/state={s}/{s}_upgrade{upgrade}.parquet"
    path = _download(url, cache_dir() / f"{DATASET}_{s}_upgrade{upgrade}.parquet")
    return pd.read_parquet(path, columns=ANNUAL_COLS)


def climate_zone_shape(zone: str, housing_type: str, upgrade: int) -> pd.DataFrame:
    """15-minute electricity and gas (kWh, period-ending, local standard time)
    summed over a climate zone's dwellings of one housing type, for one upgrade."""
    slug = HOUSING_TYPES[housing_type][1]
    z = zone.upper()
    name = f"up{upgrade:02d}-{z.lower()}-{slug}.csv"
    url = (f"{OEDI}/timeseries_aggregates/by_ashrae_iecc_climate_zone_2004/upgrade={upgrade}/"
           f"ashrae_iecc_climate_zone_2004={z}/{name}")
    path = _download(url, cache_dir() / f"{DATASET}_{name}")
    return pd.read_csv(path, usecols=SHAPE_COLS)


def county_weather(gisjoin: str, year: int = 2018) -> pd.DataFrame:
    """Hourly weather that drove ResStock for one county (e.g. G4801130)."""
    state = {"48": "TX"}.get(gisjoin[1:3], None)
    if state is None:
        raise ValueError(f"only Texas counties are mapped so far, got {gisjoin}")
    name = f"{gisjoin}_{year}.csv"
    path = _download(f"{OEDI}/weather/state={state}/{name}", cache_dir() / f"{DATASET}_weather_{name}")
    return pd.read_csv(path)


def building_timeseries(state: str, bldg_id: int, upgrade: int) -> pd.DataFrame:
    """15-minute electricity and gas (kWh, period-ending, local standard time)
    for one ResStock dwelling and upgrade (about 5.5 MB per file)."""
    s = state.upper()
    name = f"{bldg_id}-{upgrade}.parquet"
    url = f"{OEDI}/timeseries_individual_buildings/by_state/upgrade={upgrade}/state={s}/{name}"
    path = _download(url, cache_dir() / f"{DATASET}_bldg_{s}_{name}")
    return pd.read_parquet(path, columns=["timestamp", "out.electricity.total.energy_consumption..kwh",
                                          "out.natural_gas.total.energy_consumption..kwh"])
