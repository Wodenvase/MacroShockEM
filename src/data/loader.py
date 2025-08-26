from __future__ import annotations

from pathlib import Path

import polars as pl


def load_bonds(path: str | Path) -> pl.DataFrame:
	return pl.read_csv(path)


def load_commodities(path: str | Path) -> pl.DataFrame:
	df = pl.read_csv(path, try_parse_dates=True)
	return df.sort("date")


def load_fx(path: str | Path) -> pl.DataFrame:
	df = pl.read_csv(path, try_parse_dates=True)
	return df.sort("date")


def compute_pct_change(df: pl.DataFrame, cols: list[str]) -> pl.DataFrame:
	return df.with_columns([pl.col(c).pct_change().alias(f"{c}_ret") for c in cols])
