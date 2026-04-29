from __future__ import annotations

import hashlib
import json
from typing import Any


class PromptCompressor:
    """简化版 Prompt 压缩器：保留关键字段，避免把完整数据表塞给 LLM。"""

    def compress_product_features(self, features: list[dict[str, Any]]) -> list[dict[str, Any]]:
        keep = [
            "sku", "name", "category", "avg_units_sold", "profit_margin",
            "turnover_days", "stock_risk", "opportunity_score"
        ]
        return [{k: item.get(k) for k in keep} for item in features]


class SimpleCache:
    """基于输入哈希的内存缓存，可替换为 Redis。"""

    def __init__(self) -> None:
        self._cache: dict[str, Any] = {}

    def key(self, payload: Any) -> str:
        raw = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def get(self, payload: Any) -> Any | None:
        return self._cache.get(self.key(payload))

    def set(self, payload: Any, value: Any) -> None:
        self._cache[self.key(payload)] = value
