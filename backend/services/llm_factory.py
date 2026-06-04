"""
LLM Factory Service.
Provides a unified factory to initialize LangChain Chat Models and Embeddings dynamically.
Supports OpenAI, Anthropic (Claude), and Google Generative AI (Gemini).
"""

from config import settings
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

class LLMFactory:
    """Factory class to create LangChain models based on dynamic configuration."""

    @staticmethod
    def get_chat_model(provider: str, model_name: str, temperature: float = 0.0):
        """
        Instantiate a LangChain chat model.
        
        Args:
            provider: The name of the API provider (e.g. 'google', 'openai', 'anthropic')
            model_name: The name of the specific model (e.g. 'gemini-1.5-flash', 'gpt-4o')
            temperature: Sampling temperature
            
        Returns:
            An instance of BaseChatModel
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
            
        else:
            raise ValueError(f"Unsupported LLM provider: '{provider}'")

    @staticmethod
    def get_embeddings(provider: str, model_name: str):
        """
        Instantiate a LangChain embedding model.
        
        Args:
            provider: The name of the API provider (e.g. 'google', 'openai')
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
            
        else:
            raise ValueError(f"Unsupported Embeddings provider: '{provider}'")
