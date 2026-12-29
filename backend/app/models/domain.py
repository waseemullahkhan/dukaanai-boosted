"""Domain models representing core DukaanBoost AI entities."""

from dataclasses import dataclass
from typing import Literal

ProductStatus = Literal["active", "low_stock", "draft", "out_of_stock"]
TrendDirection = Literal["up", "down", "neutral"]
ActivityType = Literal["order", "product", "inventory", "milestone"]
InsightImpact = Literal["high", "medium", "low"]
PeriodKey = Literal["7d", "30d", "6m", "1y"]


@dataclass(frozen=True)
class ProductRecord:
    """Internal product entity used by services in Phase 1."""

    id: str
    sku: str
    name: str
    category: str
    price: float
    unit_cost: float
    stock_quantity: int
    units_sold: int
    revenue: float
    margin_percent: float
    status: ProductStatus
    rating: float
    trend_percent: float
