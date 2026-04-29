from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from agents.content_agent import ContentGenerationAgent
from agents.data_agent import DataProcessingAgent
from agents.execution_agent import ExecutionAgent
from agents.strategy_agent import StrategyPlanningAgent
from feedback_loop import FeedbackLoop
from utils.logger import setup_logger, write_json
from utils.token_optimizer import PromptCompressor, SimpleCache


class RetailCopilotOrchestrator:
    """统一任务调度器，负责编排各 Agent 的执行顺序。"""

    def __init__(self, data_dir: str = "data", output_dir: str = "outputs") -> None:
        self.logger = setup_logger()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.data_agent = DataProcessingAgent(data_dir)
        self.strategy_agent = StrategyPlanningAgent()
        self.content_agent = ContentGenerationAgent()
        self.execution_agent = ExecutionAgent(output_dir)
        self.feedback_loop = FeedbackLoop()
        self.compressor = PromptCompressor()
        self.cache = SimpleCache()

    async def run(self) -> dict[str, Any]:
        self.logger.info("启动 Multi-Agent Retail Copilot 工作流")

        features = await asyncio.to_thread(self.data_agent.run)
        write_json(self.output_dir / "feature_vectors.json", features)
        self.logger.info("数据处理 Agent 完成：生成商品特征向量")

        compressed_features = self.compressor.compress_product_features(features)
        cached_strategy = self.cache.get(compressed_features)
        if cached_strategy:
            strategy_plan = cached_strategy
            self.logger.info("策略规划命中缓存")
        else:
            strategy_plan = await asyncio.to_thread(self.strategy_agent.run, features)
            self.cache.set(compressed_features, strategy_plan)
        write_json(self.output_dir / "strategy_plan.json", strategy_plan)
        self.logger.info("策略规划 Agent 完成：生成运营策略")

        marketing_assets = await asyncio.to_thread(self.content_agent.run, strategy_plan)
        write_json(self.output_dir / "marketing_assets.json", marketing_assets)
        self.logger.info("内容生成 Agent 完成：生成营销内容")

        execution_log = await asyncio.to_thread(
            self.execution_agent.run, strategy_plan, marketing_assets
        )
        self.logger.info("执行 Agent 完成：生成执行任务")

        feedback_report = await asyncio.to_thread(self.feedback_loop.run, marketing_assets)
        write_json(self.output_dir / "feedback_report.json", feedback_report)
        self.logger.info("反馈闭环完成：生成 A/B 测试反馈报告")

        return {
            "features": features,
            "strategy_plan": strategy_plan,
            "marketing_assets": marketing_assets,
            "execution_log": execution_log,
            "feedback_report": feedback_report,
        }
