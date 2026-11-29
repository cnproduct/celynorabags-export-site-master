#!/usr/bin/env python3
"""
Full-Lifecycle Clean-URL Static Site Compiler for
Guangzhou Huadu Celynora Bags & Handbags Factory (CELYNORA / womenshandbagoem.com).
Compiles 660+ Clean-URL HTML pages into site/dist/:
- Homepage (/)
- 6 Category Hubs (/category/<slug>)
- 323 Product Detail Pages (/product/<slug>)
- /oem-odm Capability & Audits Page
- 6 Handbag Engineering & Trends Guides (/guides/<slug>)
- /ma-dpp Registry + 323 /dpp/dpp-<sku> Digital Product Passports
- /ru Russian & CIS Hub
- sitemap.xml, sitemap-dpp.xml, robots.txt, llms.txt, ai/chatgpt-search-index.json, ai/faq.json, <indexnow_key>.txt
"""
import html
import json
import os
import shutil
from pathlib import Path

ROOT = Path(os.environ.get("SITE_ROOT", Path(__file__).resolve().parent.parent)).resolve()
SITE_DIR = ROOT / "site"
DIST_DIR = SITE_DIR / "dist"
VER = "20261128"

cfg_path = ROOT / "celynora_site_config.json"
if not cfg_path.exists():
    cfg_path = ROOT / "templates" / "site_config.json"
CONFIG = json.loads(cfg_path.read_text(encoding="utf-8"))
CATALOG = json.loads((SITE_DIR / "data" / "catalog.json").read_text(encoding="utf-8"))

if DIST_DIR.exists():
    shutil.rmtree(DIST_DIR)
DIST_DIR.mkdir(parents=True, exist_ok=True)

shutil.copytree(SITE_DIR / "images", DIST_DIR / "images")
shutil.copy(SITE_DIR / "favicon.ico", DIST_DIR / "favicon.ico")
shutil.copy(SITE_DIR / "site.webmanifest", DIST_DIR / "site.webmanifest")

DOMAIN = f"https://{CONFIG['domain']}"
EMAIL = CONFIG["email"]
BRAND = CONFIG["brand"]
NAME_EN = CONFIG["name_en"]

if not EMAIL or "{{" in EMAIL:
    raise RuntimeError("Invalid email in celynora_site_config.json — cannot compile site without verified client email.")


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def breadcrumb_html(crumbs: list[tuple[str, str]]) -> str:
    items = []
    for i, (label, href) in enumerate(crumbs):
        if i < len(crumbs) - 1:
            items.append(f'<li><a href="{esc(href)}">{esc(label)}</a></li>')
        else:
            items.append(f'<li aria-current="page"><span>{esc(label)}</span></li>')
    return (
        '<nav class="breadcrumb" aria-label="Breadcrumb">'
        '<ol class="breadcrumb-list">'
        + '<li class="sep" aria-hidden="true">/</li>'.join(items)
        + "</ol></nav>"
    )


def breadcrumb_ld(crumbs: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx + 1,
                "name": label,
                "item": f"{DOMAIN}{href if href.startswith('/') else '/' + href}",
            }
            for idx, (label, href) in enumerate(crumbs)
        ],
    }


CAT_LINKS_HTML = "\n".join(
    f'<li><a href="/category/{esc(c["slug"])}">{esc(c["name"])}</a></li>'
    for c in CATALOG["categories"]
)

CAT_FIRST_IMG = {}
for c in CATALOG["categories"]:
    first_prod = next((p for p in CATALOG["products"] if p["category_id"] == c["id"]), None)
    CAT_FIRST_IMG[c["id"]] = first_prod["image"] if first_prod else "/images/logo.svg"

HEADER_HTML = f"""
<header class="header">
  <div class="top-bar">
    <div class="container top-bar-inner">
      <span>Factory: Shiling Town, Huadu, Guangzhou (China Leather Hub) | FOB Guangzhou / Shenzhen</span>
      <span>Email: <a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a> | 48H Spot Dispatch (91.08% Rate)</span>
    </div>
  </div>
  <div class="nav-container container">
    <a href="/" class="brand-logo" aria-label="{esc(BRAND)} Handbags Home">
      <img src="/images/logo.svg?v={VER}" alt="{esc(BRAND)} Women's Handbags OEM" width="225" height="50">
    </a>
    <input type="checkbox" id="nav-toggle" class="nav-toggle" aria-label="Toggle Menu">
    <label for="nav-toggle" class="nav-toggle-btn" aria-label="Open Navigation Menu">Menu &#9776;</label>
    <nav class="main-nav" aria-label="Primary Navigation">
      <ul class="nav-links">
        <li><a href="/">Home</a></li>
        <li class="dropdown">
          <a href="/category/womens-tote-commuter-bags">Handbag Categories &#9662;</a>
          <ul class="dropdown-menu">
            {CAT_LINKS_HTML}
          </ul>
        </li>
        <li><a href="/oem-odm">OEM/ODM Capability</a></li>
        <li><a href="/ma-dpp">EU MA-DPP</a></li>
        <li><a href="/guides/shiling-handbag-manufacturing-hub-guide">Fashion Guides</a></li>
        <li><a href="/ru">RU / CIS</a></li>
      </ul>
    </nav>
    <a href="#rfq" class="btn btn-primary nav-cta">Request Factory Quote</a>
  </div>
</header>
"""

FOOTER_HTML = f"""
<footer class="footer">
  <div class="container footer-grid">
    <div class="footer-col">
      <img src="/images/logo-light.svg?v={VER}" alt="{esc(BRAND)} Logo" width="210" height="47" style="margin-bottom: 1rem;">
      <p style="color: #CBD5E1; font-size: 0.9rem; line-height: 1.6;">
        {esc(NAME_EN)}<br>
        Direct manufacturer of women's commuter totes, woven basket bucket bags, Y2K cloud underarm bags, and vintage Boston handbags rooted in Shiling Town, Huadu, Guangzhou.
      </p>
      <p style="color: #94A3B8; font-size: 0.85rem; margin-top: 1rem;">
        <strong>Ports of Loading:</strong> {esc(CONFIG['port'])} / {esc(CONFIG['port_secondary'])}<br>
        <strong>Air Freight Hub:</strong> {esc(CONFIG['air_hub'])}<br>
        <strong>Factory Address:</strong> {esc(CONFIG['address'])}
      </p>
    </div>
    <div class="footer-col">
      <h4>Handbag Hubs</h4>
      <ul>
        {CAT_LINKS_HTML}
      </ul>
    </div>
    <div class="footer-col">
      <h4>B2B Sourcing Guides</h4>
      <ul>
        <li><a href="/oem-odm">Shiling Factory OEM / ODM Workflow</a></li>
        <li><a href="/guides/shiling-handbag-manufacturing-hub-guide">Shiling Guangzhou Handbag Sourcing</a></li>
        <li><a href="/guides/vegan-pu-leather-vs-microfiber-suede">Vegan PU vs Microfiber Faux Suede</a></li>
        <li><a href="/guides/y2k-cloud-slouchy-tote-crossborder-trends">2026 Y2K Cloud &amp; Slouchy Tote Trends</a></li>
        <li><a href="/guides/handbag-hardware-plating-zipper-qc-guide">Hardware Electroplating &amp; Zipper QC</a></li>
        <li><a href="/guides/low-moq-private-label-handbag-branding">Low-MOQ Private-Label Custom Branding</a></li>
        <li><a href="/guides/eu-reach-cpsia-handbag-compliance">EU REACH &amp; CPSIA Chemical Testing</a></li>
        <li><a href="/ma-dpp">ISO/IEC 15459 MA-DPP Registry</a></li>
        <li><a href="/ru">Russian B2B Portal</a></li>
      </ul>
    </div>
    <div class="footer-col">
      <h4>Verified Factory Credentials</h4>
      <p style="color: #CBD5E1; font-size: 0.9rem;">
        <strong>Inquiry Email:</strong> <a href="mailto:{esc(EMAIL)}" style="color: {esc(CONFIG['accent_light'])};">{esc(EMAIL)}</a><br>
        <strong>TrustPass Rating:</strong> {esc(CONFIG['credit_grade'])}<br>
        <strong>Quality Defect Rate (30D):</strong> {esc(CONFIG['quality_return_rate_30d'])}<br>
        <strong>Dispute Rate (30D):</strong> {esc(CONFIG['dispute_rate_30d'])}<br>
        <strong>48H Fulfillment Rate:</strong> {esc(CONFIG['fulfillment_48h_rate'])}<br>
        <strong>Repeat Buyer Rate:</strong> {esc(CONFIG['repeat_buyer_rate'])}
      </p>
      <div style="margin-top: 1.25rem; display: flex; flex-wrap: wrap; gap: 0.4rem;">
        <span class="footer-badge">100% Animal-Free Vegan PU</span>
        <span class="footer-badge">GRS Recycled Fiber Available</span>
        <span class="footer-badge">EU REACH &amp; CPSIA Compliant</span>
      </div>
    </div>
  </div>
  <div class="container footer-bottom">
    <p>&copy; 2026 {esc(NAME_EN)}. All rights reserved. Professional Women's Handbag Manufacturer &amp; Exporter.</p>
    <p><a href="/sitemap.xml">XML Sitemap</a> | <a href="/sitemap-dpp.xml">DPP Sitemap</a> | <a href="/llms.txt">LLMs.txt</a> | <a href="/ai/chatgpt-search-index.json">ChatGPT Search Index</a> | <a href="/ai/faq.json">FAQ JSON</a></p>
  </div>
</footer>
"""

