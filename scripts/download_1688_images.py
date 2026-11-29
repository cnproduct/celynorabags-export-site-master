#!/usr/bin/env python3
"""
Download Full-HD 1688 product photos from crawled shop JSONs and normalize to 800x800 RGB JPEGs.
"""
import concurrent.futures
import io
import json
import urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw_crawl"
ORIG_DIR = RAW_DIR / "originals"
NORM_DIR = RAW_DIR / "normalized"
ORIG_DIR.mkdir(parents=True, exist_ok=True)
NORM_DIR.mkdir(parents=True, exist_ok=True)

SOURCES = [("cn", RAW_DIR / "celynora_offers.json")]
SKIP_RE = ("补差价", "打样费", "邮费", "运费", "专属下单链接", "定制链接")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
    "Referer": "https://www.1688.com/",
}


def fetch_image_bytes(url: str) -> bytes | None:
    if not url:
        return None
    if url.startswith("//"):
        url = "https:" + url
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status == 200:
                return resp.read()
    except Exception:
        return None
    return None


def normalize_to_800_rgb(raw_bytes: bytes, orig_path: Path, norm_path: Path) -> tuple[int, int]:
    im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    orig_size = im.size
    im.save(orig_path, format="JPEG", quality=93, optimize=True)

    # Fit cleanly inside 800x800 white studio canvas if non-square, or resize directly if square
    w, h = im.size
    if abs(w - h) <= 6:
        out = im.resize((800, 800), Image.Resampling.LANCZOS)
    else:
        im.thumbnail((800, 800), Image.Resampling.LANCZOS)
        out = Image.new("RGB", (800, 800), (255, 255, 255))
        out.paste(im, ((800 - im.width) // 2, (800 - im.height) // 2))
    out.save(norm_path, format="JPEG", quality=92, optimize=True)
    return orig_size


def process_item(task):
    prefix, idx, offer = task
    key = f"{prefix}-{idx:03d}"
    orig_path = ORIG_DIR / f"{key}.jpg"
    norm_path = NORM_DIR / f"{key}.jpg"

    if norm_path.exists() and norm_path.stat().st_size > 4000 and orig_path.exists():
        return {
            "key": key,
            "source": prefix,
            "index": idx,
            "title": offer["title"],
            "price": offer.get("price", ""),
            "sales": offer.get("sales", ""),
            "page": offer.get("page", 1),
            "hd_img": offer.get("hd_img", ""),
            "thumb_img": offer.get("thumb_img", ""),
            "orig_path": str(orig_path),
            "norm_path": str(norm_path),
            "status": "CACHED",
        }

    data = fetch_image_bytes(offer.get("hd_img", ""))
    used_url = offer.get("hd_img", "")
    if data:
        try:
            Image.open(io.BytesIO(data)).verify()
        except Exception:
            data = None

    if not data:
        used_url = offer.get("thumb_img", "")
        data = fetch_image_bytes(used_url)

    if not data:
        return {
            "key": key,
            "source": prefix,
            "index": idx,
            "title": offer["title"],
            "status": "FAILED",
        }

    try:
        orig_w, orig_h = normalize_to_800_rgb(data, orig_path, norm_path)
    except Exception as e:
        return {
            "key": key,
            "source": prefix,
            "index": idx,
            "title": offer["title"],
            "status": f"DECODE_ERR:{e}",
        }

    return {
        "key": key,
        "source": prefix,
        "index": idx,
        "title": offer["title"],
        "price": offer.get("price", ""),
        "sales": offer.get("sales", ""),
        "page": offer.get("page", 1),
        "hd_img": offer.get("hd_img", ""),
        "thumb_img": offer.get("thumb_img", ""),
        "used_url": used_url,
        "orig_dims": [orig_w, orig_h],
        "orig_path": str(orig_path),
        "norm_path": str(norm_path),
        "bytes": norm_path.stat().st_size,
        "status": "OK",
    }


def main():
    tasks = []
    for prefix, jpath in SOURCES:
        if not jpath.exists():
            print(f"[SKIP] Missing {jpath}")
            continue
        data = json.loads(jpath.read_text(encoding="utf-8"))
        offers = [o for o in data.get("offers", []) if not any(k in o["title"] for k in SKIP_RE)]
        print(f"[LOAD] {prefix}: {len(offers)} offers from {jpath.name}")
        for idx, off in enumerate(offers, 1):
            tasks.append((prefix, idx, off))

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        for res in pool.map(process_item, tasks):
            results.append(res)

    ok_cnt = sum(1 for r in results if r["status"] in ("OK", "CACHED"))
    fail_cnt = sum(1 for r in results if r["status"] not in ("OK", "CACHED"))
    manifest = {
        "total": len(results),
        "ok": ok_cnt,
        "failed": fail_cnt,
        "items": results,
    }
    manifest_path = RAW_DIR / "downloaded_images_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"DONE download: total={len(results)} ok={ok_cnt} failed={fail_cnt} -> {manifest_path}")
    if fail_cnt > 0:
        for r in results:
            if r["status"] not in ("OK", "CACHED"):
                print("  FAILED:", r)


if __name__ == "__main__":
    main()
