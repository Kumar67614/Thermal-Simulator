# WTE Design Basis Generator – Streamlit MVP

## Run locally

1. Install Python 3.10 or newer.
2. Extract the ZIP.
3. Open a terminal in the extracted project folder.
4. Create and activate a virtual environment (recommended):

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Start the application:

```bash
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

Upload/push the complete extracted project folder to a GitHub repository. In Streamlit Community Cloud, select `app.py` as the main file. Keep `requirements.txt` in the repository root.

## Included preliminary calculations

- Weighted fuel blend analysis (as-received basis expected)
- Theoretical oxygen and air, approximate actual air and simplified wet flue-gas mass
- Preliminary gross boiler steam requirement from MSSV net flow, upstream auxiliary branches and blowdown
- SCAPH duty and steam demand using entered enthalpies
- Deaerator heating steam demand using a simplified steady-state energy balance
- Steam enthalpy via IAPWS-IF97 when applicable
- Excel summary export

## Engineering limitations

This is a starter/MVP and is not an approved boiler design program. It does not yet implement a complete validated boiler heat balance, turbine cycle/extraction model, full wet/dry flue-gas composition, flue-gas volume at reference conditions, ash partitioning, air leakage, CO/unburnt carbon, DA vent/drain balance, heat exchanger rating, pressure drops, control range, or code checks. Confirm all input bases and project boundaries. Do not use generated values for released design without independent engineering verification and applicable TBWES standards, ASME/IBR/EN requirements and vendor data.
