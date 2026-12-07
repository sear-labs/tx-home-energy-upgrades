"""Engine tests on small synthetic ResStock-shaped data: no downloads."""
import numpy as np
import pandas as pd
import pytest

from tx_home_energy_upgrades import bills, engine, ledger, sources
from tx_home_energy_upgrades.measures import MEASURES, upgrade_id

E, G = engine.ELEC, engine.GAS


def _annual(post_factor=1.0, applicable=True):
    rows = []
    for i in range(40):
        rows.append({"bldg_id": i, "weight": 100.0 + i, "applicability": applicable,
                     "in.county": "G4801130" if i < 35 else "G4804390",
                     "in.county_name": "Dallas County" if i < 35 else "Tarrant County",
                     "in.geometry_building_type_recs": "Single-Family Detached",
                     "in.heating_fuel": "Natural Gas" if i % 2 else "Electricity", "in.vintage": "1980s",
                     "in.ashrae_iecc_climate_zone_2004": "3A",
                     E: 10000.0 * post_factor, G: 8000.0 * post_factor})
    return pd.DataFrame(rows)


def test_county_codes():
    assert engine.county_gisjoin("48113") == "G4801130"
    assert engine.county_gisjoin("g4801130") == "G4801130"
    base = _annual()
    assert engine.resolve_county(base, "Dallas") == "G4801130"
    assert engine.resolve_county(base, "48439") == "G4804390"


def test_annual_savings_and_fallback():
    base, upg = _annual(), _annual(post_factor=0.8)
    a = engine.annual_savings(base, upg, "G4801130", "single_family_detached")
    assert a["elec_kwh_baseline"] == pytest.approx(10000)
    assert a["elec_kwh_post"] == pytest.approx(8000)
    assert a["gas_therm_baseline"] == pytest.approx(8000 / engine.KWH_PER_THERM)
    assert a["sample_scope"] == "county" and a["n_samples"] == 35
    assert a["applicability_share"] == pytest.approx(1.0)
    # gas-heated only: 17 of the 35 Dallas dwellings; share counted within the same fuel
    g = engine.annual_savings(base, upg, "G4801130", "single_family_detached", "Natural Gas", min_samples=5)
    assert g["n_samples"] == 17 and g["applicability_share"] == pytest.approx(1.0)
    # too few in Tarrant -> climate zone fallback, flagged
    t = engine.annual_savings(base, upg, "G4804390", "single_family_detached", min_samples=30)
    assert t["sample_scope"].startswith("climate zone 3A") and t["n_samples"] == 40


def test_not_applicable_dwellings_are_excluded():
    base = _annual()
    upg = _annual(post_factor=0.5)
    upg.loc[upg.bldg_id < 10, "applicability"] = False
    a = engine.annual_savings(base, upg, "G4801130", "single_family_detached", min_samples=5)
    assert a["n_samples"] == 25
    assert a["applicability_share"] == pytest.approx(25 / 35)


def _month_hour():
    rows = [{"month": m, "hour": h, "elec_kwh_baseline": 10.0, "elec_kwh_post": 8.0 if h >= 12 else 10.0,
             "gas_therm_baseline": 1.0, "gas_therm_post": 0.5}
            for m in range(1, 13) for h in range(24)]
    t = pd.DataFrame(rows)
    t["quality"], t["notes"], t["measure"], t["housing_type"], t["county"] = (
        "simulated", "test", "weatherization", "single_family_detached", "G4801130")
    return t


def test_bills_keep_fixed_separate_and_tou():
    mh = _month_hour()
    flat = bills.ElectricPlan("flat", {"base": 5.0}, energy_per_kwh=0.10)
    b = bills.electric_bill(mh, flat, "elec_kwh_baseline")
    assert len(b) == 12 and (b.fixed_charges == 5.0).all()
    assert b.energy_charges.iloc[0] == pytest.approx(240 * 0.10)
    tou = bills.ElectricPlan("tou", {"base": 5.0}, tou_per_kwh={h: (0.30 if 14 <= h < 20 else 0.05) for h in range(24)})
    t = bills.electric_bill(mh, tou, "elec_kwh_baseline")
    assert t.energy_charges.iloc[0] == pytest.approx(10 * (6 * 0.30 + 18 * 0.05))
    with pytest.raises(ValueError):
        bills.electric_bill(mh.groupby("month", as_index=False).sum(), tou, "elec_kwh_baseline")
    gas = bills.GasPlan("gas", customer_charge_monthly=20.0, per_therm=1.0)
    kept = bills.annual_bill_change(mh, gas, "gas")
    gone = bills.annual_bill_change(mh, gas, "gas", gas_service_removed=True)
    assert kept["fixed_baseline"] == kept["fixed_post"] == 240
    assert gone["fixed_post"] == 0 and gone["savings"] == pytest.approx(kept["savings"] + 240)


def test_ledger_long_format():
    mh = _month_hour()
    long = ledger.to_ledger(mh, event_id="test")
    assert list(long.columns) == ledger.ENERGY_COLS
    assert len(long) == 288 * 4 and set(long.quality) == {"simulated"}
    assert long.datetime_utc.iloc[0] == "2018-01-01T00:00:00Z"
    bad = mh.assign(quality="modelled")
    with pytest.raises(ValueError):
        ledger.to_ledger(bad, event_id="x")


def test_measures_map_to_upgrades():
    assert upgrade_id("weatherization") == 15
    assert set(MEASURES) >= {"heat_pump", "weatherization", "ev_level2"}
    assert set(sources.HOUSING_TYPES) == {"single_family_detached", "single_family_attached",
                                          "multifamily_2_4", "multifamily_5plus", "mobile_home"}
    with pytest.raises(KeyError):
        upgrade_id("solar")


@pytest.mark.network
def test_dallas_weatherization_end_to_end():
    import os
    if os.environ.get("RUN_NETWORK_TESTS") != "1":
        pytest.skip("set RUN_NETWORK_TESTS=1 to download ResStock data")
    r = engine.savings_table("weatherization", "single_family_detached", "Dallas", heating_fuel="Natural Gas")
    a = r["annual"].iloc[0]
    assert a.elec_kwh_post < a.elec_kwh_baseline and a.gas_therm_post < a.gas_therm_baseline
    assert np.isclose(r["month_hour"].elec_kwh_baseline.sum(), a.elec_kwh_baseline)
    assert len(r["monthly"]) == 12 and len(r["month_hour"]) == 288
