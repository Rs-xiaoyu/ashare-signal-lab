"""Simple long-only backtest with position sizing, stop-loss, fees, slippage.

Fills happen at the signal day's close (a simplification, documented in the
README). No broker connection and no real orders — ever.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .data import Bar
from .indicators import max_drawdown, pct_change, sharpe_ratio
from .signals import score_series


@dataclass
class BacktestConfig:
    initial_cash: float = 100_000.0
    entry_score: float = 70.0     # buy when score >= this
    exit_score: float = 40.0      # sell when score <= this
    position_fraction: float = 0.5  # fraction of equity per position
    stop_loss: float = 0.07       # exit if down this fraction from entry
    fee_rate: float = 0.0003      # commission per side
    stamp_duty: float = 0.0005    # sell-side stamp duty (A-share style)
    slippage: float = 0.001       # adverse fill adjustment per side
    lot_size: int = 100           # A-share board lot

    def validate(self) -> None:
        if self.initial_cash <= 0:
            raise ValueError("initial_cash must be positive")
        if not 0 < self.position_fraction <= 1:
            raise ValueError("position_fraction must be in (0, 1]")
        if self.entry_score <= self.exit_score:
            raise ValueError("entry_score must exceed exit_score")
        if not 0 < self.stop_loss < 1:
            raise ValueError("stop_loss must be in (0, 1)")


@dataclass
class Trade:
    entry_day: str
    exit_day: str
    entry_price: float
    exit_price: float
    shares: int
    pnl: float
    return_pct: float
    exit_reason: str


@dataclass
class BacktestResult:
    config: BacktestConfig
    equity_curve: list[tuple[str, float]] = field(default_factory=list)
    trades: list[Trade] = field(default_factory=list)
    final_equity: float = 0.0
    total_return: float = 0.0
    max_drawdown: float = 0.0
    sharpe: float = 0.0
    win_rate: float = 0.0
    exposure: float = 0.0  # fraction of days holding a position


def run_backtest(bars: list[Bar], config: BacktestConfig | None = None) -> BacktestResult:
    cfg = config or BacktestConfig()
    cfg.validate()
    if len(bars) < 25:
        raise ValueError("need at least 25 bars for a meaningful backtest")
    signals = score_series(bars)
    cash, shares, entry_price, entry_day = cfg.initial_cash, 0, 0.0, ""
    result = BacktestResult(cfg)
    held_days = 0

    def sell(bar: Bar, reason: str) -> None:
        nonlocal cash, shares
        price = bar.close * (1 - cfg.slippage)
        proceeds = shares * price
        fees = proceeds * (cfg.fee_rate + cfg.stamp_duty)
        cash += proceeds - fees
        cost = shares * entry_price
        result.trades.append(Trade(entry_day, bar.day.isoformat(), entry_price,
                                   price, shares, proceeds - fees - cost,
                                   (proceeds - fees) / cost - 1 if cost else 0.0, reason))
        shares = 0

    for bar, sig in zip(bars, signals):
        if shares:
            held_days += 1
            if bar.close <= entry_price * (1 - cfg.stop_loss):
                sell(bar, "止损")
            elif sig.score <= cfg.exit_score:
                sell(bar, "信号转弱")
        if not shares and sig.score >= cfg.entry_score:
            price = bar.close * (1 + cfg.slippage)
            budget = cash * cfg.position_fraction
            lots = int(budget // (price * cfg.lot_size * (1 + cfg.fee_rate)))
            if lots > 0:
                shares = lots * cfg.lot_size
                cost = shares * price
                cash -= cost + cost * cfg.fee_rate
                entry_price, entry_day = price, bar.day.isoformat()
        result.equity_curve.append((bar.day.isoformat(), cash + shares * bar.close))

    if shares:  # close out at the end for honest accounting
        sell(bars[-1], "回测结束平仓")
        result.equity_curve[-1] = (bars[-1].day.isoformat(), cash)

    equities = [v for _, v in result.equity_curve]
    result.final_equity = equities[-1]
    result.total_return = equities[-1] / cfg.initial_cash - 1
    result.max_drawdown = max_drawdown(equities)
    result.sharpe = sharpe_ratio([r for r in pct_change(equities) if r is not None])
    wins = sum(1 for t in result.trades if t.pnl > 0)
    result.win_rate = wins / len(result.trades) if result.trades else 0.0
    result.exposure = held_days / len(bars)
    return result
