"""Product service encapsulating SQLite CRUD, filtering, sorting, and activity logging."""

import uuid
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ResourceNotFoundError
from app.models.db_models import BusinessProfileModel, ActivityLogModel, ProductModel
from app.schemas.product import (
    ProductCreateSchema,
    ProductDeleteResultSchema,
    ProductListSchema,
    ProductSchema,
    ProductUpdateSchema,
)


def _compute_margin_percent(price: float, unit_cost: float) -> float:
    if price <= 0:
        return 0.0
    return round(((price - unit_cost) / price) * 100.0, 1)


def _compute_revenue(price: float, units_sold: int) -> float:
    return round(price * units_sold, 2)


def _to_schema(model: ProductModel) -> ProductSchema:
    return ProductSchema(
        id=model.id,
        sku=model.sku,
        name=model.name,
        category=model.category,
        description=model.description or "",
        price=model.price,
        unit_cost=model.unit_cost,
        stock_quantity=model.stock_quantity,
        units_sold=model.units_sold,
        revenue=model.revenue,
        margin_percent=model.margin_percent,
        status=model.status,  # type: ignore[arg-type]
        rating=model.rating,
        trend_percent=model.trend_percent,
        is_sample_data=model.is_sample_data,
    )


def _record_activity(
    db: Session,
    business_id: str,
    event_type: str,
    title: str,
    description: str,
    amount_label: Optional[str] = None,
) -> None:
    db.add(
        ActivityLogModel(
            id=f"act-{uuid.uuid4().hex[:10]}",
            business_id=business_id,
            event_type=event_type,
            title=title,
            description=description,
            timestamp_label="Just now",
            amount_label=amount_label,
        )
    )


def get_products(
    db: Session,
    business_id: str,
    search: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    sort_by: str = "revenue_desc",
) -> ProductListSchema:
    """Return filtered and sorted products from SQLite."""
    all_rows = list(db.scalars(select(ProductModel).where(ProductModel.business_id == business_id)).all())
    categories = sorted({row.category for row in all_rows})
    records: List[ProductModel] = list(all_rows)

    if search:
        query = search.strip().lower()
        records = [
            item
            for item in records
            if query in item.name.lower()
            or query in item.sku.lower()
            or query in item.category.lower()
            or query in (item.description or "").lower()
        ]

    if category and category.lower() != "all":
        cat_lower = category.strip().lower()
        records = [item for item in records if item.category.lower() == cat_lower]

    if status and status.lower() != "all":
        status_lower = status.strip().lower()
        records = [item for item in records if item.status.lower() == status_lower]

    sort_key_map = {
        "revenue_desc": (lambda p: p.revenue, True),
        "revenue_asc": (lambda p: p.revenue, False),
        "units_desc": (lambda p: p.units_sold, True),
        "margin_desc": (lambda p: p.margin_percent, True),
        "price_desc": (lambda p: p.price, True),
        "price_asc": (lambda p: p.price, False),
        "stock_asc": (lambda p: p.stock_quantity, False),
        "name_asc": (lambda p: p.name.lower(), False),
    }
    key_fn, reverse = sort_key_map.get(sort_by, sort_key_map["revenue_desc"])
    records.sort(key=key_fn, reverse=reverse)

    return ProductListSchema(
        items=[_to_schema(item) for item in records],
        total_count=len(all_rows),
        filtered_count=len(records),
        categories=categories,
        applied_search=search,
        applied_category=category,
        applied_status=status,
    )


def get_product_by_id(db: Session, business_id: str, product_id: str) -> ProductSchema:
    """Return a single product by ID or raise ResourceNotFoundError."""
    record = db.scalar(select(ProductModel).where(ProductModel.id == product_id, ProductModel.business_id == business_id))
    if record is None:
        raise ResourceNotFoundError(resource="Product", identifier=product_id)
    return _to_schema(record)


def get_top_products(db: Session, business_id: str, limit: int = 5) -> List[ProductSchema]:
    """Return top-performing products ordered by revenue."""
    stmt = select(ProductModel).where(ProductModel.business_id == business_id).order_by(ProductModel.revenue.desc()).limit(limit)
    rows = db.scalars(stmt).all()
    return [_to_schema(row) for row in rows]


