# WTE Design Basis Generator — starter architecture

This is an engineering-software scaffold, not a validated boiler design program.
It deliberately distinguishes customer inputs, calculated values and missing/vendor-confirmation data.

## Setup

Python 3.10+; no third-party packages are required for this first scaffold.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
```

## Current modules

- `models.py`: typed project, fuel and auxiliary-load inputs.
- `fuel.py`: validates and blends as-received fuel analyses.
- `combustion.py`: preliminary complete-combustion mass balance.
- `auxiliaries.py`: preliminary SCAPH duty, condensing-steam estimate and DA energy helper.
- `steam_balance.py`: MSSV-boundary steam balance with project-specific tap locations.
- `engine.py`: orchestration and explicit pending-calculation register.

## Boundary convention

The stated required flow is 30 TPH crossing the MSSV. A steam load tapped upstream of the MSSV is additional to the MSSV requirement. A load tapped downstream of the MSSV is contained within the 30 TPH crossing the MSSV and is not added again. The actual P&ID tap location must be configured for every project.

Blowdown is currently represented as a fraction of gross steam generation. Thus:

`gross = (MSSV flow + upstream direct auxiliary steam + other upstream losses) / (1 - blowdown fraction)`

## Engineering limitations to close before production use

1. Fuel ultimate and proximate analyses must be normalised to a common as-received basis and independently reconciled. This starter validates a single combined mass closure; production validation should separately validate ultimate and proximate analyses.
2. Combustion is complete oxidation and uses dry-air oxygen mass fraction 0.232. It does not yet model CO, unburnt carbon, fuel-N conversion, air leakage, humidity, ash carryover or measured excess-O2 reconciliation.
3. Do not use a constant assumed boiler efficiency for final fuel sizing. Add a heat-loss method and approved design assumptions.
4. Add IAPWS-IF97 steam properties for all water/steam enthalpies. Do not estimate steam properties using AI or interpolation from unverified tables.
5. DA calculation must be a coupled mass and energy balance including vent, drains, condensate, makeup, recirculation and steam condensate. The helper is only an early-stage utility.
6. Turbine extraction conditions/capacity must be confirmed by the turbine vendor or approved turbine heat balance.
7. All calculated outputs require engineering review and applicable ASME/IBR/EN and company-standard checks before design release.
