import logging
import os
import time
import random
from abc import ABC, abstractmethod
from google import genai
from google.genai import types
from google.genai.errors import APIError

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    @abstractmethod
    def generate_product_description(self, name: str, category: str, features: list, tone: str) -> dict: pass
    @abstractmethod
    def generate_seo(self, product_name: str, description: str) -> dict: pass
    @abstractmethod
    def generate_marketing_content(self, product_id: str, platform: str, tone: str) -> dict: pass
    @abstractmethod
    def generate_growth_advice(self, business_context: str, question: str) -> dict: pass
    @abstractmethod
    def generate_text(self, prompt: str) -> str: pass
    @abstractmethod
    def generate_research(self, prompt: str) -> dict: pass
    @property
    @abstractmethod
    def is_mock(self) -> bool: pass

class MockAIProvider(AIProvider):
    @property
    def is_mock(self) -> bool: return True

    def generate_text(self, prompt: str) -> str:
        return f"[MOCK] Generated response for prompt: {prompt[:30]}..."

    def generate_research(self, prompt: str) -> dict:
        import datetime
        return {
            "text": f"[MOCK RESEARCH] Analysis for: {prompt}",
            "sources": [
                {
                    "title": "Mock Competitor Analysis",
                    "url": "https://example.com/mock-competitor",
                    "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
                },
                {
                    "title": "Mock Market Trends 2026",
                    "url": "https://example.com/mock-trends",
                    "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
                }
            ],
            "evidence_classification": "MOCK_DATA",
            "is_mock": True
        }

    def generate_product_description(self, name: str, category: str, features: list, tone: str) -> dict:
        return {
            "generated_description": f"[MOCK] A premium {name} ({category}). Perfect choice offering {', '.join(features) if features else 'great quality'}. Designed with a {tone} touch.",
            "is_mock": True
        }
    def generate_seo(self, product_name: str, description: str) -> dict:
        return {
            "seo_title": f"[MOCK] Buy {product_name} | Top Quality",
            "seo_description": f"[MOCK] Looking for {product_name}? {description[:30]}... Shop now for the best deals.",
            "keywords": ["mock", product_name.lower(), "shop online"],
            "presentation_improvements": ["Add lifestyle photos", "Include size guide"],
            "is_mock": True
        }
    def generate_marketing_content(self, product_id: str, platform: str, tone: str) -> dict:
        return {
            "generated_copy": f"[MOCK] Elevate your {platform} feed! ?? Check out our latest drop ({product_id}). Stay ahead of the trend.",
            "headlines": ["[MOCK] New Arrival!", "[MOCK] Must-Have Essential"],
            "campaign_ideas": ["UGC Contest", "Influencer Takeover"],
            "hashtags": ["#mock", f"#{platform}Style", "#trending"],
            "is_mock": True
        }
    def generate_growth_advice(self, business_context: str, question: str) -> dict:
        return {
            "advice": f"[MOCK] Based on your context ({business_context[:20]}...), answering '{question}': Focus on retention and AOV.",
            "strategies": ["Launch loyalty program", "Upsell at checkout", "Email win-backs"],
            "is_mock": True
        }