def create_product(db: Session, business_id: str, payload: ProductCreateSchema) -> ProductSchema:
    """Validate uniqueness, compute derived fields, and persist a new product."""
    existing = db.scalar(select(ProductModel).where(ProductModel.sku == payload.sku, ProductModel.business_id == business_id))
    if existing is not None:
        raise ConflictError(
            message=f"A product with SKU '{payload.sku}' already exists.",
            details={"sku": payload.sku},
        )

    record = ProductModel(
        business_id=business_id,
        id=f"prod-{uuid.uuid4().hex[:8]}",
        sku=payload.sku,
        name=payload.name,
        category=payload.category,
        description=payload.description.strip(),
        price=round(payload.price, 2),
        unit_cost=round(payload.unit_cost, 2),
        stock_quantity=payload.stock_quantity,
        units_sold=payload.units_sold,
        revenue=_compute_revenue(payload.price, payload.units_sold),
        margin_percent=_compute_margin_percent(payload.price, payload.unit_cost),
        status=payload.status,
        rating=round(payload.rating, 1),
        trend_percent=round(payload.trend_percent, 1),
        is_sample_data=False,
    )
    db.add(record)
    _record_activity(
        db,
        business_id,
        event_type="product",
        title=f"Product added: {record.name}",
        description=f"SKU {record.sku} saved to local SQLite catalog ({record.category}).",
        amount_label=f"${record.price:.2f}",
    )
    db.commit()
    db.refresh(record)
    return _to_schema(record)


def update_product(db: Session, business_id: str, product_id: str, payload: ProductUpdateSchema) -> ProductSchema:
    """Update an existing product in SQLite and recalculate margin and revenue."""
    record = db.scalar(select(ProductModel).where(ProductModel.id == product_id, ProductModel.business_id == business_id))
    if record is None:
        raise ResourceNotFoundError(resource="Product", identifier=product_id)

    updates = payload.model_dump(exclude_unset=True)
    if "sku" in updates and updates["sku"] != record.sku:
        clash = db.scalar(
            select(ProductModel).where(
                ProductModel.sku == updates["sku"],
                ProductModel.id != product_id,
                ProductModel.business_id == business_id
            )
        )
        if clash is not None:
            raise ConflictError(
                message=f"A product with SKU '{updates['sku']}' already exists.",
                details={"sku": updates["sku"]},
            )

    for field_name, value in updates.items():
        if field_name == "description" and isinstance(value, str):
            setattr(record, field_name, value.strip())
        elif field_name in {"price", "unit_cost"} and value is not None:
            setattr(record, field_name, round(float(value), 2))
        elif field_name in {"rating", "trend_percent"} and value is not None:
            setattr(record, field_name, round(float(value), 1))
        else:
            setattr(record, field_name, value)

    record.revenue = _compute_revenue(record.price, record.units_sold)
    record.margin_percent = _compute_margin_percent(record.price, record.unit_cost)

    _record_activity(
        db,
        business_id,
        event_type="product",
        title=f"Product updated: {record.name}",
        description=f"SKU {record.sku} updated in local SQLite catalog.",
    )
    db.commit()
    db.refresh(record)
    return _to_schema(record)


def delete_product(db: Session, business_id: str, product_id: str) -> ProductDeleteResultSchema:
    """Delete a product from SQLite and log the removal."""
    record = db.scalar(select(ProductModel).where(ProductModel.id == product_id, ProductModel.business_id == business_id))
    if record is None:
        raise ResourceNotFoundError(resource="Product", identifier=product_id)

    deleted_info = ProductDeleteResultSchema(
        deleted_id=record.id,
        deleted_sku=record.sku,
        deleted_name=record.name,
    )
    db.delete(record)
    _record_activity(
        db,
        business_id,
        event_type="inventory",
        title=f"Product removed: {deleted_info.deleted_name}",
        description=f"SKU {deleted_info.deleted_sku} deleted from local SQLite catalog.",
    )
    db.commit()
    return deleted_info
