# AI Bill of Materials (AI-BOM) — Reference Blueprint

Version: 2026-12-30. Scope: this local scaffold. This file is a provenance starting point, not a legal opinion. Verify each upstream license and model card at the pinned digest before any deployment.

## 1. Component License Matrix

| Component | Role | License family | Conditions / notes |
|---|---|---|---|
| IBM Granite Docling V2 | Layout-aware PDF parsing | Apache-2.0 | Preserve NOTICE and license text. |
| vLLM | OpenAI-compatible inference server | Apache-2.0 | Pin image digest. |
| Qdrant | Vector database | Apache-2.0 | Default dense store. |
| pgvector | PostgreSQL vector extension (alternative) | PostgreSQL License | Permissive, but outside the Apache/MIT/OpenMDW default set; obtain explicit client approval before use. |
| bge-reranker-v2-m3 | Cross-encoder reranker | Apache-2.0 | Pin model revision. |
| Ragas | Evaluation harness | Apache-2.0 | Keep evaluation datasets synthetic or redacted. |
| Langfuse | Self-hosted tracing | MIT | Use the open-source core; exclude enterprise-only folders. Pin image digest. |
| Promptfoo | Adversarial prompt-injection suite | MIT | Run offline against the local endpoint. |
| Open WebUI | Chat UI | Open WebUI License | Branding must stay intact. Free up to 50 rolling 30-day active users; above that, move to a white-label MIT UI or obtain a commercial license. |
| Onyx | White-label UI alternative | MIT | Use above 50 seats when white-label is required. |
| LibreChat | White-label UI alternative | MIT | Use above 50 seats when white-label is required. |

## 2. Model Weights and VRAM Sizing

| GPU VRAM | EU/US default models | Selection rule |
|---|---|---|
| 24–48 GB | Gemma 4 or Ministral 3 | Default Standard build. Quantized context length and concurrency are measured during the 5-day diagnostic. |
| 96 GB ECC | Mistral Small 4 or gpt-oss-120b | Higher concurrency or longer context on Advanced builds. |
| Any | Qwen models | Strictly opt-in on explicit client request. |

**License rule for weights:** Apache-2.0 is the default. A model in the OpenMDW-1.1 family may be used when its upstream model card is verified as OpenMDW-1.1. Re-verify the upstream license file at every pinned model revision. The table above reflects the launch pack's approved defaults, not a blanket license claim.

## 3. UI Seat Threshold

- **Open WebUI:** branding intact, free up to **50 rolling 30-day active users**.
- **Above 50 seats or white-label required:** use MIT-licensed **Onyx** or **LibreChat**, or purchase the appropriate Open WebUI license.

## 4. Pre-Deployment Checklist

1. Replace every `REPLACE_WITH_PINNED_DIGEST` placeholder with a verified image or model digest.
2. Confirm every component license against the pinned upstream release and file the evidence.
3. Record model name, revision, quantization, license and VRAM profile in the project AI-BOM.
4. Confirm outbound egress is blocked by default and only the client's private network is reachable.
5. Confirm the client owns or rents the EU Linux NVIDIA ECC server directly; never macOS in production.
6. Confirm no client production data is present in the offline lab; use redacted or synthetic fixtures only.
