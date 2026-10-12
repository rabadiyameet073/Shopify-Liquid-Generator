"""
Learning Service — V3 Save-To-Model pipeline: summary, chunking, embeddings.
"""

import uuid
from sqlalchemy.orm import Session

from config import settings
from models.job import Job, ImprovementChunk
from models.cost_log import CostLog
from services import chunk_service, vector_service
from services.cost_calculator import calculate_cost


async def persist_improvement_learning(
    db: Session,
    job: Job,
    diff_text: str,
    diff_notes: str,
) -> tuple[str, int]:
    """
    Generate LLM summary, chunk sources, embed each chunk (PGVector + improvement_chunks).
    Returns (final_summary, total_embedding_tokens).
    """
    tags = job.tags if job.tags else ["shopify"]
    total_embed_tokens = 0

    summary, sum_in, sum_out = await chunk_service.generate_improvement_summary(
        diff_text,
        job.user_prompt or "",
        tags,
    )
    if settings.ENABLE_COST_TRACKING and (sum_in or sum_out):
        cost_usd = calculate_cost(settings.CODE_GEN_MODEL, sum_in, sum_out)
        db.add(
            CostLog(
                log_id=str(uuid.uuid4()),
                job_id=job.job_id,
                step="diff_embed",
                model=settings.CODE_GEN_MODEL,
                input_tokens=sum_in,
                output_tokens=sum_out,
                cost_usd=cost_usd,
            )
        )
        job.total_cost_usd = float(job.total_cost_usd or 0) + cost_usd
        job.total_tokens = (job.total_tokens or 0) + sum_in + sum_out

    final_summary = summary if summary else diff_notes
    chunks = chunk_service.chunk_improvement_sources(
        diff_text=diff_text,
        user_prompt=job.user_prompt or "",
        image_description=job.image_description or "",
        tags=tags,
        improvement_summary=final_summary,
    )

    for chunk_text in chunks:
        try:
            tokens, emb_vector = await vector_service.embed_and_store_chunk(
                chunk_text,
                job.job_id,
                tags,
                final_summary,
            )
            total_embed_tokens += tokens
            db.add(
                ImprovementChunk(
                    job_id=job.job_id,
                    chunk_text=chunk_text,
                    embedding=emb_vector,
                    tag=tags[0] if tags else "shopify",
                )
            )
        except Exception as e:
            print(f"[LEARNING] Chunk store skipped: {e}")

    if settings.ENABLE_COST_TRACKING and total_embed_tokens:
        cost_usd = calculate_cost(settings.EMBEDDING_MODEL, total_embed_tokens)
        db.add(
            CostLog(
                log_id=str(uuid.uuid4()),
                job_id=job.job_id,
                step="diff_embed",
                model=settings.EMBEDDING_MODEL,
                input_tokens=total_embed_tokens,
                output_tokens=0,
                cost_usd=cost_usd,
            )
        )
        job.total_cost_usd = float(job.total_cost_usd or 0) + cost_usd
        job.total_tokens = (job.total_tokens or 0) + total_embed_tokens

    return final_summary, total_embed_tokens
