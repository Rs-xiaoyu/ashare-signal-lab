import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ashare_signal_lab.backtest import BacktestConfig, run_backtest
from ashare_signal_lab.data import Bar, load_csv, write_csv
from ashare_signal_lab.indicators import max_drawdown, sharpe_ratio, sma, volume_ratio
from ashare_signal_lab.report import render_report
from ashare_signal_lab.sample import generate_sample
from ashare_signal_lab.signals import score_latest, score_series


def make_bars(closes, volumes=None):
    volumes = volumes or [1_000_000] * len(closes)
    return [Bar(date(2025, 1, 1) + timedelta(days=i), c, c * 1.01, c * 0.99, c, v)
            for i, (c, v) in enumerate(zip(closes, volumes))]


class TestIndicators(unittest.TestCase):
    def test_sma(self):
        self.assertEqual(sma([1, 2, 3, 4, 5], 5), [None, None, None, None, 3.0])

    def test_volume_ratio(self):
        vr = volume_ratio([100] * 5 + [200], 5)
        self.assertAlmostEqual(vr[-1], 2.0)

    def test_max_drawdown(self):
        self.assertAlmostEqual(max_drawdown([100, 120, 60, 90]), 0.5)

    def test_sharpe_flat(self):
        self.assertEqual(sharpe_ratio([0.0, 0.0, 0.0]), 0.0)


class TestData(unittest.TestCase):
    def test_roundtrip_and_chinese_headers(self):
        bars = generate_sample(30)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.csv"
            write_csv(bars, path)
            self.assertEqual(len(load_csv(path)), 30)
            zh = Path(tmp) / "zh.csv"
            zh.write_text("日期,开盘,最高,最低,收盘,成交量\n"
                          "2025-01-02,10,11,9,10.5,1000\n", encoding="utf-8")
            self.assertEqual(load_csv(zh)[0].close, 10.5)

    def test_invalid_bar_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("date,open,high,low,close,volume\n"
                            "2025-01-02,10,9,8,10.5,1000\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_csv(path)


class TestSignalsAndBacktest(unittest.TestCase):
    def test_uptrend_scores_higher_than_downtrend(self):
        up = make_bars([10 + i * 0.1 for i in range(60)],
                       [1_000_000] * 59 + [1_800_000])
        down = make_bars([20 - i * 0.1 for i in range(60)])
        self.assertGreater(score_latest(up).score, score_latest(down).score)
        self.assertTrue(score_latest(up).reasons)

    def test_backtest_on_sample(self):
        bars = generate_sample(250)
        result = run_backtest(bars, BacktestConfig())
        self.assertEqual(len(result.equity_curve), 250)
        self.assertGreater(result.final_equity, 0)
        self.assertTrue(0 <= result.win_rate <= 1)
        self.assertTrue(0 <= result.max_drawdown <= 1)
        for trade in result.trades:
            self.assertEqual(trade.shares % 100, 0)  # board lots

    def test_stop_loss_exits(self):
        closes = [10 + i * 0.15 for i in range(40)] + [14.0, 12.5, 11.0, 10.0, 9.0]
        volumes = [1_000_000] * 39 + [2_000_000] + [1_000_000] * 5
        result = run_backtest(make_bars(closes, volumes),
                              BacktestConfig(entry_score=60, exit_score=-1))
        self.assertTrue(any(t.exit_reason == "止损" for t in result.trades))

    def test_report_contains_risk_notice(self):
        bars = generate_sample(120)
        text = render_report(bars, score_latest(bars), run_backtest(bars),
                             simulated=True)
        self.assertIn("不构成任何投资建议", text)
        self.assertIn("模拟数据", text)
        self.assertIn("最大回撤", text)

    def test_sample_is_deterministic(self):
        self.assertEqual(generate_sample(50, seed=7), generate_sample(50, seed=7))


if __name__ == "__main__":
    unittest.main()
