# Demo
本資料夾放置 HW4 Pi Memory 的 demo 截圖。  
Demo 目標是展示本地端 memory system 可以完成：  

Capture -> Store -> Retrieve -> Inject  

此外，本 demo 也展示任務二 Privacy Filter 的效果，以及 Pi bridge + Ollama local model 的執行情況。  

這邊展示「跨 session 記憶生效」：  
1. session A：告訴 agent 一個慣例（例如「這專案用 pnpm」），agent 呼叫 remember 記下。
2. 關閉 agent，重開 session B：問相關問題，並透過 retrieve/inject 驗證記憶可以被找回與注入。

---
## 影片連結
demo 連結：https://drive.google.com/file/d/1-2Cr6jAKAGgnpnBFvUwICaNuuiboolsM/view?usp=sharing

## 截圖
本 demo 使用以下截圖展示 memory system 的完整流程：  

01_pytest_passed.jpg  
02_benchmark_small.jpg  
03_benchmark_large.jpg  
04_privacy_filter.jpg  
05_ollama_model_list.jpg  
06_pi_session_a_remember.jpg  
07_memory_json_after_session_a.jpg  
08_memory_injection_contains_pnpm.jpg  

## 1. Unit Test Demo
![Unit test passed](./01_pytest_passed.jpg)

指令：
```
python -m pytest -q
```
結果：
```
13 passed
```
這張圖證明核心 Python memory system 通過公開單元測試，包括 BM25 ranking、JSON store persistence、deduplication、empty input handling，以及 injection budget handling。
## 2. Small Corpus Benchmark Demo
![Small corpus benchmark result](./02_benchmark_small.jpg)  
指令：
```
python benchmark/run_benchmark.py --k 5 --per-query
```
結果：
```
Recall@5 : 0.810
MRR : 0.810 
nDCG@5 : 0.802
```
此結果與作業提供的 pure BM25 small corpus 參考值一致。
## 3. Large Corpus Benchmark Demo
![Large corpus benchmark result](./03_benchmark_large.jpg)  
指令：
```
python benchmark/run_benchmark.py --corpus corpus_large.jsonl --queries queries_large.jsonl --k 5 --per-query
```
結果：
```
Recall@5 : 0.838
MRR : 0.826
nDCG@5 : 0.795
```
此結果與作業提供的 pure BM25 large corpus 參考值一致。  
## 4. Privacy Filter Demo
![Privacy filter redaction test](./04_privacy_filter.jpg)  
指令：
```
python -c "from memory.privacy import redact_secrets; print(redact_secrets('password=abc123 api_key=sk-abcdef1234567890 token=mytoken123 ghp_abcdef1234567890'))"
```
輸出：
```
password=[REDACTED_PASSWORD] api_key=[REDACTED_API_KEY] token=[REDACTED_TOKEN] [REDACTED_GITHUB_TOKEN]
```
這張圖展示任務二 Privacy Filter 可以在 memory 寫入硬碟前遮蔽敏感資訊。  

## 5. Ollama Local Model Demo
![Ollama local model list](./05_ollama_model_list.jpg)  
指令：
```
ollama list
```
此截圖顯示本地 Ollama 模型已安裝並可用。  
本次 Pi demo 使用的本地模型為：`qwen2.5-coder:1.5b`

## 6. Session A: Capture
![Pi Session A remember tool call](./06_pi_session_a_remember.jpg)  
在 Session A 中，我輸入：
```
Remember this project convention: this project uses pnpm and tests should be run with pnpm test.
```  
Pi 呼叫 `remember` tool，並產生 memory observation：  
```
This project uses pnpm and tests should be run with pnpm test.
```
這張圖展示 Capture 步驟成功觸發。
## 7. Store Verification
![Memory JSON after Session A](./07_memory_json_after_session_a.jpg)  
此截圖顯示 memory JSON 中確實存在 Session A 儲存的記憶：  
```
This project uses pnpm and tests should be run with pnpm test.
```
這張圖展示 Store 步驟成功完成，記憶已被寫入硬碟。  
## 8. Retrieve + Inject Verification
![Memory injection contains pnpm test](./08_memory_injection_contains_pnpm.jpg)  
指令：  
```
python -m memory.cli inject --query "How should I run the tests for this project?" --budget 2000
```  
此截圖顯示 Python memory CLI 可以根據 query 找回並注入正確記憶，內容包含：  
```
This project uses pnpm and tests should be run with pnpm test.
```  
這張圖展示 Retrieve + Inject 步驟成功完成。
## Session B 說明
我也嘗試在 Pi Session B 中重新啟動 agent，並詢問：  
```
How should I run the tests for this project?
```  
Pi extension 可以成功載入，本地 Ollama model 也可以回應。  
不過，由於本次使用的是小型本地模型 qwen2.5-coder:1.5b，模型有時沒有穩定 verbalize injected memory，會猜測其他測試指令。  
因此，本 demo 使用 deterministic Python CLI 的 retrieve/inject 截圖作為主要證據，直接證明 memory system 本身已完成：  
```
Capture -> Store -> Retrieve -> Inject
```
## Demo Summary
本 demo 已展示：  
- Unit tests passed
- BM25 benchmark results match reference values
- Privacy Filter works
- Ollama local model is available
- Session A can call remember
- Memory is stored in JSON
- Python memory CLI can retrieve and inject the correct `pnpm test` memory  

因此，本系統的核心 memory pipeline 已成功完成。  