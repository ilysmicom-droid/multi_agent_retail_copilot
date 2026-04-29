from __future__ import annotations

import asyncio
import json

from orchestrator import RetailCopilotOrchestrator


async def main() -> None:
    orchestrator = RetailCopilotOrchestrator(data_dir="data", output_dir="outputs")
    result = await orchestrator.run()
    print("\n=== Multi-Agent Retail Copilot 运行完成 ===")
    print(json.dumps({
        "商品数量": len(result["features"]),
        "高曝光商品数": result["strategy_plan"]["summary"]["high_exposure_items"],
        "促销商品数": result["strategy_plan"]["summary"]["promotion_items"],
        "执行任务数": len(result["execution_log"]["tasks"]),
        "反馈状态": result["feedback_report"]["loop_status"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
