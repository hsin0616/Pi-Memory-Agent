# REPORT.md

**Student:** Hsin-En Tsai
**Last updated:** 2026/05/30

---

## 1. 我如何判斷「記憶有效」？這個指標為何不可被作弊？
我使用 benchmark 提供的固定語料與固定標準答案來判斷記憶是否有效。對每個 query，系統會使用 BM25 從 memory corpus 中取回 top-k 筆 observation，然後與標準答案 gold ids 比對。評估指標包含 Recall@5、MRR 與 nDCG@5。  
Recall@5 可以衡量正確記憶是否出現在前 5 筆結果中；MRR 可以衡量第一筆正確答案的排名是否夠前面；nDCG@5 則會考慮多個正確答案以及排序品質。這些指標都是根據固定 query、固定 corpus、固定 gold answer 計算，因此不是主觀感覺，也不能只靠寫一段好看的 demo 來灌水。  
這個指標不容易被作弊，因為 hidden tests 可以替換成不同的 corpus 與 query。如果我只是針對公開測資硬編碼答案，在隱藏測試中就會失敗。因此比較合理的做法是實作一個 deterministic 且通用的 BM25 retrieval，而不是記住 benchmark 的答案。

## 2. 我的 benchmark 分數
### Public unit test
13 passed
### Small corpus benchmark
使用指令：
```
python benchmark/run_benchmark.py --k 5 --per-query
```
結果：
- 純 BM25：Recall@5 = 0.810，MRR = 0.810，nDCG@5 = 0.802  
這個結果與作業提供的 pure BM25 參考值相同，代表我的 BM25 實作與預期一致。
### Large corpus benchmark
使用指令：
```
python benchmark/run_benchmark.py --corpus corpus_large.jsonl --queries queries_large.jsonl --k 5 --per-query
```
結果：
- 改進後：Recall@5 = 0.838，MRR = 0.826，nDCG@5 = 0.795  
這個結果也與作業提供的 pure BM25 大語料參考值相同。
## 3. 哪幾題純 BM25 接不到？為什麼？（提示：語義/跨語言落差）
在 small corpus 中，純 BM25 沒有接到的題目包含：  
- how big can an uploaded picture be?
- when is the team sync meeting each week?
- 我要怎麼把新功能慢慢開放給部分使用者？
- 怎麼確認我的程式碼風格符合規範？  

在 large corpus 中，純 BM25 也有幾題接不到，例如：  

- what package manager should I use?
- how big can an uploaded picture be?
- what payment provider do we use?  

主要原因是 BM25 是 lexical retrieval，根據字面詞彙重疊進行檢索。當 query 和 memory 使用不同詞彙描述同一件事時，BM25 無法真正理解語意。例如：  
- `picture` 可能對應到 memory 裡的 `image`、`upload limit` 或 `file size`
- 「新功能慢慢開放給部分使用者」語意上可能是 `feature rollout` 或 `feature flag`
- 「程式碼風格符合規範」語意上可能是 `lin`t、`formatter` 或 `code style`
- `payment provider` 可能對應到 `Stripe`

