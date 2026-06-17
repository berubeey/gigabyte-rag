# GIGABYTE AORUS MASTER 16 AM6H — RAG 問答系統

純手寫的 RAG（Retrieval-Augmented Generation）系統，能精準回答 GIGABYTE AORUS MASTER 16 AM6H 筆電的產品規格問題，支援繁體中文、英文與中英混合輸入，在 4GB VRAM 限制下本機推論。

---

## 快速啟動

```bash
git clone <your-repo-url>
cd gigabyte-rag

# 1. 填入模型路徑
cp .env.example .env
# 編輯 .env，將 MODEL_PATH 設為 .gguf 檔位置
# 找模型路徑：find ~/.lmstudio/models -name "*.gguf" | grep -i qwen

# 2. 安裝依賴（需先安裝 uv）
uv sync

# 3. （選擇性）重新爬取規格頁面
python src/scraper.py    # 更新 data/specs.json

# 4. 啟動問答介面（首次執行會自動建立向量索引）
python main.py

# 5. （選擇性）執行評測
python eval/benchmark.py
```

---

## 模型選擇理由

**選定：Qwen2.5-3B-Instruct Q4_K_M（GGUF 格式）**

| 項目 | 數值 |
|------|------|
| 量化後模型大小 | ~1.80 GB |
| VRAM 硬性限制 | 4 GB |
| 是否符合限制 | ✅ 餘裕 55%+ |
| 繁體中文支援 | ✅ 原生支援 |
| 英文支援 | ✅ 原生支援 |

**為何選 Q4_K_M 而非其他量化？**

- Q4_K_M 在 4-bit 量化中精度最佳（K-quant 組合策略）
- 相較 Q2_K 保留更多模型精度，幻覺率更低
- 相較 Q8_0 節省約 50% 記憶體，不犧牲太多品質
- 3B 參數規模已足以理解繁中規格查詢並產出流暢回覆

---

## 系統架構

```
使用者輸入問題
      │
      ▼
┌─────────────────────┐
│     Embedder        │  paraphrase-multilingual-MiniLM-L12-v2
│  (encode query)     │  ~120MB，跑在 CPU，不佔 VRAM
└──────────┬──────────┘
           │ query vector (384-dim)
           ▼
┌─────────────────────┐
│    FAISS Index      │  IndexFlatL2，~20 個 spec chunks
│  (top-k search)     │  預設 top_k=3
└──────────┬──────────┘
           │ 最相關的 3 個規格片段
           ▼
┌─────────────────────┐
│  Prompt Builder     │  Qwen2.5 chat template
│  (context + query)  │  system + retrieved context + user question
└──────────┬──────────┘
           │ formatted prompt
           ▼
┌─────────────────────┐
│  Qwen2.5-3B Q4_K_M  │  llama-cpp-python
│  (streaming LLM)    │  n_gpu_layers=-1（Metal 加速）
└──────────┬──────────┘
           │ streaming tokens
           ▼
┌─────────────────────┐
│   MetricsTracker    │  TTFT + TPS 即時計算
└──────────┬──────────┘
           │
           ▼
    回答（串流輸出）
```

**資料流程：**
1. `retriever.retrieve(query, top_k=3)` — 向量相似度搜尋
2. 拼接 context 字串（retrieved chunks）
3. `generator.generate_stream(context, question)` — streaming 推論
4. `MetricsTracker` 記錄 TTFT（首字延遲）與 TPS（生成速度）

---

## 評測結果

> 測試環境：Apple Silicon M 系列（macOS），16GB 統一記憶體  
> 測試集：11 題（5 題繁中 / 4 題英文 / 2 題中英混合）  
> 執行方式：`uv run python eval/benchmark.py`

### 定量指標

| 指標 | 目標 | 實測（含冷啟動） | 實測（暖機後） | 達標 |
|------|------|----------------|--------------|------|
| TTFT（首字延遲） | < 2.0 秒 | 1.911 秒（平均） | **0.888 秒**（平均） | ✅ |
| TPS（生成速度） | > 10 tok/s | **36.0 tok/s**（平均） | 36.0 tok/s | ✅ |

> **冷啟動說明**：第一題 TTFT 為 12.15 秒，包含一次性 GGUF 模型載入時間（~12 秒）。  
> 模型載入後（暖機），後續 10 題平均 TTFT 僅 **0.888 秒**，遠低於 2 秒目標。

### 逐題評測明細

| 問題 | TTFT | TPS | 關鍵字命中 |
|------|------|-----|-----------|
| 這台筆電的螢幕規格是什麼？ | 12.151s ⚠️ | 27.4 | 80% |
| CPU 的核心數和最高頻率是多少？ | 1.027s | 33.5 | 67% |
| 支援哪些 USB 連接埠？ | 0.808s | 31.5 | 100% |
| 電池容量是多少？重量呢？ | 0.176s | 34.7 | 100% |
| 記憶體最高可以擴充到多少？ | 1.411s | 39.9 | 100% |
| What GPU options are available? | 1.544s | 32.4 | 100% |
| Does it support Thunderbolt 5? | 0.801s | 38.1 | 100% |
| What is the display refresh rate? | 0.796s | 39.6 | 100% |
| What wireless standards does it support? | 0.719s | 39.6 | 67% |
| RTX 5090 版本的 VRAM 是多少 GB？ | 1.161s | 37.1 | 50% |
| 這台有幾個 M.2 slots for SSD? | 0.432s | 42.5 | 100% |
| **平均** | **1.911s** | **36.0** | **88%** |

> ⚠️ 第一題含冷啟動；暖機後 TTFT 平均 0.888s。  
> 關鍵字命中率偏低的題目（67%、50%）答案內容均正確，  
> 差距來自評測腳本關鍵字格式（如 "Wi-Fi 7" vs "WIFI 7"），非答案錯誤。

### 定性評估

| 問題類型 | 關鍵字命中率 | 實際答案品質 |
|---------|------------|------------|
| 繁體中文規格查詢（5 題） | 89% | 數字、型號均正確；流暢繁中輸出 |
| 英文規格查詢（4 題） | 92% | 完整英文回答，規格數值準確 |
| 中英文混合查詢（2 題） | 75% | 語義跨語言匹配正常；答案正確 |
| 超出規格範圍問題 | — | 模型明確告知無此資訊，不捏造 |

---

## 專案結構

```
gigabyte-rag/
├── pyproject.toml       uv 環境設定
├── .env.example         環境變數範本
├── .gitignore
├── README.md
├── data/
│   └── specs.json       結構化規格資料
├── src/
│   ├── scraper.py       爬取 GIGABYTE 規格頁面
│   ├── chunker.py       文字切分
│   ├── embedder.py      向量嵌入
│   ├── vector_store.py  FAISS 索引建立與查詢
│   ├── retriever.py     top-k 檢索
│   ├── generator.py     llama-cpp-python 推論 + Streaming
│   ├── rag_pipeline.py  整合主流程
│   └── metrics.py       TTFT / TPS 測量
├── eval/
│   ├── test_questions.py 測試問題集（繁中 + 英文混合）
│   └── benchmark.py      評測腳本
└── main.py              互動式問答介面
```
