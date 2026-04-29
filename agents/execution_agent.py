from __future__ import annotations

from pathlib import Path
from typing import Any

from utils.logger import now_iso, write_json


class ExecutionAgent:
    """执行 Agent：模拟对接设计工具、发布系统和运营流程。"""

    def __init__(self, output_dir: str = "outputs") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def run(self, strategy_plan: dict[str, Any], marketing_assets: dict[str, Any]) -> dict[str, Any]:
        tasks = []
        for asset in marketing_assets["assets"]:
            tasks.append({
                "task_id": f"TASK-{asset['sku']}",
                "sku": asset["sku"],
                "status": "ready_to_publish",
                "channels": ["朋友圈", "门店海报", "社群", "收银台推荐"],
                "material_file": f"poster_prompt_{asset['sku']}.txt",
                "created_at": now_iso(),
            })
            (self.output_dir / f"poster_prompt_{asset['sku']}.txt").write_text(
                asset["visual_prompt"], encoding="utf-8"
            )
        execution_log = {
            "workflow_status": "completed",
            "strategy_summary": strategy_plan["summary"],
            "tasks": tasks,
            "next_step": "等待 A/B 测试数据回流，更新商品机会分与内容策略。",
        }
        write_json(self.output_dir / "execution_log.json", execution_log)
        return execution_log