BASE_CSS = f"""
:root {{
  --primary: {CONFIG['primary_color']};
  --primary-dark: {CONFIG['primary_dark']};
  --secondary: {CONFIG['secondary_color']};
  --accent: {CONFIG['accent_color']};
  --accent-light: {CONFIG['accent_light']};
  --canvas: {CONFIG['canvas_color']};
  --surface: {CONFIG['surface_color']};
  --text-main: {CONFIG['text_color']};
  --text-muted: {CONFIG['muted_color']};
  --border-color: #E2E8F0;
  --container-max: 1240px;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ overflow-x: hidden; }}
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: var(--text-main); background: var(--canvas); line-height: 1.6; }}
a {{ color: inherit; text-decoration: none; }}
img {{ max-width: 100%; height: auto; display: block; }}
.container {{ max-width: var(--container-max); margin: 0 auto; padding: 0 1.25rem; }}
.header {{ position: sticky; top: 0; z-index: 1000; background: #FFFFFF; box-shadow: 0 2px 10px rgba(23,23,23,0.06); }}
.top-bar {{ background: var(--secondary); color: #E2E8F0; font-size: 0.8rem; padding: 0.45rem 0; }}
.top-bar-inner {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; }}
.top-bar a {{ color: var(--accent-light); font-weight: 600; }}
.nav-container {{ display: flex; justify-content: space-between; align-items: center; padding: 0.75rem 1.25rem; gap: 1rem; flex-wrap: wrap; }}
.brand-logo img {{ height: 46px; width: auto; }}
.nav-toggle {{ display: none; }}
.nav-toggle-btn {{ display: none; cursor: pointer; font-weight: 700; color: var(--secondary); border: 1px solid var(--border-color); padding: 0.4rem 0.8rem; border-radius: 6px; }}
.nav-links {{ display: flex; list-style: none; gap: 1.35rem; align-items: center; }}
.nav-links a {{ font-weight: 600; font-size: 0.92rem; color: var(--text-main); transition: color 0.2s; }}
.nav-links a:hover {{ color: var(--primary); }}
.dropdown {{ position: relative; }}
.dropdown-menu {{ display: none; position: absolute; top: 100%; left: 0; background: #FFFFFF; box-shadow: 0 10px 25px rgba(23,23,23,0.12); border-radius: 8px; padding: 0.6rem 0; min-width: 310px; list-style: none; border: 1px solid var(--border-color); z-index: 1001; }}
.dropdown:hover .dropdown-menu {{ display: block; }}
.dropdown-menu a {{ display: block; padding: 0.48rem 1.15rem; font-size: 0.86rem; font-weight: 500; }}
.dropdown-menu a:hover {{ background: #FAF7F2; color: var(--primary); }}
.btn {{ display: inline-block; padding: 0.72rem 1.4rem; border-radius: 6px; font-weight: 700; font-size: 0.92rem; cursor: pointer; text-align: center; border: none; transition: background 0.2s, transform 0.1s; }}
.btn-primary {{ background: var(--primary); color: #FFFFFF; }}
.btn-primary:hover {{ background: var(--primary-dark); }}
.btn-accent {{ background: var(--accent); color: #171717; }}
.btn-accent:hover {{ background: var(--accent-light); }}
.btn-outline {{ border: 2px solid var(--primary); color: var(--primary); background: transparent; }}
.btn-outline:hover {{ background: var(--primary); color: #FFFFFF; }}
.hero {{ background: linear-gradient(135deg, var(--primary-dark) 0%, var(--secondary) 100%); color: #FFFFFF; padding: 4.25rem 0 3.75rem; text-align: center; }}
.hero h1 {{ font-size: 2.55rem; line-height: 1.2; margin-bottom: 1.15rem; font-weight: 800; }}
.hero p {{ font-size: 1.12rem; color: #E2E8F0; max-width: 860px; margin: 0 auto 1.8rem; }}
.trust-strip {{ background: #2A150E; border-top: 1px solid rgba(255,255,255,0.12); color: #F8FAFC; padding: 0.9rem 0; font-size: 0.85rem; }}
.trust-strip-grid {{ display: flex; justify-content: center; flex-wrap: wrap; gap: 1.5rem; font-weight: 600; }}
.breadcrumb {{ margin-bottom: 1.25rem; font-size: 0.86rem; color: var(--text-muted); }}
.breadcrumb-list {{ display: flex; flex-wrap: wrap; list-style: none; gap: 0.45rem; align-items: center; }}
.breadcrumb-list a {{ color: var(--primary); font-weight: 600; }}
.breadcrumb-list .sep {{ color: #94A3B8; }}
.bluf-box {{ background: #FFFFFF; border-left: 5px solid var(--primary); padding: 1.6rem; border-radius: 8px; box-shadow: 0 4px 18px rgba(23,23,23,0.05); margin: 2rem 0; border-top: 1px solid var(--border-color); border-right: 1px solid var(--border-color); border-bottom: 1px solid var(--border-color); }}
.bluf-box h2, .bluf-box h3 {{ color: var(--primary); font-size: 1.18rem; margin-bottom: 0.5rem; }}
.section {{ padding: 3.75rem 0; }}
.section-alt {{ background: #FFFFFF; }}
.section-title {{ font-size: 2rem; text-align: center; margin-bottom: 0.75rem; color: var(--secondary); font-weight: 800; }}
.section-subtitle {{ text-align: center; color: var(--text-muted); max-width: 780px; margin: 0 auto 2.25rem; font-size: 1rem; }}
.grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 1.75rem; }}
.grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1.5rem; }}
.grid-4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.25rem; }}
.card {{ background: #FFFFFF; border: 1px solid var(--border-color); border-radius: 10px; overflow: hidden; box-shadow: 0 2px 10px rgba(23,23,23,0.03); transition: transform 0.2s, box-shadow 0.2s; display: flex; flex-direction: column; }}
.card:hover {{ transform: translateY(-3px); box-shadow: 0 12px 24px rgba(23,23,23,0.07); }}
.card img {{ width: 100%; aspect-ratio: 1 / 1; object-fit: contain; background: #FFFFFF; border-bottom: 1px solid var(--border-color); }}
.card-body {{ padding: 1.25rem; flex: 1; display: flex; flex-direction: column; }}
.card-title {{ font-size: 1.08rem; font-weight: 700; margin-bottom: 0.45rem; color: var(--secondary); }}
.card-meta {{ font-size: 0.82rem; color: var(--primary); font-weight: 700; margin-bottom: 0.55rem; }}
.card-text {{ font-size: 0.88rem; color: var(--text-muted); margin-bottom: 1rem; flex: 1; }}
.spec-table {{ width: 100%; border-collapse: collapse; margin: 1.5rem 0; background: #FFFFFF; border: 1px solid var(--border-color); border-radius: 8px; overflow: hidden; }}
.spec-table th, .spec-table td {{ padding: 0.85rem 1.1rem; text-align: left; border-bottom: 1px solid var(--border-color); font-size: 0.9rem; vertical-align: top; }}
.spec-table th {{ background: #F8FAFC; font-weight: 700; color: var(--secondary); width: 28%; }}
.badge {{ display: inline-block; padding: 0.25rem 0.65rem; font-size: 0.75rem; font-weight: 700; border-radius: 4px; background: #E2E8F0; color: var(--secondary); }}
.badge-gold {{ background: #FEF3C7; color: #78350F; }}
.badge-cognac {{ background: #F5EBE6; color: #6B3423; }}
.faq-item {{ background: #FFFFFF; border: 1px solid var(--border-color); border-radius: 8px; margin-bottom: 1rem; padding: 1.25rem 1.4rem; }}
.faq-q {{ font-weight: 700; font-size: 1.05rem; color: var(--secondary); margin-bottom: 0.45rem; }}
.faq-a {{ color: var(--text-muted); font-size: 0.93rem; line-height: 1.65; }}
.rfq-box {{ background: linear-gradient(135deg, var(--secondary) 0%, #2A150E 100%); color: #FFFFFF; padding: 3.25rem; border-radius: 12px; margin: 3.5rem 0; box-shadow: 0 10px 30px rgba(23,23,23,0.15); }}
.rfq-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2.5rem; align-items: start; }}
.form-group {{ margin-bottom: 1.15rem; }}
.form-label {{ display: block; font-size: 0.86rem; font-weight: 700; margin-bottom: 0.35rem; color: #E2E8F0; }}
.form-control {{ width: 100%; padding: 0.75rem 0.9rem; border-radius: 6px; border: 1px solid #475569; background: #0F172A; color: #FFFFFF; font-size: 0.9rem; }}
.footer {{ background: var(--secondary); color: #F1F5F9; padding: 4.25rem 0 2rem; margin-top: 4.5rem; }}
.footer-grid {{ display: grid; grid-template-columns: 2fr 1fr 1.3fr 1.7fr; gap: 2.5rem; }}
.footer-col h4 {{ font-size: 1.08rem; margin-bottom: 1.2rem; color: var(--accent-light); font-weight: 700; }}
.footer-col ul {{ list-style: none; }}
.footer-col ul li {{ margin-bottom: 0.55rem; }}
.footer-col ul a {{ color: #94A3B8; font-size: 0.88rem; transition: color 0.2s; }}
.footer-col ul a:hover {{ color: #FFFFFF; }}
.footer-badge {{ display: inline-block; padding: 3px 8px; background: #262626; color: #CBD5E1; border-radius: 4px; font-size: 0.75rem; border: 1px solid #404040; }}
.footer-bottom {{ border-top: 1px solid #262626; margin-top: 3rem; padding-top: 1.5rem; display: flex; justify-content: space-between; font-size: 0.84rem; color: #94A3B8; flex-wrap: wrap; gap: 1rem; }}
.footer-bottom a {{ color: #94A3B8; }}
.footer-bottom a:hover {{ color: #FFFFFF; }}
@media (max-width: 900px) {{
  .hero h1 {{ font-size: 2rem; }}
  .nav-toggle-btn {{ display: block; }}
  .nav-links {{ display: none; width: 100%; flex-direction: column; align-items: flex-start; gap: 0.75rem; padding-top: 0.75rem; }}
  .nav-toggle:checked ~ .nav-links {{ display: flex; }}
  .dropdown-menu {{ position: static; box-shadow: none; border: none; padding-left: 1rem; }}
  .rfq-grid {{ grid-template-columns: 1fr; }}
  .footer-grid {{ grid-template-columns: 1fr; }}
}}
"""

