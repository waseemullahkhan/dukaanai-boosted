"""Pydantic schemas for product catalog CRUD endpoints."""

from typing import List, Optional

from pydantic import BaseModel, Field, field_validator

from app.models.domain import ProductStatus


class ProductBaseSchema(BaseModel):
    """Shared validated product fields."""

    sku: str = Field(..., min_length=2, max_length=40, description="Unique stock keeping unit.")
    name: str = Field(..., min_length=2, max_length=160)
    category: str = Field(..., min_length=2, max_length=80)
    description: str = Field(default="", max_length=600)
    price: float = Field(..., gt=0, le=1_000_000)
    unit_cost: float = Field(..., ge=0, le=1_000_000)
    stock_quantity: int = Field(..., ge=0, le=1_000_000)
    units_sold: int = Field(default=0, ge=0, le=10_000_000)
    status: ProductStatus = "active"
    rating: float = Field(default=0.0, ge=0, le=5)
    trend_percent: float = Field(default=0.0, ge=-100, le=1000)

    @field_validator("sku")
    @classmethod
    def normalize_sku(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if not cleaned:
            raise ValueError("SKU cannot be empty.")
        return cleaned

    @field_validator("name", "category")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Must be at least 2 characters.")
        return cleaned


class ProductCreateSchema(ProductBaseSchema):
    """Payload to create a new product in SQLite."""


class ProductUpdateSchema(BaseModel):
    """Payload to update an existing product (all fields optional)."""

    sku: Optional[str] = Field(default=None, min_length=2, max_length=40)
    name: Optional[str] = Field(default=None, min_length=2, max_length=160)
    category: Optional[str] = Field(default=None, min_length=2, max_length=80)
    description: Optional[str] = Field(default=None, max_length=600)
    price: Optional[float] = Field(default=None, gt=0, le=1_000_000)
    unit_cost: Optional[float] = Field(default=None, ge=0, le=1_000_000)
    stock_quantity: Optional[int] = Field(default=None, ge=0, le=1_000_000)
    units_sold: Optional[int] = Field(default=None, ge=0, le=10_000_000)
    status: Optional[ProductStatus] = None
    rating: Optional[float] = Field(default=None, ge=0, le=5)
    trend_percent: Optional[float] = Field(default=None, ge=-100, le=1000)

    @field_validator("sku")
    @classmethod
    def normalize_optional_sku(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip().upper()
        if len(cleaned) < 2:
            raise ValueError("SKU must be at least 2 characters.")
        return cleaned

    @field_validator("name", "category")
    @classmethod
    def strip_optional_text(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Must be at least 2 characters.")
        return cleaned


class ProductSchema(BaseModel):
    """Serialized product record returned by the API."""

    id: str
    sku: str
    name: str
    category: str
    description: str = ""
    price: float = Field(..., ge=0)
    unit_cost: float = Field(..., ge=0)
    stock_quantity: int = Field(..., ge=0)
    units_sold: int = Field(..., ge=0)
    revenue: float = Field(..., ge=0)
    margin_percent: float
    status: ProductStatus
    rating: float = Field(..., ge=0, le=5)
    trend_percent: float
    is_sample_data: bool = True


class ProductListSchema(BaseModel):
    """Product collection with aggregate metadata and available categories."""

    items: List[ProductSchema]
    total_count: int
    filtered_count: int
    categories: List[str]
    applied_search: Optional[str] = None
    applied_category: Optional[str] = None
    applied_status: Optional[str] = None


class ProductDeleteResultSchema(BaseModel):
    """Confirmation payload after deleting a product."""

    deleted_id: str
    deleted_sku: str
    deleted_name: str
