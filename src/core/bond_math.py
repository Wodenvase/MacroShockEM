from __future__ import annotations

import math
from typing import Tuple

import numpy as np


def price_yield_to_maturity(face_value: float, coupon_rate: float, yield_rate: float, years_to_maturity: float, payments_per_year: int = 2) -> float:
	"""Price a fixed-coupon bond given YTM.

	Args:
		face_value: Redemption value at maturity.
		coupon_rate: Annual coupon rate (e.g., 0.05 for 5%).
		yield_rate: Annual yield to maturity (continuously compounded not assumed) as simple APR.
		years_to_maturity: Time to maturity in years.
		payments_per_year: Coupon frequency per year.
	"""
	periods = int(round(years_to_maturity * payments_per_year))
	coupon = face_value * coupon_rate / payments_per_year
	period_yield = yield_rate / payments_per_year
	if periods == 0:
		return face_value
	pv_coupons = sum(coupon / ((1 + period_yield) ** t) for t in range(1, periods + 1))
	pv_redemption = face_value / ((1 + period_yield) ** periods)
	return pv_coupons + pv_redemption


def macaulay_duration(face_value: float, coupon_rate: float, yield_rate: float, years_to_maturity: float, payments_per_year: int = 2) -> float:
	"""Compute Macaulay duration in years."""
	periods = int(round(years_to_maturity * payments_per_year))
	if periods == 0:
		return 0.0
	coupon = face_value * coupon_rate / payments_per_year
	period_yield = yield_rate / payments_per_year
	cashflows = [coupon] * (periods - 1) + [coupon + face_value]
	pv_factors = [(1 + period_yield) ** t for t in range(1, periods + 1)]
	pv_cashflows = [cf / df for cf, df in zip(cashflows, pv_factors)]
	bond_price = sum(pv_cashflows)
	weighted_times = [t * c for t, c in zip(range(1, periods + 1), pv_cashflows)]
	mac_dur_periods = sum(weighted_times) / bond_price
	return mac_dur_periods / payments_per_year


def modified_duration(face_value: float, coupon_rate: float, yield_rate: float, years_to_maturity: float, payments_per_year: int = 2) -> float:
	"""Compute Modified duration in years."""
	mac = macaulay_duration(face_value, coupon_rate, yield_rate, years_to_maturity, payments_per_year)
	period_yield = yield_rate / payments_per_year
	return mac / (1 + period_yield)


def convexity(face_value: float, coupon_rate: float, yield_rate: float, years_to_maturity: float, payments_per_year: int = 2) -> float:
	"""Approximate convexity in years^2."""
	periods = int(round(years_to_maturity * payments_per_year))
	if periods == 0:
		return 0.0
	coupon = face_value * coupon_rate / payments_per_year
	period_yield = yield_rate / payments_per_year
	cashflows = [coupon] * (periods - 1) + [coupon + face_value]
	conv = 0.0
	for t, cf in enumerate(cashflows, start=1):
		df = (1 + period_yield) ** t
		conv += cf * t * (t + 1) / (df * (1 + period_yield) ** 2)
	price = price_yield_to_maturity(face_value, coupon_rate, yield_rate, years_to_maturity, payments_per_year)
	return conv / price / (payments_per_year ** 2)


def price_change_approx(duration_years: float, convexity_years2: float, delta_y: float) -> float:
	"""Return dP/P approximation using duration and convexity.
	Delta P/P ≈ -D*Δy + 0.5*C*(Δy)^2
	"""
	return -duration_years * delta_y + 0.5 * convexity_years2 * (delta_y ** 2)
