"""
Vector store module - Pakai custom embedding function untuk avoid version incompat.
"""

from typing import List, Dict, Optional
from pathlib import Path

import chromadb
from chromadb.config import Settings
from chromadb import Documents, EmbeddingFunction, Embeddings
from sentence_transformers import SentenceTransformer
import pandas as pd
from tqdm import tqdm

from src.config import (
    CHROMA_DB_PATH,
    COLLECTION_NAME,
    TOP_K_RESULTS,
    EMBEDDING_MODEL,
)


class CustomEmbeddingFunction(EmbeddingFunction):
    """
    Custom embedding function yang explicitly return format yang ChromaDB expect.
    
    Ini fix bug version compat antara chromadb dan sentence-transformers.
    ChromaDB expect: List[List[float]] - list of embeddings, each is list of floats.
    """

    def __init__(self, model_name: str):
        print(f"🔄 Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        print(f"✅ Model loaded")

    def __call__(self, input: Documents) -> Embeddings:
        """
        Embed list of documents.
        
        Args:
            input: List of strings (documents/queries to embed)
            
        Returns:
            List of List[float] - one embedding per input
        """
        # Encode returns 2D numpy array: shape [n_inputs, embedding_dim]
        embeddings = self.model.encode(
            input,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        
        # Convert to List[List[float]] - format yang ChromaDB butuhkan
        # tolist() di numpy 2D array → list of lists ✓
        result = embeddings.tolist()
        
        # Safety check: ensure proper format
        if not isinstance(result, list):
            result = [result]
        
        return result


# Singleton
_EMBEDDING_FN = None


def get_embedding_function():
    global _EMBEDDING_FN
    if _EMBEDDING_FN is None:
        _EMBEDDING_FN = CustomEmbeddingFunction(EMBEDDING_MODEL)
    return _EMBEDDING_FN


class VectorStore:
    """ChromaDB wrapper dengan custom embedding function."""

    def __init__(
        self,
        db_path: str = CHROMA_DB_PATH,
        collection_name: str = COLLECTION_NAME,
    ):
        self.db_path = Path(db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name

        # Pakai custom embedding function
        self.embedding_function = get_embedding_function()

        # Initialize persistent client
        self.client = chromadb.PersistentClient(
            path=str(self.db_path),
            settings=Settings(anonymized_telemetry=False)
        )

        # Attach embedding function ke collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_function,
            metadata={"hnsw:space": "cosine"},
        )

        print(f"📂 Vector store initialized: {self.db_path}")
        print(f"📊 Existing documents: {self.collection.count()}")

    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict]] = None,
        ids: Optional[List[str]] = None,
        batch_size: int = 100
    ):
        """Add documents - embedding di-handle oleh custom function."""
        n_docs = len(documents)
        print(f"\n📝 Adding {n_docs} documents to vector store...")

        if ids is None:
            existing_count = self.collection.count()
            ids = [f"doc_{existing_count + i}" for i in range(n_docs)]

        if metadatas is None:
            metadatas = [{} for _ in range(n_docs)]

        for i in tqdm(range(0, n_docs, batch_size), desc="Embedding & indexing"):
            batch_docs = documents[i:i + batch_size]
            batch_metas = metadatas[i:i + batch_size]
            batch_ids = ids[i:i + batch_size]

            self.collection.add(
                documents=batch_docs,
                metadatas=batch_metas,
                ids=batch_ids,
            )

        print(f"✅ Total documents in store: {self.collection.count()}")

    def search(
        self,
        query: str,
        top_k: int = TOP_K_RESULTS,
        filter_metadata: Optional[Dict] = None
    ) -> Dict:
        """Search - pakai query_texts, embedding-nya auto via custom function."""
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k,
            where=filter_metadata,
        )

        return {
            'documents': results['documents'][0] if results['documents'] else [],
            'metadatas': results['metadatas'][0] if results['metadatas'] else [],
            'distances': results['distances'][0] if results['distances'] else [],
            'ids': results['ids'][0] if results['ids'] else [],
        }

    def count(self) -> int:
        return self.collection.count()

    def reset(self):
        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_function,
            metadata={"hnsw:space": "cosine"},
        )
        print(f"🗑️  Collection '{self.collection_name}' has been reset.")


def build_vector_store_from_dataset(
    parquet_path: str,
    reset: bool = False
) -> VectorStore:
    """Build vector store from dataset."""
    print("=" * 60)
    print("🏗️  Building Vector Store from Dataset")
    print("=" * 60)

    df = pd.read_parquet(parquet_path)
    print(f"📊 Loaded {len(df):,} rows")

    store = VectorStore()

    if reset:
        store.reset()

    if store.count() > 0 and not reset:
        print(f"⚠️  Vector store already contains {store.count()} documents.")
        return store

    documents = []
    metadatas = []
    ids = []

    for idx, row in df.iterrows():
        question = str(row.get('Question', ''))
        answer = str(row.get('Answer', ''))
        title = str(row.get('Title', ''))
        link = str(row.get('Link', ''))

        doc_text = f"{title}\n\nPertanyaan: {question}\n\nJawaban: {answer}"
        documents.append(doc_text)

        metadatas.append({
            'title': title,
            'link': link,
            'question': question[:500],
            'answer_preview': answer[:500],
        })

        ids.append(f"legal_qa_{idx}")

    store.add_documents(
        documents=documents,
        metadatas=metadatas,
        ids=ids,
        batch_size=64
    )

    print("\n✅ Vector store ready!")
    return store


if __name__ == "__main__":
    from src.config import DATA_DIR

    parquet_path = DATA_DIR / "indonesian_legal_qa.parquet"

    if not parquet_path.exists():
        print(f"❌ Dataset tidak ditemukan: {parquet_path}")
        print("   Jalankan: python -m src.download_dataset")
    else:
        store = build_vector_store_from_dataset(str(parquet_path))

        print("\n" + "=" * 60)
        print("🔍 Test Search")
        print("=" * 60)

        query = "Apa hak cuti tahunan pekerja?"
        results = store.search(query, top_k=3)

        print(f"\nQuery: {query}\n")
        for i, (doc, meta, dist) in enumerate(zip(
            results['documents'],
            results['metadatas'],
            results['distances']
        )):
            print(f"Result {i + 1} (distance: {dist:.4f}):")
            print(f"  Title: {meta.get('title', 'N/A')}")
            print(f"  Preview: {doc[:200]}...")
            print()
