# edific-sovereign-rag-eval-blueprint

Minimal, reproducible blueprint for evaluating sovereign private RAG pipelines on complex 50–400 page legal/compliance PDFs—completely offline, with zero outbound API calls.

## Why This Repo Exists
Standard RAG demos pass on clean text files and fail silently on real contracts: merged tables break under fixed-token chunking, pure vector search misses exact clause IDs, and ungrounded prompts invent clauses. This repository demonstrates the exact diagnostic architecture Edific runs during 5-day offline audits on redacted/synthetic documents.

## Architecture
- **Layout-aware PDF parsing:** IBM Granite Docling V2 (Apache-2.0) preserving multi-column tables and section headers.
- **Hybrid retrieval + reranking:** BM25 exact lexical match + `pgvector` / Qdrant dense retrieval + `bge-reranker-v2-m3`.
- **Pre-retrieval RBAC filter:** Document-level metadata ACL filter applied *before* context assembly.
- **Deterministic refusal gate:** Low-confidence / out-of-corpus queries return `"Not in corpus"` rather than extrapolating.
- **Evaluation & red-teaming:** Rerunnable Ragas faithfulness/recall/refusal harness + Promptfoo adversarial prompt-injection suite + self-hosted Langfuse tracing.

## What Is Included
- `docker-compose.yml` — Open-standard Linux + NVIDIA GPU production template (vLLM, Qdrant/pgvector, Langfuse, zero-egress network profile).
- `eval/` — Synthetic multi-page lease fixture, 10-query sample test set (including 3 out-of-corpus refusal traps), and Ragas runner script.
- `ai-bom.md` — Verified license provenance matrix (Apache-2.0 / MIT components + UI seat thresholds).
- `SECURITY.md` & `SECURITY-AND-DATA-HANDLING.md` — Operating boundaries and zero-production-data protocol.

## Quickstart (Offline Lab Check)
1. Clone the repository and pull pinned container/model digests before disconnecting network access.
2. Disconnect Wi-Fi / block outbound egress (`ping -c 2 1.1.1.1` returns unreachable).
3. Run `make parse && make eval` to reproduce faithfulness, context recall, out-of-corpus refusal rate, and latency metrics locally.

## License
MIT License. Model weights remain subject to their respective upstream Apache-2.0 licenses documented in `ai-bom.md`.
