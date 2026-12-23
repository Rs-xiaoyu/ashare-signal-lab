"""Transparent 0-100 signal scoring: 5-day line + volume ratio + momentum.

Every point is explained in `reasons` so a beginner can audit the score.
This is a research heuristic, not a buy recommendation.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .data import Bar
from .indicators import pct_change, sma, volatility, volume_ratio


@dataclass
class Signal:
    index: int
    day: str
    score: float
    reasons: list[str] = field(default_factory=list)
    close: float = 0.0
    ma5: float | None = None
    ma20: float | None = None
    vol_ratio: float | None = None
    day_change: float | None = None
    vol20: float | None = None


def score_series(bars: list[Bar]) -> list[Signal]:
    closes = [b.close for b in bars]
    volumes = [b.volume for b in bars]
    ma5, ma20 = sma(closes, 5), sma(closes, 20)
    vr, chg, vol = volume_ratio(volumes, 5), pct_change(closes), volatility(closes, 20)
    signals: list[Signal] = []
    for i, bar in enumerate(bars):
        score, reasons = 0.0, []
        # Trend vs 5-day line (30 pts)
        if ma5[i] is not None:
            if bar.close > ma5[i]:
                score += 30; reasons.append("收盘站上5日线 +30")
            elif bar.close > ma5[i] * 0.99:
                score += 12; reasons.append("收盘贴近5日线 +12")
            else:
                reasons.append("收盘在5日线下方 +0")
        # Short vs medium trend (20 pts)
        if ma5[i] is not None and ma20[i] is not None:
            if ma5[i] > ma20[i]:
                score += 20; reasons.append("5日线在20日线上方 +20")
            else:
                reasons.append("5日线在20日线下方 +0")
        # Volume ratio: healthy expansion scores, climax volume is penalised (25 pts)
        if vr[i] is not None:
            if 1.2 <= vr[i] <= 2.5:
                score += 25; reasons.append(f"量比 {vr[i]:.2f} 温和放量 +25")
            elif 1.0 <= vr[i] < 1.2:
                score += 12; reasons.append(f"量比 {vr[i]:.2f} 略放量 +12")
            elif vr[i] > 2.5:
                score += 5; reasons.append(f"量比 {vr[i]:.2f} 过度放量(警惕出货) +5")
            else:
                reasons.append(f"量比 {vr[i]:.2f} 缩量 +0")
        # Momentum without chasing limit-up style spikes (15 pts)
        if chg[i] is not None:
            if 0 < chg[i] <= 0.05:
                score += 15; reasons.append(f"当日涨幅 {chg[i]:.2%} 温和 +15")
            elif 0.05 < chg[i] <= 0.09:
                score += 6; reasons.append(f"当日涨幅 {chg[i]:.2%} 偏大不追高 +6")
            elif chg[i] > 0.09:
                reasons.append(f"当日涨幅 {chg[i]:.2%} 过热 +0")
            else:
                reasons.append(f"当日涨跌 {chg[i]:.2%} 未转强 +0")
        # Volatility guard (10 pts)
        if vol[i] is not None:
            if vol[i] <= 0.45:
                score += 10; reasons.append(f"20日波动率 {vol[i]:.0%} 可控 +10")
            elif vol[i] <= 0.70:
                score += 4; reasons.append(f"20日波动率 {vol[i]:.0%} 偏高 +4")
            else:
                reasons.append(f"20日波动率 {vol[i]:.0%} 过高 +0")
        signals.append(Signal(i, bar.day.isoformat(), round(score, 1), reasons,
                              bar.close, ma5[i], ma20[i], vr[i], chg[i], vol[i]))
    return signals


def score_latest(bars: list[Bar]) -> Signal:
    if not bars:
        raise ValueError("no bars")
    return score_series(bars)[-1]
