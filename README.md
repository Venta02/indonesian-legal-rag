# Indonesian Legal RAG Assistant
# 印尼法律 RAG 助理

> AI-powered legal information assistant for Indonesian law, using Retrieval-Augmented Generation (RAG) with Google Gemini and ChromaDB.
>
> 基於 Google Gemini 與 ChromaDB 的檢索增強生成（RAG）技術，為印尼法律提供 AI 智能法律資訊助理。

[![Python](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-blue.svg)](https://ai.google.dev/)
[![LangChain](https://img.shields.io/badge/LangChain-Latest-green.svg)](https://www.langchain.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Demo / 演示

<!-- Add your demo screenshot or GIF here -->
<p align="center">
  <img src="docs/demo.gif" alt="Demo" width="800"/>
</p>

> **Live demo:** [Hugging Face Spaces](https://huggingface.co/spaces/) *(link will be available after deployment)*
>
> **線上演示：** [Hugging Face Spaces](https://huggingface.co/spaces/) *（部署後將提供連結）*

---

## Problem Statement / 問題陳述

Indonesia has thousands of regulations and laws scattered across various sources. Access to legal information is often difficult for the general public, SMEs, and young professionals. Lawyer consultations are expensive, while manual searches through legal documents are time-consuming and prone to misinterpretation.

印尼擁有數千條分散在各處的法規與法律。一般民眾、中小企業及年輕專業人士往往難以取得法律資訊。聘請律師諮詢費用昂貴，而手動搜尋法律文件不僅耗時，還容易產生誤解。

**This project** provides an AI assistant that can:

**本專案**提供的 AI 助理能夠：

- Answer legal questions in Indonesian / 以印尼語回答法律問題
- Retrieve information from over 8,000 credible legal Q&A documents / 從超過 8,000 份可信的法律問答文件中檢索資訊
- Provide citations to original sources for verification / 提供原始資料來源以供驗證
- Deliver answers in seconds / 在數秒內提供答案

## Features / 功能特色

- **Retrieval-Augmented Generation (RAG)** — combines semantic search with LLM / 結合語義搜尋與大型語言模型
- **Multilingual embeddings** — native support for Indonesian / 原生支援印尼語的多語言嵌入
- **Citation tracking** — every answer includes its source / 每個答案均附帶來源引用
- **Local vector database** — privacy-friendly, no data sent to external services / 本地向量資料庫，注重隱私
- **Free LLM API** — uses Google Gemini free tier / 使用 Google Gemini 免費方案
- **Modern UI** — Streamlit chat interface / 現代化的 Streamlit 聊天介面
- **Production-ready architecture** — modular, testable, deployable / 模組化、可測試、可部署的生產級架構

## Architecture / 系統架構

```
┌──────────────────────────────────────────────────────┐
│                      USER QUERY                      │
│           "Apa hak cuti tahunan pekerja?"            │
└─────────────────────┬────────────────────────────────┘
                      │
              ┌───────▼────────┐
              │   Embedding    │ ← sentence-transformers
              │     Model      │   (multilingual)
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │   ChromaDB     │ ← Vector similarity
              │  Vector Search │   (cosine distance)
              └───────┬────────┘
                      │
              Top-K Documents
                      │
              ┌───────▼────────┐
              │  Google Gemini │ ← LLM generation
              │   2.5 Flash    │   (with context)
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │   Streamlit    │ ← User interface
              │      UI        │
              └────────────────┘
```

## Tech Stack / 技術堆疊

| Component / 元件 | Technology / 技術 | Purpose / 用途 |
|------------------|-------------------|----------------|
| **LLM** | Google Gemini 2.5 Flash | Generate natural language answers / 生成自然語言答案 |
| **Embeddings** | sentence-transformers (multilingual) | Convert text to vectors / 將文字轉換為向量 |
| **Vector DB** | ChromaDB | Store and search embeddings / 儲存與搜尋嵌入向量 |
| **Framework** | LangChain | RAG orchestration / RAG 流程協調 |
| **UI** | Streamlit | Web interface / 網頁介面 |
| **Dataset** | Azzindani/Indonesian_Legal_QA | 8K+ legal Q&A pairs / 超過 8,000 組法律問答 |

## Dataset / 資料集

**[Azzindani/Indonesian_Legal_QA](https://huggingface.co/datasets/Azzindani/Indonesian_Legal_QA)**

- **Size / 資料量:** 8,078 Q&A pairs / 8,078 組問答對
- **License / 授權:** Apache 2.0
- **Format / 格式:** Parquet
- **Source / 來源:** hukumonline.com (legal expert curated / 法律專家精選)
- **Fields / 欄位:** Title, Link, Question, Answer / 標題、連結、問題、答案
- **Topics / 主題:** Employment, Corporate, Divorce, Tax, Property, etc. / 勞工、公司、離婚、稅務、不動產等

## Quick Start / 快速開始

### Prerequisites / 前置需求

- Python 3.10+
- 4 GB RAM minimum / 最少 4 GB 記憶體
- Google account (for Gemini API) / Google 帳號（用於 Gemini API）
- Hugging Face account (for dataset) / Hugging Face 帳號（用於資料集）

### Installation / 安裝步驟

**1. Clone repository / 複製儲存庫**

```bash
git clone https://github.com/your-username/indonesian-legal-rag.git
cd indonesian-legal-rag
```

**2. Setup environment / 設定環境**

```bash
# Use existing conda env / 使用現有 conda 環境
conda activate env

# Or create new / 或建立新環境
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

**3. Install dependencies / 安裝相依套件**

```bash
pip install -r requirements.txt
```

**4. Setup API key / 設定 API 金鑰**

Copy `.env.example` to `.env` / 將 `.env.example` 複製為 `.env`:

```bash
cp .env.example .env       # Linux/Mac
copy .env.example .env     # Windows
```

Edit `.env` and enter your API key / 編輯 `.env` 並輸入您的 API 金鑰:

```env
GEMINI_API_KEY=your_actual_api_key_here
```

> Get a free Gemini API key at: https://aistudio.google.com/app/apikey
>
> 請至上述網址免費取得 Gemini API 金鑰

**5. Download dataset / 下載資料集**

```bash
python -m src.download_dataset
```

Output: `data/indonesian_legal_qa.parquet` (~35 MB)

**6. Build vector store (one-time, ~10-15 minutes) / 建立向量資料庫（一次性，約 10-15 分鐘）**

```bash
python -m src.vector_store
```

Output: `chroma_db/` (~200 MB)

**7. Run Streamlit app / 執行 Streamlit 應用程式**

```bash
streamlit run app/streamlit_app.py
```

Open browser at: http://localhost:8501 / 在瀏覽器開啟上述網址

## Project Structure / 專案結構

```
indonesian-legal-rag/
├── app/
│   └── streamlit_app.py        # Web UI / 網頁介面
├── src/
│   ├── __init__.py
│   ├── config.py               # Centralized config / 集中設定
│   ├── download_dataset.py     # Dataset downloader / 資料集下載器
│   ├── embeddings.py           # Embedding model wrapper / 嵌入模型封裝
│   ├── vector_store.py         # ChromaDB integration / ChromaDB 整合
│   ├── llm.py                  # Gemini LLM wrapper / Gemini LLM 封裝
│   └── rag_pipeline.py         # End-to-end pipeline / 端到端管線
├── notebooks/
│   ├── 01_explore_dataset.ipynb    # Dataset exploration / 資料集探索
│   └── 02_test_rag_pipeline.ipynb  # Pipeline testing / 管線測試
├── data/                       # Dataset (gitignored) / 資料集（已忽略）
├── chroma_db/                  # Vector DB (gitignored) / 向量資料庫（已忽略）
├── docs/                       # Documentation and demo assets / 文件與演示資源
├── tests/                      # Unit tests / 單元測試
├── scripts/                    # Helper scripts / 輔助腳本
├── .env.example                # Environment template / 環境變數範本
├── .gitignore
├── requirements.txt
└── README.md
```

## Usage Examples / 使用範例

### Python API

```python
from src.rag_pipeline import LegalRAGPipeline

# Initialize pipeline / 初始化管線
pipeline = LegalRAGPipeline()

# Ask a question / 提出問題
result = pipeline.query("Apa hak cuti tahunan pekerja?")

# Print answer / 輸出答案
print(result['answer'])

# Print sources / 輸出來源
for source in result['sources']:
    print(f"- {source['title']}: {source['link']}")
```

### Streamlit UI

Run the interactive web application / 執行互動式網頁應用：

```bash
streamlit run app/streamlit_app.py
```

UI Features / 介面功能：

- Chat interface / 聊天介面
- Configurable top-k and temperature / 可調整的 top-k 與 temperature 參數
- Display sources with links / 顯示來源連結
- Debug mode (view retrieved documents) / 除錯模式（檢視檢索文件）

## Testing / 測試

Run notebook tests / 執行 notebook 測試：

```bash
jupyter notebook notebooks/02_test_rag_pipeline.ipynb
```

Or test individual modules / 或測試個別模組：

```bash
python -m src.embeddings        # Test embeddings / 測試嵌入
python -m src.llm               # Test Gemini / 測試 Gemini
python -m src.vector_store      # Test vector store / 測試向量儲存
python -m src.rag_pipeline      # Test full pipeline / 測試完整管線
```

## Configuration / 設定

Edit `.env` to customize / 編輯 `.env` 進行自訂：

| Variable / 變數 | Default / 預設值 | Description / 說明 |
|-----------------|------------------|--------------------|
| `GEMINI_API_KEY` | - | (Required) Gemini API key / Gemini API 金鑰（必填） |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Model name / 模型名稱 |
| `EMBEDDING_MODEL` | `paraphrase-multilingual-MiniLM-L12-v2` | Embedding model / 嵌入模型 |
| `TOP_K_RESULTS` | `5` | Documents retrieved per query / 每次查詢檢索的文件數 |
| `CHUNK_SIZE` | `512` | Text chunk size / 文字區塊大小 |

## Key Design Decisions / 關鍵設計決策

1. **Why Gemini over OpenAI? / 為何選擇 Gemini 而非 OpenAI？**
   - Generous free tier / 慷慨的免費額度
   - Excellent Indonesian language support / 優秀的印尼語支援
   - 1M token context window / 1M token 的上下文視窗

2. **Why ChromaDB over Pinecone/Weaviate? / 為何選擇 ChromaDB 而非 Pinecone 或 Weaviate？**
   - Local-first (privacy-friendly) / 本地優先（注重隱私）
   - No cloud cost / 無雲端費用
   - Easy setup, no auth needed / 設定簡單，無需認證

3. **Why multilingual MiniLM? / 為何使用多語言 MiniLM？**
   - Native support for Indonesian / 原生支援印尼語
   - Lightweight (only 400 MB) / 輕量化（僅 400 MB）
   - Fast inference on CPU / CPU 推論速度快

4. **Why combine Q&A in single document? / 為何將問答合併為單一文件？**
   - Better retrieval — users ask new questions similar to old ones / 更好的檢索效果
   - Context preserved for LLM / 為 LLM 保留上下文

## Future Improvements / 未來改進方向

- [ ] Multi-turn conversation memory / 多輪對話記憶
- [ ] PDF upload for custom documents / 自訂文件 PDF 上傳
- [ ] Hybrid search (BM25 + dense embeddings) / 混合搜尋
- [ ] Reranking with Cohere or cross-encoder / 使用 Cohere 或 cross-encoder 重新排序
- [ ] Citation highlighting in answers / 答案中的引用高亮顯示
- [ ] Query expansion for better recall / 查詢擴展以提升召回率
- [ ] Evaluation framework (RAGAS) / 評估框架
- [ ] Fine-tune embeddings on legal domain / 法律領域的嵌入微調
- [ ] Add tax and business compliance specialty / 新增稅務與商業合規專業領域
- [ ] Multi-language (English) support / 多語言（英語）支援
- [ ] Voice input/output / 語音輸入與輸出
- [ ] Mobile app version / 行動應用程式版本

## Disclaimer / 免責聲明

> **IMPORTANT:** This application provides **general** legal information based on available documents. It is **NOT** professional legal advice. For specific legal matters, always consult a **licensed attorney**.
>
> **重要：** 本應用程式根據可用文件提供**一般性**法律資訊，**並非**專業法律建議。針對特定法律案件，請務必諮詢**合格律師**。

## License / 授權

MIT License — see [LICENSE](LICENSE) for details / 詳見 LICENSE 檔案

Dataset license: Apache 2.0 (Azzindani/Indonesian_Legal_QA)

## Acknowledgments / 致謝

- **Dataset / 資料集:** [Azzindani/Indonesian_Legal_QA](https://huggingface.co/datasets/Azzindani/Indonesian_Legal_QA)
- **LLM:** [Google Gemini](https://ai.google.dev/)
- **Vector DB / 向量資料庫:** [ChromaDB](https://www.trychroma.com/)
- **Embeddings / 嵌入:** [sentence-transformers](https://www.sbert.net/)
- **Framework / 框架:** [LangChain](https://www.langchain.com/)
- **UI / 介面:** [Streamlit](https://streamlit.io/)

## Author / 作者

**[Embun Ventani]**

- GitHub: [@Venta02](https://github.com/Venta02)
- LinkedIn: [embun ventani](https://linkedin.com/in/embun-ventani-34ba50206)
- Email: embunventa02@gmail.com

---

<p align="center">
  <strong>If this project helped you, please consider starring the repository.</strong><br/>
  <strong>若本專案對您有所幫助，歡迎為儲存庫加上星標。</strong>
</p>
