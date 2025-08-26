# MacroShock EM: Sovereign Risk & Commodity Dependence Simulator

Stress-test sovereign local-currency bond portfolios of commodity-dependent EM/frontier economies under global shocks.

## Quickstart

1) Install uv (recommended): `curl -LsSf https://astral.sh/uv/install.sh | sh`

2) Create and sync environment:
```
uv sync
```

3) Run the Streamlit app:
```
uv run streamlit run app/streamlit_app.py
```

## Data
Sample CSVs are in `data/` and scenario presets in `scenarios/presets.json`.
Replace with real sources (World Bank, IMF, etc.) when ready.

## Structure
```
app/
  streamlit_app.py
src/
  core/
    bond_math.py
    simulation.py
    scenarios.py
  data/
    loader.py
data/
  bonds.csv
  commodities.csv
  fx.csv
scenarios/
  presets.json
```

License: MIT
