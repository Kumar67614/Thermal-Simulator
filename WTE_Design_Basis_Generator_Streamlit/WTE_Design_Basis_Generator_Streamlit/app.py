import streamlit as st
import pandas as pd
from datetime import datetime
from wte_design_basis.calculations import (
    blend_fuels, combustion_balance, gross_steam_at_boiler,
    scaph_steam_demand, deaerator_steam_demand, steam_enthalpy
)

st.set_page_config(page_title="WTE Design Basis Generator", page_icon="♨️", layout="wide")
st.title("WTE Boiler – Design Basis Generator")
st.caption("Preliminary engineering calculation tool | Validate all inputs and outputs before design release")

with st.sidebar:
    st.header("Project information")
    project = st.text_input("Project name", "WTE Project – Preliminary")
    revision = st.text_input("Revision", "00")
    engineer = st.text_input("Prepared by", "")
    st.info("Default system boundary: required net steam flow available at MSSV.")

st.subheader("1. Boiler and steam requirements")
c1, c2, c3 = st.columns(3)
with c1:
    mssv_tph = st.number_input("Required steam at MSSV (TPH)", min_value=0.01, value=30.0, step=1.0)
    steam_type = st.selectbox("Steam condition", ["Superheated", "Saturated"])
with c2:
    mssv_pressure = st.number_input("MSSV pressure (kg/cm²(g))", min_value=0.0, value=45.0, step=1.0)
    mssv_temp = st.number_input("MSSV temperature (°C)", min_value=0.0, value=400.0, step=5.0, disabled=(steam_type == "Saturated"))
with c3:
    blowdown_pct = st.number_input("Blowdown (% of gross steam)", min_value=0.0, max_value=20.0, value=3.0, step=0.5)
    other_upstream_tph = st.number_input("Other steam outlets upstream of MSSV (TPH)", min_value=0.0, value=0.0, step=0.1)

st.subheader("2. Auxiliary steam supply arrangement")
st.write("Select the source and connection boundary separately for each auxiliary consumer.")
aux_rows = []
for label in ["Deaerator", "FD SCAPH", "SA SCAPH"]:
    with st.expander(f"{label} settings", expanded=(label == "Deaerator")):
        a, b, c = st.columns(3)
        with a:
            source = st.selectbox(f"{label}: steam source", ["Turbine extraction", "Direct boiler steam", "Other / external"], key=f"{label}_src")
        with b:
            boundary = st.selectbox(f"{label}: take-off location", ["Upstream of MSSV", "Downstream of MSSV", "External to boiler boundary"], key=f"{label}_boundary")
        with c:
            flow = st.number_input(f"{label}: steam consumption (TPH)", min_value=0.0, value=0.0, step=0.1, key=f"{label}_flow")
        aux_rows.append({"Consumer": label, "Steam source": source, "Take-off location": boundary, "Steam flow (TPH)": flow})
aux_df = pd.DataFrame(aux_rows)

st.subheader("3. Fuel blend and fuel analysis")
st.caption("Enter all analyses on the same basis. This starter version expects as-received mass percentages.")
default_fuels = pd.DataFrame([
    {"Fuel": "RDF", "Blend (wt%)": 75.0, "GCV (kcal/kg)": 3200.0, "C (%)": 25.0, "H (%)": 3.0, "O (%)": 18.0, "N (%)": 1.0, "S (%)": 0.2, "Moisture (%)": 35.0, "Ash (%)": 17.8},
    {"Fuel": "Rice husk", "Blend (wt%)": 25.0, "GCV (kcal/kg)": 3000.0, "C (%)": 35.0, "H (%)": 4.5, "O (%)": 32.0, "N (%)": 0.5, "S (%)": 0.1, "Moisture (%)": 10.0, "Ash (%)": 17.9},
])
fuel_df = st.data_editor(default_fuels, num_rows="dynamic", use_container_width=True, key="fuel_editor")

st.subheader("4. Combustion and thermal assumptions")
a, b, c, d = st.columns(4)
with a:
    excess_air_pct = st.number_input("Excess air (%)", min_value=0.0, max_value=150.0, value=40.0, step=5.0)
with b:
    boiler_eff_pct = st.number_input("Boiler efficiency (%)", min_value=1.0, max_value=100.0, value=80.0, step=1.0)
