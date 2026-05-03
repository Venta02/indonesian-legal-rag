# 🚀 Deployment Guide — Hugging Face Spaces

Panduan deploy aplikasi ke Hugging Face Spaces (gratis, public link).

## 📋 Prerequisites

- ✅ Akun Hugging Face (gratis)
- ✅ Aplikasi sudah jalan local
- ✅ Vector database sudah ter-build

## ⚠️ Important Considerations

**Hugging Face Spaces Free Tier:**
- 16 GB RAM
- 2 CPU cores
- 50 GB persistent storage
- No GPU (kecuali pakai paid)

**Limitations untuk project ini:**
- ChromaDB dengan 8K documents akan butuh ~300 MB storage (OK)
- Embedding model 400 MB (OK)
- Gemini API call dari cloud (OK, tapi pakai quota Anda)

## 🎯 Step-by-Step Deployment

### Step 1: Buat Space Baru

1. Buka https://huggingface.co/new-space
2. Isi form:
   - **Space name:** `indonesian-legal-rag` (atau sesuai keinginan)
   - **License:** MIT
   - **SDK:** **Streamlit** ✓
   - **Hardware:** CPU basic (free)
   - **Visibility:** Public

3. Klik **"Create Space"**

### Step 2: Setup Secrets (API Keys)

⚠️ **JANGAN PERNAH commit `.env` ke Spaces repo!**

1. Di halaman Space Anda, klik **"Settings"** (di sebelah kanan atas)
2. Scroll ke **"Repository secrets"**
3. Klik **"New secret"**
4. Tambahkan:
   - Name: `GEMINI_API_KEY`
   - Value: API key Anda (`AIzaSy...`)
5. Klik **"Add"**

### Step 3: Modify Code untuk Deployment

**Buat file `app.py`** di root (HF Spaces standard entry point):

```python
# app.py (di root folder)
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

# Import dan run streamlit app
exec(open('app/streamlit_app.py').read())
```

ATAU rename `app/streamlit_app.py` menjadi `app.py` di root.

### Step 4: Buat `requirements.txt` Khusus Spaces

Pakai requirements yang sama, tapi pastikan kompatibel:

```txt
streamlit>=1.30.0
google-generativeai>=0.5.0
sentence-transformers>=2.5.0
chromadb>=0.4.22
datasets>=2.16.0
python-dotenv>=1.0.0
pandas>=2.0.0
numpy>=1.24.0
tqdm>=4.66.0
```

### Step 5: Buat `README.md` Khusus Spaces

Spaces butuh README.md dengan YAML frontmatter:

```markdown
---
title: Indonesian Legal RAG Assistant
emoji: ⚖️
colorFrom: blue
colorTo: purple
sdk: streamlit
sdk_version: 1.30.0
app_file: app.py
pinned: false
license: mit
---

# Indonesian Legal RAG Assistant

(your existing README content here)
```

### Step 6: Strategy untuk Vector Database

**Pilihan A: Pre-build & upload chroma_db/ ke Spaces**

Pros: Instant boot, no download saat startup
Cons: Storage besar (~300 MB)

```bash
# Upload chroma_db/ folder ke Spaces (lewat git lfs)
git lfs install
git lfs track "chroma_db/**"
git add .gitattributes chroma_db/
git commit -m "Add vector database"
git push
```

**Pilihan B: Build on first run** (Recommended)

Pros: Repo lebih kecil
Cons: First user akan tunggu ~10 menit

Tambahkan code di awal `app.py`:

```python
import os
from pathlib import Path

# Build vector store kalau belum ada
chroma_path = Path("chroma_db")
if not chroma_path.exists() or not any(chroma_path.iterdir()):
    st.info("🏗️ First-time setup: building vector database... (~10 menit)")
    from src.download_dataset import download_dataset, save_full_dataset
    from src.vector_store import build_vector_store_from_dataset
    
    # Download dataset
    dataset = download_dataset()
    parquet_path = Path("data/indonesian_legal_qa.parquet")
    save_full_dataset(dataset, parquet_path)
    
    # Build vector store
    build_vector_store_from_dataset(str(parquet_path))
    st.success("✅ Setup complete! Reloading...")
    st.rerun()
```

