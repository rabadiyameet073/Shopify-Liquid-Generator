import uuid
import tiktoken
from typing import Tuple
from config import settings
from services.llm_factory import LLMFactory
from langchain_community.vectorstores import PGVector
from langchain_core.documents import Document

_vector_store = None

def _get_vector_store() -> PGVector:
    """Lazy initialization of LangChain PGVector store."""
    global _vector_store
    if _vector_store is not None:
        return _vector_store
        
    embeddings = LLMFactory.get_embeddings(settings.EMBEDDING_PROVIDER, settings.EMBEDDING_MODEL)
    
    try:
        _vector_store = PGVector(
            connection_string=settings.DATABASE_URL,
            embedding_function=embeddings,
            collection_name=settings.PGVECTOR_COLLECTION_NAME,
        )
    except Exception as e:
        print(f"[ERROR] Failed to initialize PGVector store: {e}")
        print("Please ensure your PostgreSQL database is running and has the 'vector' extension enabled.")
        raise e
        
    return _vector_store

def _count_tokens(text: str, model: str = "text-embedding-3-small") -> int:
    """Helper to count tokens using tiktoken (fallback to approx char count)."""
    try:
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except Exception:
        return len(text) // 4

async def embed_text(text: str) -> Tuple[list[float], int]:
    """
    Embeds a single text query using the configured embedding model.
    Returns:
        (vector, input_tokens)
    """
    embeddings = LLMFactory.get_embeddings(settings.EMBEDDING_PROVIDER, settings.EMBEDDING_MODEL)
    # LangChain embed_query returns list[float]
    vector = embeddings.embed_query(text)
    tokens = _count_tokens(text, settings.EMBEDDING_MODEL)
    return vector, tokens

async def embed_and_store(
    diff_text: str, 
    job_id: str, 
    tags: list[str], 
    improvement_notes: str
) -> int:
    """
    Embeds the diff text and stores it in PGVector using LangChain.
    Returns:
        input_tokens used for embedding
    """
    vector_store = _get_vector_store()
    
    doc = Document(
        page_content=diff_text,
        metadata={
            "job_id": job_id,
            "tags": tags,
            "improvement_notes": improvement_notes,
            "diff_text": diff_text
        }
    )
    
    # Store document under a unique random ID
    doc_id = str(uuid.uuid4())
    vector_store.add_documents([doc], ids=[doc_id])
    
    return _count_tokens(diff_text, settings.EMBEDDING_MODEL)

async def fetch_context(text: str, tags: list[str] = None, top_k: int = 3) -> Tuple[str, int]:
    """
    Queries PGVector for similar past corrections and returns a formatted prompt context.
    Returns:
        (context_string, input_tokens)
    """
    vector_store = _get_vector_store()
    
    # Setup optional metadata filters
    search_filter = None
    if tags:
        search_filter = {"tags": {"$in": tags}}
        
    # Query vector store
    docs = vector_store.similarity_search(text, k=top_k, filter=search_filter)
    
    if not docs:
        return "", _count_tokens(text, settings.EMBEDDING_MODEL)
        
    context_parts = []
    for idx, doc in enumerate(docs):
        notes = doc.metadata.get("improvement_notes", "No notes.")
        diff = doc.metadata.get("diff_text", "")
        context_parts.append(f"### Correction {idx + 1}: {notes}\n```diff\n{diff}\n```")
        
    context_string = "\n\n".join(context_parts)
    input_tokens = _count_tokens(text, settings.EMBEDDING_MODEL)
    
    return context_string, input_tokens
