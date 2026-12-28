"""AI service wrappers for Gemini Interactions API."""

from google import genai
from google.genai import types
import numpy as np
import os
import time
from typing import Any, Optional, Dict, List

# ---------------------------------------------------------------------------
# Model / task constants
# ---------------------------------------------------------------------------
import os

EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

INDEXING_TASK = "RETRIEVAL_DOCUMENT"
QUERY_TASK = "RETRIEVAL_QUERY"

# ---------------------------------------------------------------------------
# Helper: get a configured Gemini client (lazy – returns None if key missing)
# ---------------------------------------------------------------------------
def _get_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        return genai.Client(api_key=api_key)
    except Exception:  # pragma: no cover
        return None


# ---------------------------------------------------------------------------
# Embedding
# ---------------------------------------------------------------------------
def embed_text(text: str, task_type: str) -> Optional[np.ndarray]:
    """
    Embed a string using gemini-embedding-001 and L2-normalise to 768 dims.

    Returns None if the Gemini client is unavailable.
    """
    client = _get_client()
    if client is None:
        return None

    try:
        resp = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=text,
            config=types.EmbedContentConfig(
                output_dimensionality=768, task_type=task_type
            ),
        )
        vec = np.array(resp.embeddings[0].values, dtype=np.float64)  # type: ignore
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        # guarantee 768 length (pad or truncate if needed)
        if len(vec) < 768:
            vec = np.pad(vec, (0, 768 - len(vec)))
        elif len(vec) > 768:
            vec = vec[:768]
        return vec
    except Exception:  # missing key, 429, network etc.
        return None


# ---------------------------------------------------------------------------
# Structured output via Interactions API
# ---------------------------------------------------------------------------
def _structured_call(
    client,
    system_prompt: str,
    user_text: str,
    schema: Any,
    max_retries: int = 2,
) -> Any:
    """
    Call `client.interactions.create` with structured output.

    Returns the parsed data dict or None on failure.
    """
    for attempt in range(max_retries + 1):
        try:
            response = client.interactions.create(
                model="gemini-3.5-flash-lite",
                system_instruction=system_prompt,
                messages=[{"role": "user", "content": user_text}],
                config=types.GenerateContentConfig(
                    response_format={
                        "type": "text",
                        "mime_type": "application/json",
                        "schema": schema.model_json_schema()
                        if hasattr(schema, "model_json_schema")
                        else schema,
                    }
                ),
            )
            # The response text is JSON; parse it.
            import json

            text = response.text or "{}"
            data = json.loads(text)
            return data
        except Exception as exc:  # network, 429, etc.
            if attempt < max_retries:
                time.sleep(2 ** attempt)  # simple back‑off
                continue
            # All retries exhausted – return None (caller must fallback)
            return None
    return None


# ---------------------------------------------------------------------------
# sync_missing_embeddings
# ---------------------------------------------------------------------------
def sync_missing_embeddings(force: bool = False) -> Dict[str, int]:
    """
    Generate & save normalized 768-dim embeddings for

    * Property.search_text  where embedding IS NULL
    * DocumentChunk.content where embedding IS NULL

    If force=True we re‑process even already‑embedded rows.

    Returns a dict with counts of embedded rows.
    """
    from listings.models import Property, DocumentChunk
    from listings.ai_service import embed_text

    client = _get_client()
    if client is None:
        # No API key – nothing to do; return current counts
        prop_count = Property.objects.filter(embedding__isnull=True).count()
        chunk_count = DocumentChunk.objects.filter(embedding__isnull=True).count()
        return {"property_embeddings": prop_count, "chunk_embeddings": chunk_count}

    embedded_props = 0
    embedded_chunks = 0

    # --- Properties ---
    qs = Property.objects.filter(search_text__isnull=False)
    if force:
        qs = Property.objects.all()
    for prop in qs.distinct():
        if prop.embedding is not None and not force:
            continue
        vec = embed_text(prop.search_text, QUERY_TASK)  # query task for indexing consistency
        if vec is not None:
            prop.embedding = vec
            prop.save(update_fields=["embedding"])
            embedded_props += 1

    # --- Document chunks ---
    chunks_qs = DocumentChunk.objects.filter(embedding__isnull=True)
    if force:
        chunks_qs = DocumentChunk.objects.all()
    for chunk in chunks_qs:
        vec = embed_text(chunk.content, INDEXING_TASK)
        if vec is not None:
            chunk.embedding = vec
            chunk.save(update_fields=["embedding"])
            embedded_chunks += 1

    return {"property_embeddings": embedded_props, "chunk_embeddings": embedded_chunks}