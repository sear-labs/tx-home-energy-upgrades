"""Household energy outside the building: cylinder propane and gasoline.

These are user-entered estimates, not bills or models, so every value is
quality "estimated" (the RAID ledger vocabulary). Building upgrades do not
change them; they belong in household energy and cost accounting, beside the
engine's building savings (Jones, 2026-12-07: cylinder propane is a user
input in the calculator; home energy burden in tool #5 stays home-only).

Conversion factors: EIA, "Units and calculators explained: British thermal
units" (propane 91,452 Btu/gal; finished motor gasoline about 120,214 Btu/gal,
2023); propane 4.24 lb/gal. 1 kWh = 3,412.14 Btu. Check the gasoline factor
against the EIA year in use.
"""
from __future__ import annotations

import pandas as pd

BTU_PER_KWH = 3412.14
PROPANE_BTU_PER_GAL = 91_452
PROPANE_LB_PER_GAL = 4.24
GASOLINE_BTU_PER_GAL = 120_214


def propane_cylinders(refills_per_year: float, cylinder_lb: float = 20.0,
                      price_per_refill: float | None = None) -> dict:
    """Cylinder refills or swaps (grills, space heaters). A 20 lb cylinder is
    about 4.7 gallons, about 126 kWh-equivalent."""
    gal = refills_per_year * cylinder_lb / PROPANE_LB_PER_GAL
    return {"source": "propane_cylinder", "gallons_per_year": gal,
            "kwh_eq_per_year": gal * PROPANE_BTU_PER_GAL / BTU_PER_KWH,
            "cost_per_year": None if price_per_refill is None else refills_per_year * price_per_refill,
            "quality": "estimated",
            "notes": f"{refills_per_year} refills x {cylinder_lb} lb; user-entered"}


def gasoline(gallons_per_week: float | None = None, miles_per_week: float | None = None, mpg: float | None = None,
             price_per_gallon: float | None = None) -> dict:
    """Gasoline from gallons a week, or from miles a week and mpg."""
    if gallons_per_week is None:
        if miles_per_week is None or not mpg:
            raise ValueError("give gallons_per_week, or miles_per_week and mpg")
        gallons_per_week = miles_per_week / mpg
        how = f"{miles_per_week} mi/wk at {mpg} mpg"
    else:
        how = f"{gallons_per_week} gal/wk"
    gal = gallons_per_week * 52
    return {"source": "gasoline", "gallons_per_year": gal,
            "kwh_eq_per_year": gal * GASOLINE_BTU_PER_GAL / BTU_PER_KWH,
            "cost_per_year": None if price_per_gallon is None else gal * price_per_gallon,
            "quality": "estimated", "notes": f"{how}; user-entered"}


def household_table(*items: dict) -> pd.DataFrame:
    """One row per estimate, for display beside the building results."""
    return pd.DataFrame(list(items))
