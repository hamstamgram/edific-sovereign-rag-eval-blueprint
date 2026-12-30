# Security, Data Handling & Operating Boundaries — Edific Systems

**Entity:** Edific Systems — Hammadou Monoja, independent professional (ENI), Lisbon, Portugal (EU)  
**Scope:** Principal-led sovereign private RAG architecture, offline document-AI evaluation, and AI agent / MCP security verification.  
**Last updated:** December 2026

## 1. What Edific Is (and Is Not)
Edific is an independent engineering and verification practice. Edific is **not** a cloud service provider (CSP), does **not** operate multi-tenant production SaaS or datacenters, employs **no** subcontracted staff, and never retains administrative control over client production environments.

## 2. Zero-Production-Data Diagnostic Protocol
During the 5-day Sovereign RAG Diagnostic (and all security verification engagements):
- **Redacted / synthetic files only:** Clients provide 20–50 redacted/anonymized PDFs or synthetic staging fixtures. No unredacted client production data is requested or accepted.
- **Air-gapped offline lab:** Document parsing (IBM Granite Docling V2), retrieval benchmarking, and model scoring execute locally inside encrypted EU workspaces (AES-256) with outbound internet disabled (Wi-Fi off).
- **Automated retention & deletion proof:** Diagnostic artifacts are purged on Day 21 post-delivery with a signed SHA-256 deletion certificate, unless earlier destruction is requested under the signed SOW/RoE.

## 3. Production Deployment Ownership & Hardening Standards
When deploying a production RAG stack on client infrastructure:
- **Client-controlled EU infrastructure:** Deployed exclusively on Linux servers with NVIDIA ECC GPUs owned or rented directly under the client's own account (e.g., Hetzner DE/FI, Scaleway Paris, or client on-premise hardware). Never macOS in production.
- **Zero-egress network posture:** Outbound internet access from inference and retrieval containers is blocked by default; access is restricted to client VPN/private network.
- **Pre-retrieval access control:** Matter/folder permissions (RBAC/ACL) are enforced prior to retrieval so restricted documents never enter the LLM context window.
- **Client retains merge & deploy:** All infrastructure-as-code (open-standard Docker Compose, pinned container and model digests, architecture runbook) is delivered to the client's private Git repository. Zero dependency on Edific accounts or proprietary wrappers.

## 4. License Provenance (AI-BOM) & Compliance Boundary
- **Permissive weights & tooling:** Every build ships with an explicit AI Bill of Materials (Apache-2.0, MIT, or OpenMDW-1.1 components; Open WebUI branding rules documented for >50 rolling 30-day users).
- **Honest regulatory boundary:** Edific builds technical controls and documents data flows to support GDPR and EU AI Act readiness. Technical architecture does not constitute legal advice or turnkey compliance certification; compliance sign-off remains with the client's DPO and legal counsel, and human review stays mandatory for legal outputs.

## 5. Vendor Questionnaire Readiness
An internal CSA CAIQ v4.1 / AI-CAIQ answer library is maintained for enterprise vendor security reviews and available upon NDA/SOW request.
