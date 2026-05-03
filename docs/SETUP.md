# 💻 Setup Guide

Panduan setup environment untuk Indonesian Legal RAG Assistant.

## System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 4 GB | 8 GB |
| Storage | 5 GB free | 10 GB free |
| OS | Windows 10+, macOS 10.14+, Ubuntu 20.04+ | Latest |
| Python | 3.10+ | 3.11 |
| Internet | Required | Stable broadband |

⚡ **Note:** Project ini **tidak memerlukan GPU** — semua LLM call via Google Gemini API (cloud).

## Prerequisites

### 1. Python Installation

**Cek apakah Python sudah ada:**

```bash
python --version
# atau
python3 --version
```

Pastikan output: `Python 3.10.x` atau lebih baru.

**Kalau belum ada:**
- **Windows:** Download dari https://www.python.org/downloads/
- **Mac:** `brew install python@3.11`
- **Linux:** `sudo apt install python3.11`

### 2. Virtual Environment (Recommended)

**Pakai Conda** (kalau sudah pakai Anaconda):

```bash
conda create -n legal-rag python=3.11
conda activate legal-rag
```

**Atau pakai venv:**

```bash
python -m venv venv

# Activate
source venv/bin/activate    # Linux/Mac
venv\Scripts\activate       # Windows
```

## Installation Steps

### Step 1: Clone Repository

```bash
git clone https://github.com/your-username/legal-rag-assistant.git
cd legal-rag-assistant
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

**Estimated install time:** 5-10 menit (tergantung internet)

**What gets installed:**
- `google-generativeai` — Gemini API client
- `langchain` + extensions — RAG framework
- `sentence-transformers` — Embeddings (~400 MB)
- `chromadb` — Vector database
- `streamlit` — Web UI
- `datasets` — HuggingFace datasets

### Step 3: Get API Keys

#### Google Gemini API (Required)

1. Buka https://aistudio.google.com/app/apikey
2. Sign in dengan Google account
3. Klik **"Create API key"** → **"Create API key in new project"**
4. Copy API key (format: `AIzaSy...`)

⚠️ **JANGAN share atau commit API key!**

#### Hugging Face Token (Optional)

Hanya diperlukan kalau:
- Dataset butuh authentication
- Mau push ke HF Spaces

1. Sign up di https://huggingface.co/join
2. Verify email
3. Generate token: https://huggingface.co/settings/tokens
4. Type: **Read**
5. Copy token

### Step 4: Configure Environment

```bash
# Copy template
cp .env.example .env  # Linux/Mac
copy .env.example .env  # Windows
```

Edit `.env` dengan editor (notepad, nano, VS Code):

```env
GEMINI_API_KEY=AIzaSyC_your_actual_key_here
HF_TOKEN=hf_your_token_here  # Optional
```

### Step 5: Verify Setup

Run test:

```bash
python -m src.config
```

Expected output:
```
==================================================
⚖️  Indonesian Legal RAG Assistant - Config
==================================================
📁 Project root: /path/to/legal-rag-assistant
📁 Data dir: /path/to/legal-rag-assistant/data
📁 ChromaDB dir: /path/to/legal-rag-assistant/chroma_db
🤖 LLM Model: gemini-2.0-flash
🔤 Embedding Model: paraphrase-multilingual-MiniLM-L12-v2
📊 Top K Results: 5
🔑 API Key: ✅ Loaded
==================================================
```

## Initial Data Setup

### 1. Download Dataset (3 menit)

```bash
python -m src.download_dataset
```

**Output:**
- `data/indonesian_legal_qa.parquet` (~35 MB)
- `data/sample_data.json` (sample 50 rows)

### 2. Build Vector Store (10-15 menit) ⏰

```bash
python -m src.vector_store
```

⚠️ **Step ini paling lama** — embed 8K documents pertama kali. Pertama kali juga akan download embedding model (~400 MB).

**Tip:** Jalankan saat istirahat, makan, atau nonton video. Tidak perlu pegang laptop.

### 3. Verify Pipeline

```bash
python -m src.rag_pipeline
```

Akan run 3 sample queries dan tampilkan hasil.

## Running the Application

### Option A: Streamlit Web App

```bash
streamlit run app/streamlit_app.py
```

Browser otomatis buka di: http://localhost:8501

### Option B: Python Script

```python
from src.rag_pipeline import LegalRAGPipeline

pipeline = LegalRAGPipeline()
result = pipeline.query("Apa hak cuti pekerja?")
print(result['answer'])
```

### Option C: Jupyter Notebook

```bash
jupyter notebook notebooks/02_test_rag_pipeline.ipynb
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'src'"

**Cause:** Running dari subfolder

**Fix:** Run dari root project, atau pakai module syntax:
```bash
# ✅ Correct (from project root)
python -m src.download_dataset

# ❌ Wrong (file path)
python src/download_dataset.py
```

### Issue: "GEMINI_API_KEY tidak ditemukan"

**Cause:** `.env` file tidak ada atau salah lokasi

**Fix:**
1. Pastikan `.env` ada di **root folder** (bukan di `src/`)
2. Cek isi `.env`:
   ```bash
   cat .env  # Linux/Mac
   type .env  # Windows
   ```
3. Format harus: `GEMINI_API_KEY=AIzaSy...` (no spaces, no quotes)

### Issue: Slow embedding

**Symptom:** Embedding 8K docs butuh > 30 menit

**Causes & Fixes:**
- **Slow internet** saat first download — normal, sabar
- **Old hardware** — pakai smaller batch size:
  ```python
  store.add_documents(documents, batch_size=32)  # default 100
  ```
- **No SIMD support** — install optimized version:
  ```bash
  pip install -U sentence-transformers
  ```

### Issue: ChromaDB error

**Symptom:** `chromadb.errors.InvalidArgumentError`

**Fix:** Reset vector store:
```bash
# Delete folder
rm -rf chroma_db/  # Linux/Mac
rmdir /s chroma_db  # Windows

# Rebuild
python -m src.vector_store
```

### Issue: Out of memory saat embedding

**Symptom:** Process killed, atau MemoryError

**Fix:** Reduce batch size:
```python
# Edit src/vector_store.py, function build_vector_store_from_dataset
store.add_documents(documents, metadatas, ids, batch_size=16)  # smaller batch
```

### Issue: Streamlit port already in use

**Fix:** Pakai port lain:
```bash
streamlit run app/streamlit_app.py --server.port 8502
```

## Performance Tips

1. **Pre-load embedding model:**
   - First run: ~30 detik untuk load model
   - Cached after first run

2. **Persistent vector store:**
   - Build sekali, pakai berulang
   - Backup `chroma_db/` folder kalau mau migrate

3. **Cache LLM responses:**
   - Streamlit `@st.cache_resource` untuk pipeline
   - Bisa add Redis untuk production caching

4. **Monitor API usage:**
   - Free tier Gemini: 1,500 req/day
   - Cek di: https://aistudio.google.com/

## Next Steps

Setelah setup selesai, lihat:

1. 📖 [QUICKSTART.md](../QUICKSTART.md) — Quick reference commands
2. 🚀 [DEPLOYMENT.md](DEPLOYMENT.md) — Deploy ke HF Spaces
3. 📓 `notebooks/01_explore_dataset.ipynb` — Explore data
4. 🧪 `notebooks/02_test_rag_pipeline.ipynb` — Test pipeline

## Need Help?

- 📚 [Main README](../README.md)
- 🐛 [Open an issue](https://github.com/your-username/legal-rag-assistant/issues)
