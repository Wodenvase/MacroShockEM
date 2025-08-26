from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List

from .simulation import ShockInputs


@dataclass
class Scenario:
	name: str
	usd_appreciation: float
	oil_price_change: float
	local_inflation_spike: float

	def to_shock(self) -> ShockInputs:
		return ShockInputs(
			usd_appreciation=self.usd_appreciation,
			oil_price_change=self.oil_price_change,
			local_inflation_spike=self.local_inflation_spike,
		)


def load_presets(path: str | Path) -> List[Scenario]:
	data = json.loads(Path(path).read_text())
	scenarios: List[Scenario] = []
	for item in data:
		scenarios.append(Scenario(
			name=item["name"],
			usd_appreciation=float(item["usd_appreciation"]),
			oil_price_change=float(item["oil_price_change"]),
			local_inflation_spike=float(item["local_inflation_spike"]),
		))
	return scenarios
