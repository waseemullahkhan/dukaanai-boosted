from app.core.auth import get_current_business
"""Product catalog CRUD routes backed by local SQLite."""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status, Request
from app.core.rate_limit import limiter
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.schemas.common import ApiResponse, PaginatedApiResponse, PaginatedMeta, ResponseMeta
from app.schemas.product import (
    ProductCreateSchema,
    ProductDeleteResultSchema,
    ProductListSchema,
    ProductSchema,
    ProductUpdateSchema,
)
from app.services.product_service import (
    create_product,
    delete_product,
    get_product_by_id,
    get_products,
    update_product,
)

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=PaginatedApiResponse[ProductListSchema])
def list_products(
    search: Optional[str] = Query(default=None, max_length=100, description="Filter by name, SKU, category, or description."),
    category: Optional[str] = Query(default=None, max_length=80, description="Filter by exact category name."),
    status_filter: Optional[str] = Query(
        default=None,
        alias="status",
        description="Filter by status: active, low_stock, out_of_stock, draft, or all.",
    ),
    sort: str = Query(
        default="revenue_desc",
        description="Sort option: revenue_desc, revenue_asc, units_desc, margin_desc, price_desc, price_asc, stock_asc, name_asc.",
    ),
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> PaginatedApiResponse[ProductListSchema]:
    """Return the product catalog from SQLite with optional filtering and sorting."""
    settings = get_settings()
    result = get_products(
        db=db, business_id=business_id,
        search=search,
        category=category,
        status=status_filter,
        sort_by=sort,
    )
    return PaginatedApiResponse(
        data=result,
        meta=PaginatedMeta(
            total=result.total_count,
            filtered=result.filtered_count,
            is_sample_data=True,
            api_version=settings.app_version,
        ),
    )


@router.get("/{product_id}", response_model=ApiResponse[ProductSchema])
def read_product(
    product_id: str,
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> ApiResponse[ProductSchema]:
    """Return a single product by ID."""
    settings = get_settings()
    product = get_product_by_id(db=db, business_id=business_id, product_id=product_id)
    return ApiResponse(
        data=product,
        meta=ResponseMeta(
            is_sample_data=product.is_sample_data,
            api_version=settings.app_version,
        ),
    )


@router.post("", response_model=ApiResponse[ProductSchema], status_code=status.HTTP_201_CREATED)
@limiter.limit("30/minute")
def add_product(
    request: Request,
    payload: ProductCreateSchema,
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> ApiResponse[ProductSchema]:
    """Create a new product in local SQLite."""
    settings = get_settings()
    created = create_product(db=db, business_id=business_id, payload=payload)
    return ApiResponse(
        data=created,
        meta=ResponseMeta(
            is_sample_data=False,
            data_notice="Product saved to local SQLite database.",
            api_version=settings.app_version,
        ),
    )


@router.put("/{product_id}", response_model=ApiResponse[ProductSchema])
@limiter.limit("30/minute")
def edit_product(
    request: Request,
    product_id: str,
    payload: ProductUpdateSchema,
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> ApiResponse[ProductSchema]:
    """Update an existing product in local SQLite."""
    settings = get_settings()
    updated = update_product(db=db, business_id=business_id, product_id=product_id, payload=payload)
    return ApiResponse(
        data=updated,
        meta=ResponseMeta(
            is_sample_data=updated.is_sample_data,
            data_notice="Product updated in local SQLite database.",
            api_version=settings.app_version,
        ),
    )


@router.delete("/{product_id}", response_model=ApiResponse[ProductDeleteResultSchema])
@limiter.limit("30/minute")
def remove_product(
    request: Request,
    product_id: str,
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> ApiResponse[ProductDeleteResultSchema]:
    """Delete a product from local SQLite."""
    settings = get_settings()
    deleted = delete_product(db=db, business_id=business_id, product_id=product_id)
    return ApiResponse(
        data=deleted,
        meta=ResponseMeta(
            is_sample_data=True,
            data_notice="Product removed from local SQLite database.",
            api_version=settings.app_version,
        ),
    )