(DIST_DIR / "css").mkdir(parents=True, exist_ok=True)
(DIST_DIR / "css" / "style.css").write_text(BASE_CSS, encoding="utf-8")


def wrap_html(title, desc, canonical, json_ld, content):
    crumbs_data = json_ld.get("@graph", []) if isinstance(json_ld, dict) else []
    bc_el = next((x for x in crumbs_data if x.get("@type") == "BreadcrumbList"), None)
    bc_html = ""
    if bc_el and "itemListElement" in bc_el:
        c_list = [(it["name"], it["item"].replace(DOMAIN, "")) for it in bc_el["itemListElement"]]
        bc_html = breadcrumb_html(c_list)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <meta name="keywords" content="women handbags wholesale, tote bag manufacturer China, bucket bag supplier, Y2K cloud underarm bag, vintage Boston satchel, Shiling Guangzhou bag factory, private label purse OEM">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="{DOMAIN}{canonical}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{DOMAIN}{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{DOMAIN}{CAT_FIRST_IMG.get('womens-tote-commuter-bags', '/images/logo.svg')}?v={VER}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <link rel="stylesheet" href="/css/style.css?v={VER}">
  <link rel="icon" href="/images/favicon.svg" type="image/svg+xml">
  <link rel="manifest" href="/site.webmanifest">
  <script type="application/ld+json">
{json.dumps(json_ld, ensure_ascii=False, indent=2)}
  </script>
</head>
<body>
  {HEADER_HTML}
  <main>
    {bc_html}
    {content}
  </main>
  {FOOTER_HTML}
</body>
</html>"""


# RFQ Section with Progressive Enhancement Fallback
RFQ_SECTION_HTML = f"""
<section class="container" id="rfq" data-contact-email="{esc(EMAIL)}">
  <div class="rfq-box">
    <div class="rfq-grid">
      <div>
        <span class="badge badge-gold" style="margin-bottom: 0.75rem;">Fast 12-Hour Factory Response</span>
        <h2 style="font-size: 2rem; margin-bottom: 1rem; color: #FFFFFF;">Request Wholesale Price Tier &amp; Custom Handbag OEM Dieline</h2>
        <p style="color: #CBD5E1; line-height: 1.6; margin-bottom: 1.5rem;">
          Connect directly with CELYNORA's Shiling engineering atelier. Inquire about 48H spot wholesale dispatch, custom debossed logo prototypes, or custom Pantone vegan PU swatches.
        </p>
        <p style="color: #94A3B8; font-size: 0.9rem; line-height: 1.7;">
          Direct Email: <a href="mailto:{esc(EMAIL)}" style="color: var(--accent-light);">{esc(EMAIL)}</a><br>
          Factory Address: {esc(CONFIG['address'])}<br>
          Verified 1688 Credit: {esc(CONFIG['credit_grade'])} | 0.00% Defect Rate
        </p>
      </div>
      <div>
        <form action="/api/inquiry" method="POST" class="rfq-form" style="background: rgba(255,255,255,0.05); padding: 2rem; border-radius: 8px; border: 1px solid rgba(255,255,255,0.1);">
          <div class="form-group">
            <label class="form-label">Contact Name &amp; Company *</label>
            <input type="text" name="name" class="form-control" placeholder="e.g. Jessica Miller, Studio London" required>
          </div>
          <div class="form-group">
            <label class="form-label">Business Email *</label>
            <input type="email" name="email" class="form-control" placeholder="{esc(EMAIL)}" required>
          </div>
          <div class="form-group">
            <label class="form-label">Category &amp; Target Quantity *</label>
            <input type="text" name="category" class="form-control" placeholder="e.g. Commuter Totes / Bucket Bags, 200 pcs" required>
          </div>
          <div class="form-group">
            <label class="form-label">Custom Specifications or Project Notes</label>
            <textarea name="message" class="form-control" rows="3" placeholder="Specify custom vegan PU texture, hardware finish, logo debossing, or shipping destination..."></textarea>
          </div>
          <button type="submit" class="btn btn-accent" style="width: 100%;">Submit Inquiry &amp; Get Tiered Pricing</button>
        </form>
      </div>
    </div>
  </div>
</section>
"""

# 1. Compile Homepage (/)
INDEX_JSON_LD = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Organization",
            "@id": f"{DOMAIN}/#organization",
            "name": CONFIG["name_en"],
            "url": DOMAIN,
            "logo": f"{DOMAIN}/images/logo.svg?v={VER}",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "No. 5, Lane 8, Yishe Huozhuanwu, Zhenxing Village, Shiling Town",
                "addressLocality": "Huadu, Guangzhou",
                "addressRegion": "Guangdong",
                "postalCode": "510850",
                "addressCountry": "CN"
            },
            "contactPoint": {
                "@type": "ContactPoint",
                "contactType": "sales",
                "email": CONFIG["email"],
                "availableLanguage": ["English", "Russian"]
            },
            "knowsAbout": [
                "Women's Commuter Totes",
                "Woven Bucket Bags",
                "Y2K Ruched Cloud Underarm Bags",
                "Vintage Boston Handbags",
                "Vegan PU Leather Sourcing",
                "Shiling Guangzhou Bag Manufacturing"
            ]
        },
        {
            "@type": "WebSite",
            "@id": f"{DOMAIN}/#website",
            "url": DOMAIN,
            "name": f"{CONFIG['brand']} Handbags OEM",
            "publisher": {"@id": f"{DOMAIN}/#organization"}
        }
    ]
}

INDEX_CONTENT = f"""
<section class="hero">
  <div class="container">
    <span class="badge badge-gold" style="margin-bottom: 1rem; font-size: 0.85rem; padding: 0.4rem 1rem;">Direct Manufacturer in Shiling, Huadu, Guangzhou &#8226; China Leather &amp; Handbag Capital</span>
    <h1>Women's Commuter Totes, Woven Bucket Bags &amp; Y2K Cloud Handbags OEM</h1>
    <p>Direct handbag atelier in Shiling Town. Over 320+ commercial fashion silhouettes in pebbled vegan PU, frosted faux suede, and woven textures. 91.08% verified 48-hour spot dispatch, 0.00% defect track record, and low-MOQ private-label customization.</p>
    <div style="display: flex; justify-content: center; gap: 1rem; flex-wrap: wrap;">
      <a href="#rfq" class="btn btn-accent">Request Wholesale Catalog &amp; Swatches</a>
      <a href="/category/womens-tote-commuter-bags" class="btn btn-outline" style="border-color: #FFFFFF; color: #FFFFFF;">Explore {len(CATALOG['products'])} Factory SKUs</a>
    </div>
  </div>
</section>

<div class="trust-strip">
  <div class="container trust-strip-grid">
    <span>&#10003; 0.00% 30-Day Defect Return Rate</span>
    <span>&#10003; 91.08% 48-Hour Order Fulfillment</span>
    <span>&#10003; 46% Verified Repeat Buyer Rate</span>
    <span>&#10003; 1688 TrustPass BBB (Top 10%+)</span>
    <span>&#10003; FOB Guangzhou / Shenzhen &amp; CAN Air Freight</span>
  </div>
</div>

<div class="container">
  <div class="bluf-box">
    <h2>Executive Factory Summary (BLUF: Bottom Line Up Front)</h2>
    <p><strong>{CONFIG['name_en']} (CELYNORA)</strong> is a specialized women's handbag manufacturer situated in Zhenxing Village, Shiling Town, Huadu District, Guangzhou — the core epicenter of China's leathergoods supply chain. We offer immediate access to thousands of vegan PU grains, microfiber suedes, and custom electroplated zinc-alloy hardware. Backed by a verified 0.00% quality defect return rate across 246 recent 30-day orders and 91.08% 48-hour spot fulfillment, we support both ready-to-ship boutique wholesale and 100-piece private-label OEM custom branding.</p>
  </div>
</div>

