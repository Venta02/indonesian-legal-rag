"""
Indonesian Legal RAG Assistant - Streamlit Web App

Run:
    streamlit run app/streamlit_app.py
"""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
from src.rag_pipeline import LegalRAGPipeline


# ============================================
# Page Config
# ============================================
st.set_page_config(
    page_title="⚖️ Indonesian Legal Assistant",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================
# Custom CSS
# ============================================
st.markdown("""
<style>
    .stApp {
        max-width: 1200px;
        margin: 0 auto;
    }
    .source-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .disclaimer {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ============================================
# Initialize Pipeline (cached)
# ============================================
@st.cache_resource
def load_pipeline():
    """Load RAG pipeline (cached singleton)."""
    return LegalRAGPipeline()


# ============================================
# Sidebar
# ============================================
with st.sidebar:
    st.title("⚙️ Configuration")

    st.markdown("### 🔧 RAG Settings")
    top_k = st.slider(
        "Top K Documents",
        min_value=1,
        max_value=10,
        value=5,
        help="Jumlah dokumen relevan yang di-retrieve"
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.3,
        step=0.1,
        help="0 = deterministic, 1 = creative"
    )

    show_sources = st.checkbox("Show sources", value=True)
    show_retrieved = st.checkbox("Show retrieved documents", value=False)

    st.markdown("---")

    st.markdown("### 📊 About")
    st.markdown("""
    **Indonesian Legal RAG Assistant**

    AI-powered legal Q&A untuk hukum Indonesia.

    🔧 Tech stack:
    - 🤖 Google Gemini 2.0 Flash
    - 🔍 ChromaDB (vector search)
    - 🌐 Streamlit (UI)
    - 📚 8K+ Indonesian legal Q&A pairs

    📂 [GitHub](https://github.com/your-username/legal-rag-assistant)
    """)


# ============================================
# Main Content
# ============================================
st.title("⚖️ Indonesian Legal RAG Assistant")
st.markdown("**AI-powered legal information assistant untuk hukum Indonesia**")

# Disclaimer
st.markdown("""
<div class="disclaimer">
⚠️ <strong>Disclaimer:</strong> Asisten ini memberikan informasi hukum umum berdasarkan dokumen
yang tersedia. Ini <strong>BUKAN</strong> nasihat hukum profesional. Untuk kasus spesifik,
selalu konsultasikan dengan pengacara berlisensi.
</div>
""", unsafe_allow_html=True)


# ============================================
# Initialize session state
# ============================================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pipeline" not in st.session_state:
    with st.spinner("🚀 Loading RAG pipeline... (mungkin butuh 30 detik pertama kali)"):
        try:
            st.session_state.pipeline = load_pipeline()
            st.success("✅ System ready!")
        except Exception as e:
            st.error(f"❌ Error loading pipeline: {e}")
            st.info("""
            **Troubleshooting:**
            1. Pastikan `.env` file sudah ada dengan `GEMINI_API_KEY`
            2. Pastikan vector store sudah di-build (jalankan `python src/vector_store.py`)
            3. Pastikan dataset sudah di-download (jalankan `python src/download_dataset.py`)
            """)
            st.stop()


# ============================================
# Sample Questions
# ============================================
st.markdown("### 💡 Contoh pertanyaan:")
col1, col2, col3 = st.columns(3)

sample_questions = [
    "Apa hak cuti tahunan pekerja?",
    "Bagaimana prosedur PHK yang sah?",
    "Apa syarat sahnya perceraian?",
]

for col, question in zip([col1, col2, col3], sample_questions):
    if col.button(question, use_container_width=True):
        st.session_state.pending_question = question


# ============================================
# Chat History
# ============================================
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Show sources kalau ada
        if message.get("sources") and show_sources:
            with st.expander(f"📚 Sources ({len(message['sources'])})"):
                for i, source in enumerate(message["sources"], 1):
                    st.markdown(f"""
                    <div class="source-card">
                    <strong>{i}. {source['title']}</strong><br/>
                    <a href="{source['link']}" target="_blank">{source['link']}</a>
                    </div>
                    """, unsafe_allow_html=True)


# ============================================
# Chat Input
# ============================================
user_input = None

# Check for pending question dari sample button
if "pending_question" in st.session_state:
    user_input = st.session_state.pending_question
    del st.session_state.pending_question

# Or from chat input
chat_input = st.chat_input("Tanyakan tentang hukum Indonesia...")
if chat_input:
    user_input = chat_input

# Process input
if user_input:
    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("🔍 Mencari dokumen relevan dan menggenerate jawaban..."):
            try:
                result = st.session_state.pipeline.query(
                    question=user_input,
                    top_k=top_k,
                    temperature=temperature,
                )

                # Display answer
                st.markdown(result["answer"])

                # Save to history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result["sources"],
                })

                # Show sources
                if show_sources and result["sources"]:
                    with st.expander(f"📚 Sources ({len(result['sources'])})"):
                        for i, source in enumerate(result["sources"], 1):
                            st.markdown(f"""
                            <div class="source-card">
                            <strong>{i}. {source['title']}</strong><br/>
                            <a href="{source['link']}" target="_blank">{source['link']}</a>
                            </div>
                            """, unsafe_allow_html=True)

                # Show retrieved docs (debugging)
                if show_retrieved and result["retrieved_docs"]:
                    with st.expander("🔍 Retrieved Documents (debug)"):
                        for i, (doc, dist) in enumerate(zip(
                            result["retrieved_docs"],
                            result["distances"]
                        )):
                            st.markdown(f"**Doc {i + 1}** (distance: {dist:.4f})")
                            st.text(doc[:500] + "...")
                            st.markdown("---")

            except Exception as e:
                st.error(f"❌ Error: {e}")


# ============================================
# Footer
# ============================================
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "Built with ❤️ using Gemini, ChromaDB, and Streamlit"
    "</div>",
    unsafe_allow_html=True
)
