"""
Quick test script untuk verify semua module berjalan.

Usage:
    python -m tests.test_setup
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_imports():
    """Test semua imports berhasil."""
    print("🧪 Test 1: Imports")
    try:
        import google.generativeai
        import langchain
        import sentence_transformers
        import chromadb
        import streamlit
        import datasets
        from dotenv import load_dotenv
        print("✅ All imports OK\n")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}\n")
        return False


def test_config():
    """Test config dapat di-load."""
    print("🧪 Test 2: Configuration")
    try:
        from src.config import (
            GEMINI_API_KEY,
            GEMINI_MODEL,
            EMBEDDING_MODEL,
            DATA_DIR,
            CHROMA_DB_PATH,
        )
        assert GEMINI_API_KEY, "GEMINI_API_KEY not loaded"
        print(f"✅ API key loaded: {GEMINI_API_KEY[:10]}...")
        print(f"✅ LLM model: {GEMINI_MODEL}")
        print(f"✅ Embedding model: {EMBEDDING_MODEL}")
        print(f"✅ Data dir: {DATA_DIR}\n")
        return True
    except Exception as e:
        print(f"❌ Config failed: {e}\n")
        print("   Did you setup .env file? See QUICKSTART.md\n")
        return False


def test_gemini_api():
    """Test Gemini API connection."""
    print("🧪 Test 3: Gemini API")
    try:
        import google.generativeai as genai
        from src.config import GEMINI_API_KEY, GEMINI_MODEL

        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)

        response = model.generate_content("Halo! Balas dengan satu kata: SUKSES")
        print(f"✅ Response: {response.text.strip()[:100]}")
        print("✅ Gemini API working!\n")
        return True
    except Exception as e:
        print(f"❌ Gemini API failed: {e}\n")
        return False


def test_embedding():
    """Test embedding model."""
    print("🧪 Test 4: Embedding Model")
    print("   (First time will download ~400 MB, please wait...)")
    try:
        from src.embeddings import get_embedding_model

        embedder = get_embedding_model()
        embedding = embedder.encode("Apa hak pekerja?")
        print(f"✅ Embedding shape: {embedding.shape}")
        print("✅ Embedding model working!\n")
        return True
    except Exception as e:
        print(f"❌ Embedding failed: {e}\n")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("🧪 Legal RAG Assistant - Setup Tests")
    print("=" * 60)
    print()

    results = []

    results.append(("Imports", test_imports()))
    results.append(("Config", test_config()))

    if results[1][1]:  # Only test API kalau config OK
        results.append(("Gemini API", test_gemini_api()))
        results.append(("Embedding", test_embedding()))

    # Summary
    print("=" * 60)
    print("📊 Test Summary")
    print("=" * 60)

    passed = sum(1 for _, success in results if success)
    total = len(results)

    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}  {name}")

    print(f"\n{passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed! You can now:")
        print("   1. python -m src.download_dataset")
        print("   2. python -m src.vector_store")
        print("   3. streamlit run app/streamlit_app.py")
    else:
        print("\n⚠️  Some tests failed. Check error messages above.")
        print("   See QUICKSTART.md for troubleshooting.")


if __name__ == "__main__":
    main()