<section class="section">
  <div class="container">
    <h2 class="section-title">{len(CATALOG['categories'])} Core Handbag Categories</h2>
    <p class="section-subtitle">Engineered for viral cross-border retail, boutique collections, and rapid replenishment.</p>
    <div class="grid-3">
      {"".join([f'''
      <div class="card">
        <img src="{CAT_FIRST_IMG.get(cat['id'], '/images/logo.svg')}?v={VER}" alt="{esc(cat['name'])}" loading="lazy" width="400" height="400">
        <div class="card-body">
          <span class="badge badge-cognac" style="margin-bottom: 0.5rem;">{cat.get('count', 0)} Active SKUs</span>
          <h3 class="card-title"><a href="/category/{esc(cat['slug'])}">{esc(cat['name'])}</a></h3>
          <p class="card-text">{esc(cat['desc'])}</p>
          <a href="/category/{esc(cat['slug'])}" class="btn btn-outline" style="width: 100%; padding: 0.5rem;">Browse {esc(cat['name'])} &rarr;</a>
        </div>
      </div>
      ''' for cat in CATALOG["categories"]])}
    </div>
  </div>
</section>

<section class="section section-alt">
  <div class="container">
    <h2 class="section-title">Technical Material, Hardware &amp; Stitching Matrix</h2>
    <p class="section-subtitle">Complete transparency across vegan PU leather calipers, hardware electroplating, lining fabrics, and inspection standards.</p>
    <table class="spec-table">
      <thead>
        <tr>
          <th>Category</th>
          <th>Shell Material &amp; Caliper</th>
          <th>Hardware Plating Spec</th>
          <th>Lining &amp; Pouch</th>
          <th>Standard Dimensions</th>
          <th>Production MOQ</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Commuter Totes</strong></td>
          <td>1.2mm Pebbled Vegan PU / Oil-Waxed PU</td>
          <td>Light Gold Multi-Layer Plated Zinc Alloy</td>
          <td>210D Water-Resistant Twill + Zip Divider</td>
          <td>38 x 28 x 14 cm</td>
          <td>50 Spot / 200 OEM</td>
        </tr>
        <tr>
          <td><strong>Woven Basket Bags</strong></td>
          <td>Intrecciato Braided PU / Synthetic Straw</td>
          <td>Polished Gold Ring Buckles &amp; Aglets</td>
          <td>Removable Canvas Drawstring Inner Bag</td>
          <td>24 x 22 x 13 cm</td>
          <td>50 Spot / 200 OEM</td>
        </tr>
        <tr>
          <td><strong>Y2K Cloud Bags</strong></td>
          <td>Ruched Crinkle Padded Vegan Leather</td>
          <td>Acrylic &amp; Polished Metal Link Chain</td>
          <td>Polyester Taffeta + Card Pocket</td>
          <td>22 x 14 x 8 cm</td>
          <td>50 Spot / 200 OEM</td>
        </tr>
        <tr>
          <td><strong>Vintage Boston Bags</strong></td>
          <td>Scratch-Resistant Milk-Grain Calfskin PU</td>
          <td>Antique Brass Hinged Frame &amp; Dual Zips</td>
          <td>Thickened Herringbone Twill</td>
          <td>26 x 18 x 13 cm</td>
          <td>50 Spot / 200 OEM</td>
        </tr>
        <tr>
          <td><strong>Crossbody Bags</strong></td>
          <td>Semi-Rigid Napa PU Leather</td>
          <td>Magnetic Turn-Lock &amp; Swivel Snaps</td>
          <td>Dual-Slot Security Pocket</td>
          <td>20 x 13 x 7 cm</td>
          <td>50 Spot / 200 OEM</td>
        </tr>
        <tr>
          <td><strong>Mommy &amp; Travel Totes</strong></td>
          <td>High-Density Waterproof Crinkle Nylon</td>
          <td>Reinforced Luggage Sleeve &amp; Metal Zips</td>
          <td>Wipe-Clean TPU Pockets + Thermal Sleeves</td>
          <td>42 x 32 x 16 cm</td>
          <td>50 Spot / 200 OEM</td>
        </tr>
      </tbody>
    </table>
  </div>
</section>

