"""Typed input models for the WTE Design Basis Generator (starter version)."""
from dataclasses import dataclass, field
from typing import Literal

SteamState = Literal["saturated", "superheated"]
SteamSource = Literal["turbine_extraction", "boiler_direct", "mixed"]
TapLocation = Literal["upstream_mssv", "downstream_mssv"]

@dataclass(frozen=True)
class FuelAnalysis:
    """All fractions are mass fractions on an as-received basis (0 to 1)."""
    name: str
    blend_fraction: float
    carbon: float
    hydrogen: float
    oxygen: float
    nitrogen: float
    sulphur: float
    moisture: float
    ash: float
    gcv_kj_kg: float

@dataclass(frozen=True)
class SteamRequirement:
    mssv_flow_tph: float
    state: SteamState
    pressure_kg_cm2g: float | None = None
    temperature_c: float | None = None

@dataclass(frozen=True)
class AuxiliarySteamLoad:
    name: str
    source: SteamSource
    tap_location: TapLocation
    flow_tph: float | None = None
    duty_kw: float | None = None
    steam_inlet_enthalpy_kj_kg: float | None = None
    condensate_outlet_enthalpy_kj_kg: float | None = None

@dataclass(frozen=True)
class ProjectInputs:
    steam: SteamRequirement
    fuels: list[FuelAnalysis]
    excess_air_fraction: float
    boiler_efficiency_fraction: float
    blowdown_fraction_of_gross: float = 0.03
    other_upstream_steam_losses_tph: float = 0.0
    auxiliary_loads: list[AuxiliarySteamLoad] = field(default_factory=list)

@dataclass
class CalculationItem:
    name: str
    value: float | str | None
    unit: str
    status: str  # customer_specified / calculated / assumed / missing / vendor_confirm
    note: str = ""
