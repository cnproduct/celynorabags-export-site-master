#!/usr/bin/env python3
"""
Generate dual-contrast vector brand assets (SVG logos, favicon, manifest)
for Guangzhou Huadu Celynora Bags & Handbags Factory (CELYNORA / womenshandbagoem.com).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
IMG_DIR = SITE_DIR / "images"
PRODUCTS_IMG_DIR = IMG_DIR / "products"

IMG_DIR.mkdir(parents=True, exist_ok=True)
PRODUCTS_IMG_DIR.mkdir(parents=True, exist_ok=True)

with open(ROOT / "celynora_site_config.json", "r", encoding="utf-8") as f:
    CONFIG = json.load(f)

# 1. Dual-Contrast Vector Logos (Cognac #6B3423 + Champagne Brass #C8A165 + Obsidian #171717)
LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 120" width="540" height="120">
  <defs>
    <linearGradient id="celyCognac" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8B452D"/>
      <stop offset="100%" stop-color="#4A2216"/>
    </linearGradient>
    <linearGradient id="celyBrass" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E6C896"/>
      <stop offset="100%" stop-color="#B38A4B"/>
    </linearGradient>
  </defs>
  <!-- Handbag Emblem -->
  <g transform="translate(16, 14)">
    <!-- Arch handle -->
    <path d="M 28 34 C 28 12, 64 12, 64 34" fill="none" stroke="url(#celyBrass)" stroke-width="4.5" stroke-linecap="round"/>
    <!-- Trapezoidal Bag Silhouette -->
    <polygon points="18,34 74,34 84,84 8,84" fill="url(#celyCognac)" stroke="#8B452D" stroke-width="1.5"/>
    <!-- Overlapping Flap -->
    <polygon points="20,34 72,34 66,58 26,58" fill="#4A2216"/>
    <!-- Metallic Turn-Lock Accent -->
    <circle cx="46" cy="58" r="5" fill="url(#celyBrass)" stroke="#8C6627" stroke-width="1"/>
    <rect x="44" y="55" width="4" height="6" rx="1" fill="#4A2216"/>
  </g>
  <text x="122" y="58" font-family="'Cinzel', 'Playfair Display', Georgia, serif" font-size="40" font-weight="700" letter-spacing="4" fill="#171717">CELYNORA</text>
  <text x="125" y="86" font-family="'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="12.5" font-weight="700" letter-spacing="4.5" fill="#6B3423">SHILING HANDBAG OEM / ODM</text>
</svg>"""

LOGO_LIGHT_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 120" width="540" height="120">
  <defs>
    <linearGradient id="celyCognacLight" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#A55438"/>
      <stop offset="100%" stop-color="#6B3423"/>
    </linearGradient>
    <linearGradient id="celyBrassLight" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F3DCB0"/>
      <stop offset="100%" stop-color="#C8A165"/>
    </linearGradient>
  </defs>
  <g transform="translate(16, 14)">
    <path d="M 28 34 C 28 12, 64 12, 64 34" fill="none" stroke="url(#celyBrassLight)" stroke-width="4.5" stroke-linecap="round"/>
    <polygon points="18,34 74,34 84,84 8,84" fill="url(#celyCognacLight)" stroke="#C86E4B" stroke-width="1.5"/>
    <polygon points="20,34 72,34 66,58 26,58" fill="#4A2216"/>
    <circle cx="46" cy="58" r="5" fill="url(#celyBrassLight)" stroke="#E6C896" stroke-width="1"/>
    <rect x="44" y="55" width="4" height="6" rx="1" fill="#171717"/>
  </g>
  <text x="122" y="58" font-family="'Cinzel', 'Playfair Display', Georgia, serif" font-size="40" font-weight="700" letter-spacing="4" fill="#FFFFFF">CELYNORA</text>
  <text x="125" y="86" font-family="'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="12.5" font-weight="700" letter-spacing="4.5" fill="#E6C896">SHILING HANDBAG OEM / ODM</text>
</svg>"""

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <defs>
    <linearGradient id="favBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8B452D"/>
      <stop offset="100%" stop-color="#4A2216"/>
    </linearGradient>
    <linearGradient id="favBrass" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E6C896"/>
      <stop offset="100%" stop-color="#B38A4B"/>
    </linearGradient>
  </defs>
  <rect width="100" height="100" rx="22" fill="#171717"/>
  <g transform="translate(6, 6)">
    <path d="M 28 32 C 28 10, 60 10, 60 32" fill="none" stroke="url(#favBrass)" stroke-width="4.5" stroke-linecap="round"/>
    <polygon points="18,32 70,32 78,76 10,76" fill="url(#favBg)" stroke="#A55438" stroke-width="1.5"/>
    <polygon points="20,32 68,32 62,54 26,54" fill="#3D1A10"/>
    <circle cx="44" cy="54" r="5" fill="url(#favBrass)"/>
  </g>
</svg>"""

(IMG_DIR / "logo.svg").write_text(LOGO_SVG, encoding="utf-8")
(IMG_DIR / "logo-light.svg").write_text(LOGO_LIGHT_SVG, encoding="utf-8")
(IMG_DIR / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
(SITE_DIR / "favicon.ico").write_text(FAVICON_SVG, encoding="utf-8")

# 2. site.webmanifest
MANIFEST = {
    "name": "Guangzhou Huadu Celynora Bags & Handbags Factory - Women's Handbags OEM/ODM",
    "short_name": "CELYNORA Handbags",
    "icons": [
        {"src": "/images/favicon.svg", "sizes": "any", "type": "image/svg+xml"}
    ],
    "theme_color": "#6B3423",
    "background_color": "#FAF7F2",
    "display": "standalone",
    "start_url": "/"
}
(SITE_DIR / "site.webmanifest").write_text(json.dumps(MANIFEST, indent=2), encoding="utf-8")

print("CELYNORA vector brand assets generated successfully.")
