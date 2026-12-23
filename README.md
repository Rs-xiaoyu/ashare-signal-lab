# ashare-signal-lab · A股信号与回测实验室

> ⚠️ **风险提示 / Risk notice**：本项目仅供学习与研究，信号评分与回测结果**不构成任何投资建议**，历史表现不代表未来收益。本工具**不连接券商、不下单、不碰真实资金**。股市有风险，决策请独立判断。
> Research and education only — **not investment advice**. No broker connection, no real orders.

一个零依赖（Python 标准库）、可审计的 A 股日线信号与回测小实验室：每个评分点都写明理由，适合新手理解「5 日线、量比、仓位、止损、回撤」到底在算什么，而不是黑箱荐股。

A zero-dependency, auditable lab for A-share daily-bar signal scoring and backtesting. Every score point is explained — built for learning, not black-box stock tips.

## 功能 / Features

- 读取 CSV 日线数据（`date,open,high,low,close,volume`，也支持中文表头 日期/开盘/最高/最低/收盘/成交量），带数据校验
- 指标：5/20 日均线、量比、涨跌幅、20 日年化波动率、最大回撤、夏普比率
- 信号评分 0–100：站上 5 日线、均线多头、温和放量、温和涨幅、波动可控，逐项给出中文理由；过度放量与追高会被扣分
- 简单回测：仓位上限、止损、佣金 + 卖出印花税 + 滑点、100 股整手、净值曲线、胜率/回撤/夏普/持仓占比
- 输出 Markdown 复盘报告（含交易明细与净值抽样）
- 模拟数据生成器（种子可复现，**明确标注为模拟数据，不对应真实股票**）

## 快速开始 / Quick start

需要 Python 3.10+，无需安装任何依赖。

```bash
cd ashare-signal-lab
export PYTHONPATH=src

# 1) 生成模拟示例数据（非真实行情）
python3 -m ashare_signal_lab sample examples/sample.csv

# 2) 看最新信号评分
python3 -m ashare_signal_lab score examples/sample.csv

# 3) 回测并生成复盘报告
python3 -m ashare_signal_lab report examples/sample.csv --simulated --out examples/sample-report.md
```

用自己的数据：准备同样格式的 CSV（可从行情软件导出日线），把路径换掉即可。参数示例：

```bash
python3 -m ashare_signal_lab report my-data.csv --cash 200000 --position 0.3 \
    --entry 75 --exit 45 --stop-loss 0.05 --out report.md
```

## 评分规则 / Scoring rules

| 项目 | 满分 | 说明 |
|---|---|---|
| 收盘 vs 5 日线 | 30 | 站上得满分，贴近得部分分 |
| 5 日线 vs 20 日线 | 20 | 短期趋势在中期上方 |
| 量比 | 25 | 1.2–2.5 温和放量满分；>2.5 过度放量只给 5 分 |
| 当日涨幅 | 15 | 0–5% 温和满分；涨太猛不追高 |
| 波动率 | 10 | 20 日年化波动 ≤45% 满分 |

## 回测假设 / Backtest assumptions（重要）

- 信号日收盘价成交（简化假设，真实交易有涨跌停、停牌、排队等摩擦）
- 佣金默认 0.03%/边、卖出印花税 0.05%、滑点 0.1%/边，均可通过代码参数调整
- 单票、只做多、100 股整手；空仓是合法状态，没信号就不买
- 回测好看 ≠ 能赚钱：样本偏差、过拟合、未来函数都是常见陷阱

## 测试 / Tests

```bash
python3 -m unittest discover -s tests -v
```

## 目录 / Layout

```
src/ashare_signal_lab/   data / indicators / signals / backtest / report / sample / cli
tests/                   unit tests
examples/                simulated sample data + sample report
```

## 参与贡献 / Contributing

见 [CONTRIBUTING.md](CONTRIBUTING.md)。欢迎提 issue 讨论指标与风控规则；请勿提交任何荐股、代客理财或接券商下单相关内容。

## License

MIT，见 [LICENSE](LICENSE)。
