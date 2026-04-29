from __future__ import annotations

from typing import Any


class StrategyPlanningAgent:
    """基于规则约束和模拟 LLM 推理的策略规划 Agent。"""

    def __init__(self, max_discount: float = 0.18) -> None:
        self.max_discount = max_discount

    def run(self, features: list[dict[str, Any]]) -> dict[str, Any]:
        strategies = [self._plan_product(item) for item in features]
        reflected = self._self_reflect(strategies)
        return {
            "objective": ["利润最大化", "库存周转率提升", "高毛利商品曝光提升", "用户转化率提升"],
            "constraints": {
                "max_discount": self.max_discount,
                "avoid_low_margin_deep_discount": True,
                "fresh_goods_priority_turnover": True,
            },
            "strategies": reflected,
            "summary": self._summary(reflected),
        }

    def _plan_product(self, item: dict[str, Any]) -> dict[str, Any]:
        margin = item["profit_margin"]
        risk = item["stock_risk"]
        score = item["opportunity_score"]

        if risk == "缺货风险":
            action = "控制曝光 + 触发补货"
            discount = 0.0
        elif risk == "临期/滞销风险":
            action = "组合促销 + 加速动销"
            discount = min(self.max_discount, 0.15)
        elif margin > 0.38 and score > 0.65:
            action = "高毛利重点曝光 + 礼盒化推荐"
            discount = 0.05
        else:
            action = "常规曝光 + 关联推荐"
            discount = 0.08

        return {
            "sku": item["sku"],
            "name": item["name"],
            "category": item["category"],
            "recommended_action": action,
            "discount_rate": discount,
            "exposure_level": self._exposure_level(score, margin, risk),
            "reasoning": [
                f"平均日销量 {item['avg_units_sold']}，利润率 {margin:.1%}",
                f"库存状态：{risk}，预计周转 {item['turnover_days']} 天",
                f"机会分 {score:.2f}，适合执行 {action}",
            ],
            "scene": item.get("rag_pattern", {}).get("best_scenes", ["门店日常"])[0],
        }

    @staticmethod
    def _exposure_level(score: float, margin: float, risk: str) -> str:
        if risk == "缺货风险":
            return "低"
        if score > 0.7 or margin > 0.4:
            return "高"
        if score > 0.45:
            return "中"
        return "低"

    def _self_reflect(self, strategies: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """模拟多轮自反思：修正低毛利深折扣和缺货高曝光。"""
        for item in strategies:
            if item["recommended_action"].startswith("控制曝光"):
                item["discount_rate"] = 0.0
                item["exposure_level"] = "低"
                item["reflection"] = "已避免缺货商品继续高曝光，优先补货。"
            elif item["discount_rate"] > self.max_discount:
                item["discount_rate"] = self.max_discount
                item["reflection"] = "折扣超过约束，已回调至最大允许折扣。"
            else:
                item["reflection"] = "策略符合约束，无需回调。"
        return strategies

    @staticmethod
    def _summary(strategies: list[dict[str, Any]]) -> dict[str, int]:
        return {
            "high_exposure_items": sum(1 for x in strategies if x["exposure_level"] == "高"),
            "replenishment_items": sum(1 for x in strategies if "补货" in x["recommended_action"]),
            "promotion_items": sum(1 for x in strategies if x["discount_rate"] > 0),
        }
