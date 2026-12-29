"""Clearly labelled fictional sample data for Phase 1 testing and UI preview."""

from typing import Dict, List

from app.models.domain import PeriodKey, ProductRecord

SAMPLE_BUSINESS_PROFILE: Dict[str, object] = {
    "merchant_name": "Amina Tariq",
    "owner_initials": "AT",
    "business_name": "CraftLoom Studio (Demo Store)",
    "tagline": "Handcrafted Home & Lifestyle Goods — Fictional Demo",
    "industry": "Home & Lifestyle Retail",
    "business_type": "Independent D2C & Online Seller",
    "location": "Lahore, Pakistan (Sample)",
    "email": "demo-owner@dukaanboost.example",
    "currency": "USD",
    "currency_symbol": "$",
    "timezone": "Asia/Karachi",
    "plan_label": "Phase 1 Sandbox",
    "store_status": "Demo Mode (Mock Data)",
    "onboarding_phase": "Phase 1 — Foundation Setup",
    "goals": [
        "Improve profit margins on best-selling home accessories",
        "Identify high-demand seasonal product bundles",
        "Build repeatable customer retention campaigns",
    ],
    "connected_integrations": [],
    "is_sample_profile": True,
}

SAMPLE_PRODUCTS: List[ProductRecord] = [
    ProductRecord(
        id="prod-001",
        sku="CL-THW-01",
        name="Handwoven Cotton Throw Blanket",
        category="Home Textiles",
        price=64.00,
        unit_cost=26.50,
        stock_quantity=48,
        units_sold=214,
        revenue=13696.00,
        margin_percent=58.6,
        status="active",
        rating=4.9,
        trend_percent=18.4,
    ),
    ProductRecord(
        id="prod-002",
        sku="CL-CER-04",
        name="Matte Ceramic Pour-Over Set",
        category="Kitchen & Dining",
        price=48.00,
        unit_cost=19.00,
        stock_quantity=12,
        units_sold=182,
        revenue=8736.00,
        margin_percent=60.4,
        status="low_stock",
        rating=4.8,
        trend_percent=14.2,
    ),
    ProductRecord(
        id="prod-003",
        sku="CL-CND-09",
        name="Cedar & Fig Soy Wax Candle",
        category="Home Fragrance",
        price=28.00,
        unit_cost=9.20,
        stock_quantity=134,
        units_sold=296,
        revenue=8288.00,
        margin_percent=67.1,
        status="active",
        rating=4.7,
        trend_percent=22.1,
    ),
    ProductRecord(
        id="prod-004",
        sku="CL-LIN-02",
        name="Indigo Block-Print Cushion Cover",
        category="Home Textiles",
        price=34.00,
        unit_cost=13.50,
        stock_quantity=62,
        units_sold=178,
        revenue=6052.00,
        margin_percent=60.3,
        status="active",
        rating=4.8,
        trend_percent=9.6,
    ),
    ProductRecord(
        id="prod-005",
        sku="CL-WOD-07",
        name="Walnut Serving Board — Medium",
        category="Kitchen & Dining",
        price=52.00,
        unit_cost=24.00,
        stock_quantity=8,
        units_sold=98,
        revenue=5096.00,
        margin_percent=53.8,
        status="low_stock",
        rating=4.6,
        trend_percent=-3.2,
    ),
    ProductRecord(
        id="prod-006",
        sku="CL-TOT-11",
        name="Heavy Canvas Everyday Tote",
        category="Accessories",
        price=29.00,
        unit_cost=11.40,
        stock_quantity=95,
        units_sold=145,
        revenue=4205.00,
        margin_percent=60.7,
        status="active",
        rating=4.7,
        trend_percent=11.5,
    ),
    ProductRecord(
        id="prod-007",
        sku="CL-DFU-03",
        name="Botanical Reed Diffuser Trio",
        category="Home Fragrance",
        price=42.00,
        unit_cost=17.80,
        stock_quantity=0,
        units_sold=74,
        revenue=3108.00,
        margin_percent=57.6,
        status="out_of_stock",
        rating=4.5,
        trend_percent=-6.8,
    ),
    ProductRecord(
        id="prod-008",
        sku="CL-JRN-05",
        name="Linen Hardcover Studio Notebook",
        category="Accessories",
        price=22.00,
        unit_cost=7.90,
        stock_quantity=70,
        units_sold=0,
        revenue=0.00,
        margin_percent=64.1,
        status="draft",
        rating=0.0,
        trend_percent=0.0,
    ),
]

