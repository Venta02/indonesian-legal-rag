# Quickstart Guide / 快速入門指南

A concise guide to get the application running from scratch.

從零開始讓應用程式運作的簡明指南。

---

## Step 1: Setup Gemini API Key (5 minutes) / 設定 Gemini API 金鑰（5 分鐘）

1. Open https://aistudio.google.com/app/apikey
   開啟上述網址
2. Login with your Google account / 使用 Google 帳號登入
3. Click **"Create API key"** / 點擊「Create API key」
4. Copy the API key (format: `AIzaSy...`) / 複製 API 金鑰（格式如 `AIzaSy...`）

## Step 2: Setup Project (5 minutes) / 設定專案（5 分鐘）

```bash
# Use existing conda env (the one used for PPE Detection previously)
# 使用現有的 conda 環境（先前 PPE Detection 專案所用）

# Install dependencies / 安裝相依套件
pip install -r requirements.txt
```

**For VS Code users with explicit Python path / 使用明確 Python 路徑的 VS Code 使用者：**

```powershell
C:/Users/luqman_Arif/anaconda3/envs/env/python.exe -m pip install -r requirements.txt
```

## Step 3: Configure Environment (2 minutes) / 設定環境變數（2 分鐘）

**Windows:**
```powershell
copy .env.example .env
notepad .env
```

**Mac/Linux:**
```bash
cp .env.example .env
nano .env
```

Edit `.env` and replace `your_gemini_api_key_here` with your actual API key.

編輯 `.env` 檔案，將 `your_gemini_api_key_here` 替換為您的實際 API 金鑰。

```env
GEMINI_API_KEY=AIzaSyC...your_actual_key
```

## Step 4: Download Dataset (3 minutes) / 下載資料集（3 分鐘）

```bash
python -m src.download_dataset
```

Expected output / 預期輸出：

```
Downloading dataset: Azzindani/Indonesian_Legal_QA
Dataset downloaded successfully
Total samples: 8078
Saving full dataset to: data/indonesian_legal_qa.parquet
Saved 8,078 rows (34.7 MB)
```

## Step 5: Build Vector Store (10-15 minutes) / 建立向量資料庫（10-15 分鐘）

**This step takes the longest** — embedding 8,000 documents for the first time.

**此步驟耗時最久**——首次為 8,000 份文件建立嵌入向量。

```bash
python -m src.vector_store
```

Output / 輸出：

```
Building Vector Store from Dataset
Loaded 8,078 rows
Loading embedding model: paraphrase-multilingual-MiniLM-L12-v2
Model loaded. Embedding dimension: 384
Adding 8078 documents to vector store...
Embedding & indexing: 100%|████████| 127/127 [12:34<00:00, ...]
Total documents in store: 8078
```

**First time will download embedding model (~400 MB). Ensure stable internet connection.**

**首次執行會下載嵌入模型（約 400 MB）。請確保網路連線穩定。**

## Step 6: Test Pipeline (2 minutes) / 測試管線（2 分鐘）

```bash
python -m src.rag_pipeline
```

This will run 3 sample queries and display the answers with sources.

此步驟將執行 3 個範例查詢，並顯示答案與來源。

## Step 7: Launch Streamlit App / 啟動 Streamlit 應用程式

```bash
streamlit run app/streamlit_app.py
```

Browser will open automatically at: http://localhost:8501

瀏覽器將自動開啟上述網址。

---

## Troubleshooting / 疑難排解

### Error: "GEMINI_API_KEY not found" / "找不到 GEMINI_API_KEY"

**Solution / 解決方法:** Ensure the `.env` file exists in the **root project folder** (not in `src/`) and contains:

確保 `.env` 檔案位於**專案根目錄**（非 `src/` 資料夾），且內容為：

```env
GEMINI_API_KEY=AIzaSyC...
```

### Error: "ModuleNotFoundError: No module named 'src'"

**Solution / 解決方法:** Run from the **root project folder**, not from a subfolder. Use module syntax:

請從**專案根目錄**執行，而非子資料夾。使用模組語法：

```bash
python -m src.download_dataset  # Correct / 正確
python src/download_dataset.py  # May cause import error / 可能導致匯入錯誤
```

### Error: "ChromaDB error" when building vector store / 建立向量資料庫時發生 ChromaDB 錯誤

**Solution / 解決方法:** Delete the `chroma_db/` folder and rebuild:

刪除 `chroma_db/` 資料夾並重新建立：

```bash
rm -rf chroma_db/   # Linux/Mac
rmdir /s chroma_db  # Windows
```

### Embedding model downloads slowly / 嵌入模型下載緩慢

**Solution / 解決方法:** First-time download is approximately 400 MB. Ensure stable internet. After first download, the model is cached at `~/.cache/huggingface/`.

首次下載約 400 MB，請確保網路穩定。下載後將快取於上述路徑。

### Streamlit "connection refused" / Streamlit 連線被拒絕

**Solution / 解決方法:** Ensure port 8501 is not in use. Or use a different port:

確認 8501 連接埠未被佔用，或使用其他連接埠：

```bash
streamlit run app/streamlit_app.py --server.port 8502
```

### "Quota exceeded" error from Gemini / Gemini 配額超出錯誤

**Solution / 解決方法:** Gemini free tier has daily request limits. Wait 24 hours or use a different API key. Check your usage dashboard at https://aistudio.google.com/

Gemini 免費方案有每日請求限制。請等待 24 小時或更換 API 金鑰。可至上述網址查看用量儀表板。

---

## Tips / 實用技巧

1. **Test with a small dataset first / 先以小資料集測試**
   Modify `src/download_dataset.py` to save only 100 samples for quick testing.
   修改該檔案以僅儲存 100 筆樣本進行快速測試。

2. **Monitor API usage / 監控 API 用量**
   Check usage at https://aistudio.google.com/ in the "API usage" tab.
   請至 Google AI Studio 的 API usage 分頁查看用量。

3. **Cache embeddings / 快取嵌入向量**
   Once built, the vector store is cached in `chroma_db/`. Do not delete unless you want to rebuild.
   建立後向量資料庫會快取於 `chroma_db/`，除非需要重建，否則請勿刪除。

4. **Develop iteratively / 迭代開發**
   Use notebooks for exploration first, then move code to `src/` modules.
   先使用 notebook 進行探索，再將程式碼移至 `src/` 模組中。

---

## Next Steps After Application is Running / 應用程式運作後的後續步驟

1. **Customize prompt template** in `src/llm.py` / 在該檔案自訂提示範本
2. **Add evaluation** with RAGAS framework / 新增評估框架
3. **Polish UI** in `app/streamlit_app.py` / 美化使用者介面
4. **Deploy** to Hugging Face Spaces / 部署至 Hugging Face Spaces
5. **Update README** with demo screenshots / 更新 README 並加入演示截圖
6. **Publish** to GitHub portfolio / 發布至 GitHub 作品集

---

## Need Help? / 需要協助？

Refer to `README.md` for complete documentation.

請參閱 README.md 取得完整文件。
