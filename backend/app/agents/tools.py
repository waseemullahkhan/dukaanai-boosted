import logging
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models.db_models import ProductModel, BusinessProfileModel, ProfitScenarioModel
from app.services.ai_provider import AIProvider

logger = logging.getLogger(__name__)

class AgentTools:
    def __init__(self, db: Session, business_id: str, ai_provider: AIProvider = None):
        self.db = db
        self.business_id = business_id
        self.ai_provider = ai_provider

    def get_business_profile(self) -> Dict[str, Any]:
        """Fetch the business profile."""
        profile = self.db.query(BusinessProfileModel).filter(BusinessProfileModel.business_id == self.business_id).first()
        if not profile:
            return {"error": "No business profile found."}
        return {
            "name": profile.business_name,
            "industry": profile.industry,
            "currency": profile.currency,
            "timezone": profile.timezone
        }

    def get_products(self) -> List[Dict[str, Any]]:
        """Fetch all products."""
        products = self.db.query(ProductModel).filter(ProductModel.business_id == self.business_id).limit(50).all()
        return [
            {
                "id": p.id,
                "name": p.name,
                "sku": p.sku,
                "category": p.category,
                "price": p.price,
                "unit_cost": p.unit_cost,
                "stock_quantity": p.stock_quantity,
                "status": p.status
            }
            for p in products
        ]

    def calculate_profit(self, selling_price: float, unit_cost: float, estimated_monthly_sales: int = 100, monthly_fixed_costs: float = 0.0) -> Dict[str, Any]:
        """Calculate profit margins securely in python."""
        if selling_price <= 0:
            return {"error": "Selling price must be greater than 0."}
            
        gross_profit_per_unit = selling_price - unit_cost
        gross_margin_pct = (gross_profit_per_unit / selling_price) * 100
        
        total_revenue = selling_price * estimated_monthly_sales
        total_cogs = unit_cost * estimated_monthly_sales
        net_profit = (total_revenue - total_cogs) - monthly_fixed_costs
        net_margin_pct = (net_profit / total_revenue * 100) if total_revenue > 0 else 0
        
        return {
            "gross_profit_per_unit": round(gross_profit_per_unit, 2),
            "gross_margin_pct": round(gross_margin_pct, 2),
            "net_profit": round(net_profit, 2),
            "net_margin_pct": round(net_margin_pct, 2)
        }

    def get_customer_segments(self) -> Dict[str, Any]:
        """Return customer segments based on available customer information and actual order history."""
        from app.models.db_models import CustomerModel
        from sqlalchemy import func, case
        
        # Dynamic segmentation based on actual order history
        segment_expr = case(
            (CustomerModel.orders_count == 0, 'New'),
            (CustomerModel.orders_count >= 5, 'VIP'),
            ((CustomerModel.orders_count > 0) & (CustomerModel.orders_count < 5), 'At-Risk'),
            else_='Unknown'
        )

        segments = self.db.query(
            segment_expr.label('segment_name'),
            func.count(CustomerModel.id).label('count'),
            func.avg(
                case(
                    (CustomerModel.orders_count > 0, CustomerModel.total_spent / CustomerModel.orders_count),
                    else_=0.0
                )
            ).label('avg_order_value')
        ).group_by(segment_expr).all()
        
        if not segments:
            # If data is insufficient, provide labelled sample scenarios
            return {
                "note": "Insufficient real customer data. Providing clearly labelled sample scenarios based on industry averages.",
                "segments": [
                    {"name": "VIP Customers (Sample)", "count": 120, "avg_order_value": 150.0},
                    {"name": "Occasional Shoppers (Sample)", "count": 850, "avg_order_value": 45.0},
                    {"name": "Churn Risk (Sample)", "count": 300, "avg_order_value": 30.0}
                ]
            }

        return {
            "segments": [
                {
                    "name": s.segment_name,
                    "count": s.count,
                    "avg_order_value": round(float(s.avg_order_value), 2) if s.avg_order_value else 0.0
                }
                for s in segments
            ]
        }

    def get_sales_summary(self) -> Dict[str, Any]:
        """Return a real sales summary from database."""
        from app.models.db_models import ProductModel, RevenueSnapshotModel
        from sqlalchemy import func
        
        # Product aggregations
        total_products = self.db.query(ProductModel).count()
        if total_products == 0:
            return {"note": "No products in database.", "metrics": None}
            
        top_category_row = self.db.query(
            ProductModel.category, 
            func.sum(ProductModel.revenue).label('total_rev')
        ).group_by(ProductModel.category).order_by(func.sum(ProductModel.revenue).desc()).first()
        
        top_product_row = self.db.query(ProductModel).order_by(ProductModel.revenue.desc()).first()
        
        # Revenue Snapshot aggregation
        recent_snapshots = self.db.query(RevenueSnapshotModel).order_by(RevenueSnapshotModel.sort_order.desc()).limit(3).all()
        
        return {
            "catalog_size": total_products,
            "top_category": top_category_row.category if top_category_row else "N/A",
            "top_product": top_product_row.name if top_product_row else "N/A",
            "recent_revenue_trend": [
                {"period": s.period, "revenue": s.revenue, "orders": s.orders, "estimated_profit": s.estimated_profit}
                for s in recent_snapshots
            ]
        }

    # --- Phase 5 Market Research Tools ---
    def search_market_information(self, query: str) -> Dict[str, Any]:
        """Research relevant public market information."""
        if not self.ai_provider:
            return {"error": "AI Provider not configured."}
        prompt = f"Perform live market research and gather information on the following topic: {query}. Focus on actual current data, facts, and figures where publicly available."
        return self.ai_provider.generate_research(prompt)

    def search_competitors(self, product_category: str) -> Dict[str, Any]:
        """Discover relevant public competitors and their positioning."""
        if not self.ai_provider:
            return {"error": "AI Provider not configured."}
        prompt = f"Search for publicly available competitors in the {product_category} category. Compare their product positioning and listed pricing if available."
        return self.ai_provider.generate_research(prompt)

    def analyze_market_trends(self, industry: str) -> Dict[str, Any]:
        """Research industry trends and seasonal opportunities."""
        if not self.ai_provider:
            return {"error": "AI Provider not configured."}
        prompt = f"Identify current market trends, seasonal opportunities, and emerging product categories in the {industry} industry."
        return self.ai_provider.generate_research(prompt)

    def analyze_product_opportunity(self, product: str) -> Dict[str, Any]:
        """Compare product positioning and identify differentiation opportunities."""
        if not self.ai_provider:
            return {"error": "AI Provider not configured."}
        prompt = f"Analyze the market opportunity for {product}. Identify potential target markets, compare with publicly available competitor information, and suggest differentiation strategies and market gaps."
        return self.ai_provider.generate_research(prompt)

    def summarize_research_sources(self, findings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Combine and summarize multiple research findings."""
        if not self.ai_provider:
            return {"error": "AI Provider not configured."}
        
        # Here we don't necessarily need grounding, we just summarize
        summary_prompt = "Summarize the following combined market research findings into a cohesive analysis:\n\n"
        for finding in findings:
            summary_prompt += f"- {finding.get('text', '')[:500]}...\n"
            
        summary = self.ai_provider.generate_text(summary_prompt)
        
        # Aggregate sources
        all_sources = []
        for finding in findings:
            for source in finding.get("sources", []):
                if source not in all_sources:
                    all_sources.append(source)
                    
        return {
            "text": summary,
            "sources": all_sources,
            "evidence_classification": "AI_ANALYSIS",
            "is_mock": self.ai_provider.is_mock
        }
