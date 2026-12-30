def steam_flow_from_duty_tph(duty_kw: float, steam_enthalpy_kj_kg: float, condensate_enthalpy_kj_kg: float) -> float:
    """Condensing-steam estimate: Q = m*(hsteam-hcondensate)."""
    dh = steam_enthalpy_kj_kg - condensate_enthalpy_kj_kg
    if duty_kw < 0 or dh <= 0:
        raise ValueError("Duty must be non-negative and steam-to-condensate enthalpy drop positive.")
    return duty_kw * 3600.0 / dh / 1000.0


def scaph_duty_kw(air_flow_kg_h: float, cp_air_kj_kgk: float, inlet_c: float, outlet_c: float) -> float:
    if air_flow_kg_h < 0 or cp_air_kj_kgk <= 0 or outlet_c < inlet_c:
        raise ValueError("Invalid SCAPH inputs.")
    return air_flow_kg_h * cp_air_kj_kgk * (outlet_c - inlet_c) / 3600.0


def deaerator_steam_flow_tph(inlet_streams: list[tuple[float, float]], outlet_streams: list[tuple[float, float]], steam_enthalpy_kj_kg: float, heat_loss_kw: float = 0.0) -> float:
    """Solve steady-state DA energy balance. Streams are (kg/h, kJ/kg).
    Outlet streams should include DA feedwater and any specified vent/drain streams.
    Returns required heating steam in t/h; negative result indicates inconsistent inputs.
    """
    if steam_enthalpy_kj_kg <= 0:
        raise ValueError("DA steam enthalpy must be positive.")
    h_in = sum(m*h for m, h in inlet_streams)
    h_out = sum(m*h for m, h in outlet_streams)
    q_loss_kj_h = heat_loss_kw * 3600.0
    # Steam mass must also be included in the outlet mass. This simplified form assumes
    # steam condenses into the DA and its condensate joins the specified DA outlet flow.
    # Use a fully coupled mass/energy solver when vent and drain balances are modelled.
    m_steam_kg_h = (h_out + q_loss_kj_h - h_in) / steam_enthalpy_kj_kg
    if m_steam_kg_h < 0:
        raise ValueError("Calculated DA heating steam is negative; check stream boundaries and data.")
    return m_steam_kg_h / 1000.0