<section class="section">
  <div class="container">
    <h2 class="section-title">Frequently Asked Questions for Handbag Importers</h2>
    <p class="section-subtitle">Commercial terms, custom sample turnaround, and quality control assurances.</p>
    <div style="max-width: 900px; margin: 0 auto;">
      <div class="faq-item">
        <div class="faq-q">What is the MOQ for spot wholesale vs. custom OEM branding?</div>
        <div class="faq-a">Our in-stock ready-to-ship styles support flexible mixed wholesale from 50 pcs consolidated across colors. For private-label OEM orders featuring custom debossed logo heat-stamps or metal plaques, MOQ starts at 100-200 pcs per style.</div>
      </div>
      <div class="faq-item">
        <div class="faq-q">How fast can CELYNORA ship wholesale orders and OEM samples?</div>
        <div class="faq-a">In-stock warehouse styles achieve a verified 91.08% 48-hour dispatch fulfillment rate. Custom OEM logo samples are delivered in 5-7 business days, and mass production runs take 15-20 business days.</div>
      </div>
      <div class="faq-item">
        <div class="faq-q">Can you match custom seasonal Pantone colors and textures?</div>
        <div class="faq-a">Yes. Being physically located in Shiling Town (Guangzhou's leather hub), we can source and swatch thousands of vegan PU grains, frosted suedes, and custom lining colors within 24 hours.</div>
      </div>
      <div class="faq-item">
        <div class="faq-q">How is handbag shape protected during ocean freight?</div>
        <div class="faq-a">Structured bags are packed with recycled paper stuffing or air cushions, enclosed in non-woven dust bags, and packed into heavy-duty 5-layer export master cartons strapped to fumigated pallets.</div>
      </div>
    </div>
  </div>
</section>
"""

INDEX_CONTENT += RFQ_SECTION_HTML

homepage_html = wrap_html(
    title=f"Women's Commuter Totes, Bucket Bags & Y2K Cloud Handbags Manufacturer | {BRAND}",
    desc="Guangzhou Huadu Celynora Bags & Handbags Factory is a premier direct manufacturer in Shiling Guangzhou. 320+ wholesale handbag styles, 48H dispatch, 0.00% defect rate, FOB Guangzhou.",
    canonical="/",
    json_ld=INDEX_JSON_LD,
    content=INDEX_CONTENT
)
(DIST_DIR / "index.html").write_text(homepage_html, encoding="utf-8")

# 2. Compile Category Pages (/category/<slug>)
for cat in CATALOG["categories"]:
    cat_dir = DIST_DIR / "category" / cat["slug"]
    cat_dir.mkdir(parents=True, exist_ok=True)
    cat_prods = [p for p in CATALOG["products"] if p["category_id"] == cat["id"]]

    cat_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": cat["name"],
                "url": f"{DOMAIN}/category/{cat['slug']}",
                "description": cat["desc"],
                "mainEntity": {
                    "@type": "ItemList",
                    "itemListElement": [
                        {
                            "@type": "ListItem",
                            "position": idx + 1,
                            "url": f"{DOMAIN}{p['clean_url']}",
                            "name": p["title"]
                        }
                        for idx, p in enumerate(cat_prods[:25])
                    ]
                }
            },
            breadcrumb_ld([("Home", "/"), (cat["name"], f"/category/{cat['slug']}")])
        ]
    }

    cat_content = f"""
    <section class="hero" style="padding: 3.5rem 0 3rem;">
      <div class="container">
        <span class="badge badge-gold" style="margin-bottom: 0.75rem;">Shiling Guangzhou Atelier &#8226; FOB Guangzhou / Shenzhen</span>
        <h1>{esc(cat['name'])}</h1>
        <p>{esc(cat['desc'])}</p>
        <div style="margin-top: 1.5rem;">
          <a href="#rfq" class="btn btn-accent">Request Category Wholesale Price Sheet</a>
        </div>
      </div>
    </section>

    <div class="container">
      <div class="bluf-box">
        <h3>Category BLUF &amp; Manufacturing Standard</h3>
        <p>Our <strong>{esc(cat['name'])}</strong> collection is manufactured in Shiling, Huadu, utilizing premium vegan PU leather, frosted microfibers, and multi-layer electroplated hardware. Backed by verified 0.00% defect return rates and 48-hour spot dispatch. Supports custom logo debossing, private-label dust bags, and low MOQ pilot wholesale.</p>
      </div>

      <div style="margin: 3rem 0;">
        <h2 class="section-title" style="text-align: left; font-size: 1.75rem;">Available Catalog ({len(cat_prods)} SKUs)</h2>
        <p style="color: var(--text-muted); margin-bottom: 2rem;">Explore wholesale designs below. All models support private-label branding, custom Pantone colorways, and bulk export pricing.</p>

        <div class="grid-3">
          {"".join([f'''
          <div class="card">
            <img src="{p['image']}?v={VER}" alt="{esc(p['title'])}" loading="lazy" width="400" height="400">
            <div class="card-body">
              <span class="badge badge-cognac" style="margin-bottom: 0.5rem;">SKU: {esc(p['sku'])}</span>
              <h3 class="card-title" style="font-size: 1.05rem;"><a href="{p['clean_url']}">{esc(p['title'])}</a></h3>
              <p class="card-meta">{esc(p['dimensions'])}</p>
              <p class="card-text">{esc(p['description'])}</p>
              <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--border-color); padding-top: 0.75rem; margin-top: auto;">
                <span style="font-size: 0.85rem; color: var(--primary); font-weight: 700;">Est. ${p['unit_price_usd']}</span>
                <a href="{p['clean_url']}" class="btn btn-outline" style="padding: 0.35rem 0.75rem; font-size: 0.85rem;">Specs &amp; RFQ &rarr;</a>
              </div>
            </div>
          </div>
          ''' for p in cat_prods])}
        </div>
      </div>
    </div>
    {RFQ_SECTION_HTML}
    """

    cat_html = wrap_html(
        title=f"{cat['name']} Wholesale & Manufacturer | {BRAND}",
        desc=f"Factory-direct wholesale {cat['name']} from {NAME_EN}. High-grade vegan PU, precision stitching, custom hardware plating, FOB Guangzhou.",
        canonical=f"/category/{cat['slug']}",
        json_ld=cat_json_ld,
        content=cat_content
    )
    (cat_dir / "index.html").write_text(cat_html, encoding="utf-8")

# 3. Compile Product Detail Pages (/product/<slug>)
for p in CATALOG["products"]:
    prod_dir = DIST_DIR / "product" / p["slug"]
    prod_dir.mkdir(parents=True, exist_ok=True)

    prod_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "name": p["title"],
                "sku": p["sku"],
                "url": f"{DOMAIN}{p['clean_url']}",
                "image": f"{DOMAIN}{p['image']}?v={VER}",
                "description": p["description"],
                "brand": {"@type": "Brand", "name": BRAND},
                "manufacturer": {"@type": "Organization", "name": NAME_EN},
                "offers": {
                    "@type": "Offer",
                    "priceCurrency": "USD",
                    "price": p["unit_price_usd"],
                    "priceValidUntil": "2027-12-31",
                    "itemCondition": "https://schema.org/NewCondition",
                    "availability": "https://schema.org/InStock",
                    "seller": {"@type": "Organization", "name": NAME_EN}
                }
            },
            breadcrumb_ld([
                ("Home", "/"),
                (p["category_name"], f"/category/{p['category_slug']}"),
                (p["title"], p["clean_url"])
            ])
        ]
    }

    prod_content = f"""
    <div class="container" style="padding-top: 1.5rem;">
      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 3rem; align-items: start; margin-bottom: 4rem;">
        <div>
          <img src="{p['image']}?v={VER}" alt="{esc(p['title'])}" width="600" height="600" style="width: 100%; aspect-ratio: 1 / 1; object-fit: contain; background: #FFFFFF; border-radius: 10px; border: 1px solid var(--border-color); box-shadow: 0 4px 15px rgba(23,23,23,0.06);">
          <div style="margin-top: 1.5rem; display: flex; gap: 1rem; flex-wrap: wrap;">
            <a href="{p['dpp_url']}" class="btn btn-outline" style="font-size: 0.85rem; padding: 0.5rem 1rem;">View EU MA-DPP Passport</a>
            <a href="#rfq" class="btn btn-primary" style="font-size: 0.85rem; padding: 0.5rem 1rem;">Inquire This Model</a>
          </div>
        </div>
        <div>
          <span class="badge badge-gold" style="margin-bottom: 0.5rem;">Factory Direct SKU: {esc(p['sku'])}</span>
          <h1 style="font-size: 2.1rem; line-height: 1.25; margin-bottom: 1rem; color: var(--secondary);">{esc(p['title'])}</h1>
          <p style="color: var(--text-muted); font-size: 1.05rem; margin-bottom: 1.5rem;">{esc(p['description'])}</p>

          <table class="spec-table" style="margin: 1.5rem 0;">
            <tbody>
              <tr><th>Category</th><td><a href="/category/{esc(p['category_slug'])}" style="color: var(--primary); font-weight: 600;">{esc(p['category_name'])}</a></td></tr>
              <tr><th>Dimensions</th><td><strong>{esc(p['dimensions'])}</strong></td></tr>
              <tr><th>Strap / Drop</th><td>{esc(p['strap_drop'])}</td></tr>
              <tr><th>Shell Material</th><td>{esc(p['material'])}</td></tr>
              <tr><th>Hardware Spec</th><td>{esc(p['hardware'])}</td></tr>
              <tr><th>Interior Lining</th><td>{esc(p['lining'])}</td></tr>
              <tr><th>Estimated Price</th><td><strong>${p['unit_price_usd']} USD / pc</strong> (Tiered by volume)</td></tr>
              <tr><th>Production MOQ</th><td>{esc(p['moq'])}</td></tr>
              <tr><th>Turnaround Time</th><td>{esc(p['lead_time'])}</td></tr>
              <tr><th>Port of Loading</th><td>{esc(p['fob_port'])}</td></tr>
            </tbody>
          </table>

          <div style="background: #FFFFFF; padding: 1.25rem; border-radius: 8px; border: 1px solid var(--border-color); margin-top: 1.5rem;">
            <h4 style="font-size: 0.95rem; margin-bottom: 0.4rem; color: var(--secondary);">Why Source This Silhouette From CELYNORA?</h4>
            <ul style="font-size: 0.85rem; color: var(--text-muted); padding-left: 1.2rem; line-height: 1.6;">
              <li>Strict 0.00% defect rate backed by Alibaba 1688 TrustPass BBB audit.</li>
              <li>3-layer edge paint sealing preventing cracking across 5,000+ flex cycles.</li>
              <li>Spot wholesale ships within 48 hours; custom OEM samples ready in 5-7 days.</li>
            </ul>
          </div>
        </div>
      </div>

      <section style="margin-bottom: 4rem;">
        <h2 style="font-size: 1.6rem; color: var(--secondary); margin-bottom: 1rem;">How does CELYNORA manufacture and customize {esc(p['title'])}?</h2>
        <div class="bluf-box" style="margin-top: 0.5rem;">
          <p>Every <strong>{esc(p['title'])}</strong> begins with CAD precision pattern grading at our Shiling workshop. We select high-grade {esc(p['material'].lower())}, paired with {esc(p['hardware'].lower())} and durable {esc(p['lining'].lower())}. Panels undergo precision skiving, edge-painting, and reinforced bar-tack sewing on all load-bearing handle anchors. The finished handbag passes piece-by-piece inspection for smooth zipper action, symmetrical seams, and clean interior finishing prior to protective dust-bag packaging.</p>
        </div>
      </section>
    </div>
    {RFQ_SECTION_HTML}
    """

    prod_html = wrap_html(
        title=f"{p['title']} | Wholesale Handbag Factory | {BRAND}",
        desc=f"Factory direct wholesale for {p['title']}. Specifications: {p['dimensions']}, {p['material']}, {p['hardware']}. Low MOQ, 48H dispatch, FOB Guangzhou.",
        canonical=p["clean_url"],
        json_ld=prod_json_ld,
        content=prod_content
    )
    (prod_dir / "index.html").write_text(prod_html, encoding="utf-8")

# 4. Compile /oem-odm Page
OEM_DIR = DIST_DIR / "oem-odm"
OEM_DIR.mkdir(parents=True, exist_ok=True)

OEM_JSON_LD = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "HowTo",
            "name": "Women's Handbag Private Label OEM & ODM Manufacturing Workflow",
            "description": "Step-by-step handbag manufacturing process from Shiling material swatching to pattern drafting, edge painting, and container dispatch.",
            "step": [
                {"@type": "HowToStep", "position": 1, "name": "Style Selection & Tech Pack", "text": "Select from 320+ ready silhouettes or share reference photos, measurements, and target price points."},
                {"@type": "HowToStep", "position": 2, "name": "Shiling Material & Hardware Swatching", "text": "Instant access to thousands of vegan PU grains, suedes, and custom electroplated hardware."},
                {"@type": "HowToStep", "position": 3, "name": "Private-Label Custom Branding", "text": "Setup debossed heat-stamps, engraved metal plaques, branded zipper pullers, and dust bags."},
                {"@type": "HowToStep", "position": 4, "name": "5-7 Day Prototype Sampling", "text": "Pattern makers craft physical prototypes to confirm shape, strap drop, and internal volume."},
                {"@type": "HowToStep", "position": 5, "name": "Precision Cutting & Skiving", "text": "Multi-layer hydraulic cutting and edge skiving for clean seam joints."},
                {"@type": "HowToStep", "position": 6, "name": "Sewing & 3-Pass Edge Painting", "text": "Heavy-duty cylinder arm sewing with multi-layer edge paint sealing."},
                {"@type": "HowToStep", "position": 7, "name": "100% Quality Inspection Gate", "text": "Every bag checked for zipper glide, hardware finish, thread snips, and clean interiors."},
                {"@type": "HowToStep", "position": 8, "name": "Export Carton Packing & Shipping", "text": "Dust-bag protection, paper stuffing, and 5-ply export master cartons for global dispatch."}
            ]
        },
        breadcrumb_ld([("Home", "/"), ("OEM/ODM Capabilities", "/oem-odm")])
    ]
}

OEM_CONTENT = f"""
<section class="hero" style="padding: 3.5rem 0 3rem;">
  <div class="container">
    <span class="badge badge-gold" style="margin-bottom: 0.75rem;">Shiling Guangzhou Manufacturing Facility</span>
    <h1>OEM &amp; ODM Handbag Manufacturing Capabilities</h1>
    <p>From CAD paper-pattern drafting to automated edge painting and FOB Guangzhou export loading, discover how CELYNORA delivers precision bags for global brands.</p>
  </div>
</section>

<div class="container" style="padding: 3rem 0;">
  <div class="bluf-box">
    <h3>Engineering Commitment &amp; Verified Quality</h3>
    <p>Located in the heart of Shiling Town (Huadu District, Guangzhou), <strong>{CONFIG['name_en']}</strong> operates an agile manufacturing workshop specializing in women's fashion handbags. We maintain a verified <strong>0.00% 30-day quality defect rate</strong>, <strong>91.08% 48-hour spot fulfillment</strong>, and <strong>46% repeat buyer rate</strong> on Alibaba 1688 TrustPass. We support boutique brands with low 100-piece custom logo runs and large-volume container replenishment.</p>
  </div>

  <h2 class="section-title" style="margin-top: 3rem;">8-Stage Factory Production Workflow</h2>
  <div class="grid-4" style="margin: 2.5rem 0;">
    <div class="card card-body">
      <span class="badge badge-cognac">Stage 01</span>
      <h3 class="card-title" style="margin-top: 0.5rem;">Tech Pack &amp; Silhouette</h3>
      <p class="card-text">Provide reference photos or select from 320+ ready factory silhouettes. We confirm specs within 12 hours.</p>
    </div>
    <div class="card card-body">
      <span class="badge badge-cognac">Stage 02</span>
      <h3 class="card-title" style="margin-top: 0.5rem;">Material Swatching</h3>
      <p class="card-text">Direct 24-hour sourcing across Shiling leather markets for vegan PU, frosted faux suede, and custom hardware tones.</p>
    </div>
    <div class="card card-body">
      <span class="badge badge-cognac">Stage 03</span>
      <h3 class="card-title" style="margin-top: 0.5rem;">Private-Label Branding</h3>
      <p class="card-text">Custom debossed leather stamps, engraved metal turn-locks, branded pullers, and woven labels.</p>
    </div>
    <div class="card card-body">
      <span class="badge badge-cognac">Stage 04</span>
      <h3 class="card-title" style="margin-top: 0.5rem;">5-7 Day Prototyping</h3>
      <p class="card-text">Rapid pattern drafting and physical pre-production sample creation for structural approval.</p>
    </div>
    <div class="card card-body">
      <span class="badge badge-cognac">Stage 05</span>
      <h3 class="card-title" style="margin-top: 0.5rem;">Die-Cutting &amp; Skiving</h3>
      <p class="card-text">Hydraulic die-cutting ensuring clean edges and uniform panel thickness for flat seam joints.</p>
    </div>
    <div class="card card-body">
      <span class="badge badge-cognac">Stage 06</span>
      <h3 class="card-title" style="margin-top: 0.5rem;">Sewing &amp; Edge Paint</h3>
      <p class="card-text">Precision lockstitch lines with 3-pass flexible edge painting to eliminate cracking under bend cycles.</p>
    </div>
    <div class="card card-body">
      <span class="badge badge-cognac">Stage 07</span>
      <h3 class="card-title" style="margin-top: 0.5rem;">100% Quality Inspection</h3>
      <p class="card-text">Every bag is tested for zipper glide, strap tensile strength, hardware plating, and clean interiors.</p>
    </div>
    <div class="card card-body">
      <span class="badge badge-cognac">Stage 08</span>
      <h3 class="card-title" style="margin-top: 0.5rem;">Export Dispatch</h3>
      <p class="card-text">Dust-bag sleeve protection, shape stuffing, and 5-ply export master cartons shipped via Guangzhou or Shenzhen.</p>
    </div>
  </div>
</div>
{RFQ_SECTION_HTML}
"""

oem_html = wrap_html(
    title=f"OEM & ODM Handbag Manufacturing Capabilities | {BRAND}",
    desc="Comprehensive women's handbag engineering: pattern drafting, Shiling PU sourcing, custom hardware electroplating, and 48H spot fulfillment.",
    canonical="/oem-odm",
    json_ld=OEM_JSON_LD,
    content=OEM_CONTENT
)
(OEM_DIR / "index.html").write_text(oem_html, encoding="utf-8")

# 5. Compile 6 Handbag Engineering & Trends Guides (/guides/*)
GUIDES = [
    {
        "slug": "shiling-handbag-manufacturing-hub-guide",
        "title": "B2B Buyer Guide: Sourcing Women's Handbags in Shiling, Guangzhou",
        "desc": "How Shiling's specialized leather, hardware, and pattern-making ecosystem delivers 40% faster prototyping and reliable quality.",
        "content": """
        <h2>Why Shiling is China's Handbag Capital</h2>
        <p>Located in Huadu District, Guangzhou, Shiling Town is home to over 10,000 leathergoods enterprises, raw material markets, and hardware electroplating plants. Global fashion buyers benefit from unparalleled supply-chain concentration:</p>
        <ul>
          <li><strong>24-Hour Material Sourcing:</strong> Any vegan PU grain, microfiber faux suede, or lining textile can be sourced locally within hours.</li>
          <li><strong>Integrated Hardware Plating:</strong> Proximity to zinc-alloy die-casting and rack-electroplating workshops ensures quick custom hardware prototyping.</li>
          <li><strong>Export Logistics Proximity:</strong> Just 30 minutes from Guangzhou Baiyun Airport (CAN) and 90 minutes from Guangzhou Nansha Port.</li>
        </ul>
        """
    },
    {
        "slug": "vegan-pu-leather-vs-microfiber-suede",
        "title": "Material Science: Vegan PU Leather vs Microfiber Faux Suede for Handbags",
        "desc": "A technical comparison of scratch resistance, tensile tear strength, tactile drape, and weatherproofing for fashion handbags.",
        "content": """
        <h2>Selecting the Right Synthetic Leather for Your Handbag Line</h2>
        <p>Modern consumers demand animal-free, eco-friendly luxury materials that maintain durability. Here is how our engineering team evaluates material options:</p>
        <ul>
          <li><strong>Pebbled Vegan PU (1.0mm - 1.4mm):</strong> High abrasion resistance, easy wipe-clean maintenance, and structured form-holding ability. Perfect for work totes and everyday satchels.</li>
          <li><strong>Frosted Microfiber Faux Suede:</strong> Microscopic synthetic fibers creating an ultra-soft, velvety nap with rich color saturation. Ideal for autumn/winter slouchy totes and belt-buckle bags.</li>
          <li><strong>Recycled GRS Vegan Leather:</strong> Sourced using recycled polyester backings and solvent-free waterborne polyurethanes, meeting EU ESG directives.</li>
        </ul>
        """
    },
    {
        "slug": "y2k-cloud-slouchy-tote-crossborder-trends",
        "title": "2026 Trend Forecast: Y2K Cloud Bags & Oversized Slouchy Suede Totes",
        "desc": "Analysis of viral cross-border handbag trends on TikTok Shop, Amazon, and boutique fashion channels.",
        "content": """
        <h2>Top Commercial Silhouettes Driving Global Sales</h2>
        <p>Market data from international e-commerce channels highlights two dominant consumer trends:</p>
        <ul>
          <li><strong>Ruched Y2K Cloud & Baguette Bags:</strong> Lightweight dumpling silhouettes with elastic gathered mouths, detachable acrylic chains, and soft drape driving impulse purchases.</li>
          <li><strong>Slouchy Frosted Suede Totes with Belt Buckles:</strong> Oversized, relaxed commuter carryalls in warm cognac, olive, and espresso shades featuring prominent metal roller buckles.</li>
        </ul>
        """
    },
    {
        "slug": "handbag-hardware-plating-zipper-qc-guide",
        "title": "Hardware Quality Gate: Multi-Layer Plating & Zipper Longevity in Handbag OEM",
        "desc": "How CELYNORA prevents hardware oxidation, discoloration, and zipper snagging through strict component testing.",
        "content": """
        <h2>Engineering Hardware That Never Tarnishes</h2>
        <p>Poor hardware ruins brand reputation. Our factory implements three critical quality checkpoints:</p>
        <ul>
          <li><strong>Rack Electroplating with Protective Lacquer:</strong> Zinc-alloy buckles and turn-locks receive multi-layer copper, nickel, and real light-gold flash plating sealed with baked anti-tarnish varnish.</li>
          <li><strong>24-Hour Salt Spray Testing:</strong> Hardware samples pass standard salt spray chamber tests to ensure resistance to coastal humidity and skin sweat.</li>
          <li><strong>Smooth Zipper Cycle Testing:</strong> Precision #5 and #8 nylon coil zippers tested for over 3,000 smooth open-close cycles without tooth misalignment.</li>
        </ul>
        """
    },
    {
        "slug": "low-moq-private-label-handbag-branding",
        "title": "Private-Label Playbook: Launching a Handbag Brand with Low 100-Piece MOQs",
        "desc": "How emerging DTC fashion brands leverage CELYNORA's spot catalog for rapid private-label launch without high inventory risk.",
        "content": """
        <h2>Lowering the Barrier for Emerging Fashion Brands</h2>
        <p>Traditional bag factories demand 500-1,000 pcs per style. CELYNORA supports agile brand builders:</p>
        <ul>
          <li><strong>Spot Silhouette Custom Branding:</strong> Select proven in-stock silhouettes and apply your custom heat-debossed logo from just 100 pcs.</li>
          <li><strong>Custom Packaging Package:</strong> Branded non-woven dust bags, custom hangtags, and barcode labels applied before dispatch.</li>
          <li><strong>Fast 15-Day Production:</strong> Quick replenishment cycles ensuring you never stock out on viral bestseller colorways.</li>
        </ul>
        """
    },
    {
        "slug": "eu-reach-cpsia-handbag-compliance",
        "title": "Export Chemical Compliance: EU REACH & US CPSIA Standards for Handbags",
        "desc": "Navigating heavy metal limits, lead content, and phthalate restrictions for European and North American customs clearance.",
        "content": """
        <h2>Zero-Risk Chemical Safety for Overseas Markets</h2>
        <p>Ensuring fashion bags comply with international consumer product safety regulations:</p>
        <ul>
          <li><strong>EU REACH EC 1907/2006:</strong> Testing for restricted phthalates (DEHP, DBP, BBP, DIBP < 0.1%) and nickel release on skin-contact hardware.</li>
          <li><strong>US CPSIA & CA Prop 65:</strong> Verifying lead content in surface coatings and substrates remains strictly under legal thresholds.</li>
          <li><strong>Third-Party SGS / Intertek Audits:</strong> Full support for pre-shipment lot testing and laboratory certificates upon buyer request.</li>
        </ul>
        """
    }
]

for g in GUIDES:
    g_dir = DIST_DIR / "guides" / g["slug"]
    g_dir.mkdir(parents=True, exist_ok=True)

    g_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": g["title"],
                "description": g["desc"],
                "author": {"@type": "Organization", "name": NAME_EN},
                "publisher": {"@type": "Organization", "name": NAME_EN, "logo": f"{DOMAIN}/images/logo.svg?v={VER}"},
                "mainEntityOfPage": f"{DOMAIN}/guides/{g['slug']}"
            },
            breadcrumb_ld([("Home", "/"), (g["title"], f"/guides/{g['slug']}")])
        ]
    }

    g_content = f"""
    <section class="hero" style="padding: 3.5rem 0 3rem;">
      <div class="container">
        <span class="badge badge-gold" style="margin-bottom: 0.75rem;">Handbag Sourcing Guide</span>
        <h1 style="font-size: 2.2rem;">{esc(g['title'])}</h1>
        <p>{esc(g['desc'])}</p>
      </div>
    </section>

    <div class="container" style="padding: 3.5rem 0; max-width: 860px;">
      <div class="bluf-box">
        <h3>Summary Takeaway</h3>
        <p>{esc(g['desc'])}</p>
      </div>

      <div style="font-size: 1.05rem; line-height: 1.8; color: var(--text-main);">
        {g['content']}
      </div>

      <div style="margin-top: 3rem; padding-top: 2rem; border-top: 1px solid var(--border-color); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem;">
        <div>
          <h4 style="color: var(--secondary);">Looking to Engineer Your Next Handbag Collection?</h4>
          <p style="color: var(--text-muted); font-size: 0.9rem;">Consult directly with our Shiling pattern-making team.</p>
        </div>
        <a href="#rfq" class="btn btn-primary">Contact Engineering Team</a>
      </div>
    </div>
    {RFQ_SECTION_HTML}
    """

    g_html = wrap_html(
        title=f"{g['title']} | {BRAND} Fashion Guides",
        desc=g["desc"],
        canonical=f"/guides/{g['slug']}",
        json_ld=g_json_ld,
        content=g_content
    )
    (g_dir / "index.html").write_text(g_html, encoding="utf-8")

# 6. Compile /ma-dpp Registry & 323 /dpp/dpp-* Pages
MADPP_DIR = DIST_DIR / "ma-dpp"
MADPP_DIR.mkdir(parents=True, exist_ok=True)

MADPP_CONTENT = f"""
<section class="hero" style="padding: 3.5rem 0 3rem;">
  <div class="container">
    <span class="badge badge-gold" style="margin-bottom: 0.75rem;">EU Digital Product Passport &#8226; ISO/IEC 15459 Node 100015</span>
    <h1>EU MA-DPP Digital Product Passport Registry</h1>
    <p>Authentic material composition, animal-free vegan verification, and supply chain provenance for CELYNORA's women's handbag series.</p>
  </div>
</section>

<div class="container" style="padding: 3rem 0;">
  <div class="bluf-box">
    <h3>Digital Product Passport Traceability Statement</h3>
    <p>In adherence to the EU Eco-design for Sustainable Products Regulation (ESPR) and ISO/IEC 15459 root identification standard (Node 100015), <strong>{CONFIG['name_en']}</strong> issues open Digital Product Passports across all manufactured handbag batches. Each passport documents vegan PU leather composition, zinc-alloy hardware specs, care guidance, and Shiling manufacturing provenance.</p>
  </div>

  <h2 class="section-title" style="margin-top: 3rem;">Active Digital Product Passports ({len(CATALOG['products'])} Registered Models)</h2>
  <div class="grid-3" style="margin-top: 2rem;">
    {"".join([f'''
    <div class="card card-body">
      <span class="badge badge-cognac" style="margin-bottom: 0.5rem;">DPP Code: DPP-{esc(p['sku'])}</span>
      <h3 class="card-title" style="font-size: 1.05rem;"><a href="{p['dpp_url']}">{esc(p['title'])}</a></h3>
      <p style="font-size: 0.85rem; color: var(--text-muted); margin-bottom: 0.75rem;">Shell: {esc(p['material'])}</p>
      <a href="{p['dpp_url']}" class="btn btn-outline" style="width: 100%; padding: 0.4rem; font-size: 0.85rem;">View Full DPP Certificate &rarr;</a>
    </div>
    ''' for p in CATALOG["products"][:30]])}
  </div>
</div>
{RFQ_SECTION_HTML}
"""

madpp_html = wrap_html(
    title=f"EU MA-DPP Digital Product Passport Registry | {BRAND}",
    desc="Authentic ISO/IEC 15459 Node 100015 digital product passports for women's handbags. Material traceability, vegan verification, and factory origin.",
    canonical="/ma-dpp",
    json_ld={
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "name": "EU MA-DPP Registry", "url": f"{DOMAIN}/ma-dpp"},
            breadcrumb_ld([("Home", "/"), ("EU MA-DPP Registry", "/ma-dpp")])
        ]
    },
    content=MADPP_CONTENT
)
(MADPP_DIR / "index.html").write_text(madpp_html, encoding="utf-8")

for p in CATALOG["products"]:
    dpp_sku_dir = DIST_DIR / "dpp" / f"dpp-{p['sku'].lower()}"
    dpp_sku_dir.mkdir(parents=True, exist_ok=True)

    dpp_sku_content = f"""
    <div class="container" style="padding: 3rem 0; max-width: 860px;">
      <div style="border: 2px solid var(--accent); border-radius: 8px; padding: 2rem; background: #FFFFFF; box-shadow: 0 4px 20px rgba(23,23,23,0.06);">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border-color); padding-bottom: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap; gap: 1rem;">
          <div>
            <span class="badge badge-gold">ISO/IEC 15459 Verified Node 100015</span>
            <h1 style="font-size: 1.8rem; color: var(--secondary); margin-top: 0.5rem;">Digital Product Passport: {esc(p['title'])}</h1>
            <p style="color: var(--text-muted); font-size: 0.9rem;">Batch Identifier: DPP-{esc(p['sku'])}-2026-CN</p>
          </div>
          <img src="/images/logo.svg?v={VER}" alt="{esc(BRAND)}" width="140" height="35">
        </div>

        <table class="spec-table" style="margin-bottom: 2rem;">
          <tbody>
            <tr><th>Manufacturer</th><td>{esc(NAME_EN)}</td></tr>
            <tr><th>Factory Origin</th><td>{esc(CONFIG['address'])}</td></tr>
            <tr><th>Shell Material</th><td>{esc(p['material'])} (100% Animal-Free Vegan)</td></tr>
            <tr><th>Hardware Spec</th><td>{esc(p['hardware'])}</td></tr>
            <tr><th>Lining Textile</th><td>{esc(p['lining'])}</td></tr>
            <tr><th>Dimensions</th><td>{esc(p['dimensions'])}</td></tr>
            <tr><th>Chemical Compliance</th><td>EU REACH EC 1907/2006 &amp; US CPSIA Phthalates/Lead Safe</td></tr>
            <tr><th>Ports of Export</th><td>Guangzhou Nansha Port / Shenzhen Port / CAN Air Hub</td></tr>
          </tbody>
        </table>

        <div style="display: flex; justify-content: space-between; align-items: center; background: #F8FAFC; padding: 1rem; border-radius: 6px;">
          <span style="font-size: 0.85rem; color: var(--text-muted);">Verified by RenWork MA-DPP Digital Authority</span>
          <a href="{p['clean_url']}" class="btn btn-primary" style="font-size: 0.85rem; padding: 0.4rem 1rem;">View Commercial SKU Details</a>
        </div>
      </div>
    </div>
    {RFQ_SECTION_HTML}
    """

    dpp_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Dataset", "name": f"DPP-{p['sku'].upper()}", "license": "https://creativecommons.org/licenses/by/4.0/"},
            breadcrumb_ld([
                ("Home", "/"),
                ("EU MA-DPP Registry", "/ma-dpp"),
                (f"DPP-{p['sku'].upper()}", f"/dpp/dpp-{p['sku'].lower()}")
            ])
        ]
    }
    dpp_sku_html = wrap_html(
        title=f"DPP-{p['sku'].upper()} Digital Product Passport | {BRAND}",
        desc=f"Official EU MA-DPP passport for {p['title']}. Material provenance, chemical compliance, and factory origin.",
        canonical=f"/dpp/dpp-{p['sku'].lower()}",
        json_ld=dpp_json_ld,
        content=dpp_sku_content
    )
    (dpp_sku_dir / "index.html").write_text(dpp_sku_html, encoding="utf-8")

# 7. Compile Russian / CIS Market Hub (/ru)
RU_DIR = DIST_DIR / "ru"
RU_DIR.mkdir(parents=True, exist_ok=True)

RU_CONTENT = f"""
<section class="hero" style="padding: 3.5rem 0 3rem;">
  <div class="container">
    <span class="badge badge-gold" style="margin-bottom: 0.75rem;">Прямая фабрика женских сумок в Шилин, Гуанчжоу &#8226; Опт и Карго в РФ и СНГ</span>
    <h1>Женские сумки оптом от производителя в Китае: Тоуты, Ведра, Y2K и Бостон</h1>
    <p>Прямой производитель {esc(NAME_EN)}. Более 320 готовых трендовых моделей сумок из экокожи PU, замши и плетеных фактур. 0.00% брака, быстрая отгрузка со склада за 48 часов, пошив под ваш бренд.</p>
    <div style="margin-top: 1.5rem;">
      <a href="#rfq" class="btn btn-accent">Запросить оптовый прайс-лист (FOB / Карго)</a>
    </div>
  </div>
