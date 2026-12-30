import pandas as pd

REQUIRED = ["Blend (wt%)", "GCV (kcal/kg)", "C (%)", "H (%)", "O (%)", "N (%)", "S (%)", "Moisture (%)", "Ash (%)"]


def blend_fuels(df: pd.DataFrame) -> dict:
    if df.empty:
        raise ValueError("Enter at least one fuel row.")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing fuel columns: {missing}")
    x = pd.to_numeric(df["Blend (wt%)"], errors="coerce").fillna(0) / 100.0
    if (x < 0).any() or abs(x.sum() - 1.0) > 1e-4:
        raise ValueError("Fuel blend percentages must be non-negative and total exactly 100%.")
    result = {}
    for col in REQUIRED[1:]:
        vals = pd.to_numeric(df[col], errors="coerce")
        if vals.isna().any():
            raise ValueError(f"Invalid or missing values in {col}.")
        result[col] = float((x * vals).sum())
    total_ultimate = sum(result[k] for k in ["C (%)", "H (%)", "O (%)", "N (%)", "S (%)"])
    total_prox = result["Moisture (%)"] + result["Ash (%)"]
    if total_ultimate > 100.5 or total_prox > 100.5:
        raise ValueError("Fuel analysis totals are inconsistent. Check basis and laboratory data.")
    return result


def combustion_balance(blend: dict, excess_air_pct: float) -> dict:
    # Ultimate analysis in kg per 100 kg fuel; oxygen demand in kg O2 per 100 kg fuel.
    C, H, O, S = [blend[k] for k in ["C (%)", "H (%)", "O (%)", "S (%)"]]
    o2_kg_per_100kg = (2.667 * C) + (8.0 * H) + S - O
    if o2_kg_per_100kg <= 0:
        raise ValueError("Calculated theoretical oxygen demand is non-positive; check ultimate analysis.")
    theoretical_air_kg_per_kg = (o2_kg_per_100kg / 0.232) / 100.0
    actual_air = theoretical_air_kg_per_kg * (1 + excess_air_pct / 100.0)
    # Approximate product masses per kg fuel; assumes complete combustion and dry air.
    co2 = C / 100.0 * (44.0 / 12.0)
    so2 = S / 100.0 * 2.0
    fuel_water = blend["Moisture (%)"] / 100.0
    combustion_water = H / 100.0 * 9.0
    oxygen_in_air = actual_air * 0.232
    nitrogen_in_air = actual_air * 0.768
    oxygen_consumed = o2_kg_per_100kg / 100.0
    excess_o2 = max(0.0, oxygen_in_air - oxygen_consumed)
    flue_gas_wet = co2 + so2 + fuel_water + combustion_water + nitrogen_in_air + excess_o2
    return {
        "Theoretical O2 (kg/kg fuel)": o2_kg_per_100kg / 100.0,
        "Theoretical air (kg/kg fuel)": theoretical_air_kg_per_kg,
        "Actual air (kg/kg fuel)": actual_air,
        "CO2 (kg/kg fuel)": co2,
        "SO2 (kg/kg fuel)": so2,
        "Fuel moisture water (kg/kg fuel)": fuel_water,
        "Hydrogen combustion water (kg/kg fuel)": combustion_water,
        "Approx. wet flue gas (kg/kg fuel)": flue_gas_wet,
        "Excess air (%)": excess_air_pct,
    }


def gross_steam_at_boiler(mssv_tph: float, upstream_aux_tph: float, other_upstream_tph: float, blowdown_pct: float) -> float:
    if not 0 <= blowdown_pct < 100:
        raise ValueError("Blowdown must be between 0 and 100%.")
    return (mssv_tph + upstream_aux_tph + other_upstream_tph) / (1 - blowdown_pct / 100.0)


def scaph_steam_demand(duty_kw: float, steam_h_kjkg: float, condensate_h_kjkg: float) -> float:
    delta_h = steam_h_kjkg - condensate_h_kjkg
    if delta_h <= 0:
        raise ValueError("SCAPH steam enthalpy must exceed condensate enthalpy.")
    # kW = kJ/s; convert to kg/h then TPH.
    return duty_kw * 3600.0 / delta_h / 1000.0


def deaerator_steam_demand(inlet_tph: float, inlet_h: float, outlet_h: float, steam_h: float, heat_loss_kw: float = 0.0) -> float:
    delta_h = steam_h - outlet_h
    if delta_h <= 0:
        raise ValueError("DA steam enthalpy must exceed DA outlet water enthalpy.")
    # Q required in kJ/h. 1 kW = 3600 kJ/h.
    q_kj_h = inlet_tph * 1000.0 * (outlet_h - inlet_h) + heat_loss_kw * 3600.0
    if q_kj_h < 0:
        raise ValueError("DA inlet enthalpy exceeds outlet requirement; check inputs/return flows.")
    return q_kj_h / delta_h / 1000.0


def steam_enthalpy(pressure_kgcm2g: float, temperature_c: float | None = None) -> float:
    try:
        from iapws import IAPWS97
    except ImportError as exc:
        raise RuntimeError("Install iapws package to calculate steam properties.") from exc
    # Convert gauge pressure to absolute MPa; standard atmospheric pressure added internally.
    p_mpa_abs = (pressure_kgcm2g + 1.03323) * 0.0980665
    if temperature_c is None:
        state = IAPWS97(P=p_mpa_abs, x=1)
    else:
        state = IAPWS97(P=p_mpa_abs, T=temperature_c + 273.15)
    return float(state.h)
