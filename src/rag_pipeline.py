"""
RAG Pipeline - End-to-end orchestration.

Pipeline lengkap: query → retrieve → generate → response.
"""

from typing import Dict, List, Optional

from src.vector_store import VectorStore
from src.llm import get_generator
from src.config import TOP_K_RESULTS


class LegalRAGPipeline:
    """End-to-end RAG pipeline untuk Indonesian Legal Q&A."""

    def __init__(self, vector_store: Optional[VectorStore] = None):
        """
        Initialize pipeline.

        Args:
            vector_store: Existing VectorStore instance. Kalau None, akan dibuat baru.
        """
        print("🚀 Initializing RAG Pipeline...")
        self.vector_store = vector_store if vector_store else VectorStore()
        self.generator = get_generator()
        print("✅ Pipeline ready!")

    def query(
        self,
        question: str,
        top_k: int = TOP_K_RESULTS,
        temperature: float = 0.3,
        verbose: bool = False
    ) -> Dict:
        """
        Process query end-to-end.

        Args:
            question: Pertanyaan dari user.
            top_k: Jumlah documents yang di-retrieve.
            temperature: LLM sampling temperature.
            verbose: Tampilkan detail proses.

        Returns:
            Dict dengan keys:
                - answer: Jawaban dari LLM
                - sources: List of source documents
                - retrieved_docs: Raw retrieved documents
                - distances: Similarity distances
        """
        if verbose:
            print(f"\n❓ Question: {question}")

        # Step 1: Retrieve relevant documents
        if verbose:
            print(f"\n🔍 Retrieving top {top_k} documents...")

        retrieval_results = self.vector_store.search(
            query=question,
            top_k=top_k
        )

        if not retrieval_results['documents']:
            return {
                'answer': "Maaf, saya tidak menemukan dokumen yang relevan untuk menjawab pertanyaan Anda.",
                'sources': [],
                'retrieved_docs': [],
                'distances': [],
            }

        if verbose:
            print(f"✅ Retrieved {len(retrieval_results['documents'])} documents")
            for i, (doc, dist) in enumerate(zip(
                retrieval_results['documents'],
                retrieval_results['distances']
            )):
                print(f"\n  📄 Doc {i + 1} (distance: {dist:.4f}):")
                print(f"     {doc[:150]}...")

        # Step 2: Generate answer using LLM
        if verbose:
            print(f"\n🤖 Generating answer...")

        generation_result = self.generator.generate(
            question=question,
            retrieved_docs=retrieval_results['documents'],
            metadatas=retrieval_results['metadatas'],
            temperature=temperature,
        )

        # Combine results
        return {
            'answer': generation_result['answer'],
            'sources': generation_result['sources'],
            'retrieved_docs': retrieval_results['documents'],
            'distances': retrieval_results['distances'],
        }


def main():
    """Test pipeline dengan beberapa query contoh."""
    pipeline = LegalRAGPipeline()

    test_questions = [
        "Apa hak cuti tahunan pekerja menurut UU Ketenagakerjaan?",
        "Bagaimana prosedur pemutusan hubungan kerja yang sah?",
        "Apa itu buyback saham dan kapan boleh dilakukan?",
    ]

    print("\n" + "=" * 60)
    print("🧪 Testing RAG Pipeline")
    print("=" * 60)

    for i, question in enumerate(test_questions, 1):
        print(f"\n{'=' * 60}")
        print(f"Test {i}/{len(test_questions)}")
        print(f"{'=' * 60}")

        result = pipeline.query(question, verbose=True)

        print(f"\n💬 Answer:")
        print("-" * 60)
        print(result['answer'])
        print("-" * 60)

        print(f"\n📚 Sources ({len(result['sources'])}):")
        for j, source in enumerate(result['sources'], 1):
            print(f"  {j}. {source['title']}")
            if source['link']:
                print(f"     {source['link']}")


if __name__ == "__main__":
    main()
