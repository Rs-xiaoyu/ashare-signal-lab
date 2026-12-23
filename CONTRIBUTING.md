# Contributing

欢迎贡献！Welcome!

## 原则 / Principles

- **零依赖**：只用 Python 标准库，方便新手直接运行。Zero dependencies — standard library only.
- **可审计**：新指标/新规则必须能用一句话向新手解释，并写进 README。Every rule must be explainable.
- **不荐股**：不接受荐股、代客理财、接券商自动下单相关功能。No stock tips, no broker/order integration.
- **风险提示不可删**：README 与报告中的风险提示必须保留。Keep the risk notices.

## 开发 / Development

```bash
export PYTHONPATH=src
python3 -m unittest discover -s tests -v
python3 -m ashare_signal_lab sample examples/sample.csv
python3 -m ashare_signal_lab report examples/sample.csv --simulated --out examples/sample-report.md
```

提交前请确保测试全部通过，并为新功能补单元测试。Please add tests for new features and make sure the suite passes.
