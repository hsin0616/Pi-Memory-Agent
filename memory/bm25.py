"""BM25-lite：給每筆文件對查詢打相關度分數，回傳排序後的前 K 筆。整個作業的核心。
tokenize() 已給你；bm25_search() 的計分要你填。"""
from __future__ import annotations
import math
import re
from collections import Counter, defaultdict

_TOKEN_RE = re.compile(r"[a-z0-9]+|[\u4e00-\u9fff]")


def tokenize(text: str) -> list[str]:
    """小寫化後，取出英數字詞與單個 CJK 字元。不做 stemming。（已提供）"""
    return _TOKEN_RE.findall(text.lower())


def bm25_search(
    query: str,
    docs: list[dict],
    k: int = 8,
    k1: float = 1.5,
    b: float = 0.75,
) -> list[dict]:
    """
    Standard deterministic BM25 search.

    docs = [{"id": str, "text": str}, ...]
    return = [{"id": str, "score": float}, ...]
    """

    # 空語料直接回傳空 list
    if not docs:
        return []

    # tokenize query
    query_terms = tokenize(query)

    # tokenize documents
    tokenized_docs = []
    doc_lengths = []

    for doc in docs:
        tokens = tokenize(doc.get("text", ""))
        tokenized_docs.append(tokens)
        doc_lengths.append(len(tokens))

    # 平均文件長度，避免除以 0
    avgdl = sum(doc_lengths) / len(doc_lengths) if doc_lengths else 0.0
    if avgdl == 0:
        avgdl = 1.0

    N = len(docs)

    # document frequency: 每個 term 出現在幾篇文件中
    df = defaultdict(int)
    for tokens in tokenized_docs:
        unique_terms = set(tokens)
        for term in unique_terms:
            df[term] += 1

    results = []

    for idx, doc in enumerate(docs):
        tokens = tokenized_docs[idx]
        dl = doc_lengths[idx]

        tf_counter = Counter(tokens)
        score = 0.0

        for term in query_terms:
            tf = tf_counter.get(term, 0)
            if tf == 0:
                continue

            n = df.get(term, 0)
            idf = math.log((N - n + 0.5) / (n + 0.5) + 1)

            denominator = tf + k1 * (1 - b + b * dl / avgdl)
            contribution = idf * (tf * (k1 + 1)) / denominator
            score += contribution

        results.append({
            "id": doc.get("id"),
            "score": score,
        })

    # Python sort 是 stable sort，所以同分會保持原本順序
    results.sort(key=lambda x: x["score"], reverse=True)

    return results[:k]