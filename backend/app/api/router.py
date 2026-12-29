"""Central API router registering versioned feature routes."""

from fastapi import APIRouter

from app.api.routes import analytics, business, dashboard, products, profit, auth

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(products.router)
api_router.include_router(business.router)
api_router.include_router(profit.router)
api_router.include_router(analytics.router)
from app.api.routes import marketing, campaigns, customers, growth, ai, agents
api_router.include_router(marketing.router)
api_router.include_router(campaigns.router)
api_router.include_router(customers.router)
api_router.include_router(growth.router)

api_router.include_router(ai.router)


api_router.include_router(agents.router)
