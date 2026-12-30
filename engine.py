from .models import ProjectInputs
from .fuel import blend_fuels
from .steam_balance import steam_balance

def run_project_calculation(inputs: ProjectInputs) -> dict:
    blend = blend_fuels(inputs.fuels)
    steam = steam_balance(inputs)
    # Fuel flow is deliberately not calculated here yet: it requires a validated
    # steam-property calculation (IAPWS-IF97), feedwater state, boiler efficiency,
    # blowdown enthalpy and a declared heat-loss boundary.
    return {
        "project_status": "STARTER_ENGINE__ENGINEERING_REVIEW_REQUIRED",
        "fuel_blend_as_received": blend,
        "steam_balance": steam,
        "pending_calculations": [
            "IAPWS-IF97 steam properties and enthalpy balance",
            "Fuel flow and boiler thermal efficiency reconciliation",
            "SCAPH air-side duty and steam/condensate balance",
            "Deaerator coupled mass and energy balance including vent and drains",
            "Flue-gas wet/dry composition and normal-volume conversion",
            "Ash split and emissions/stack-loss calculations",
            "Turbine extraction pressure/temperature and extraction capacity validation",
        ],
    }
