"""Automated API tests for DukaanBoost AI Phase 2 (SQLite + CRUD + Profit + Analytics)."""

from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import build_engine, get_db, init_db
from app.main import create_app


@pytest.fixture()
def client(tmp_path: Path) -> Generator[TestClient, None, None]:
    """Create a FastAPI TestClient bound to an isolated temporary SQLite database."""
    db_file = tmp_path / "test_dukaanboost.db"
    test_engine = build_engine(f"sqlite:///{db_file.as_posix()}")
    init_db(target_engine=test_engine, seed=True)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine, future=True)

    fastapi_app = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    from app.core.auth import get_current_business, get_current_user, FirebaseUser

    def override_get_current_business(): return 'biz-demo-workspace-001'
    def override_get_current_user(): return FirebaseUser(uid='test', email='test@test.com')

    fastapi_app.dependency_overrides[get_db] = override_get_db
    fastapi_app.dependency_overrides[get_current_business] = override_get_current_business
    fastapi_app.dependency_overrides[get_current_user] = override_get_current_user

    import app.main as app_main
    original_init_db = app_main.init_db
    app_main.init_db = lambda *args, **kwargs: None
    
    with TestClient(fastapi_app) as test_client:
        # Re-apply override in case lifespan ran against default engine
        fastapi_app.dependency_overrides[get_db] = override_get_db
        fastapi_app.dependency_overrides[get_current_business] = override_get_current_business
        fastapi_app.dependency_overrides[get_current_user] = override_get_current_user
        yield test_client
        
    app_main.init_db = original_init_db

    test_engine.dispose()


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["status"] == "ok"
    assert body["data"]["database_connected"] is True
    assert body["data"]["database_dialect"] in ("sqlite", "postgresql")
    assert body["data"]["ai_connected"] is False


