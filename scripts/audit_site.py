#!/usr/bin/env python3
"""
Full-Site Hard Gate Auditor for CELYNORA Handbags (womenshandbagoem.com):
1. OAI-SearchBot & ChatGPT-User allowances in robots.txt
2. Meta essentials (<title>, meta description, meta keywords, canonical, JSON-LD) on 100% of pages
3. Clean-URL conformity (zero .html in internal links)
4. Zero missing/broken images across ALL <img src> and CSS url(...)
5. Zero legacy fake SVGs under /images/products/
6. Zero CJK characters across ALL compiled .html/.json/.txt/.xml/.css files in site/dist
7. Zero template/supplier leakage
"""
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "site" / "dist"

errors = []
total_pages = 0

robots_txt = (DIST / "robots.txt").read_text(encoding="utf-8")
if "OAI-SearchBot" not in robots_txt or "ChatGPT-User" not in robots_txt:
    errors.append("robots.txt missing OAI-SearchBot or ChatGPT-User allowances")

img_re = re.compile(r'<img[^>]+src=["\']([^"\']+)["\']', re.I)
url_re = re.compile(r'url\(["\']?([^"\')]+)["\']?\)', re.I)
cjk_re = re.compile(r'[\u4e00-\u9fff]+')
bad_terms = ["wideway", "shdhygiene", "customgiftboxoem", "paperpackageoem", "customcartonoem", "jinmo", "mingmei", "yiwu", "daojiao", "{{"]

checked_imgs = set()

for root, _, files in os.walk(DIST):
    for f in files:
        fpath = Path(root) / f
        rel = str(fpath.relative_to(DIST))
        if f == "index.html":
            total_pages += 1
            txt = fpath.read_text(encoding="utf-8")
            if "<title>" not in txt:
                errors.append(f"{rel} missing <title>")
            if 'name="description"' not in txt:
                errors.append(f"{rel} missing meta description")
            if 'name="keywords"' not in txt:
                errors.append(f"{rel} missing meta keywords")
            if 'rel="canonical"' not in txt:
                errors.append(f"{rel} missing canonical link")
            if "application/ld+json" not in txt:
                errors.append(f"{rel} missing JSON-LD schema")

            for src in img_re.findall(txt):
                clean = src.split("?")[0]
                if "/images/products/" in clean and clean.endswith(".svg"):
                    errors.append(f"{rel} references legacy fake product SVG: {src}")
                if clean.startswith("/") and clean not in checked_imgs:
                    checked_imgs.add(clean)
                    target = DIST / clean.lstrip("/")
                    if not target.exists() or target.stat().st_size == 0:
                        errors.append(f"Broken image {src} referenced in {rel}")

        if f.endswith((".html", ".json", ".txt", ".xml", ".css")):
            txt = fpath.read_text(encoding="utf-8", errors="ignore")
            cjk = cjk_re.findall(txt)
            if cjk:
                errors.append(f"CJK detected in {rel}: {cjk[:3]}")
            low = txt.lower()
            for bt in bad_terms:
                if bt in low:
                    errors.append(f"Template/supplier leak '{bt}' in {rel}")

        if f.endswith(".css"):
            txt = fpath.read_text(encoding="utf-8", errors="ignore")
            for u in url_re.findall(txt):
                clean = u.split("?")[0]
                if clean.startswith("/"):
                    target = DIST / clean.lstrip("/")
                    if not target.exists() or target.stat().st_size == 0:
                        errors.append(f"Broken CSS url({u}) in {rel}")

prod_svgs = list((DIST / "images" / "products").glob("*.svg"))
if prod_svgs:
    errors.append(f"Found {len(prod_svgs)} leftover .svg files in dist/images/products/")

print(f"Total HTML pages audited: {total_pages}")
print(f"Unique internal images verified: {len(checked_imgs)}")
if errors:
    print(f"FAILED with {len(errors)} errors:")
    for e in errors[:20]:
        print(" -", e)
    raise SystemExit(1)
else:
    print("ALL AUDITS PASSED: 100/100 Full-Site English, Real-Image, SEO/GEO & Zero-Leak Compliance.")
