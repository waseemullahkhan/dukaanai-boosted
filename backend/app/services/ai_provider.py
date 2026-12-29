import logging
import os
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
    def __init__(self, project: str, location: str):
        if not project or not location:
            raise ValueError("Vertex AI requires GOOGLE_CLOUD_PROJECT and GOOGLE_CLOUD_LOCATION to be set.")
        self.client = genai.Client(
            vertexai=True, 
            project=project, 
            location=location, 
            http_options={'timeout': 30.0}
        )
        self.model_name = "gemini-1.5-flash"
        
    @property
    def is_mock(self) -> bool: return False

    def generate_text(self, prompt: str) -> str:
        return self._call_gemini(prompt)

    def generate_research(self, prompt: str) -> dict:
        try:
            # Call with Google Search grounding enabled
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[types.Tool(google_search=types.GoogleSearch())]
                )
            )

            sources = []
            evidence_classification = "AI_ANALYSIS" # Default if no grounding is found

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
                                    "timestamp": "Now"  # The API doesn't always provide a clear timestamp, we could use datetime.now
                                })

            return {
                "text": response.text,
                "sources": sources,
                "evidence_classification": evidence_classification,
                "is_mock": False
            }

        except APIError as e:
            logger.error(f"Vertex AI API Error in generate_research: {e}")
            raise RuntimeError(f"Vertex AI API Error: {e}")
        except Exception as e:
            logger.error(f"Vertex AI Unexpected Error in generate_research: {e}")
            raise RuntimeError(f"Unexpected Vertex AI Error: {e}")

    def _call_gemini(self, prompt: str) -> str:
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            return response.text
        except APIError as e:
            logger.error(f"Vertex AI API Error: {e}")
            raise RuntimeError(f"Vertex AI API Error: {e}")
        except Exception as e:
            logger.error(f"Vertex AI Unexpected Error: {e}")
            raise RuntimeError(f"Unexpected Vertex AI Error: {e}")

    def generate_product_description(self, name: str, category: str, features: list, tone: str) -> dict:
        prompt = f"Write a {tone} product description for '{name}' (Category: {category}). Features: {', '.join(features)}. Output plain text only."
        raw_text = self._call_gemini(prompt)
        return {"generated_description": raw_text.strip(), "is_mock": False}

    def generate_seo(self, product_name: str, description: str) -> dict:
        prompt = f"For product '{product_name}' with description '{description}', provide:\n1. SEO Title\n2. SEO Description\n3. 3 Keywords (comma separated)\n4. 2 Presentation improvements. Format clearly."
        raw_text = self._call_gemini(prompt)
        return {
            "seo_title": f"{product_name} - Optimized",
            "seo_description": raw_text[:150],
            "keywords": ["vertex", "seo"],
            "presentation_improvements": ["Vertex: Check lighting", "Vertex: Highlight benefits"],
            "is_mock": False
        }

    def generate_marketing_content(self, product_id: str, platform: str, tone: str) -> dict:
        prompt = f"Create a short {tone} social media caption for a product on {platform}. Include 2 headlines, 2 campaign ideas, and 3 hashtags."
        raw_text = self._call_gemini(prompt)
        return {
            "generated_copy": raw_text[:200],
            "headlines": ["Vertex Headline 1", "Vertex Headline 2"],
            "campaign_ideas": ["Vertex Idea 1", "Vertex Idea 2"],
            "hashtags": ["#VertexAI", f"#{platform}"],
            "is_mock": False
        }

    def generate_growth_advice(self, business_context: str, question: str) -> dict:
        prompt = f"Business Context: {business_context}\nQuestion: {question}\nProvide actionable business growth advice and 3 strategies."
        raw_text = self._call_gemini(prompt)
        return {
            "advice": raw_text[:300],
            "strategies": ["Vertex Strategy 1", "Vertex Strategy 2", "Vertex Strategy 3"],
            "is_mock": False
        }

def get_ai_provider() -> AIProvider:
    provider_type = os.getenv("AI_PROVIDER", "mock")
    if provider_type.lower() == "vertex":
        project = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION")
        if not project or not location:
            raise ValueError("Vertex AI mode enabled but missing GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_LOCATION credentials.")
        return VertexAIProvider(project=project, location=location)
    return MockAIProvider()