### Step 7: Push ke Hugging Face

**Clone Spaces repo:**

```bash
git clone https://huggingface.co/spaces/YOUR_USERNAME/indonesian-legal-rag
cd indonesian-legal-rag
```

**Copy project files:**

```bash
# Copy semua kecuali yang di .gitignore
cp -r ../legal-rag-assistant/src .
cp -r ../legal-rag-assistant/app .
cp ../legal-rag-assistant/requirements.txt .
cp ../legal-rag-assistant/.gitignore .
# DON'T copy: .env, chroma_db (kalau pilih opsi B), data/
```

**Buat README.md dengan YAML frontmatter** (lihat Step 5).

**Buat app.py entry point** (lihat Step 3).

**Push:**

```bash
git add .
git commit -m "Initial deployment"
git push
```

### Step 8: Monitor Deployment

1. Buka halaman Space Anda di https://huggingface.co/spaces/YOUR_USERNAME/indonesian-legal-rag
2. Tab **"App"** akan show logs deployment
3. Tunggu sampai status: **"Running"** ✅
4. App siap digunakan!

## 🐛 Common Issues

### Build timeout

**Solusi:** Tingkatkan timeout di Space settings, atau pakai opsi B (build on first run).

### Out of memory

**Solusi:** 
- Reduce dataset size (filter top 1000 most-relevant docs dulu)
- Pakai smaller embedding model: `all-MiniLM-L6-v2` (English only, 80 MB)
- Upgrade hardware ke CPU upgrade ($0.03/hour)

### "Failed to load module"

**Solusi:** Pastikan struktur folder dan import paths sesuai dengan layout di Spaces.

### API quota exceeded di public demo

**Solusi:**
- Add rate limiting di app
- Pakai Spaces secret rotation
- Switch ke OpenRouter untuk alternative

## 📊 Best Practices

1. **Gunakan caching agresif:**
   ```python
   @st.cache_resource
   def load_pipeline():
       return LegalRAGPipeline()
   ```

2. **Tambahkan loading states:**
   ```python
   with st.spinner("Loading..."):
       pipeline = load_pipeline()
   ```

3. **Limit retrieved docs untuk speed:**
   ```python
   top_k = 3  # Bukan 10, untuk demo lebih cepat
   ```

4. **Add demo limits:**
   ```python
   if len(st.session_state.messages) > 20:
       st.warning("Demo limit reached. Refresh untuk reset.")
       st.stop()
   ```

5. **Show project info:**
   - Link GitHub di sidebar
   - "Built by [Your Name]" di footer
   - Disclaimer untuk legal use case

## 🎯 Setelah Deployment

✅ Update GitHub README dengan link ke HF Spaces  
✅ Update LinkedIn profile dengan project link  
✅ Tweet/post tentang project (untuk visibility)  
✅ Submit ke Hugging Face leaderboard kalau cocok  
✅ Add monitoring (Posthog gratis untuk traffic analytics)

## 💰 Cost Estimation

**Free tier setup:**
- HF Spaces hosting: $0 (CPU basic)
- Gemini API: $0 (free tier)
- Storage: $0 (50 GB included)
- **Total: $0/month** ✨

**If growing:**
- HF Spaces CPU upgrade: $0.03/hour ($21/month)
- Gemini paid: $0.10 per 1M input tokens
- For ~10K queries/month: ~$5

## 📝 Template Files

Saya sudah include template untuk deployment di project. Tinggal modify sesuai kebutuhan.

---

## 🆘 Need Help?

- HF Spaces docs: https://huggingface.co/docs/hub/spaces
- Streamlit docs: https://docs.streamlit.io/
- Issue di GitHub: [your-username/legal-rag-assistant](https://github.com/your-username/legal-rag-assistant/issues)
