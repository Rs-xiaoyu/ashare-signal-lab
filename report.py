"""Markdown review report （复盘报告） generation."""
from __future__ import annotations

from .backtest import BacktestResult
from .data import Bar
from .signals import Signal

RISK_NOTICE = (
    "> ⚠️ 风险提示：本工具仅供学习与研究，信号与回测结果不构成任何投资建议；"
    "历史表现不代表未来收益。本工具不连接券商、不下单、不碰真实资金。"
    "股市有风险，决策请独立判断。\n"
    "> Risk notice: research/education only, not investment advice. "
    "No broker connection, no real orders."
)


def render_report(bars: list[Bar], latest: Signal, result: BacktestResult,
                  title: str = "A股信号复盘报告", simulated: bool = False) -> str:
    cfg = result.config
    lines = [f"# {title}", ""]
    if simulated:
        lines += ["> 📌 本报告使用**模拟数据**演示，不对应任何真实股票。", ""]
    lines += [
        f"- 数据区间：{bars[0].day} ~ {bars[-1].day}（{len(bars)} 个交易日）",
        f"- 最新收盘：{latest.close:.2f}，信号评分：**{latest.score:.0f}/100**",
        "",
        "## 最新信号拆解",
        "",
    ]
    lines += [f"- {r}" for r in latest.reasons] or ["- 数据不足，暂无信号"]
    lines += [
        "",
        "## 回测结果",
        "",
        f"- 初始资金：{cfg.initial_cash:,.0f} 元，单票仓位上限：{cfg.position_fraction:.0%}",
        f"- 入场/离场评分：≥{cfg.entry_score:.0f} / ≤{cfg.exit_score:.0f}，止损：{cfg.stop_loss:.0%}",
        f"- 成本假设：佣金 {cfg.fee_rate:.2%}/边，印花税 {cfg.stamp_duty:.2%}（卖出），滑点 {cfg.slippage:.2%}/边",
        f"- 期末净值：{result.final_equity:,.2f} 元，总收益：{result.total_return:+.2%}",
        f"- 最大回撤：{result.max_drawdown:.2%}，夏普比率：{result.sharpe:.2f}",
        f"- 交易次数：{len(result.trades)}，胜率：{result.win_rate:.0%}，持仓天数占比：{result.exposure:.0%}",
        "",
        "## 交易明细",
        "",
        "| 入场 | 离场 | 入场价 | 离场价 | 股数 | 盈亏(元) | 收益率 | 原因 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for t in result.trades:
        lines.append(f"| {t.entry_day} | {t.exit_day} | {t.entry_price:.2f} | "
                     f"{t.exit_price:.2f} | {t.shares} | {t.pnl:+,.2f} | "
                     f"{t.return_pct:+.2%} | {t.exit_reason} |")
    if not result.trades:
        lines.append("| - | - | - | - | - | - | - | 无交易（空仓也是选择） |")
    lines += ["", "## 净值曲线数据（抽样）", "",
              "| 日期 | 净值(元) |", "|---|---|"]
    curve = result.equity_curve
    step = max(1, len(curve) // 20)
    for day, value in curve[::step]:
        lines.append(f"| {day} | {value:,.2f} |")
    if curve and curve[-1] not in curve[::step]:
        lines.append(f"| {curve[-1][0]} | {curve[-1][1]:,.2f} |")
    lines += ["", RISK_NOTICE, ""]
    return "\n".join(lines)
