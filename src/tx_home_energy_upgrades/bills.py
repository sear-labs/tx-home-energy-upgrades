"""Bills from the engine's monthly or month-hour energy, with fixed charges
kept separate from energy charges.

Rate plans are data, not code: pass an ElectricPlan or GasPlan built from a
tariff you have checked, with its source. No tariff values ship with the
package; a fixed gas customer charge counts as saved only when a measure
removes gas service entirely (gas_service_removed=True).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


@dataclass
class ElectricPlan:
    name: str
    fixed_monthly: dict[str, float]          # e.g. {"REP base charge": 4.95, "TDU customer and metering": 4.23}
    energy_per_kwh: float = 0.0              # flat energy plus per-kWh delivery charges, $/kWh
    tou_per_kwh: dict[int, float] = field(default_factory=dict)   # optional hour (0-23) -> $/kWh, replaces energy_per_kwh
    export_credit_per_kwh: float = 0.0      # solar buyback; many Texas retail plans pay none
    source: str = ""


@dataclass
class GasPlan:
    name: str
    customer_charge_monthly: float
    per_therm: float
    source: str = ""


def electric_bill(energy: pd.DataFrame, plan: ElectricPlan, column: str, export_column: str | None = None) -> pd.DataFrame:
    """Monthly electric bill for one kWh column. `energy` is the engine's
    monthly table (month, column) or month-hour table (month, hour, column);
    time-of-use plans need the month-hour table. With solar, pass the grid
    purchases as `column` and the exported kWh as `export_column`."""
    if plan.tou_per_kwh:
        if "hour" not in energy:
            raise ValueError("a time-of-use plan needs the month-hour table")
        rate = energy["hour"].map(plan.tou_per_kwh)
        if rate.isna().any():
            raise ValueError("tou_per_kwh must give a rate for every hour 0-23")
        e = (energy[column] * rate).groupby(energy["month"]).sum()
        kwh = energy.groupby("month")[column].sum()
    else:
        kwh = energy.groupby("month")[column].sum()
        e = kwh * plan.energy_per_kwh
    fixed = sum(plan.fixed_monthly.values())
    credit = 0.0
    if export_column and export_column in energy:
        credit = energy.groupby("month")[export_column].sum().values * plan.export_credit_per_kwh
    return pd.DataFrame({"month": kwh.index, "kwh": kwh.values, "fixed_charges": fixed,
                         "energy_charges": e.values, "export_credit": credit,
                         "total": fixed + e.values - credit, "plan": plan.name})


def gas_bill(energy: pd.DataFrame, plan: GasPlan, column: str, gas_service_removed: bool = False) -> pd.DataFrame:
    therms = energy.groupby("month")[column].sum()
    fixed = 0.0 if gas_service_removed else plan.customer_charge_monthly
    e = therms * plan.per_therm
    return pd.DataFrame({"month": therms.index, "therm": therms.values, "fixed_charges": fixed,
                         "energy_charges": e.values, "total": fixed + e.values, "plan": plan.name})


def annual_bill_change(energy: pd.DataFrame, plan: ElectricPlan | GasPlan, fuel: str,
                       gas_service_removed: bool = False) -> dict:
    """Baseline vs post annual bill for one fuel ("elec" or "gas")."""
    unit = "kwh" if fuel == "elec" else "therm"
    if fuel == "elec":
        b = electric_bill(energy, plan, f"elec_{unit}_baseline")
        p = electric_bill(energy, plan, f"elec_{unit}_post", export_column="export_kwh")
    else:
        b = gas_bill(energy, plan, f"gas_{unit}_baseline")
        p = gas_bill(energy, plan, f"gas_{unit}_post", gas_service_removed)
    out = {"fixed_baseline": b.fixed_charges.sum(), "fixed_post": p.fixed_charges.sum(),
           "energy_baseline": b.energy_charges.sum(), "energy_post": p.energy_charges.sum()}
    out["export_credit_post"] = float(p["export_credit"].sum()) if "export_credit" in p else 0.0
    out["total_baseline"] = out["fixed_baseline"] + out["energy_baseline"]
    out["total_post"] = out["fixed_post"] + out["energy_post"] - out["export_credit_post"]
    out["savings"] = out["total_baseline"] - out["total_post"]
    return out
