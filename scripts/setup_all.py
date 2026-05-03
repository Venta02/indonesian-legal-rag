"""
Setup script - jalankan semua step setup dalam 1 command.

Usage:
    python scripts/setup_all.py

Steps:
    1. Verify environment
    2. Download dataset
    3. Build vector store
    4. Test pipeline

Total time: ~15-25 menit
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def print_step(num: int, total: int, title: str):
    """Print step header."""
    print("\n" + "=" * 60)
    print(f"📍 Step {num}/{total}: {title}")
    print("=" * 60)


def main():
    """Run full setup."""
    print("🚀 Indonesian Legal RAG - Full Setup")
    print("⏱️  Estimated time: 15-25 minutes")
    print("☕ Saat menunggu, cocok ditemani kopi")
    print()

    start_time = time.time()

    # Step 1: Verify environment
    print_step(1, 4, "Verify Environment")
    try:
        from src.config import print_config
        print_config()
    except Exception as e:
        print(f"❌ Config error: {e}")
        print("\n💡 Solution: Setup .env file first!")
        print("   1. cp .env.example .env")
        print("   2. Edit .env, masukkan GEMINI_API_KEY")
        return

    # Step 2: Download dataset
    print_step(2, 4, "Download Dataset")
    try:
        from src.download_dataset import main as download_main
        download_main()
    except Exception as e:
        print(f"❌ Download failed: {e}")
        return

    # Step 3: Build vector store
    print_step(3, 4, "Build Vector Store (paling lama)")
    print("⏰ Step ini akan butuh ~10-15 menit untuk 8K documents.")
    print("   Pertama kali juga akan download embedding model ~400 MB.")
    try:
        from src.vector_store import build_vector_store_from_dataset
        from src.config import DATA_DIR

        parquet_path = DATA_DIR / "indonesian_legal_qa.parquet"
        store = build_vector_store_from_dataset(str(parquet_path))
        print(f"✅ Vector store ready with {store.count()} documents")
    except Exception as e:
        print(f"❌ Vector store build failed: {e}")
        return

    # Step 4: Test pipeline
    print_step(4, 4, "Test RAG Pipeline")
    try:
        from src.rag_pipeline import LegalRAGPipeline

        pipeline = LegalRAGPipeline()
        result = pipeline.query(
            "Apa hak cuti tahunan pekerja menurut UU Ketenagakerjaan?"
        )

        print("\n💬 Sample Answer:")
        print("-" * 60)
        print(result['answer'][:500])
        print("-" * 60)

        print(f"\n📚 Sources: {len(result['sources'])} documents")
    except Exception as e:
        print(f"❌ Pipeline test failed: {e}")
        return

    # Summary
    elapsed = (time.time() - start_time) / 60
    print("\n" + "=" * 60)
    print(f"🎉 SETUP COMPLETE in {elapsed:.1f} minutes!")
    print("=" * 60)
    print("\n🚀 Next steps:")
    print("   streamlit run app/streamlit_app.py")
    print("\n   Then open: http://localhost:8501")


if __name__ == "__main__":
    main()
