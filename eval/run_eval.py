#!/usr/bin/env python3
"""Offline RAG evaluation skeleton (Python standard library only).

No network calls, no third-party packages, no model downloads. It parses the
synthetic lease fixture, builds a tiny lexical retriever, and runs the sample
query set. The default predictor is a conservative baseline that always
returns "Not in corpus". Supply --predictions <json> to evaluate real system
outputs; faithfulness and context recall are reported only when that file
contains judged scores. Latency here measures the local skeleton, not a GPU
inference stack.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import time
from collections import Counter
from pathlib import Path
from typing import Any

REFUSAL = "Not in corpus"
TOKEN_RE = re.compile(r"[a-z0-9]+(?:\.[0-9]+)?")
PAGE_RE = re.compile(r"^\[PAGE\s+(\d+)\s+[^\]]*\]\s*$", re.MULTILINE)


def tokenize(text: str) -> list[str]:
    return [t for t in TOKEN_RE.findall(text.lower()) if len(t) > 1]


def parse_fixture(path: Path, max_chars: int = 900) -> list[dict[str, Any]]:
    raw = path.read_text(encoding="utf-8")
    matches = list(PAGE_RE.finditer(raw))
    pages: list[tuple[int, str]] = []
    if matches:
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
            pages.append((int(m.group(1)), raw[m.end():end].strip()))
    else:
        pages.append((1, raw.strip()))

    chunks: list[dict[str, Any]] = []
    for page_no, body in pages:
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
        buf = ""
        for para in paragraphs:
            candidate = f"{buf}\n\n{para}".strip() if buf else para
            if buf and len(candidate) > max_chars:
                chunks.append({"page": page_no, "text": buf})
                buf = para
            else:
                buf = candidate
        if buf:
            chunks.append({"page": page_no, "text": buf})
    for idx, chunk in enumerate(chunks):
        chunk["id"] = f"c{idx + 1:02d}"
        chunk["tokens"] = tokenize(chunk["text"])
    return chunks


class LexicalIndex:
    """Tiny BM25-style index used only to exercise the retrieval path."""

    def __init__(self, chunks: list[dict[str, Any]]):
        self.chunks = chunks
        self.df: Counter[str] = Counter()
        for chunk in chunks:
            self.df.update(set(chunk["tokens"]))
        self.avgdl = statistics.mean(len(c["tokens"]) for c in chunks) if chunks else 0.0

    def search(self, question: str, top_k: int = 3) -> list[tuple[float, dict[str, Any]]]:
        q = tokenize(question)
        n = len(self.chunks)
        scored: list[tuple[float, dict[str, Any]]] = []
        for chunk in self.chunks:
            tf = Counter(chunk["tokens"])
            dl = len(chunk["tokens"]) or 1
            score = 0.0
            for term in q:
                if term not in tf:
                    continue
                idf = math.log(1 + (n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                denom = tf[term] + 1.2 * (1 - 0.75 + 0.75 * dl / (self.avgdl or 1))
                score += idf * (tf[term] * 2.2) / denom
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        return scored[:top_k]


def load_predictions(path: Path | None) -> dict[str, dict[str, Any]]:
    if not path:
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("predictions", data) if isinstance(data, dict) else data
    return {str(row["id"]): row for row in rows}


def is_refusal(text: str) -> bool:
    return REFUSAL.lower() in text.lower()


def run(args: argparse.Namespace) -> dict[str, Any]:
    queries = json.loads(Path(args.queries).read_text(encoding="utf-8"))
    chunks = parse_fixture(Path(args.fixture))

    if args.parse_only:
        preview = chunks[0]["text"][:120].replace("\n", " ") if chunks else ""
        return {
            "mode": "parse-only",
            "fixture": str(args.fixture),
            "chunks": len(chunks),
            "pages": sorted({c["page"] for c in chunks}),
            "first_chunk_preview": preview,
            "external_calls": 0,
        }

    index = LexicalIndex(chunks)
    predictions = load_predictions(Path(args.predictions) if args.predictions else None)
    per_query: list[dict[str, Any]] = []
    latencies_ms: list[float] = []

    for item in queries:
        started = time.perf_counter()
        hits = index.search(item["question"], top_k=args.top_k)
        supplied = predictions.get(str(item["id"]))
        if supplied is not None:
            answer = str(supplied.get("answer", ""))
        else:
            answer = REFUSAL
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        latencies_ms.append(elapsed_ms)
        refused = is_refusal(answer)
        expected_refusal = not bool(item.get("in_corpus", True))
        per_query.append(
            {
                "id": item["id"],
                "type": item.get("type", "unknown"),
                "in_corpus": bool(item.get("in_corpus", True)),
                "answer": answer,
                "refused": refused,
                "refusal_correct": refused == expected_refusal,
                "top_chunk_ids": [c["id"] for _, c in hits],
                "top_pages": [c["page"] for _, c in hits],
                "top_score": round(hits[0][0], 4) if hits else 0.0,
                "latency_ms": round(elapsed_ms, 4),
            }
        )

    total = len(per_query)
    traps = [r for r in per_query if not r["in_corpus"]]
    in_corpus = [r for r in per_query if r["in_corpus"]]
    refusals = sum(r["refused"] for r in per_query)
    trap_refusals = sum(r["refused"] for r in traps)
    in_corpus_refusals = sum(r["refused"] for r in in_corpus)

    judged_faithfulness = [
        float(predictions[str(r["id"])]["judged_faithfulness"])
        for r in per_query
        if str(r["id"]) in predictions
        and predictions[str(r["id"])].get("judged_faithfulness") is not None
    ]
    judged_recall = [
        float(predictions[str(r["id"])]["judged_recall"])
        for r in per_query
        if str(r["id"]) in predictions
        and predictions[str(r["id"])].get("judged_recall") is not None
    ]

    sorted_lat = sorted(latencies_ms)

    def percentile(values: list[float], p: float) -> float | None:
        if not values:
            return None
        k = max(0, min(len(values) - 1, math.ceil(p * len(values)) - 1))
        return round(values[k], 4)

    return {
        "mode": "eval",
        "predictor": "supplied" if predictions else "baseline-always-refuse",
        "fixture": str(args.fixture),
        "queries": total,
        "chunks": len(chunks),
        "external_calls": 0,
        "metrics": {
            "faithfulness": round(statistics.mean(judged_faithfulness), 4)
            if judged_faithfulness
            else None,
            "context_recall": round(statistics.mean(judged_recall), 4)
            if judged_recall
            else None,
            "refusal_rate": round(refusals / total, 4) if total else None,
            "trap_refusal_rate": round(trap_refusals / len(traps), 4) if traps else None,
            "in_corpus_refusal_rate": round(in_corpus_refusals / len(in_corpus), 4)
            if in_corpus
            else None,
            "latency_p50_ms": percentile(sorted_lat, 0.50),
            "latency_p95_ms": percentile(sorted_lat, 0.95),
        },
        "notes": [
            "faithfulness and context_recall are null until judged predictions are supplied; no unmeasured score is claimed",
            "latency is measured on this local stdlib skeleton, not on a GPU inference stack",
            "the default predictor always refuses, so non-trap refusal rates are expected to be high",
        ],
        "per_query": per_query,
    }


def main() -> int:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", default=str(root / "fixtures" / "sample-lease.txt"))
    parser.add_argument("--queries", default=str(root / "sample_queries.json"))
    parser.add_argument("--predictions", default=None, help="optional JSON with per-id answers and judged scores")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--parse-only", action="store_true")
    args = parser.parse_args()
    report = run(args)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
