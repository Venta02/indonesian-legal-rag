"""
Configuration file for Indonesian Legal RAG Assistant.
Loads environment variables and provides centralized config.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# ============================================
# Paths
# ============================================
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CHROMA_DB_DIR = PROJECT_ROOT / "chroma_db"
DOCS_DIR = PROJECT_ROOT / "docs"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
CHROMA_DB_DIR.mkdir(exist_ok=True)

# ============================================
# API Keys
# ============================================
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
HF_TOKEN = os.getenv("HF_TOKEN")

if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
    raise ValueError(
        "❌ GEMINI_API_KEY tidak ditemukan!\n"
        "Silakan setup .env file:\n"
        "1. Copy .env.example menjadi .env\n"
        "2. Isi GEMINI_API_KEY dengan API key dari https://aistudio.google.com/app/apikey"
    )

# ============================================
# Model Configuration
# ============================================
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")

# ============================================
# Vector Database
# ============================================
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", str(CHROMA_DB_DIR))
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "indonesian_legal_qa")

# ============================================
# RAG Configuration
# ============================================
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", "5"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "512"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))

# ============================================
# Dataset
# ============================================
DATASET_NAME = "Azzindani/Indonesian_Legal_QA"

# ============================================
# Streamlit
# ============================================
STREAMLIT_PORT = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))


def print_config():
    """Print current configuration (without secrets)."""
    print("=" * 50)
    print("⚖️  Indonesian Legal RAG Assistant - Config")
    print("=" * 50)
    print(f"📁 Project root: {PROJECT_ROOT}")
    print(f"📁 Data dir: {DATA_DIR}")
    print(f"📁 ChromaDB dir: {CHROMA_DB_DIR}")
    print(f"🤖 LLM Model: {GEMINI_MODEL}")
    print(f"🔤 Embedding Model: {EMBEDDING_MODEL}")
    print(f"📊 Top K Results: {TOP_K_RESULTS}")
    print(f"🔑 API Key: {'✅ Loaded' if GEMINI_API_KEY else '❌ Missing'}")
    print("=" * 50)


if __name__ == "__main__":
    print_config()
