"""Technical indicators on plain lists of floats."""
from __future__ import annotations

import math
import statistics


def sma(values: list[float], window: int) -> list[float | None]:
    """Simple moving average; None until enough data."""
    if window <= 0:
        raise ValueError("window must be positive")
    out: list[float | None] = []
    running = 0.0
    for i, v in enumerate(values):
        running += v
        if i >= window:
            running -= values[i - window]
        out.append(running / window if i >= window - 1 else None)
    return out


def pct_change(values: list[float]) -> list[float | None]:
    out: list[float | None] = [None]
    for prev, cur in zip(values, values[1:]):
        out.append(cur / prev - 1.0 if prev else None)
    return out


def volume_ratio(volumes: list[float], window: int = 5) -> list[float | None]:
    """Today's volume vs. average of the previous `window` days (量比)."""
    out: list[float | None] = []
    for i, v in enumerate(volumes):
        if i < window:
            out.append(None)
            continue
        avg = sum(volumes[i - window:i]) / window
        out.append(v / avg if avg > 0 else None)
    return out


def volatility(closes: list[float], window: int = 20) -> list[float | None]:
    """Annualised volatility of daily log returns over `window` days."""
    rets = [None] + [math.log(c / p) if p > 0 and c > 0 else None
                      for p, c in zip(closes, closes[1:])]
    out: list[float | None] = []
    for i in range(len(closes)):
        chunk = [r for r in rets[max(0, i - window + 1):i + 1] if r is not None]
        if len(chunk) < max(2, window // 2):
            out.append(None)
        else:
            out.append(statistics.pstdev(chunk) * math.sqrt(252))
    return out


def max_drawdown(equity: list[float]) -> float:
    """Largest peak-to-trough decline as a positive fraction."""
    peak = -math.inf
    worst = 0.0
    for v in equity:
        peak = max(peak, v)
        if peak > 0:
            worst = max(worst, 1.0 - v / peak)
    return worst


def sharpe_ratio(daily_returns: list[float], risk_free_annual: float = 0.0) -> float:
    """Annualised Sharpe ratio from daily simple returns."""
    clean = [r for r in daily_returns if r is not None]
    if len(clean) < 2:
        return 0.0
    sd = statistics.pstdev(clean)
    if sd == 0:
        return 0.0
    excess = statistics.fmean(clean) - risk_free_annual / 252
    return excess / sd * math.sqrt(252)
