from .models import ProjectInputs

def steam_balance(inputs: ProjectInputs) -> dict[str, float | str]:
    """MSSV boundary balance. Auxiliary taps are classified by physical tap location.

    30 TPH means flow crossing the MSSV. Loads tapped downstream of MSSV are part
    of that 30 TPH and are NOT added upstream to boiler generation. Loads tapped
    upstream of MSSV must be added to the required MSSV flow. Boiler blowdown is
    treated as a fraction of gross steam generation, so the equation is solved
    algebraically rather than added as a fixed percentage of MSSV flow.
    """
    m_mssv = inputs.steam.mssv_flow_tph
    direct_upstream = 0.0
    for load in inputs.auxiliary_loads:
        if load.tap_location == "upstream_mssv" and load.source in ("boiler_direct", "mixed"):
            if load.flow_tph is None:
                raise ValueError(f"Flow for upstream load '{load.name}' is not available yet.")
            direct_upstream += load.flow_tph
    b = inputs.blowdown_fraction_of_gross
    if not 0 <= b < 1:
        raise ValueError("Blowdown fraction must be >=0 and <1.")
    # Gross steam generation = MSSV flow + upstream auxiliary take-offs + blowdown + other upstream losses.
    fixed = m_mssv + direct_upstream + inputs.other_upstream_steam_losses_tph
    gross = fixed / (1.0 - b)
    blowdown = gross * b
    downstream_turbine_extractions = sum(
        (x.flow_tph or 0.0) for x in inputs.auxiliary_loads
        if x.tap_location == "downstream_mssv" and x.source in ("turbine_extraction", "mixed")
    )
    return {
        "mssv_required_tph": m_mssv,
        "direct_auxiliary_upstream_mssv_tph": direct_upstream,
        "other_upstream_losses_tph": inputs.other_upstream_steam_losses_tph,
        "blowdown_tph": blowdown,
        "gross_boiler_steam_generation_tph": gross,
        "downstream_turbine_extractions_tph_included_within_mssv_flow": downstream_turbine_extractions,
        "note": "Downstream extraction is within the specified MSSV flow; it is not added to gross generation in this boundary definition. Confirm the exact P&ID tap locations.",
    }
