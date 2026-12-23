"""ashare-signal-lab: A-share signal scoring and backtesting lab.

Research tool only. Not investment advice. No broker connection, no orders.
"""
from .data import Bar, load_csv
from .signals import Signal, score_latest
from .backtest import BacktestConfig, BacktestResult, run_backtest

__version__ = "0.1.0"
__all__ = ["Bar", "load_csv", "Signal", "score_latest",
           "BacktestConfig", "BacktestResult", "run_backtest", "__version__"]
