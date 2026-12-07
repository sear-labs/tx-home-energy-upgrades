"""Measures the engine knows, mapped to ResStock 2025 Release 1 upgrades.

Rooftop solar and batteries are not ResStock upgrades; they are in
solar.py (NREL PVWatts v8 and a self-consumption battery dispatch).
"""

# name: (ResStock upgrade id, short description)
MEASURES = {
    "heat_pump": (4, "Ducted air-source heat pump (cold-climate, detailed performance data)"),
    "heat_pump_water_heater": (9, "Heat pump water heater"),
    "air_sealing": (11, "Air sealing"),
    "attic_insulation": (12, "Attic floor insulation for unfinished attics"),
    "duct_sealing": (13, "Duct sealing and insulation"),
    "weatherization": (15, "Air sealing + attic floor insulation + duct sealing"),
    "weatherization_plus_walls": (16, "Weatherization + drill-and-fill wall insulation"),
    "windows": (17, "ENERGY STAR windows"),
    "ev_level2": (20, "Electric vehicle adoption with Level 2 charging"),
}


def upgrade_id(measure: str) -> int:
    try:
        return MEASURES[measure][0]
    except KeyError:
        raise KeyError(f"unknown measure {measure!r}; known: {sorted(MEASURES)}") from None
