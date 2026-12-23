"""Command line interface.

  python -m ashare_signal_lab sample examples/sample.csv
  python -m ashare_signal_lab report data.csv --out report.md
  python -m ashare_signal_lab score data.csv
"""
from __future__ import annotations

import argparse
import sys

from .backtest import BacktestConfig, run_backtest
from .data import load_csv, write_csv
from .report import render_report
from .sample import generate_sample
from .signals import score_latest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ashare-signal-lab",
                                     description="A股信号与回测实验室（研究工具，不构成投资建议）")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sample = sub.add_parser("sample", help="生成模拟示例数据 CSV")
    p_sample.add_argument("out")
    p_sample.add_argument("--days", type=int, default=250)
    p_sample.add_argument("--seed", type=int, default=42)

    p_score = sub.add_parser("score", help="查看最新信号评分")
    p_score.add_argument("csv")

    p_report = sub.add_parser("report", help="回测并输出 Markdown 复盘报告")
    p_report.add_argument("csv")
    p_report.add_argument("--out", default="-", help="输出路径，- 表示打印")
    p_report.add_argument("--cash", type=float, default=100_000.0)
    p_report.add_argument("--position", type=float, default=0.5)
    p_report.add_argument("--entry", type=float, default=70.0)
    p_report.add_argument("--exit", type=float, default=40.0)
    p_report.add_argument("--stop-loss", type=float, default=0.07)
    p_report.add_argument("--simulated", action="store_true",
                          help="标注为模拟数据报告")

    args = parser.parse_args(argv)
    try:
        if args.cmd == "sample":
            write_csv(generate_sample(args.days, args.seed), args.out)
            print(f"已生成模拟数据（非真实行情）: {args.out}")
        elif args.cmd == "score":
            sig = score_latest(load_csv(args.csv))
            print(f"{sig.day} 收盘 {sig.close:.2f} 评分 {sig.score:.0f}/100")
            for reason in sig.reasons:
                print(f"  - {reason}")
        elif args.cmd == "report":
            bars = load_csv(args.csv)
            cfg = BacktestConfig(initial_cash=args.cash,
                                 position_fraction=args.position,
                                 entry_score=args.entry, exit_score=args.exit,
                                 stop_loss=args.stop_loss)
            text = render_report(bars, score_latest(bars),
                                 run_backtest(bars, cfg), simulated=args.simulated)
            if args.out == "-":
                print(text)
            else:
                with open(args.out, "w", encoding="utf-8") as fh:
                    fh.write(text)
                print(f"报告已写入: {args.out}")
    except (ValueError, OSError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
