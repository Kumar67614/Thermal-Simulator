"""Preliminary complete-combustion mass balance; validate against project methods."""

def combustion_balance(blend: dict[str, float], fuel_flow_kg_h: float, excess_air_fraction: float) -> dict[str, float]:
    if fuel_flow_kg_h <= 0 or excess_air_fraction < 0:
        raise ValueError("Fuel flow must be positive and excess air cannot be negative.")
    c, h, o, s = blend["carbon"], blend["hydrogen"], blend["oxygen"], blend["sulphur"]
    # kg O2/kg as-received fuel, using complete oxidation of C/H/S.
    o2_theoretical = max(0.0, 2.667*c + 8.0*h + 1.0*s - o)
    air_theoretical = o2_theoretical / 0.232  # dry-air oxygen mass fraction
    air_actual = air_theoretical * (1.0 + excess_air_fraction)
    o2_supplied = air_actual * 0.232
    o2_excess = max(0.0, o2_supplied - o2_theoretical)
    products = {
        "air_kg_h": air_actual * fuel_flow_kg_h,
        "co2_kg_h": 3.667*c*fuel_flow_kg_h,
        "so2_kg_h": 2.0*s*fuel_flow_kg_h,
        "water_vapour_kg_h": (9.0*h + blend["moisture"])*fuel_flow_kg_h,
        "excess_o2_kg_h": o2_excess*fuel_flow_kg_h,
        "air_n2_kg_h": air_actual*0.768*fuel_flow_kg_h,
        "fuel_ash_kg_h": blend["ash"]*fuel_flow_kg_h,
        "theoretical_air_kg_per_kg_fuel": air_theoretical,
    }
    products["calculated_flue_gas_kg_h_excluding_fuel_nitrogen_products"] = sum(
        products[k] for k in ("co2_kg_h", "so2_kg_h", "water_vapour_kg_h", "excess_o2_kg_h", "air_n2_kg_h")
    )
    return products
