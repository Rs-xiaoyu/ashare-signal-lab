"""Regenerate the SIMULATED example data and report.

Run from the project root:
    python3 generate_sample.py
The data is synthetic and does not correspond to any real security.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from backtest import run_backtest
from data import write_csv
from report import render_report
from sample import generate_sample
from signals import score_latest

here = Path(__file__).resolve().parent
bars = generate_sample(days=250, seed=42)
write_csv(bars, here / "sample.csv")
report = render_report(bars, score_latest(bars), run_backtest(bars), simulated=True)
(here / "sample-report.md").write_text(report, encoding="utf-8")
print("模拟示例已生成: sample.csv, sample-report.md")
