from __future__ import annotations

from typing import Any


class ContentGenerationAgent:
    """生成营销文案、海报结构和视觉提示词。"""

    def run(self, strategy_plan: dict[str, Any]) -> dict[str, Any]:
        assets = []
        for item in strategy_plan["strategies"]:
            assets.append(self._create_asset(item))
        return {
            "campaign_name": "本地门店 AI 精准运营活动",
            "assets": assets,
            "ab_test_design": {
                "variant_a": "强调价格优惠与组合购",
                "variant_b": "强调品质、正品保障与专业服务",
                "metrics": ["曝光点击率", "到店转化率", "毛利贡献", "库存周转天数"],
            },
        }

    def _create_asset(self, item: dict[str, Any]) -> dict[str, Any]:
        if item["category"] == "烟酒饮品":
            tone = "黑金高端、正品保障、礼赠氛围"
            headline = f"{item['name']}｜正品好酒，体面之选"
        elif item["category"] == "乳品":
            tone = "清新健康、早餐场景、亲子家庭"
            headline = f"{item['name']}｜新鲜到家，健康每一天"
        else:
            tone = "活力丰富、家庭分享、轻松囤货"
            headline = f"{item['name']}｜好吃不贵，开心囤起来"

        discount_text = "限时优惠" if item["discount_rate"] > 0 else "品质推荐"
        body = self._body_copy(item, discount_text)
        return {
            "sku": item["sku"],
            "name": item["name"],
            "headline": headline,
            "short_copy": body,
            "poster_layout": {
                "top": "活动主标题 + 商品核心卖点",
                "center": "商品大图 / 场景化视觉 / 价格权益",
                "bottom": "门店地址、联系方式、正品保障、服务承诺",
            },
            "visual_prompt": (
                f"高端零售促销海报，主题商品：{item['name']}，风格：{tone}，"
                f"场景：{item['scene']}，突出{item['recommended_action']}，"
                "干净版式，强对比标题，真实商品摄影感，商业海报质感"
            ),
            "target_exposure": item["exposure_level"],
        }

    @staticmethod
    def _body_copy(item: dict[str, Any], discount_text: str) -> str:
        if item["discount_rate"] > 0:
            return (
                f"{discount_text}，到店选购 {item['name']}，"
                f"享约 {int(item['discount_rate'] * 100)}% 优惠。"
                "好品质、好服务、放心买。"
            )
        return f"{item['name']} 正品保障，品质精选，适合{item['scene']}，到店放心选购。"
