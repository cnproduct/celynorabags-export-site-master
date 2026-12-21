# Agent Operating Instructions — celynorabags-export-site-master (V7.1.0)

Compatible with **Antigravity**, **Codex CLI**, and **Claude Code**.

1. **Single-Source Inquiry Lock**: All forms and API handlers MUST route strictly to `sales@shilingbagfactory.com` from `site/data/config.json`. Never hardcode foreign emails or legacy `formsubmit.co` relays.
2. **Canonical Host Lock**: Preserve `https://shilingbagfactory.com` across `canonical`, `sitemap.xml`, `robots.txt`, `/.well-known/ucp`, `/api/ucp/mcp/index.json`, and Nginx.
3. **Pre-Deploy Gates**: Run `preflight-gate`, `governance-gate` (40/40), `symbolic-validate --strict`, `customs-desk --validate-only`, `gsc-index-gate --strict`, and `ui-gate --strict` before any production push.
4. **Zero-Leak Discipline**: Never commit SSH passwords, API tokens, or absolute host paths. Always keep the GitHub repository **Private**.
