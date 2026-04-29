from __future__ import annotations

from typing import Any


class FeedbackLoop:
    """简化版强化反馈闭环，根据 A/B 数据评估策略。"""

    def run(self, marketing_assets: dict[str, Any]) -> dict[str, Any]:
        feedback = []
        for idx, asset in enumerate(marketing_assets["assets"]):
            # 演示数据：真实环境中应来自 POS、企微、广告平台或小程序后台。
            variant_a_ctr = round(0.045 + idx * 0.003, 4)
            variant_b_ctr = round(0.052 + idx * 0.002, 4)
            winner = "variant_b" if variant_b_ctr >= variant_a_ctr else "variant_a"
            feedback.append({
                "sku": asset["sku"],
                "name": asset["name"],
                "variant_a_ctr": variant_a_ctr,
                "variant_b_ctr": variant_b_ctr,
                "winner": winner,
                "learning": "品质与正品信任表达更适合本地零售转化" if winner == "variant_b" else "价格权益表达更强",
            })
        return {
            "loop_status": "feedback_collected",
            "recommendation": "下一轮内容生成优先强化赢家版本的表达方式。",
            "items": feedback,
        }