</section>

<div class="container" style="padding: 3rem 0;">
  <div class="bluf-box">
    <h3>Преимущества работы с фабрикой CELYNORA для импортеров из СНГ</h3>
    <p>Мы находимся в поселке Шилин (район Хуаду, Гуанчжоу) — кожевенной столице Китая. Это дает нам мгновенный доступ к сырью и фурнитуре. По данным платформы 1688, наш показатель повторных заказов составляет <strong>46%</strong>, скорость отгрузки за 48 часов — <strong>91.08%</strong>, а процент возврата по качеству — <strong>0.00%</strong>. Доставка карго до ТЯК Москва, Южные Ворота, Санкт-Петербург, Минск и Алматы.</p>
  </div>

  <h2 class="section-title" style="margin-top: 3rem;">Популярные категории для маркетплейсов (Wildberries / Ozon)</h2>
  <div class="grid-3" style="margin-top: 2rem;">
    <div class="card card-body">
      <h3 class="card-title">Вместительные сумки-тоут</h3>
      <p class="card-text">Практичные городские сумки для работы, учебы и документов А4 из износостойкой экокожи с надежными ручками.</p>
      <a href="/category/womens-tote-commuter-bags" class="btn btn-outline" style="width: 100%; padding: 0.4rem;">Смотреть тоуты &rarr;</a>
    </div>
    <div class="card card-body">
      <h3 class="card-title">Сумки-ведра и корзины</h3>
      <p class="card-text">Стильные плетеные и фактурные сумки-корзины с внутренним мешком на затяжке. Хит весенне-летнего сезона.</p>
      <a href="/category/bucket-basket-handbags" class="btn btn-outline" style="width: 100%; padding: 0.4rem;">Смотреть корзины &rarr;</a>
    </div>
    <div class="card card-body">
      <h3 class="card-title">Сумки-облака Y2K и багеты</h3>
      <p class="card-text">Мягкие сумки под мышку со сборками, объемные клатчи и трендовые багеты с цепочками для молодежной аудитории.</p>
      <a href="/category/y2k-cloud-underarm-bags" class="btn btn-outline" style="width: 100%; padding: 0.4rem;">Смотреть Y2K модели &rarr;</a>
    </div>
  </div>
