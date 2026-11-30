"""Local-first BM25 search and extractive summarization engine."""

from collections import Counter
from html.parser import HTMLParser
import math
from pathlib import Path
import re
from typing import Dict, List, Tuple

SUPPORTED_EXTS = {".md", ".txt", ".html", ".htm", ".json"}
TOKEN_RE = re.compile(r"[a-zA-Z0-9_]+")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "yang", "dan", "di", "ke", "dari", "untuk", "dengan", "pada", "adalah", "ini", "itu",
}


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: List[str] = []

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.parts.append(data.strip())


def read_document_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if path.suffix.lower() in {".html", ".htm"}:
        parser = _HTMLTextExtractor()
        parser.feed(raw)
        return " ".join(parser.parts)
    return raw


def tokenize(text: str) -> List[str]:
    return [t.lower() for t in TOKEN_RE.findall(text) if len(t) > 1 and t.lower() not in STOPWORDS]


def list_documents(root: Path) -> List[Path]:
    if not root.exists():
        return []
    return sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS and ".git" not in p.parts
    )


def search_documents(root: Path, query: str, top_k: int = 5) -> List[Dict]:
    docs = list_documents(root)
    if not docs:
        return []

    query_tokens = tokenize(query)
    if not query_tokens:
        return []

    corpus: List[Tuple[Path, str, List[str]]] = []
    df: Counter = Counter()
    for path in docs:
        text = read_document_text(path)
        tokens = tokenize(text)
        corpus.append((path, text, tokens))
        for tok in set(tokens):
            df[tok] += 1

    n_docs = len(corpus)
    avgdl = sum(len(c[2]) for c in corpus) / max(n_docs, 1)
    k1, b = 1.5, 0.75

    scored = []
    for path, text, tokens in corpus:
        tf = Counter(tokens)
        dl = len(tokens)
        score = 0.0
        for q in query_tokens:
            if q not in tf:
                continue
            idf = math.log(1 + (n_docs - df[q] + 0.5) / (df[q] + 0.5))
            denom = tf[q] + k1 * (1 - b + b * (dl / max(avgdl, 1)))
            score += idf * (tf[q] * (k1 + 1)) / max(denom, 1e-9)
        if score > 0:
            snippet = text.replace("\n", " ").strip()[:240]
            scored.append({"path": str(path), "score": round(score, 4), "snippet": snippet})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


def summarize_text(text: str, max_sentences: int = 3) -> Dict:
    cleaned = re.sub(r"\s+", " ", text).strip()
    sentences = [s.strip() for s in SENTENCE_SPLIT_RE.split(cleaned) if len(s.strip()) > 20]
    if not sentences:
        return {"summary": cleaned[:300], "sentence_count": 1 if cleaned else 0}

    freq = Counter(tokenize(cleaned))
    scored = []
    for idx, sent in enumerate(sentences):
        toks = tokenize(sent)
        score = sum(freq[t] for t in toks) / max(len(toks), 1)
        scored.append((idx, score, sent))

    top = sorted(scored, key=lambda item: item[1], reverse=True)[:max_sentences]
    top_ordered = [item[2] for item in sorted(top, key=lambda item: item[0])]
    return {
        "summary": " ".join(top_ordered),
        "sentence_count": len(top_ordered),
        "total_sentences": len(sentences),
    }
