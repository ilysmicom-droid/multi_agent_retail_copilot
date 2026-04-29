from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


class DataProcessingAgent:
    """解析 POS 与库存数据，生成商品级特征向量。"""

    def __init__(self, data_dir: str = "data") -> None:
        self.data_dir = Path(data_dir)

    def run(self) -> list[dict[str, Any]]:
        sales = pd.read_csv(self.data_dir / "pos_sales.csv")
        inventory = pd.read_csv(self.data_dir / "inventory.csv")
        patterns = json.loads((self.data_dir / "historical_patterns.json").read_text(encoding="utf-8"))

        grouped = sales.groupby(["sku", "name", "category"], as_index=False).agg(
            total_units_sold=("units_sold", "sum"),
            avg_units_sold=("units_sold", "mean"),
            total_revenue=("revenue", "sum"),
            total_cost=("cost", "sum"),
        )
        merged = grouped.merge(inventory, on="sku", how="left")
        merged["gross_profit"] = merged["total_revenue"] - merged["total_cost"]
        merged["profit_margin"] = merged["gross_profit"] / merged["total_revenue"]
        merged["turnover_days"] = merged["current_stock"] / merged["avg_units_sold"].replace(0, np.nan)
        merged["stock_risk"] = merged.apply(self._stock_risk, axis=1)
        merged["opportunity_score"] = merged.apply(self._opportunity_score, axis=1)

        features: list[dict[str, Any]] = []
        for _, row in merged.iterrows():
            category_pattern = patterns.get(row["category"], {})
            features.append({
                "sku": row["sku"],
                "name": row["name"],
                "category": row["category"],
                "total_units_sold": int(row["total_units_sold"]),
                "avg_units_sold": round(float(row["avg_units_sold"]), 2),
                "total_revenue": round(float(row["total_revenue"]), 2),
                "gross_profit": round(float(row["gross_profit"]), 2),
                "profit_margin": round(float(row["profit_margin"]), 4),
                "current_stock": int(row["current_stock"]),
                "turnover_days": round(float(row["turnover_days"]), 2),
                "stock_risk": row["stock_risk"],
                "opportunity_score": round(float(row["opportunity_score"]), 4),
                "rag_pattern": category_pattern,
                "feature_vector": [
                    round(float(row["avg_units_sold"]), 3),
                    round(float(row["profit_margin"]), 3),
                    round(float(row["turnover_days"]), 3),
                    round(float(row["opportunity_score"]), 3),
                ],
            })
        return features

    @staticmethod
    def _stock_risk(row: pd.Series) -> str:
        if row["current_stock"] <= row["safety_stock"]:
            return "缺货风险"
        if row["turnover_days"] > row["shelf_life_days"] * 0.75:
            return "临期/滞销风险"
        if row["turnover_days"] < row["supplier_lead_time_days"] + 1:
            return "补货风险"
        return "健康"

    @staticmethod
    def _opportunity_score(row: pd.Series) -> float:
        sales_score = min(row["avg_units_sold"] / 60, 1)
        margin_score = min(row["profit_margin"] / 0.45, 1)
        stock_bonus = 0.15 if row["current_stock"] > row["safety_stock"] else -0.2
        return max(0, min(1, sales_score * 0.45 + margin_score * 0.45 + stock_bonus))
