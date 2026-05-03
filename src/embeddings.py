"""
Embeddings module - Generate vector embeddings dari teks.

Pakai sentence-transformers dengan model multilingual yang support Bahasa Indonesia.
"""

from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer

from src.config import EMBEDDING_MODEL


class EmbeddingModel:
    """Wrapper untuk sentence transformer embedding model."""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        """
        Initialize embedding model.

        Args:
            model_name: Nama model dari sentence-transformers.
                       Default: paraphrase-multilingual-MiniLM-L12-v2 (support Indonesian).
        """
        print(f"🔄 Loading embedding model: {model_name}")
        print("   (Pertama kali butuh download ~400 MB, sabar ya...)")
        self.model = SentenceTransformer(model_name)
        self.model_name = model_name
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        print(f"✅ Model loaded! Embedding dimension: {self.embedding_dim}")

    def encode(
        self,
        texts: Union[str, List[str]],
        batch_size: int = 32,
        show_progress: bool = True
    ) -> np.ndarray:
        """
        Encode text menjadi embedding vectors.

        Args:
            texts: String tunggal atau list of strings.
            batch_size: Jumlah text per batch (untuk speed).
            show_progress: Tampilkan progress bar.

        Returns:
            numpy array of embeddings (shape: [n_texts, embedding_dim]).
        """
        # Convert single string ke list
        if isinstance(texts, str):
            texts = [texts]

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True,
        )
        return embeddings

    def encode_query(self, query: str) -> np.ndarray:
        """
        Encode query tunggal (untuk semantic search).
        
        Returns:
            1D numpy array (shape: [embedding_dim])
        """
        # Pakai encode() langsung dan extract single embedding
        # Ini guarantee output 1D
        embedding = self.model.encode(
            query,  # Single string, bukan list
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        # Ensure 1D
        if embedding.ndim > 1:
            embedding = embedding.squeeze()
        return embedding


# Singleton instance (lazy loading)
_embedding_model = None


def get_embedding_model() -> EmbeddingModel:
    """Get singleton embedding model instance."""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = EmbeddingModel()
    return _embedding_model


if __name__ == "__main__":
    # Test embedding
    embedder = get_embedding_model()

    # Test encode list
    test_texts = [
        "Apa hak pekerja dalam UU Ketenagakerjaan?",
        "Bagaimana prosedur pemutusan hubungan kerja?",
    ]
    embeddings = embedder.encode(test_texts)
    print(f"\n📊 List encoding:")
    print(f"Shape: {embeddings.shape} (should be [2, 384])")

    # Test encode query (single)
    query_emb = embedder.encode_query("Berapa cuti tahunan?")
    print(f"\n📊 Query encoding:")
    print(f"Shape: {query_emb.shape} (should be [384])")
    print(f"Ndim: {query_emb.ndim} (should be 1)")
