"""Gemini text embeddings with a disk cache.
embed() returns None when there is no API key or the service fails, so the app
quietly falls back to keyword search instead of crashing."""
import hashlib
import json
import os
from pathlib import Path

import numpy as np

MODEL = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")
DIMENSIONS = 768
CACHE_FILE = Path(__file__).parent / ".cache" / "embeddings.json"
_client = None
_cache = None


def _load_cache():
    global _cache
    if _cache is None:
        try:
            _cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            _cache = {}
    return _cache


def _save_cache():
    CACHE_FILE.parent.mkdir(exist_ok=True)
    CACHE_FILE.write_text(json.dumps(_cache), encoding="utf-8")


def _call_api(texts, task):
    global _client
    from google import genai
    from google.genai import types

    if _client is None:
        _client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    vectors = []
    for start in range(0, len(texts), 50):  # small batches stay within free limits
        reply = _client.models.embed_content(
            model=MODEL, contents=texts[start:start + 50],
            config=types.EmbedContentConfig(task_type=task, output_dimensionality=DIMENSIONS))
        vectors += [e.values for e in reply.embeddings]
    return vectors


def embed(texts, query=False):
    """Return an array of unit-length vectors (one row per text), or None."""
    if not os.getenv("GEMINI_API_KEY") or not texts:
        return None
    task = "RETRIEVAL_QUERY" if query else "RETRIEVAL_DOCUMENT"
    try:
        if query:  # questions change every time, so they are not cached
            vectors = _call_api(texts, task)
        else:
            cache = _load_cache()
            keys = [hashlib.sha256(f"{MODEL}|{t}".encode()).hexdigest() for t in texts]
            missing = [i for i, k in enumerate(keys) if k not in cache]
            if missing:
                for i, vec in zip(missing, _call_api([texts[i] for i in missing], task)):
                    cache[keys[i]] = vec
                _save_cache()
            vectors = [cache[k] for k in keys]
        matrix = np.array(vectors, dtype=float)
        return matrix / np.linalg.norm(matrix, axis=1, keepdims=True)  # required for 768 dims
    except Exception as error:
        print("Embedding error (using keyword search instead):", error)
        return None