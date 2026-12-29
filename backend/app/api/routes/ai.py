from app.core.auth import get_current_business
from fastapi import APIRouter, Depends, HTTPException, Request
from app.core.rate_limit import limiter
from typing import Optional
from app.schemas.ai import (
    AIStatusResponse, ProductDescriptionRequest, ProductDescriptionResponse,
    SEORequest, SEOResponse, MarketingContentRequest, MarketingContentResponse,
    GrowthAdviceRequest, GrowthAdviceResponse, MarketResearchRequest, MarketResearchResponse
)
from app.schemas.common import ApiResponse
from app.services.ai_provider import get_ai_provider, AIProvider

router = APIRouter(prefix="/ai", tags=["AI Features"])

def provider_dependency(business_id: str = Depends(get_current_business)) -> AIProvider:
    try:
        return get_ai_provider()
    except ValueError as ve:
        raise HTTPException(status_code=500, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI initialization failed: {e}")

@router.get("/status", response_model=ApiResponse[AIStatusResponse])
def get_ai_status(provider: AIProvider = Depends(provider_dependency), business_id: str = Depends(get_current_business)):
    import os
    is_vertex = not provider.is_mock
    return ApiResponse(data=AIStatusResponse(
        provider="vertex" if is_vertex else "mock",
        vertex_configured=is_vertex,
        mock_fallback_allowed=True
    ))

@router.post("/product-description", response_model=ApiResponse[ProductDescriptionResponse])
@limiter.limit("10/minute")
def generate_product_desc(request: Request, req: ProductDescriptionRequest, provider: AIProvider = Depends(provider_dependency), business_id: str = Depends(get_current_business)):
    try:
        res = provider.generate_product_description(req.name, req.category, req.features, req.tone)
        return ApiResponse(data=ProductDescriptionResponse(**res))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/seo", response_model=ApiResponse[SEOResponse])
@limiter.limit("10/minute")
def generate_seo(request: Request, req: SEORequest, provider: AIProvider = Depends(provider_dependency), business_id: str = Depends(get_current_business)):
    try:
        res = provider.generate_seo(req.product_name, req.description)
        return ApiResponse(data=SEOResponse(**res))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/marketing-content", response_model=ApiResponse[MarketingContentResponse])
@limiter.limit("10/minute")
def generate_marketing(request: Request, req: MarketingContentRequest, provider: AIProvider = Depends(provider_dependency), business_id: str = Depends(get_current_business)):
    try:
        res = provider.generate_marketing_content(req.product_id, req.platform, req.tone)
        return ApiResponse(data=MarketingContentResponse(**res))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/growth-advice", response_model=ApiResponse[GrowthAdviceResponse])
@limiter.limit("10/minute")
def generate_growth_advice(request: Request, req: GrowthAdviceRequest, provider: AIProvider = Depends(provider_dependency), business_id: str = Depends(get_current_business)):
    try:
        res = provider.generate_growth_advice(req.business_context, req.question)
        return ApiResponse(data=GrowthAdviceResponse(**res))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/market-research", response_model=ApiResponse[MarketResearchResponse])
@limiter.limit("10/minute")
def run_market_research(request: Request, req: MarketResearchRequest, provider: AIProvider = Depends(provider_dependency), business_id: str = Depends(get_current_business)):
    try:
        from app.agents.tools import AgentTools
        # We need db for AgentTools? Not strictly if we just use AI provider for these tools
        # Actually AgentTools requires db in its constructor, but we don't use it in research tools.
        tools = AgentTools(db=None, ai_provider=provider)
        
        info = tools.search_market_information(req.query)
        trends = tools.analyze_market_trends(req.query)
        competitors = tools.search_competitors(req.query)
        
        findings = [info, trends, competitors]
        summary = tools.summarize_research_sources(findings)
        
        res = {
            "summary": summary.get("text", ""),
            "sources": summary.get("sources", []),
            "evidence_classification": summary.get("evidence_classification", "UNVERIFIED"),
            "raw_findings": {
                "market_information": info,
                "market_trends": trends,
                "competitors": competitors
            },
            "is_mock": summary.get("is_mock", True)
        }
        return ApiResponse(data=MarketResearchResponse(**res))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
