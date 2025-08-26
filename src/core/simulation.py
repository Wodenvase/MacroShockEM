from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import polars as pl

from .bond_math import modified_duration, convexity, price_change_approx, price_yield_to_maturity


@dataclass
class ShockInputs:
	usd_appreciation: float  # e.g., 0.1 for +10%
	oil_price_change: float  # e.g., -0.25 for -25%
	local_inflation_spike: float  # absolute inflation bump (e.g., +0.05)


def map_shocks_to_yield_shift(country: str, shock: ShockInputs) -> float:
	"""Very simple mapping: FX and oil shocks increase local yields via inflation/term premium.
	This is a placeholder linear model; replace with econometric mapping later.
	"""
	fx_to_yield_beta = 0.5  # 10% USD up -> +50 bps baseline
	oil_to_yield_beta = -0.2 if country == "Nigeria" else 0.3  # oil exporter vs importer
	inflation_to_yield_beta = 1.0
	delta_y = fx_to_yield_beta * shock.usd_appreciation
	delta_y += oil_to_yield_beta * shock.oil_price_change
	delta_y += inflation_to_yield_beta * shock.local_inflation_spike
	return float(delta_y)


def simulate_price_impacts(bonds: pl.DataFrame, shock: ShockInputs) -> pl.DataFrame:
	"""Compute price changes for each bond under the given shock."""
	results = []
	for row in bonds.iter_rows(named=True):
		country = row["country"]
		coupon = float(row["coupon"])  # annual
		ytm = float(row["yield_pct"])  # annual
		years = float(row["years_to_maturity"])
		face = float(row["face_value"])

		dy = map_shocks_to_yield_shift(country, shock)
		dur = modified_duration(face, coupon, ytm, years)
		conv = convexity(face, coupon, ytm, years)
		approx_dP_over_P = price_change_approx(dur, conv, dy)
		price0 = price_yield_to_maturity(face, coupon, ytm, years)
		price1 = price0 * (1.0 + approx_dP_over_P)
		results.append({
			"isin": row["isin"],
			"country": country,
			"yield_shift": dy,
			"duration": dur,
			"convexity": conv,
			"price0": price0,
			"price1": price1,
			"dP_pct": approx_dP_over_P * 100.0,
		})
	return pl.from_dicts(results)


def monte_carlo_commodity_fx(bonds: pl.DataFrame, commodity_returns: pl.DataFrame, fx_usd_returns: float, n_paths: int = 1000, seed: int | None = 42) -> pl.DataFrame:
	"""Toy Monte Carlo: sample historical oil returns, correlate loosely with FX via scalar beta.
	Returns distribution of portfolio PnL (%).
	"""
	rng = np.random.default_rng(seed)
	oil_ret = commodity_returns.select(pl.col("oil").pct_change()).drop_nulls().to_series().to_numpy()
	if oil_ret.size == 0:
		oil_ret = np.array([0.0])
	beta_fx_oil = -0.3  # oil down -> USD up
	portfolio_losses = []
	for _ in range(n_paths):
		shock_oil = float(rng.choice(oil_ret))
		usd_app = float(max(0.0, -beta_fx_oil * shock_oil) + fx_usd_returns)
		shock = ShockInputs(usd_appreciation=usd_app, oil_price_change=shock_oil, local_inflation_spike=0.01 * usd_app)
		res = simulate_price_impacts(bonds, shock)
		pnl = (res["price1"].sum() - res["price0"].sum()) / res["price0"].sum()
		portfolio_losses.append(float(pnl))
	return pl.DataFrame({"pnl": portfolio_losses})
