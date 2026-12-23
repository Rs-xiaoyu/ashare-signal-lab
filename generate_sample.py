"""Regenerate the SIMULATED example data and report.

Run from the project root:
    PYTHONPATH=src python3 examples/generate_sample.py
The data is synthetic and does not correspond to any real security.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ashare_signal_lab.backtest import run_backtest
from ashare_signal_lab.data import write_csv
from ashare_signal_lab.report import render_report
from ashare_signal_lab.sample import generate_sample
from ashare_signal_lab.signals import score_latest

here = Path(__file__).resolve().parent
bars = generate_sample(days=250, seed=42)
write_csv(bars, here / "sample.csv")
report = render_report(bars, score_latest(bars), run_backtest(bars), simulated=True)
(here / "sample-report.md").write_text(report, encoding="utf-8")
print("模拟示例已生成: examples/sample.csv, examples/sample-report.md")
