"""Deterministic SIMULATED sample data generator.

The output is synthetic (seeded random walk with trend regimes). It does not
correspond to any real security and must never be presented as market data.
"""
from __future__ import annotations

import random
from datetime import date, timedelta

from .data import Bar


def generate_sample(days: int = 250, seed: int = 42,
                    start: date = date(2025, 1, 2)) -> list[Bar]:
    rng = random.Random(seed)
    bars: list[Bar] = []
    price, day = 10.0, start
    while len(bars) < days:
        if day.weekday() < 5:  # weekdays only
            regime = (len(bars) // 50) % 3  # sideways / up / down regimes
            drift = (0.0, 0.004, -0.003)[regime]
            change = rng.gauss(drift, 0.018)
            open_ = price * (1 + rng.gauss(0, 0.004))
            close = max(0.5, price * (1 + change))
            high = max(open_, close) * (1 + abs(rng.gauss(0, 0.006)))
            low = min(open_, close) * (1 - abs(rng.gauss(0, 0.006)))
            volume = 1_000_000 * (1 + abs(change) * 18) * rng.uniform(0.6, 1.6)
            bars.append(Bar(day, round(open_, 2), round(high, 2),
                            round(low, 2), round(close, 2), round(volume)))
            price = close
        day += timedelta(days=1)
    return bars
