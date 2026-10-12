"""
LLM Factory Service.
Provides a unified factory to initialize LangChain Chat Models and Embeddings dynamically.
Supports OpenAI, Anthropic (Claude), Google Generative AI (Gemini), and Hugging Face Inference.

Provider strategy:
  - Code generation → OpenAI (paid, high quality)
  - Embeddings → HuggingFace sentence-transformers (free tier)
  - Image description → HuggingFace vision models (free tier)
  - IDE chat → HuggingFace conversational models (free tier)
"""

from typing import List

from config import settings
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from langchain_core.language_models.llms import LLM
from langchain_core.embeddings import Embeddings
from pydantic import Field
from huggingface_hub import InferenceClient, AsyncInferenceClient

# HuggingFace migrated from api-inference.huggingface.co to router.huggingface.co
HF_ROUTER_BASE_URL = "https://router.huggingface.co/v1"


class HuggingFaceEndpointWrapper(LLM):
    """LangChain-compatible LLM wrapper using HuggingFace router (OpenAI-compatible chat)."""
    model_name: str
    temperature: float = 0.7
    max_tokens: int = 2048
    huggingfacehub_api_token: str = Field(default="")

    @property
    def _llm_type(self) -> str:
        return "huggingface_hub_inference"

    def _call(self, prompt: str, stop=None, run_manager=None, **kwargs) -> str:
        client = InferenceClient(
            provider="auto",
            api_key=self.huggingfacehub_api_token,
            base_url=HF_ROUTER_BASE_URL,
        )
        try:
            response = client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            return response.choices[0].message.content
        except Exception:
            client = InferenceClient(provider="auto", api_key=self.huggingfacehub_api_token)
            return client.text_generation(
                prompt, temperature=self.temperature, max_new_tokens=self.max_tokens
            )

    async def _acall(self, prompt: str, stop=None, run_manager=None, **kwargs) -> str:
        client = AsyncInferenceClient(
            provider="auto",
            api_key=self.huggingfacehub_api_token,
            base_url=HF_ROUTER_BASE_URL,
        )
        try:
            response = await client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            return response.choices[0].message.content
        except Exception:
            client = AsyncInferenceClient(provider="auto", api_key=self.huggingfacehub_api_token)
            return await client.text_generation(
                prompt, temperature=self.temperature, max_new_tokens=self.max_tokens
            )


