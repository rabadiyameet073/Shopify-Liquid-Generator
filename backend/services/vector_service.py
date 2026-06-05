import uuid
import tiktoken
from typing import Tuple
from config import settings
from services.llm_factory import LLMFactory
from langchain_community.vectorstores import PGVector
from langchain_core.documents import Document

_vector_store = None
_vector_store_failed = False


def _get_vector_store() -> PGVector | None:
    """Lazy initialization of LangChain PGVector store. Returns None if unavailable."""
    global _vector_store, _vector_store_failed
    if _vector_store_failed:
        return None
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
        _vector_store_failed = True
        print(f"[VECTOR] PGVector unavailable (generation continues without RAG): {e}")
        return None

    return _vector_store

def _count_tokens(text: str, model: str = "text-embedding-3-small") -> int:
    """Helper to count tokens using tiktoken (fallback to approx char count).
    HuggingFace models are not known to tiktoken, so we always fall back for those."""
    try:
        # tiktoken only knows OpenAI/Google models; HF models will hit the except branch
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except Exception:
        # Approximate: ~4 chars per token for most models
        return max(len(text) // 4, 1)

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

async def embed_and_store_chunk(
    chunk_text: str,
    job_id: str,
    tags: list[str],
    improvement_notes: str,
) -> tuple[int, list[float]]:
    """Embed a single improvement chunk and store in PGVector."""
    return await embed_and_store(chunk_text, job_id, tags, improvement_notes)


async def embed_and_store(
    diff_text: str,
    job_id: str,
    tags: list[str],
    improvement_notes: str,
) -> tuple[int, list[float]]:
    """
    Embeds the diff text once and stores it in PGVector.
    Returns:
        (input_tokens, embedding_vector)
    """
    vector, tokens = await embed_text(diff_text)
    vector_store = _get_vector_store()
    if vector_store is None:
        return tokens, vector

    metadata = {
        "job_id": job_id,
        "tags": tags,
        "improvement_notes": improvement_notes,
        "diff_text": diff_text,
    }
    doc_id = str(uuid.uuid4())
    try:
        vector_store.add_embeddings(
            texts=[diff_text],
            embeddings=[vector],
            metadatas=[metadata],
            ids=[doc_id],
        )
    except Exception as e:
        print(f"[VECTOR] add_embeddings failed, falling back to add_documents: {e}")
        doc = Document(page_content=diff_text, metadata=metadata)
        vector_store.add_documents([doc], ids=[doc_id])

    return tokens, vector

async def fetch_context(text: str, tags: list[str] = None, top_k: int = 3) -> Tuple[str, int]:
    """
    Queries PGVector for similar past corrections and returns a formatted prompt context.
    Returns:
        (context_string, input_tokens)
    """
    vector_store = _get_vector_store()
    if vector_store is None:
        return "", _count_tokens(text, settings.EMBEDDING_MODEL)

    docs = []
    try:
        if tags:
            docs = vector_store.similarity_search(
                text, k=top_k, filter={"tags": {"$in": tags}}
            )
        else:
            docs = vector_store.similarity_search(text, k=top_k)
    except Exception:
        try:
            docs = vector_store.similarity_search(text, k=top_k)
        except Exception as e:
            print(f"[VECTOR] similarity_search failed: {e}")
            docs = []
    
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