with c:
    fw_temp = st.number_input("Feedwater temperature at boiler inlet (°C)", min_value=0.0, value=130.0, step=5.0)
with d:
    scaph_airflow = st.number_input("SCAPH air flow (kg/h)", min_value=0.0, value=0.0, step=100.0)

a, b, c = st.columns(3)
with a:
    air_in = st.number_input("SCAPH air inlet temperature (°C)", value=30.0, step=5.0)
with b:
    air_out = st.number_input("SCAPH air outlet temperature (°C)", value=150.0, step=5.0)
with c:
    cp_air = st.number_input("Air Cp (kJ/kg·K)", min_value=0.1, value=1.005, step=0.005, format="%.3f")

st.subheader("5. Optional steam conditions for auxiliary calculations")
a, b, c = st.columns(3)
with a:
    scaph_steam_h = st.number_input("SCAPH steam enthalpy (kJ/kg)", min_value=0.0, value=2800.0, step=10.0)
with b:
    scaph_cond_h = st.number_input("SCAPH condensate enthalpy (kJ/kg)", min_value=0.0, value=500.0, step=10.0)
with c:
    da_steam_h = st.number_input("DA heating steam enthalpy (kJ/kg)", min_value=0.0, value=2800.0, step=10.0)
a, b = st.columns(2)
with a:
    da_inlet_flow = st.number_input("DA inlet water/condensate total (TPH)", min_value=0.0, value=30.0, step=1.0)
    da_inlet_h = st.number_input("DA inlet mixed enthalpy (kJ/kg)", min_value=0.0, value=550.0, step=10.0)
with b:
    da_outlet_h = st.number_input("DA outlet water enthalpy (kJ/kg)", min_value=0.0, value=650.0, step=10.0)
    da_heat_loss_kw = st.number_input("DA heat loss (kW)", min_value=0.0, value=0.0, step=10.0)