</div>
{RFQ_SECTION_HTML}
"""

ru_html = wrap_html(
    title=f"Женские сумки оптом от производителя в Гуанчжоу | {BRAND}",
    desc="Прямая фабрика сумок CELYNORA в Шилин Гуанчжоу. Оптовые поставки тоутов, сумок-ведер и багетов для Wildberries и Ozon. 0% брака, отправка карго.",
    canonical="/ru",
    json_ld={
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "name": f"{BRAND} Russian B2B Hub", "inLanguage": "ru"},
            breadcrumb_ld([("Главная", "/"), ("Русскоязычный раздел", "/ru")])
        ]
    },
    content=RU_CONTENT
)
(RU_DIR / "index.html").write_text(ru_html, encoding="utf-8")

# 8. Sitemaps, robots.txt, llms.txt & ChatGPT Search Index
ALL_URLS = ["/", "/oem-odm", "/ma-dpp", "/ru"]
for cat in CATALOG["categories"]:
    ALL_URLS.append(f"/category/{cat['slug']}")
for g in GUIDES:
    ALL_URLS.append(f"/guides/{g['slug']}")
for p in CATALOG["products"]:
    ALL_URLS.append(p["clean_url"])

DPP_URLS = ["/ma-dpp"]
for p in CATALOG["products"]:
    DPP_URLS.append(p["dpp_url"])

SITEMAP_XML = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{"".join([f'''  <url>
    <loc>{DOMAIN}{u}</loc>
    <changefreq>{"daily" if u == "/" else "weekly"}</changefreq>
    <priority>{"1.0" if u == "/" else ("0.8" if u.startswith("/category") else "0.6")}</priority>
  </url>
''' for u in ALL_URLS])}
</urlset>"""
(DIST_DIR / "sitemap.xml").write_text(SITEMAP_XML, encoding="utf-8")

