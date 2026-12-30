from .models import FuelAnalysis

COMPONENTS = ("carbon", "hydrogen", "oxygen", "nitrogen", "sulphur", "moisture", "ash")

def validate_fuels(fuels: list[FuelAnalysis]) -> None:
    if not fuels:
        raise ValueError("At least one fuel is required.")
    if abs(sum(f.blend_fraction for f in fuels) - 1.0) > 1e-6:
        raise ValueError("Fuel blend fractions must sum to 1.000 (100%).")
    for f in fuels:
        if not 0 <= f.blend_fraction <= 1:
            raise ValueError(f"Invalid blend fraction for {f.name}.")
        if any(not 0 <= getattr(f, c) <= 1 for c in COMPONENTS):
            raise ValueError(f"Analysis fractions for {f.name} must be between 0 and 1.")
        if abs(sum(getattr(f, c) for c in COMPONENTS) - 1.0) > 0.005:
            raise ValueError(f"As-received ultimate/proximate fractions for {f.name} do not close to 100%.")
        if f.gcv_kj_kg <= 0:
            raise ValueError(f"GCV for {f.name} must be positive.")

def blend_fuels(fuels: list[FuelAnalysis]) -> dict[str, float]:
    validate_fuels(fuels)
    result = {c: sum(f.blend_fraction * getattr(f, c) for f in fuels) for c in COMPONENTS}
    result["gcv_kj_kg"] = sum(f.blend_fraction * f.gcv_kj_kg for f in fuels)
    return result