def test_dashboard_summary_default_and_periods(client: TestClient) -> None:
    response = client.get("/api/dashboard/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["selected_period"] == "30d"
    assert len(body["data"]["kpis"]) == 4
    assert len(body["data"]["revenue_series"]) == 4
    assert len(body["data"]["top_products"]) == 5

    yearly = client.get("/api/dashboard/summary?period=1y")
    assert yearly.status_code == 200
    assert len(yearly.json()["data"]["revenue_series"]) == 12

    invalid = client.get("/api/dashboard/summary?period=99y")
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"


def test_products_list_and_filters(client: TestClient) -> None:
    response = client.get("/api/products")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["total_count"] == 8
    assert body["meta"]["total"] == 8

    search_resp = client.get("/api/products?search=candle")
    assert search_resp.status_code == 200
    assert search_resp.json()["data"]["filtered_count"] == 1
    assert search_resp.json()["data"]["items"][0]["sku"] == "CL-CND-09"

    status_resp = client.get("/api/products?status=low_stock")
    assert status_resp.status_code == 200
    assert all(p["status"] == "low_stock" for p in status_resp.json()["data"]["items"])


def test_products_crud_and_validation(client: TestClient) -> None:
    # Create valid product
    create_payload = {
        "sku": "cl- mug -22",
        "name": "Artisan Stoneware Mug",
        "category": "Kitchen & Dining",
        "description": "Wheel-thrown stoneware mug with satin glaze.",
        "price": 30.0,
        "unit_cost": 12.0,
        "stock_quantity": 45,
        "units_sold": 20,
        "status": "active",
        "rating": 4.8,
        "trend_percent": 12.5,
    }
    created_resp = client.post("/api/products", json=create_payload)
    assert created_resp.status_code == 201
    created = created_resp.json()["data"]
    assert created["sku"] == "CL- MUG -22"
    assert created["revenue"] == 600.0
    assert created["margin_percent"] == 60.0
    assert created["is_sample_data"] is False
    prod_id = created["id"]

    # Duplicate SKU conflict -> 409
    dup_resp = client.post("/api/products", json=create_payload)
    assert dup_resp.status_code == 409
    assert dup_resp.json()["error"]["code"] == "CONFLICT"

    # Invalid price -> 422
    bad_resp = client.post(
        "/api/products",
        json={**create_payload, "sku": "CL-BAD-01", "price": -5},
    )
    assert bad_resp.status_code == 422

    # Update product price and units -> recomputes margin & revenue
    update_resp = client.put(
        f"/api/products/{prod_id}",
        json={"sku": "CL-MUG-22", "price": 40.0, "unit_cost": 10.0, "units_sold": 25},
    )
    assert update_resp.status_code == 200
    updated = update_resp.json()["data"]
    assert updated["sku"] == "CL-MUG-22"
    assert updated["revenue"] == 1000.0
    assert updated["margin_percent"] == 75.0

    # Delete product
    del_resp = client.delete(f"/api/products/{prod_id}")
    assert del_resp.status_code == 200
    assert del_resp.json()["data"]["deleted_id"] == prod_id

    # Reading deleted product returns 404
    missing_resp = client.get(f"/api/products/{prod_id}")
    assert missing_resp.status_code == 404
    assert missing_resp.json()["error"]["code"] == "RESOURCE_NOT_FOUND"


def test_profit_calculator_and_scenarios(client: TestClient) -> None:
    calc_resp = client.post(
        "/api/profit/calculate",
        json={
            "selling_price": 100.0,
            "unit_cost": 35.0,
            "shipping_cost": 8.0,
            "packaging_cost": 2.0,
            "platform_fee_percent": 2.0,
            "payment_fee_percent": 3.0,
            "fixed_fee": 0.5,
            "discount_percent": 10.0,
            "ad_spend_per_unit": 15.0,
            "monthly_fixed_costs": 1000.0,
            "target_units": 120,
        },
    )
    assert calc_resp.status_code == 200
    calc = calc_resp.json()["data"]
    # Effective price = 90.0; fees = 1.8 + 2.7 + 0.5 = 5.0
    # Variable before ads = 35 + 8 + 2 + 5 = 50.0; contribution = 40.0
    # Net profit per unit = 40 - 15 = 25.0
    assert calc["effective_price"] == 90.0
    assert calc["total_fees"] == 5.0
    assert calc["contribution_before_ads"] == 40.0
    assert calc["net_profit_per_unit"] == 25.0
    assert calc["break_even_roas"] == 2.25
    assert calc["break_even_units_monthly"] == 40
    assert calc["is_profitable"] is True
    assert len(calc["breakdown"]) == 5

    # List seeded scenarios
    list_resp = client.get("/api/profit/scenarios")
    assert list_resp.status_code == 200
    initial_count = list_resp.json()["data"]["total_count"]
    assert initial_count == 2

    # Save new scenario
    save_resp = client.post(
        "/api/profit/scenarios",
        json={
            "name": "Holiday Bundle Test",
            "product_id": "prod-001",
            "selling_price": 80.0,
            "unit_cost": 30.0,
            "shipping_cost": 5.0,
            "packaging_cost": 2.0,
            "platform_fee_percent": 2.0,
            "payment_fee_percent": 2.9,
            "fixed_fee": 0.3,
            "discount_percent": 5.0,
            "ad_spend_per_unit": 10.0,
            "monthly_fixed_costs": 800.0,
            "target_units": 150,
        },
    )
    assert save_resp.status_code == 201
    scen_id = save_resp.json()["data"]["id"]

    after_save = client.get("/api/profit/scenarios").json()["data"]["total_count"]
    assert after_save == initial_count + 1

    # Delete scenario
    del_scen = client.delete(f"/api/profit/scenarios/{scen_id}")
    assert del_scen.status_code == 200
    assert client.delete(f"/api/profit/scenarios/{scen_id}").status_code == 404


def test_business_analytics_overview(client: TestClient) -> None:
    resp = client.get("/api/analytics/overview?period=6m")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["selected_period"] == "6m"
    assert len(data["trend_series"]) == 6
    assert len(data["category_performance"]) >= 3
    assert len(data["margin_volume_points"]) == 8
    assert len(data["inventory_status"]) == 4
    assert data["summary"]["total_catalog_revenue"] > 0

    cat_resp = client.get("/api/analytics/overview?period=30d&category=Home%20Textiles")
    assert cat_resp.status_code == 200
    cat_data = cat_resp.json()["data"]
    assert cat_data["selected_category"] == "Home Textiles"
    assert all(pt["category"] == "Home Textiles" for pt in cat_data["margin_volume_points"])


def test_business_profile_endpoint(client: TestClient) -> None:
    response = client.get("/api/business/profile")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["is_sample_profile"] is True
    assert body["data"]["business_name"] == "CraftLoom Studio (Demo Store)"

def test_marketing_generation(client):
    response = client.post(
        "/api/ai/marketing-content",
        json={"product_id": "prod_123", "platform": "tiktok"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "tiktok" in data["data"]["generated_copy"].lower()

def test_campaigns_crud(client):
    res_list = client.get("/api/campaigns")
    assert res_list.status_code == 200
    assert isinstance(res_list.json()["data"], list)

    res_create = client.post(
        "/api/campaigns",
        json={
            "name": "Winter Promo",
            "status": "Draft",
            "platform": "TikTok Ads",
            "budget": 1000.0
        }
    )
    assert res_create.status_code == 200
    created = res_create.json()["data"]
    assert created["name"] == "Winter Promo"
    assert created["platform"] == "TikTok Ads"

def test_ai_provider_mock(client):
    response = client.post(
        "/api/ai/marketing-content",
        json={"product_id": "prod_123", "platform": "tiktok", "tone": "fun"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["is_mock"] is True
    assert "mock" in data["data"]["generated_copy"].lower()
