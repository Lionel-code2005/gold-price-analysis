from pydantic import BaseModel
from typing import Literal, Optional
from datetime import datetime


class GoldNewsSchema(BaseModel):
    news_id: str
    title: str
    content: str
    source: str
    pub_time: str
    url: str

    event_type: Literal["地缘政治", "货币政策", "经济数据", "市场情绪", "央行购金", "其他"]
    country: list[str]
    impact_direction: Literal["利多", "利空", "中性"]
    impact_level: Literal["高", "中", "低"]
    related_indicators: list[str]
    impact_mechanism: str
    confidence: float


class ImpactSummary(BaseModel):
    total_events: int
    bullish_count: int
    bearish_count: int
    neutral_count: int
    high_impact_count: int
    event_type_distribution: dict
    top_events: list[dict]