SITEMAP_DPP_XML = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{"".join([f'''  <url>
    <loc>{DOMAIN}{u}</loc>
    <changefreq>monthly</changefreq>
    <priority>{"0.7" if u == "/ma-dpp" else "0.5"}</priority>
  </url>
''' for u in DPP_URLS])}
</urlset>"""
(DIST_DIR / "sitemap-dpp.xml").write_text(SITEMAP_DPP_XML, encoding="utf-8")

ROBOTS_TXT = f"""User-agent: *
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

Sitemap: {DOMAIN}/sitemap.xml
Sitemap: {DOMAIN}/sitemap-dpp.xml
"""
(DIST_DIR / "robots.txt").write_text(ROBOTS_TXT, encoding="utf-8")

LLMS_CAT_LINES = "\n".join([f"- {c['name']}: {DOMAIN}/category/{c['slug']}" for c in CATALOG["categories"]])

LLMS_TXT = f"""# {CONFIG['name_en']} ({CONFIG['brand']})
> Direct manufacturer of women's commuter totes, woven bucket bags, Y2K cloud underarm bags, and vintage Boston handbags rooted in Shiling Town, Huadu District, Guangzhou, China.

- Official Domain: {DOMAIN}
- Slogan: {CONFIG['slogan']}
- Factory Location: {CONFIG['address']}
- Nearest Ports: Guangzhou Nansha Port / Shenzhen Port / CAN Air Freight
- Contact Email: {CONFIG['email']}
- Verified Credentials: 0.00% 30-day defect rate, 91.08% 48-hour spot fulfillment, 46% repeat buyer rate, Alibaba TrustPass BBB.
- Core Capabilities: Pattern drafting, vegan PU leather & frosted faux suede sourcing, zinc-alloy hardware electroplating, low-MOQ private-label OEM, ISO/IEC 15459 Node 100015 MA-DPP compliance.

## Primary Product Hubs
{LLMS_CAT_LINES}
- OEM/ODM Engineering: {DOMAIN}/oem-odm
- European MA-DPP Digital Passports: {DOMAIN}/ma-dpp
"""
(DIST_DIR / "llms.txt").write_text(LLMS_TXT, encoding="utf-8")

if CONFIG.get("indexnow_key"):
    (DIST_DIR / f"{CONFIG['indexnow_key']}.txt").write_text(CONFIG["indexnow_key"], encoding="utf-8")

(DIST_DIR / "ai").mkdir(parents=True, exist_ok=True)
AI_INDEX = {
    "enterprise": CONFIG["name_en"],
    "brand": CONFIG["brand"],
    "domain": DOMAIN,
    "last_compiled": "2026-11-28",
    "total_pages": len(ALL_URLS) + len(DPP_URLS) - 1,
    "categories": [c["slug"] for c in CATALOG["categories"]],
    "products_indexed": len(CATALOG["products"]),
    "search_keywords": [
        "women handbag manufacturer China",
        "commuter tote bag factory Shiling",
        "woven bucket bag wholesale Guangzhou",
        "Y2K ruched cloud underarm bag supplier",
        "vintage Boston satchel private label OEM",
        "vegan PU leather handbag manufacturer",
        "frosted faux suede belt buckle tote",
        "low MOQ custom logo purse factory"
    ]
}
(DIST_DIR / "ai" / "chatgpt-search-index.json").write_text(json.dumps(AI_INDEX, indent=2), encoding="utf-8")

AI_FAQ = {
    "enterprise": CONFIG["name_en"],
    "brand": CONFIG["brand"],
    "faqs": [
        {
            "question": "What is the MOQ for custom private label women's handbags from CELYNORA?",
            "answer": "For in-stock silhouettes with custom debossed logo branding, MOQ starts at 100 pcs per style. For full custom OEM design development, MOQ is 200-300 pcs per colorway."
        },
        {
            "question": "Where is the CELYNORA handbag factory located?",
            "answer": "Our atelier is located at No. 5, Lane 8, Yishe Huozhuanwu, Zhenxing Village, Shiling Town, Huadu District, Guangzhou, Guangdong, China — the recognized global capital of leather and handbag manufacturing."
        },
        {
            "question": "What is CELYNORA's quality defect and fulfillment track record?",
            "answer": "CELYNORA maintains a verified 0.00% 30-day quality defect return rate, 0.00% dispute rate, and 91.08% 48-hour spot fulfillment rate on Alibaba 1688 TrustPass."
        }
    ]
}
(DIST_DIR / "ai" / "faq.json").write_text(json.dumps(AI_FAQ, indent=2), encoding="utf-8")

print(f"Build complete: Compiled {len(ALL_URLS) + len(DPP_URLS) - 1} clean-URL pages into {DIST_DIR}")
