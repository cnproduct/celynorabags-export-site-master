#!/usr/bin/env python3
"""
IndexNow Auto-Submission Script for CELYNORA (womenshandbagoem.com).
Submits all site URLs to Bing & Yandex via the IndexNow protocol.
"""

import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def main():
    config_path = ROOT / "celynora_site_config.json"
    if not config_path.exists():
        print(f"Error: Config not found at {config_path}")
        sys.exit(1)
        
    config = json.loads(config_path.read_text())
    domain = config.get("domain") or config["site"]["domain"]
    indexnow_key = config.get("indexnow_key") or config["site"]["indexnow_key"]
    
    # Read sitemap to get all URLs
    sitemap_path = ROOT / "site" / "dist" / "sitemap.xml"
    if not sitemap_path.exists():
        print(f"Error: sitemap.xml not found at {sitemap_path}. Run build_site.py first.")
        sys.exit(1)
        
    import xml.etree.ElementTree as ET
    tree = ET.parse(sitemap_path)
    root = tree.getroot()
    namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    
    urls = []
    for loc in root.findall('.//ns:loc', namespace):
        urls.append(loc.text)
        
    if not urls:
        print("No URLs found in sitemap.")
        sys.exit(1)
        
    print(f"Submitting {len(urls)} URLs to IndexNow for {domain}...")
    
    payload = {
        "host": domain,
        "key": indexnow_key,
        "keyLocation": f"https://{domain}/{indexnow_key}.txt",
        "urlList": urls
    }
    
    data = json.dumps(payload).encode("utf-8")
    
    endpoints = [
        "https://api.indexnow.org/indexnow",
        "https://www.bing.com/indexnow",
        "https://yandex.com/indexnow"
    ]
    
    for endpoint in endpoints:
        try:
            req = urllib.request.Request(
                endpoint,
                data=data,
                headers={"Content-Type": "application/json; charset=utf-8"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                print(f"[{resp.status}] Success submitting to {endpoint}")
        except urllib.error.HTTPError as e:
            print(f"[{e.code}] Failed submitting to {endpoint}: {e.reason}")
        except Exception as e:
            print(f"[Error] Failed submitting to {endpoint}: {e}")

if __name__ == "__main__":
    main()
