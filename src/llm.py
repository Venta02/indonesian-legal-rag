"""
LLM module - Generate jawaban menggunakan Google Gemini API.
"""

from typing import List, Dict, Optional
import google.generativeai as genai

from src.config import GEMINI_API_KEY, GEMINI_MODEL


# Configure Gemini once
genai.configure(api_key=GEMINI_API_KEY)


# Prompt template untuk RAG
RAG_PROMPT_TEMPLATE = """Anda adalah asisten hukum AI Indonesia yang membantu menjawab pertanyaan tentang hukum Indonesia.

Tugas Anda:
1. Jawab pertanyaan user berdasarkan konteks hukum yang diberikan di bawah.
2. Berikan jawaban yang jelas, ringkas, dan mudah dipahami.
3. Jika konteks tidak cukup untuk menjawab, katakan dengan jujur.
4. Sebutkan sumber/referensi yang digunakan dari konteks.
5. Gunakan Bahasa Indonesia yang formal namun mudah dipahami.

⚠️ DISCLAIMER: Selalu ingatkan user bahwa jawaban ini adalah informasi umum, bukan nasihat hukum profesional.

KONTEKS HUKUM:
{context}

PERTANYAAN USER:
{question}

JAWABAN ANDA:"""


class LegalRAGGenerator:
    """Generator untuk RAG legal assistant."""

    def __init__(self, model_name: str = GEMINI_MODEL):
        """
        Initialize Gemini model.

        Args:
            model_name: Nama Gemini model. Default: gemini-2.0-flash
        """
        self.model_name = model_name
        self.model = genai.GenerativeModel(model_name)
        print(f"🤖 Initialized LLM: {model_name}")

    def format_context(self, retrieved_docs: List[str], metadatas: List[Dict]) -> str:
        """
        Format retrieved documents menjadi context string.

        Args:
            retrieved_docs: List of retrieved document texts.
            metadatas: List of metadata dicts (untuk citation).

        Returns:
            Formatted context string.
        """
        if not retrieved_docs:
            return "Tidak ada konteks yang ditemukan."

        context_parts = []
        for i, (doc, meta) in enumerate(zip(retrieved_docs, metadatas)):
            title = meta.get('title', f'Dokumen {i + 1}')
            link = meta.get('link', '')

            part = f"--- Sumber {i + 1}: {title} ---\n"
            if link:
                part += f"URL: {link}\n"
            part += f"\n{doc}\n"
            context_parts.append(part)

        return "\n".join(context_parts)

    def generate(
        self,
        question: str,
        retrieved_docs: List[str],
        metadatas: List[Dict],
        temperature: float = 0.3,
    ) -> Dict:
        """
        Generate jawaban berdasarkan retrieved context.

        Args:
            question: Pertanyaan user.
            retrieved_docs: Documents yang di-retrieve dari vector store.
            metadatas: Metadata untuk citation.
            temperature: Sampling temperature (0.0 = deterministic, 1.0 = creative).

        Returns:
            Dict dengan keys: 'answer', 'sources', 'prompt'
        """
        # Format context
        context = self.format_context(retrieved_docs, metadatas)

        # Build prompt
        prompt = RAG_PROMPT_TEMPLATE.format(
            context=context,
            question=question
        )

        # Generate response
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=2048,
                )
            )
            answer = response.text
        except Exception as e:
            answer = f"❌ Error generating response: {str(e)}"

        # Extract sources for citation
        sources = []
        for meta in metadatas:
            sources.append({
                'title': meta.get('title', 'Unknown'),
                'link': meta.get('link', ''),
            })

        return {
            'answer': answer,
            'sources': sources,
            'prompt': prompt,  # Untuk debugging
        }

    def generate_simple(self, prompt: str, temperature: float = 0.3) -> str:
        """Simple text generation tanpa RAG (untuk testing)."""
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=2048,
                )
            )
            return response.text
        except Exception as e:
            return f"❌ Error: {str(e)}"


# Singleton instance
_generator = None


def get_generator() -> LegalRAGGenerator:
    """Get singleton generator instance."""
    global _generator
    if _generator is None:
        _generator = LegalRAGGenerator()
    return _generator


if __name__ == "__main__":
    # Test simple generation
    gen = get_generator()
    print("\n🧪 Testing simple generation...")
    response = gen.generate_simple(
        "Halo! Sebutkan 3 fakta menarik tentang hukum di Indonesia."
    )
    print(f"\nResponse:\n{response}")
