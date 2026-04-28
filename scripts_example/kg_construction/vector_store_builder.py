"""
vector_store_builder.py
-----------------------
Builds a FAISS vector store from text chunks using OpenAI embeddings.
Reads chunks.jsonl produced by build_graph.py Step 4.
"""

import os
import sys
import json
import time
import pickle
import logging
import numpy as np
from pathlib import Path
from typing import Optional

import yaml

SCRIPTS_DIR = Path("<PROJECT_ROOT>/scripts/kg_construction")
sys.path.insert(0, str(SCRIPTS_DIR))

logger = logging.getLogger(__name__)

CONFIG_PATH = SCRIPTS_DIR / "config.yaml"


def load_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_embedding_client(config: dict):
    """Configure openai v0.28 global settings for embeddings."""
    import openai
    emb_cfg = config["embedding"]
    openai.api_key = emb_cfg["api_key"]
    openai.api_base = emb_cfg.get("openai_base_url", "https://api.openai.com/v1")
    return openai


def embed_texts(client, texts: list[str], model: str = "text-embedding-3-small",
                batch_size: int = 20, max_retries: int = 3) -> list[list[float]]:
    """Embed a list of texts in batches with retry (openai v0.28 API)."""
    all_embeddings = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        for attempt in range(max_retries):
            try:
                response = client.Embedding.create(model=model, input=batch)
                batch_embeddings = [item["embedding"] for item in response["data"]]
                all_embeddings.extend(batch_embeddings)
                break
            except Exception as e:
                wait = 2 ** attempt
                logger.warning(f"Embedding batch {i//batch_size} attempt {attempt+1} failed: {e}. Retry in {wait}s")
                time.sleep(wait)
        else:
            logger.error(f"Embedding batch {i//batch_size} failed after {max_retries} attempts")
            # Fill with zeros for failed batch
            all_embeddings.extend([[0.0] * 1536] * len(batch))

        if (i // batch_size + 1) % 5 == 0:
            logger.info(f"  Embedded {len(all_embeddings)}/{len(texts)} texts")
        time.sleep(0.1)  # rate limit

    return all_embeddings


class FAISSVectorStore:
    """Simple FAISS-based vector store with metadata."""

    def __init__(self, dimension: int = 1536):
        self.dimension = dimension
        self.index = None
        self.chunks: list[dict] = []  # metadata for each vector

    def build(self, texts: list[str], metadatas: list[dict],
              embeddings: list[list[float]]):
        """Build the FAISS index from embeddings."""
        try:
            import faiss
        except ImportError:
            logger.warning("FAISS not available, using numpy-based fallback store")
            self._build_numpy(texts, metadatas, embeddings)
            return

        vectors = np.array(embeddings, dtype=np.float32)
        if len(vectors.shape) == 1:
            vectors = vectors.reshape(1, -1)

        self.index = faiss.IndexFlatIP(self.dimension)  # inner product (cosine if normalized)
        # Normalize for cosine similarity
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1
        vectors = vectors / norms
        self.index.add(vectors)
        self.chunks = [{"text": t, **m} for t, m in zip(texts, metadatas)]
        logger.info(f"FAISS index built: {self.index.ntotal} vectors")

    def _build_numpy(self, texts: list[str], metadatas: list[dict],
                      embeddings: list[list[float]]):
        """Fallback: store embeddings as numpy array for cosine search."""
        self.index = np.array(embeddings, dtype=np.float32)
        norms = np.linalg.norm(self.index, axis=1, keepdims=True)
        norms[norms == 0] = 1
        self.index = self.index / norms
        self.chunks = [{"text": t, **m} for t, m in zip(texts, metadatas)]
        logger.info(f"Numpy fallback vector store built: {len(self.chunks)} vectors")

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[dict]:
        """Search for top-k most similar chunks."""
        if self.index is None:
            return []

        query_vec = np.array(query_embedding, dtype=np.float32)
        norm = np.linalg.norm(query_vec)
        if norm > 0:
            query_vec = query_vec / norm

        try:
            import faiss
            if isinstance(self.index, faiss.Index):
                scores, indices = self.index.search(query_vec.reshape(1, -1), top_k)
                results = []
                for score, idx in zip(scores[0], indices[0]):
                    if idx >= 0 and idx < len(self.chunks):
                        chunk = dict(self.chunks[idx])
                        chunk["score"] = float(score)
                        results.append(chunk)
                return results
        except ImportError:
            pass

        # Numpy fallback
        if isinstance(self.index, np.ndarray):
            scores = self.index @ query_vec
            top_indices = np.argsort(scores)[::-1][:top_k]
            results = []
            for idx in top_indices:
                chunk = dict(self.chunks[idx])
                chunk["score"] = float(scores[idx])
                results.append(chunk)
            return results

        return []

    def save(self, output_dir: str) -> str:
        """Save vector store to disk."""
        os.makedirs(output_dir, exist_ok=True)
        store_path = os.path.join(output_dir, "vector_store.pkl")
        with open(store_path, "wb") as f:
            pickle.dump({"index": self.index, "chunks": self.chunks,
                         "dimension": self.dimension}, f)
        logger.info(f"Vector store saved: {store_path}")
        return store_path

    @classmethod
    def load(cls, store_path: str) -> "FAISSVectorStore":
        """Load vector store from disk."""
        with open(store_path, "rb") as f:
            data = pickle.load(f)
        vs = cls(dimension=data.get("dimension", 1536))
        vs.index = data["index"]
        vs.chunks = data["chunks"]
        logger.info(f"Vector store loaded: {len(vs.chunks)} chunks from {store_path}")
        return vs


def main():
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(levelname)s] %(message)s")

    config = load_config()
    base_dir = config["paths"]["base_dir"]
    kg_output_dir = os.path.join(base_dir, config["paths"]["kg_output"])
    vector_store_dir = os.path.join(kg_output_dir, "vector_store")
    chunks_path = os.path.join(kg_output_dir, "chunks.jsonl")

    if not os.path.exists(chunks_path):
        logger.error(f"chunks.jsonl not found at {chunks_path}. Run build_graph.py first.")
        return

    # Load chunks
    chunks = []
    with open(chunks_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                chunks.append(json.loads(line))
            except:
                pass
    logger.info(f"Loaded {len(chunks)} chunks from {chunks_path}")

    # Filter chunks with text
    valid_chunks = [c for c in chunks if c.get("text", "").strip()]
    logger.info(f"Valid chunks with text: {len(valid_chunks)}")

    # Limit to max 1000 for embedding to control costs
    MAX_EMBED = 1000
    if len(valid_chunks) > MAX_EMBED:
        logger.info(f"Limiting to {MAX_EMBED} chunks for embedding (total: {len(valid_chunks)})")
        valid_chunks = valid_chunks[:MAX_EMBED]

    texts = [c["text"] for c in valid_chunks]
    metadatas = [{
        "chunk_id": c.get("chunk_id", ""),
        "doc_id": c.get("doc_id", ""),
        "source_type": c.get("source_type", ""),
        "title": c.get("title", ""),
        "ontology_layer": c.get("ontology_layer", ""),
        "governance_phases": json.dumps(c.get("governance_phases", []), ensure_ascii=False),
    } for c in valid_chunks]

    # Get embeddings
    client = get_embedding_client(config)
    emb_model = config["embedding"]["model"]
    logger.info(f"Generating embeddings with {emb_model}...")
    embeddings = embed_texts(client, texts, model=emb_model)
    logger.info(f"Generated {len(embeddings)} embeddings")

    # Build and save vector store
    vs = FAISSVectorStore(dimension=len(embeddings[0]) if embeddings else 1536)
    vs.build(texts, metadatas, embeddings)
    store_path = vs.save(vector_store_dir)
    logger.info(f"Vector store saved to: {store_path}")

    return store_path


if __name__ == "__main__":
    main()
