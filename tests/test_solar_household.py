"""Solar dispatch, bills with export credit, and household estimates: no downloads."""
import numpy as np
import pandas as pd
import pytest

from tx_home_energy_upgrades import bills, household, solar


def _mh(kwh_per_hour_day=1.0):
    rows = [{"month": m, "hour": h, "elec_kwh_post": kwh_per_hour_day * solar.DAYS[m - 1]}
            for m in range(1, 13) for h in range(24)]
    return pd.DataFrame(rows)


def test_load_8760_keeps_totals():
    mh = _mh(2.0)
    load = solar.load_8760(mh)
    assert len(load) == 8760
    assert load.sum() == pytest.approx(mh.elec_kwh_post.sum())
    assert np.allclose(load, 2.0)


def test_dispatch_balances_energy():
    load = np.full(48, 1.0)
    pv = np.tile(np.r_[np.zeros(8), np.full(8, 3.0), np.zeros(8)], 2)
    d0 = solar.dispatch(load, pv)
    assert d0["used_on_site"].sum() == pytest.approx(16.0)          # 1 kWh in each sunny hour
    assert d0["export"].sum() == pytest.approx(32.0)
    d = solar.dispatch(load, pv, battery_kwh=10.0, battery_kw=5.0, round_trip=0.9, reserve=0.2)
    assert d["used_on_site"].sum() > d0["used_on_site"].sum()
    assert np.allclose(d["used_on_site"] + d["grid_import"], load)  # load always met by site or grid
    assert d["soc"].min() >= 0 and d["soc"].max() <= 10.0 + 1e-9


def test_bill_export_credit():
    mh = pd.DataFrame({"month": [1, 1], "hour": [0, 12], "elec_kwh_baseline": [10.0, 10.0],
                       "elec_kwh_post": [10.0, 0.0], "export_kwh": [0.0, 4.0]})
    plan = bills.ElectricPlan("test", {"base": 5.0}, energy_per_kwh=0.10, export_credit_per_kwh=0.05)
    r = bills.annual_bill_change(mh, plan, "elec")
    assert r["energy_baseline"] == pytest.approx(2.0) and r["energy_post"] == pytest.approx(1.0)
    assert r["export_credit_post"] == pytest.approx(0.2)
    assert r["savings"] == pytest.approx(1.2)


def test_household_estimates():
    p = household.propane_cylinders(1)
    assert p["gallons_per_year"] == pytest.approx(4.72, abs=0.01)
    assert p["kwh_eq_per_year"] == pytest.approx(126.5, abs=0.5)
    assert p["quality"] == "estimated"
    g = household.gasoline(miles_per_week=100, mpg=25, price_per_gallon=3.0)
    assert g["gallons_per_year"] == pytest.approx(208) and g["cost_per_year"] == pytest.approx(624)
    with pytest.raises(ValueError):
        household.gasoline(miles_per_week=100)
