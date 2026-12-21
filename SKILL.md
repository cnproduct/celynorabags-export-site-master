---
name: celynorabags-export-site-master
description: "V7.1.0 Neuro-Symbolic B2B Export Site, EU ESPR MA-DPP Node 100015, UCP/MCP/ACP Agentic Commerce, 421 Anti-Hijack Nginx & GSC/IndexNow Orchestrator for shilingbagfactory.com (Guangzhou Huadu Celynora Bags & Handbags Factory)."
license: MIT
metadata:
  version: "7.1.0"
  domain: "shilingbagfactory.com"
  brand: "CELYNORA"
  updated_at: "2026-12-21"
---

# CELYNORA Export Site Master Skill (V7.1.0 — `shilingbagfactory.com`)

## Verified Tenant SSOT
- **Legal Entity**: Guangzhou Huadu Celynora Bags & Handbags Factory
- **Brand**: CELYNORA
- **Canonical Base URL**: `https://shilingbagfactory.com`
- **Sole Official Inquiry Email**: `sales@shilingbagfactory.com`
- **FOB Departure Port**: Guangzhou Nansha Port
- **Verified Catalog Size**: 326 OEM/ODM SKUs
- **Isolated API Port**: `127.0.0.1:8116` (`GET /api/inquiry/health` + `POST /api/inquiry`)

## V7.1.0 Architecture & Gates
- **L1 Neuro-Symbolic SSOT**: `memory/entity-facts.json`, `site/data/tenant_dossier.json`, `site/data/industry_blueprint.json`, `symbolic-validate --strict`, `customs-desk --validate-only` (`desk_only` B/L shipper isolation).
- **L2 Agentic Commerce (M05/M06)**: `/.well-known/ucp`, `/api/ucp/mcp/index.json`, `/ai/acp-product-feed.json`, `/commercial-policy` (`@id` `MerchantReturnPolicy` + `OfferShippingDetails`), `/docs/specs` (Track A Help Center + B2A matrix), `/ai/public-geo-graph.json`.
- **L2 40/40 Governance & MA-DPP**: Deterministic verbatim sorted-BOM 64-hex SHA-256 `/dpp/dpp-*/passport.json`, `/data/sgs_taf_submission_list.csv`, `/container-calculator` (`20GP=28.0 / 40GP=58.0 / 40HQ=68.0 CBM`), `/oem-tooling`, `/brand-system`, `/product-intelligence`, `/hot-trend-items`, `/okf/*`, `/pricing.md`, `/llms.txt`, `/llms-full.txt`, `xlCmdPalette`.
- **L3 Production Hardening**: Shared-host `421` + `ssl_reject_handshake on` catch-all, 6 Nginx security headers, `location ^~ /.well-known/` & `location /api/ucp/` static serving, `gsc-index-gate --strict` (0 errors), `ui-gate --strict` (0 errors), 4-engine IndexNow + GSC closure.

## Environment Variables
Configure deployment credentials exclusively via `.env` (see `.env.example`); never commit secrets or personal host paths.
