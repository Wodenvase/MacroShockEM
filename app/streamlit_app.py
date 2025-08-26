from __future__ import annotations

import json
from pathlib import Path
import sys

# Ensure project root and src are importable
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "src"))

import plotly.graph_objects as go
import polars as pl
import streamlit as st

from core.simulation import ShockInputs, simulate_price_impacts, monte_carlo_commodity_fx
from core.scenarios import load_presets
from data.loader import load_bonds, load_commodities

st.set_page_config(page_title="MacroShock EM", layout="wide")
st.title("Sovereign Risk & Commodity Dependence Simulator")

# Load data
bonds = load_bonds(BASE / "data/bonds.csv")
commod = load_commodities(BASE / "data/commodities.csv")
scenarios = load_presets(BASE / "scenarios/presets.json")

with st.sidebar:
	st.header("Shocks")
	scenario_names = [s.name for s in scenarios]
	sel = st.selectbox("Preset", options=["Custom"] + scenario_names)
	if sel != "Custom":
		sc = next(s for s in scenarios if s.name == sel)
		usd_app = st.number_input("USD appreciation (%)", value=sc.usd_appreciation * 100.0, step=1.0)
		oil_chg = st.number_input("Oil price change (%)", value=sc.oil_price_change * 100.0, step=1.0)
		infl_spike = st.number_input("Inflation spike (pp)", value=sc.local_inflation_spike * 100.0, step=0.5)
	else:
		usd_app = st.number_input("USD appreciation (%)", value=10.0, step=1.0)
		oil_chg = st.number_input("Oil price change (%)", value=-10.0, step=1.0)
		infl_spike = st.number_input("Inflation spike (pp)", value=2.0, step=0.5)
	
	run_btn = st.button("Run Simulation")

shock = ShockInputs(
	usd_appreciation=usd_app / 100.0,
	oil_price_change=oil_chg / 100.0,
	local_inflation_spike=infl_spike / 100.0,
)

if run_btn:
	res = simulate_price_impacts(bonds, shock)
	# Panel: yield shift summary by country
	country_summary = res.group_by("country").agg([
		pl.col("dP_pct").mean().alias("avg_dP_pct"),
		pl.col("price0").sum().alias("mv0"),
		pl.col("price1").sum().alias("mv1"),
	])
	
	col1, col2 = st.columns(2)
	with col1:
		st.subheader("Portfolio Loss Distribution (Monte Carlo)")
		mc = monte_carlo_commodity_fx(bonds, commod, fx_usd_returns=shock.usd_appreciation, n_paths=500)
		fig_hist = go.Figure()
		fig_hist.add_histogram(x=mc["pnl"].to_numpy() * 100.0, nbinsx=40)
		fig_hist.update_layout(xaxis_title="Portfolio PnL (%)", yaxis_title="Frequency")
		st.plotly_chart(fig_hist, use_container_width=True)
	with col2:
		st.subheader("Country Loss Heatmap (avg dP%)")
		heat = go.Figure(data=go.Heatmap(
			z=country_summary["avg_dP_pct"].to_numpy(),
			x=country_summary["country"].to_list(),
			y=["Impact"],
			colorscale="RdBu",
			reversescale=True,
		))
		heat.update_layout(height=350)
		st.plotly_chart(heat, use_container_width=True)

	st.subheader("Bond-level Price Changes")
	st.dataframe(res.with_columns([
		pl.col("dP_pct").round(2),
		pl.col("price0").round(2),
		pl.col("price1").round(2),
	]))

	st.subheader("Key Metrics")
	pnl = (res["price1"].sum() - res["price0"].sum()) / res["price0"].sum() * 100.0
	st.metric("Portfolio PnL (%)", f"{pnl:.2f}")