這些情況下，query 和正確 memory 的字面重疊不足，因此純 BM25 可能把不相關但剛好有共同詞的文件排到前面。這也說明了 lexical BM25 的天花板，以及為什麼實務上常會使用 hybrid retrieval，例如 BM25 加 embedding similarity。  
本次我沒有實作 hybrid retrieval，我選擇另一個進階功能：Privacy Filter。
## 4. 系統哪些部分是確定性的、哪些是機率性的？為什麼這樣切？
我把核心記憶系統設計成 deterministic，也就是相同輸入會得到相同輸出。確定性的部分包含：  
- observation 的 SHA-256 id 產生
- JSON store 的 load、persist、add
- duplicate memory detection
- BM25 scoring
- top-k ranking
- token budget injection
- regex-based privacy filter
這些部分都可以用 unit test 或 benchmark 客觀驗證，適合作為作業的核心評分項目。  
相對地，本地 LLM 是 probabilistic component。即使使用同一個 prompt，模型在不同設定或不同執行狀態下也可能產生不同回答。因此我沒有讓 LLM 決定哪一筆記憶最相關，我使用 deterministic BM25 做 retrieval。這樣可以確保測試可重現，也符合「確定性外殼包住機率性核心」的設計原則。我的設計切分是： 
``` 
Deterministic shell:  
capture / store / retrieve / inject / benchmark / privacy filter  

Probabilistic core:  
Pi agent 使用的本地 LLM 回應與工具呼叫  
```
這樣可以讓記憶檢索系統穩定、可測試，同時仍然允許 agent 使用本地模型處理自然語言任務。
## 5. 注入的 token 預算我設多少？太多 / 太少各有什麼代價？
作業提供的 injection 預設 token budget 是 2000。我保留這個設計，讓系統依照 BM25 分數由高到低選擇最相關的 memories，直到接近 token budget 為止。  
如果 token budget 設太小，可能會漏掉重要記憶。例如使用者問「幫我部署」，但相關規則包含環境、指令、安全限制與負責人，太小的 budget 可能只注入其中一部分，導致 agent 回答不完整。  
如果 token budget 設太大，則可能把太多低相關甚至無關的記憶放進 context。這會浪費 context window，也可能干擾 agent 判斷，讓模型注意到錯誤資訊或過時資訊。  
因此比較合理的做法是：先用 BM25 排序，再只注入 top-ranked memories。這樣可以在有限 context 中保留最有用的資訊。
## 6. 我的記憶外掛和 `/compact` 是互補還是競爭？
我的記憶外掛和 `/compact` 是互補關係，不是競爭關係。  
`/compact` 的主要用途是壓縮目前 session 中已經發生的對話，讓同一個 session 可以繼續進行，避免 context 過長。它處理的是「單一 session 內」的 context 壓縮問題。  
作業的 memory system 則是跨 session 的持久記憶。系統會把 observation 存到硬碟 JSON 檔，下次重新開啟 agent 時，仍然可以根據當前 query retrieve 相關記憶並 inject 回 context。  
差異如下：  
| 功能 | 解決問題 | 是否跨 session | 是否可檢索 |
|---|---|---|---|
| `/compact` | 壓縮目前對話 | 否 | 不以 query-based retrieval 為主 |
| Pi Memory | 保存專案慣例與偏好 | 是 | 是，使用 BM25 retrieval |  
因此 `/compact` 適合處理長對話，而本系統適合處理長期專案記憶。
## 7. 我的自動記憶系統 vs 人工手寫 `PROGRESS.md`，各有何優缺點？何時寧可手寫？
自動記憶系統的優點是可以在互動過程中自動 capture、store、retrieve、inject。使用者不需要每次都手動打開文件搜尋資訊，agent 可以根據當前任務自動找出相關 memory。這對於記住專案規則、測試指令、commit 格式、部署流程等重複性資訊很有幫助。  
自動記憶系統的缺點是 retrieval 可能出錯。特別是純 BM25 只看字面詞彙重疊，遇到語意相近但用字不同的 query 時，可能找不到正確記憶。此外，自動記憶也需要處理隱私問題，避免把 password、API key 或 token 長期保存。  
`PROGRESS.md` 的優點是人類可讀、結構清楚、適合記錄高層次進度與重要決策。例如研究專案目前完成哪些實驗、下週要做什麼、哪些結果不能忘，這些內容手寫會比較可靠。缺點是需要人工維護，而且 agent 不一定知道什麼時候該讀哪一段。  
我覺得以下情況寧可手寫 `PROGRESS.md`：  
- 重要研究進度與實驗結論
- 需要人工審核的設計決策
- 專案 roadmap
- 跨週會議摘要
- 不希望 agent 自動改寫或誤解的重要資訊  


而自動記憶系統比較適合：  
- 測試指令
- package manager
- commit 格式
- coding style
- 常用部署流程
- 使用者偏好  
兩者搭配使用會比只用其中一個更好。
## 8. 環境記錄
### Python / 模型 / context size / 後端 / VRAM：
- Python version: 3.11
- OS: Windows
- Environment manager: conda
- Conda environment name: hw4-memory
- Core retrieval model: deterministic BM25, no cloud API
- Local LLM model for Pi demo: not required for unit test and benchmark
- Backend: local Python CLI memory system
- Context size: depends on the selected local Pi model
- VRAM: depends on the selected local Pi model
#### 測試指令
```
python -m pytest -q
```
結果：
```
13 passed
```
#### Benchmark 指令
Small corpus:
```
python benchmark/run_benchmark.py --k 5 --per-query`
```
Large corpus:
```
python benchmark/run_benchmark.py --corpus corpus_large.jsonl --queries queries_large.jsonl --k 5 --per-query
```
## 9. 任務二做了哪一項，怎麼設計：
我選擇實作 Privacy Filter 作為任務二。

我新增 `memory/privacy.py`，使用 regex 偵測並遮蔽常見敏感資訊，包括：  
- `password=...`
- `api_key=...`
- `token=...`
- OpenAI-style `sk-...`
- GitHub token `ghp_...`  
Privacy Filter 會在 `JsonStore.add()` 寫入 observation 前執行。也就是說，記憶真正被 persist 到 JSON 檔之前，summary 內的敏感資訊已經先被 redacted。

測試範例：
```
Input:  
password=abc123 api_key=sk-abcdef1234567890 token=mytoken123 ghp_abcdef1234567890  
Output:  
password=[REDACTED_PASSWORD] api_key=[REDACTED_API_KEY] token=[REDACTED_TOKEN] [REDACTED_GITHUB_TOKEN]  
```
這個設計可以避免 agent 將敏感資訊永久寫入硬碟，同時仍保留非敏感的 project memory。由於 privacy filter 是 regex-based deterministic function，因此也符合本作業「可驗證、可重現」的精神。
