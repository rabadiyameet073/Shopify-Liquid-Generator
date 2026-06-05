import re
from typing import List, Tuple
from config import settings
from services.llm_factory import LLMFactory
from services.vector_service import embed_text

# Standard Shopify section design components/categories
CANDIDATE_TAGS = [
    "hero", "loader", "section", "footer", "header", "banner", 
    "slider", "grid", "carousel", "card", "cta", "dark-theme", 
    "light-theme", "split-layout", "accordion", "contact-form", 
    "navigation", "video-hero", "newsletter", "gallery", "product-grid"
]


def _cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Compute dot product of two normalized vectors (cosine similarity)."""
    if not vec1 or not vec2 or len(vec1) != len(vec2):
        return 0.0
    dot_prod = sum(a * b for a, b in zip(vec1, vec2))
    norm_a = sum(a * a for a in vec1) ** 0.5
    norm_b = sum(b * b for b in vec2) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot_prod / (norm_a * norm_b)


def _estimate_embed_tokens(text: str, embed_calls: int) -> int:
    """Rough token estimate for tag embedding API usage."""
    base = max(len(text) // 4, 1)
    return base + embed_calls * 8


async def generate_tags(user_prompt: str, image_description: str) -> tuple[List[Tuple[str, float]], int]:
    """
    Generate relevant tags with similarity scores by embedding content chunks and candidate tags.
    
    Args:
        user_prompt: User prompt text
        image_description: AI visually analyzed markdown description
        
    Returns:
        List of tuples: (tag_name, similarity_score) sorted by score descending
    """
    combined_text = f"{user_prompt}\n{image_description or ''}".lower()
    
    # 1. Clean and get candidate tag names present as literal substrings (automatic high score of 1.0)
    matched_tags = {}
    words = re.findall(r"\b\w+\b", combined_text)
    
    for candidate in CANDIDATE_TAGS:
        # Check direct keyword matching
        if candidate in combined_text or candidate.replace("-", " ") in combined_text:
            matched_tags[candidate] = 1.0
            
    embed_calls = 0
    # 2. Use embeddings to match semantically for remaining tags
    try:
        embeddings = LLMFactory.get_embeddings(settings.EMBEDDING_PROVIDER, settings.EMBEDDING_MODEL)

        text_vector = embeddings.embed_query(combined_text)
        embed_calls += 1

        for candidate in CANDIDATE_TAGS:
            if candidate in matched_tags:
                continue

            candidate_clean = candidate.replace("-", " ")
            candidate_vector = embeddings.embed_query(candidate_clean)
            embed_calls += 1

            similarity = _cosine_similarity(text_vector, candidate_vector)

            if similarity > 0.35:
                matched_tags[candidate] = round(similarity, 4)

    except Exception as e:
        print(f"[TAG SERVICE WARNING] Embedding similarity match failed: {e}")
        embed_calls = 0
        
    # Ensure we have at least 'section' tag
    if not matched_tags:
        matched_tags["section"] = 1.0
        
    sorted_tags = sorted(matched_tags.items(), key=lambda item: item[1], reverse=True)
    token_estimate = _estimate_embed_tokens(combined_text, embed_calls)
    return sorted_tags, token_estimate