SAMPLE_REVENUE_SERIES: Dict[PeriodKey, List[Dict[str, object]]] = {
    "7d": [
        {"label": "Mon", "revenue": 1420, "estimated_profit": 510, "orders": 29},
        {"label": "Tue", "revenue": 1680, "estimated_profit": 612, "orders": 34},
        {"label": "Wed", "revenue": 1540, "estimated_profit": 548, "orders": 31},
        {"label": "Thu", "revenue": 1910, "estimated_profit": 704, "orders": 39},
        {"label": "Fri", "revenue": 2340, "estimated_profit": 872, "orders": 48},
        {"label": "Sat", "revenue": 2690, "estimated_profit": 1015, "orders": 54},
        {"label": "Sun", "revenue": 2180, "estimated_profit": 808, "orders": 44},
    ],
    "30d": [
        {"label": "Wk 1", "revenue": 10420, "estimated_profit": 3790, "orders": 218},
        {"label": "Wk 2", "revenue": 11680, "estimated_profit": 4280, "orders": 241},
        {"label": "Wk 3", "revenue": 12940, "estimated_profit": 4810, "orders": 269},
        {"label": "Wk 4", "revenue": 14141, "estimated_profit": 5340, "orders": 296},
    ],
    "6m": [
        {"label": "Jul", "revenue": 28400, "estimated_profit": 10120, "orders": 584},
        {"label": "Aug", "revenue": 31200, "estimated_profit": 11380, "orders": 642},
        {"label": "Sep", "revenue": 34900, "estimated_profit": 12840, "orders": 715},
        {"label": "Oct", "revenue": 39800, "estimated_profit": 14920, "orders": 812},
        {"label": "Nov", "revenue": 44600, "estimated_profit": 16890, "orders": 921},
        {"label": "Dec", "revenue": 49181, "estimated_profit": 18220, "orders": 1024},
    ],
    "1y": [
        {"label": "Jan", "revenue": 18200, "estimated_profit": 6180, "orders": 378},
        {"label": "Feb", "revenue": 19800, "estimated_profit": 6790, "orders": 412},
        {"label": "Mar", "revenue": 22400, "estimated_profit": 7820, "orders": 468},
        {"label": "Apr", "revenue": 24100, "estimated_profit": 8490, "orders": 502},
        {"label": "May", "revenue": 26300, "estimated_profit": 9310, "orders": 546},
        {"label": "Jun", "revenue": 27100, "estimated_profit": 9620, "orders": 561},
        {"label": "Jul", "revenue": 28400, "estimated_profit": 10120, "orders": 584},
        {"label": "Aug", "revenue": 31200, "estimated_profit": 11380, "orders": 642},
        {"label": "Sep", "revenue": 34900, "estimated_profit": 12840, "orders": 715},
        {"label": "Oct", "revenue": 39800, "estimated_profit": 14920, "orders": 812},
        {"label": "Nov", "revenue": 44600, "estimated_profit": 16890, "orders": 921},
        {"label": "Dec", "revenue": 49181, "estimated_profit": 18220, "orders": 1024},
    ],
}

SAMPLE_KPI_OVERRIDES: Dict[PeriodKey, Dict[str, Dict[str, object]]] = {
    "7d": {
        "revenue": {"value": 13760.0, "formatted": "$13,760", "change": 9.4, "subtitle": "Last 7 days (sample)"},
        "orders": {"value": 279.0, "formatted": "279", "change": 6.8, "subtitle": "Avg. order $49.32 (sample)"},
        "profit": {"value": 5069.0, "formatted": "$5,069", "change": 11.2, "subtitle": "36.8% est. margin (sample)"},
    },
    "30d": {
        "revenue": {"value": 49181.0, "formatted": "$49,181", "change": 14.8, "subtitle": "Last 30 days (sample)"},
        "orders": {"value": 1024.0, "formatted": "1,024", "change": 10.3, "subtitle": "Avg. order $48.03 (sample)"},
        "profit": {"value": 18220.0, "formatted": "$18,220", "change": 16.5, "subtitle": "37.0% est. margin (sample)"},
    },
    "6m": {
        "revenue": {"value": 228081.0, "formatted": "$228,081", "change": 21.6, "subtitle": "Last 6 months (sample)"},
        "orders": {"value": 4698.0, "formatted": "4,698", "change": 18.2, "subtitle": "Avg. order $48.55 (sample)"},
        "profit": {"value": 84370.0, "formatted": "$84,370", "change": 23.1, "subtitle": "37.0% est. margin (sample)"},
    },
    "1y": {
        "revenue": {"value": 346081.0, "formatted": "$346,081", "change": 28.4, "subtitle": "Trailing 12 months (sample)"},
        "orders": {"value": 7145.0, "formatted": "7,145", "change": 24.0, "subtitle": "Avg. order $48.44 (sample)"},
        "profit": {"value": 128080.0, "formatted": "$128,080", "change": 29.7, "subtitle": "37.0% est. margin (sample)"},
    },
}