run = st.button("Calculate design basis", type="primary", use_container_width=True)
if run:
    try:
        blend = blend_fuels(fuel_df)
        combustion = combustion_balance(blend, excess_air_pct)
        direct_upstream = sum(r["Steam flow (TPH)"] for r in aux_rows if r["Take-off location"] == "Upstream of MSSV")
        gross = gross_steam_at_boiler(mssv_tph, direct_upstream, other_upstream_tph, blowdown_pct)
        scaph_duty_kw = scaph_airflow * cp_air * (air_out - air_in) / 3600.0
        scaph_tph = scaph_steam_demand(scaph_duty_kw, scaph_steam_h, scaph_cond_h) if scaph_duty_kw > 0 else 0.0
        da_tph = deaerator_steam_demand(da_inlet_flow, da_inlet_h, da_outlet_h, da_steam_h, da_heat_loss_kw)
        gcv_kjkg = blend["GCV (kcal/kg)"] * 4.1868
        steam_duty_kjkg = max(0.0, (gross * 1000.0 * 0 + 1)) # placeholder to keep unit handling explicit
        # Fuel rate is a preliminary duty estimate. Steam enthalpy must be confirmed from a steam-property calculation.
        try:
            h_steam = steam_enthalpy(mssv_pressure, mssv_temp if steam_type == "Superheated" else None)
            h_fw = 4.1868 * fw_temp
            steam_energy_kw = gross * 1000.0 * (h_steam - h_fw) / 3600.0
            fuel_rate_kgh = steam_energy_kw * 3600.0 / (boiler_eff_pct / 100.0 * gcv_kjkg * 1000.0) * 3600.0 if False else steam_energy_kw * 3600.0 / ((boiler_eff_pct / 100.0) * gcv_kjkg)
            steam_property_note = "IAPWS-IF97 property result used when available."
        except Exception as e:
            h_steam = None; steam_energy_kw = None; fuel_rate_kgh = None
            steam_property_note = f"Steam-property calculation unavailable: {e}. Fuel rate not calculated."

        st.success("Calculation completed. Review all warnings and assumptions below.")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Required MSSV flow", f"{mssv_tph:.2f} TPH")
        k2.metric("Preliminary gross steam", f"{gross:.2f} TPH")
        k3.metric("Blended GCV", f"{blend['GCV (kcal/kg)']:.1f} kcal/kg")
        k4.metric("Blended moisture", f"{blend['Moisture (%)']:.2f} %")

        st.markdown("#### Blended fuel properties")
        st.dataframe(pd.DataFrame([blend]), use_container_width=True)
        st.markdown("#### Preliminary combustion results (per kg fuel)")
        st.dataframe(pd.DataFrame([combustion]), use_container_width=True)
        st.markdown("#### Auxiliary steam and duty")
        aux_out = aux_df.copy()
        aux_out.loc[len(aux_out)] = ["Calculated SCAPH (combined)", "Based on entered duty", "N/A", scaph_tph]
        aux_out.loc[len(aux_out)] = ["Calculated Deaerator", "Based on entered enthalpies", "N/A", da_tph]
        st.dataframe(aux_out, use_container_width=True)
        st.write(f"**SCAPH duty:** {scaph_duty_kw:.2f} kW")
        st.write(f"**DA heat loss entered:** {da_heat_loss_kw:.2f} kW")
        st.markdown("#### Boiler thermal estimate")
        if fuel_rate_kgh is not None:
            st.write(f"Steam enthalpy: {h_steam:.2f} kJ/kg")
            st.write(f"Approximate feedwater enthalpy: {h_fw:.2f} kJ/kg (water Cp approximation)")
            st.write(f"Preliminary steam duty: {steam_energy_kw:.2f} kW")
            st.metric("Preliminary fuel consumption", f"{fuel_rate_kgh:.1f} kg/h")
        else:
            st.warning(steam_property_note)
        st.markdown("#### Engineering checks / limitations")
        warnings = []
        if abs(float(fuel_df["Blend (wt%)"].sum()) - 100) > 0.01: warnings.append("Fuel blend percentages do not total 100%.")
        if blend["Moisture (%)"] + blend["Ash (%)"] > 100: warnings.append("Blended moisture plus ash exceeds 100%; check analysis basis/data.")
        if steam_type == "Saturated": warnings.append("Saturated steam temperature should be obtained from pressure-dependent steam properties; this starter UI does not infer it yet.")
        warnings += ["DA and SCAPH steam flows are only added to gross boiler generation when their take-off location is upstream of MSSV.",
                     "For turbine extraction downstream of MSSV, auxiliary flow is already contained within the MSSV steam flow; do not add it again.",
                     "The DA and SCAPH calculations use user-entered enthalpies and are preliminary; confirm actual pressure, temperature, condensate state and losses.",
                     "Combustion assumes complete combustion and simplified dry-air oxygen fraction; include CO, unburnt carbon, leakage, humidity and ash partitioning in the detailed design model.",
                     "Fuel consumption is a preliminary energy estimate. Confirm the system boundary, steam properties, blowdown enthalpy, all steam outlets and approved boiler efficiency before use.",
                     "This application is not an approved design tool and does not replace TBWES engineering review, codes or vendor confirmation."]
        for w in warnings: st.warning(w)

        report = {
            "Project": project, "Revision": revision, "Prepared by": engineer,
            "Required MSSV steam (TPH)": mssv_tph, "Preliminary gross steam (TPH)": gross,
            "Blended GCV (kcal/kg)": blend["GCV (kcal/kg)"], "Blended moisture (%)": blend["Moisture (%)"],
            "Blended ash (%)": blend["Ash (%)"], "SCAPH duty (kW)": scaph_duty_kw,
            "SCAPH calculated steam (TPH)": scaph_tph, "DA calculated steam (TPH)": da_tph,
            "Calculation timestamp": datetime.now().isoformat(timespec="seconds")
        }
        out = pd.ExcelWriter("/tmp/wte_design_basis_report.xlsx", engine="openpyxl")
        pd.DataFrame([report]).to_excel(out, sheet_name="Summary", index=False)
        pd.DataFrame([blend]).to_excel(out, sheet_name="Fuel Blend", index=False)
        pd.DataFrame([combustion]).to_excel(out, sheet_name="Combustion", index=False)
        aux_df.to_excel(out, sheet_name="Auxiliary Arrangement", index=False)
        out.close()
        with open("/tmp/wte_design_basis_report.xlsx", "rb") as f:
            st.download_button("Download Excel design basis report", f, file_name="WTE_Design_Basis_Report.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as exc:
        st.error(f"Input/calculation error: {exc}")

st.divider()
st.caption("Version 0.1 | Preliminary MVP | All values are subject to engineering verification.")