class HuggingFaceEmbeddingsWrapper(Embeddings):
    """LangChain-compatible Embeddings wrapper using HuggingFace Inference API."""

    def __init__(self, model_name: str, api_token: str):
        self.model_name = model_name
        self.api_token = api_token
        self._client = InferenceClient(provider="auto", api_key=api_token)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents using HuggingFace feature-extraction endpoint."""
        results = []
        for text in texts:
            embedding = self._embed_single(text)
            results.append(embedding)
        return results

    def embed_query(self, text: str) -> List[float]:
        """Embed a single query string."""
        return self._embed_single(text)

    def _embed_single(self, text: str) -> List[float]:
        """Call HuggingFace Inference API for a single text embedding."""
        try:
            result = self._client.feature_extraction(text)
            # HF returns nested arrays for sentence-transformers; flatten if needed
            if hasattr(result, 'tolist'):
                result = result.tolist()
            if isinstance(result, list):
                # sentence-transformers returns [[...]] (batch of 1) or [...]
                if len(result) > 0 and isinstance(result[0], list):
                    # If it's [[token_embeddings...]], mean-pool across tokens
                    if len(result[0]) > 0 and isinstance(result[0][0], list):
                        # Shape: (1, seq_len, hidden_dim) → mean pool
                        import numpy as np
                        arr = np.array(result[0])
                        return arr.mean(axis=0).tolist()
                    else:
                        # Shape: (1, hidden_dim) → take first
                        return result[0]
                return result
            return list(result)
        except Exception as e:
            raise ValueError(f"HuggingFace embedding failed for model '{self.model_name}': {e}")


class LLMFactory:
    """Factory class to create LangChain models based on dynamic configuration."""

    @staticmethod
    def get_chat_model(provider: str, model_name: str, temperature: float = 0.0):
        """
        Instantiate a LangChain chat model.
        
        Args:
            provider: The name of the API provider (e.g. 'google', 'openai', 'anthropic', 'huggingface')
            model_name: The name of the specific model (e.g. 'gemini-2.5-pro', 'gpt-4o')
            temperature: Sampling temperature
            
        Returns:
            An instance of BaseChatModel or LLM
        """
        provider_clean = provider.strip().lower()
        
        if provider_clean in ("google", "gemini"):
            if not settings.GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY is not configured in settings (.env)")
            return ChatGoogleGenerativeAI(
                model=model_name,
                temperature=temperature,
                google_api_key=settings.GEMINI_API_KEY
            )
            
        elif provider_clean == "openai":
            if not settings.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY is not configured in settings (.env)")
            return ChatOpenAI(
                model=model_name,
                temperature=temperature,
                api_key=settings.OPENAI_API_KEY
            )
            
        elif provider_clean == "anthropic":
            if not settings.ANTHROPIC_API_KEY:
                raise ValueError("ANTHROPIC_API_KEY is not configured in settings (.env)")
            return ChatAnthropic(
                model=model_name,
                temperature=temperature,
                api_key=settings.ANTHROPIC_API_KEY
            )
            
        elif provider_clean in ("huggingface", "hf"):
            return LLMFactory.get_huggingface_chat(model_name, temperature=temperature)

        else:
            raise ValueError(f"Unsupported LLM provider: '{provider}'")

    @staticmethod
    def get_huggingface_chat(model_name: str, temperature: float = 0.7):
        """Hugging Face router chat via OpenAI-compatible API (free tier)."""
        if not settings.HUGGINGFACE_API_KEY:
            raise ValueError("HUGGINGFACE_API_KEY is not configured in settings (.env)")

        try:
            return ChatOpenAI(
                model=model_name,
                temperature=temperature,
                api_key=settings.HUGGINGFACE_API_KEY,
                base_url=HF_ROUTER_BASE_URL,
            )
        except Exception:
            return HuggingFaceEndpointWrapper(
                model_name=model_name,
                huggingfacehub_api_token=settings.HUGGINGFACE_API_KEY,
                temperature=temperature,
            )

    @staticmethod
    def get_embeddings(provider: str, model_name: str):
        """
        Instantiate a LangChain embedding model.
        
        Args:
            provider: The name of the API provider (e.g. 'google', 'openai', 'huggingface')
            model_name: The name of the embedding model
            
        Returns:
            An instance of Embeddings
        """
        provider_clean = provider.strip().lower()
        
        if provider_clean in ("google", "gemini"):
            if not settings.GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY is not configured in settings (.env)")
            return GoogleGenerativeAIEmbeddings(
                model=model_name,
                google_api_key=settings.GEMINI_API_KEY
            )
            
        elif provider_clean == "openai":
            if not settings.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY is not configured in settings (.env)")
            return OpenAIEmbeddings(
                model=model_name,
                api_key=settings.OPENAI_API_KEY
            )

        elif provider_clean in ("huggingface", "hf"):
            if not settings.HUGGINGFACE_API_KEY:
                raise ValueError("HUGGINGFACE_API_KEY is not configured in settings (.env)")
            return HuggingFaceEmbeddingsWrapper(
                model_name=model_name,
                api_token=settings.HUGGINGFACE_API_KEY,
            )
            
        else:
            raise ValueError(f"Unsupported Embeddings provider: '{provider}'")

    @staticmethod
    def get_embeddings_resilient(provider: str | None = None, model_name: str | None = None):
        """
        Return embeddings model with graceful fallback when HuggingFace is unavailable.
        Falls back to OpenAI text-embedding-3-small when OPENAI_API_KEY is configured.
        """
        provider = provider or settings.EMBEDDING_PROVIDER
        model_name = model_name or settings.EMBEDDING_MODEL
        try:
            embeddings = LLMFactory.get_embeddings(provider, model_name)
            embeddings.embed_query("healthcheck")
            return embeddings
        except Exception as primary_err:
            if provider.strip().lower() in ("huggingface", "hf") and settings.OPENAI_API_KEY:
                print(
                    f"[LLM] HuggingFace embeddings unavailable ({primary_err}); "
                    "falling back to OpenAI text-embedding-3-small."
                )
                fallback = LLMFactory.get_embeddings("openai", "text-embedding-3-small")
                fallback.embed_query("healthcheck")
                return fallback
            raise