SAMPLE_RECENT_ACTIVITY: List[Dict[str, object]] = [
    {
        "id": "act-001",
        "type": "order",
        "title": "Sample Order #DB-4108 completed",
        "description": "2× Handwoven Cotton Throw Blanket, 1× Soy Wax Candle",
        "timestamp_label": "12 min ago",
        "amount_label": "+$156.00",
    },
    {
        "id": "act-002",
        "type": "inventory",
        "title": "Low stock threshold triggered",
        "description": "Walnut Serving Board — Medium has 8 units left in sample catalog",
        "timestamp_label": "48 min ago",
        "amount_label": None,
    },
    {
        "id": "act-003",
        "type": "order",
        "title": "Sample Order #DB-4107 completed",
        "description": "1× Matte Ceramic Pour-Over Set",
        "timestamp_label": "2 hr ago",
        "amount_label": "+$48.00",
    },
    {
        "id": "act-004",
        "type": "product",
        "title": "Draft product added",
        "description": "Linen Hardcover Studio Notebook saved as draft SKU CL-JRN-05",
        "timestamp_label": "5 hr ago",
        "amount_label": None,
    },
    {
        "id": "act-005",
        "type": "milestone",
        "title": "Sample milestone reached",
        "description": "Demo dataset crossed 1,000 simulated monthly orders",
        "timestamp_label": "Yesterday",
        "amount_label": None,
    },
]

SAMPLE_AI_INSIGHTS: List[Dict[str, object]] = [
    {
        "id": "ins-001",
        "category": "Margin Opportunity",
        "title": "Bundle high-margin candles with throw blankets",
        "summary": (
            "Static example insight: Pairing Cedar & Fig Soy Wax Candle (67.1% margin) "
            "with your top throw blanket could lift average order value in a future campaign."
        ),
        "impact": "high",
        "suggested_area": "Marketing Studio",
    },
    {
        "id": "ins-002",
        "category": "Inventory Risk",
        "title": "Restock Matte Ceramic Pour-Over Set",
        "summary": (
            "Static example insight: Only 12 sample units remain while simulated demand "
            "shows +14.2% growth. Consider prioritizing restock before running promotions."
        ),
        "impact": "high",
        "suggested_area": "Product AI Studio",
    },
    {
        "id": "ins-003",
        "category": "Catalog Readiness",
        "title": "Publish Linen Hardcover Studio Notebook draft",
        "summary": (
            "Static example insight: Draft SKU CL-JRN-05 carries a healthy 64.1% sample "
            "margin and complements your Accessories category."
        ),
        "impact": "medium",
        "suggested_area": "AI Growth Planner",
    },
]

SAMPLE_NOTIFICATIONS: List[Dict[str, object]] = [
    {
        "id": "notif-001",
        "title": "Sample low-stock alert",
        "description": "Botanical Reed Diffuser Trio is marked out of stock in mock data.",
        "time_label": "25m ago",
        "read": False,
    },
    {
        "id": "notif-002",
        "title": "Phase 1 preview active",
        "description": "You are viewing fictional sample metrics. AI agents are disabled.",
        "time_label": "1h ago",
        "read": False,
    },
    {
        "id": "notif-003",
        "title": "API health check ready",
        "description": "Local FastAPI endpoints serve mock data with Pydantic validation.",
        "time_label": "3h ago",
        "read": True,
    },
]