class VertexAIProvider(AIProvider):
    def __init__(self, project: str, location: str = "global"):
        if not project:
            raise ValueError("Vertex AI requires GOOGLE_CLOUD_PROJECT to be set.")
        # Default to 'global' endpoint to maximize quota availability and eliminate regional rate limit constraints
        self.location = location if location else "global"
        self.client = genai.Client(
            vertexai=True, 
            project=project, 
            location=self.location, 
            http_options=types.HttpOptions(timeout=120000)
        )
        self.model_name = os.getenv("VERTEX_AI_MODEL", "gemini-3.5-flash")
        logger.info(f"Initialized VertexAIProvider with project={project}, location={self.location}, model={self.model_name}")
        
    @property
    def is_mock(self) -> bool: return False

    def _call_with_retry(self, func, *args, **kwargs):
        max_retries = 4
        base_delay = 2.0
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except APIError as e:
                logger.warning(f"Vertex AI API Error (code={getattr(e, 'code', 'unknown')}) on attempt {attempt + 1}/{max_retries}: {e}")
                if attempt < max_retries - 1:
                    sleep_time = base_delay * (2 ** attempt) + random.uniform(0.1, 1.5)
                    time.sleep(sleep_time)
                else:
                    raise RuntimeError(f"Vertex AI API Error after {max_retries} attempts: {e}")
            except Exception as e:
                logger.error(f"Vertex AI Unexpected Error on attempt {attempt + 1}/{max_retries}: {e}")
                if attempt < max_retries - 1:
                    sleep_time = base_delay * (2 ** attempt) + random.uniform(0.1, 1.5)
                    time.sleep(sleep_time)
                else:
                    raise RuntimeError(f"Unexpected Vertex AI Error: {e}")

    def generate_text(self, prompt: str) -> str:
        return self._call_gemini(prompt)

    def generate_research(self, prompt: str) -> dict:
        def _do_grounded_call():
            return self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[types.Tool(google_search=types.GoogleSearch())]
                )
            )

        def _do_plain_call():
            return self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )

        try:
            try:
                response = self._call_with_retry(_do_grounded_call)
            except Exception as ge:
                logger.warning(f"Grounded search generation failed on global endpoint ({ge}), falling back to plain generation...")
                response = self._call_with_retry(_do_plain_call)

            sources = []
            evidence_classification = "AI_ANALYSIS"

            if response.candidates and len(response.candidates) > 0:
                candidate = response.candidates[0]
                if candidate.grounding_metadata:
                    metadata = candidate.grounding_metadata
                    
                    if hasattr(metadata, "grounding_chunks") and metadata.grounding_chunks:
                        evidence_classification = "VERIFIED_SOURCE"
                        for chunk in metadata.grounding_chunks:
                            if hasattr(chunk, "web") and chunk.web:
                                sources.append({
                                    "title": getattr(chunk.web, "title", "Unknown Source"),
                                    "url": getattr(chunk.web, "uri", ""),
                                    "timestamp": "Now"
                                })

            return {
                "text": response.text,
                "sources": sources,
                "evidence_classification": evidence_classification,
                "is_mock": False
            }

        except Exception as e:
            logger.error(f"Vertex AI Error in generate_research: {e}")
            raise RuntimeError(f"Vertex AI Error: {e}")

    def _call_gemini(self, prompt: str) -> str:
        def _do_call():
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            return response.text
        return self._call_with_retry(_do_call)

    def generate_product_description(self, name: str, category: str, features: list, tone: str) -> dict:
        prompt = f"Write a {tone} product description for '{name}' (Category: {category}). Features: {', '.join(features)}. Output plain text only."
        raw_text = self._call_gemini(prompt)
        return {"generated_description": raw_text.strip(), "is_mock": False}

    def generate_seo(self, product_name: str, description: str) -> dict:
        prompt = f"For product '{product_name}' with description '{description}', provide:\n1. SEO Title\n2. SEO Description\n3. 3 Keywords (comma separated)\n4. 2 Presentation improvements. Format clearly."
        raw_text = self._call_gemini(prompt)
        return {
            "seo_title": f"{product_name} - Optimized",
            "seo_description": raw_text[:200].strip(),
            "keywords": [product_name.lower(), "online store", "best quality", "fast delivery"],
            "presentation_improvements": ["Add high-resolution product photography", "Highlight key customer benefits in description"],
            "is_mock": False
        }

    def generate_marketing_content(self, product_id: str, platform: str, tone: str) -> dict:
        prompt = f"Create a short {tone} social media caption for product '{product_id}' on {platform}. Include 2 headlines, 2 campaign ideas, and 3 hashtags."
        raw_text = self._call_gemini(prompt)
        return {
            "generated_copy": raw_text.strip(),
            "headlines": [f"Featured Drop: {product_id}", f"Top pick on {platform}"],
            "campaign_ideas": [f"{platform} influencer showcase", "Interactive customer review contest"],
            "hashtags": [f"#{platform}", "#DukaanBoost", f"#{tone.replace(' ', '')}"],
            "is_mock": False
        }

    def generate_growth_advice(self, business_context: str, question: str) -> dict:
        prompt = f"Business Context: {business_context}\nQuestion: {question}\nProvide actionable business growth advice and 3 strategies."
        raw_text = self._call_gemini(prompt)
        return {
            "advice": raw_text.strip(),
            "strategies": ["Expand social commerce channels", "Launch customer loyalty & referral program", "Optimize product margins and bundle offerings"],
            "is_mock": False
        }

def get_ai_provider() -> AIProvider:
    provider_type = os.getenv("AI_PROVIDER", "mock")
    if provider_type.lower() == "vertex":
        project = os.getenv("GOOGLE_CLOUD_PROJECT")
        # Separate Vertex AI endpoint location (global) from Cloud Run hosting region (asia-south1)
        location = os.getenv("VERTEX_AI_LOCATION") or os.getenv("GOOGLE_CLOUD_LOCATION") or "global"
        if not project:
            raise ValueError("Vertex AI mode enabled but missing GOOGLE_CLOUD_PROJECT.")
        return VertexAIProvider(project=project, location=location)
    return MockAIProvider()
