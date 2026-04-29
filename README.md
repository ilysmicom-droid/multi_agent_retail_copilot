# Multi-Agent Retail Copilot 本地零售多 Agent 智能运营系统

这是一个面向本地零售门店的多 Agent 协同智能运营案例工程，用于演示从数据处理、策略规划、营销内容生成、执行发布到反馈学习的端到端闭环流程。

## 核心能力

- 数据处理 Agent：解析 POS 与库存数据，计算销量、利润率、动销周期、库存风险等特征。
- 策略规划 Agent：基于规则约束与启发式推理生成促销、定价、补货与曝光策略。
- 内容生成 Agent：自动生成活动主题、短文案、海报结构与视觉提示词。
- 执行 Agent：将策略和内容转化为可发布 JSON 物料，并写入执行日志。
- Orchestrator：统一编排多 Agent 工作流，支持异步执行示例。
- Feedback Loop：根据 A/B 测试数据更新策略评分，实现简化版闭环学习。

## 项目结构

```text
multi_agent_retail_copilot/
├── agents/
│   ├── data_agent.py
│   ├── strategy_agent.py
│   ├── content_agent.py
│   └── execution_agent.py
├── data/
│   ├── pos_sales.csv
│   ├── inventory.csv
│   └── historical_patterns.json
├── outputs/
├── utils/
│   ├── logger.py
│   └── token_optimizer.py
├── orchestrator.py
├── feedback_loop.py
├── main.py
├── requirements.txt
└── README.md
```

## 快速开始

```bash
pip install -r requirements.txt
python main.py
```

运行后会在 `outputs/` 目录生成：

- `feature_vectors.json`：商品特征向量
- `strategy_plan.json`：运营策略方案
- `marketing_assets.json`：营销文案与海报提示词
- `execution_log.json`：执行日志
- `feedback_report.json`：A/B 测试反馈报告

## 说明

本项目为了便于本地演示，没有直接调用外部 LLM API，而是用可替换的规则推理模块模拟 Agent 决策。你可以在 `content_agent.py` 或 `strategy_agent.py` 中接入 OpenAI、LangChain、LlamaIndex、AutoGen 等框架。
