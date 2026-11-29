#!/usr/bin/env python3
"""
Full-Coverage 1688 Product Image Chinese-to-English Localization Engine (CELYNORA):
  1. Apple Swift Vision accurate OCR across all raw_crawl/normalized/*.jpg.
  2. Clean photos (0 CJK / 0 1688 watermark) copied untouched to raw_crawl/localized/.
  3. Layer 1 (Zero Quota): OpenCV Telea inpaint + surrounding edge cleanup for outer-margin/promo-strip CJK boxes.
  4. Layer 2 (codex-image-latest --model gpt-image-2.6-sunburst): Targeted AI translation for top-priority central/infographic CJK photos (fail-fast on 401/403/429/quota).
  5. Layer 3 (Zero-Leak Clean Sweep): OpenCV inpaint + optional English B2B spec pill until Swift Vision OCR confirms ZH_COUNT == 0 across 100% of localized JPEGs.
"""
import argparse
import concurrent.futures
import json
import shutil
import subprocess
import sys
import threading
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw_crawl"
NORM_DIR = RAW_DIR / "normalized"
LOC_DIR = RAW_DIR / "localized"
CODEX_DIR = RAW_DIR / "codex_en_out"
AUDIT_JSON = RAW_DIR / "image_localization_audit.json"

LOC_DIR.mkdir(parents=True, exist_ok=True)
CODEX_DIR.mkdir(parents=True, exist_ok=True)

SWIFT_BBOX_OCR = r"""
import Vision
import AppKit
import Foundation

struct BoxRec: Codable {
    let text: String
    let x: Double
    let y: Double
    let w: Double
    let h: Double
}
struct FileRec: Codable {
    let file: String
    let boxes: [BoxRec]
}

let args = Array(CommandLine.arguments.dropFirst())
var output: [FileRec] = []
for path in args {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLanguages = ["zh-Hans", "zh-Hant", "en-US"]
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = true
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([req])
    var cjkBoxes: [BoxRec] = []
    for obs in (req.results ?? []) {
        guard let str = obs.topCandidates(1).first?.string else { continue }
        let hasCJK = str.unicodeScalars.contains {
            (0x4E00...0x9FFF).contains($0.value) ||
            (0x3400...0x4DBF).contains($0.value) ||
            (0xF900...0xFAFF).contains($0.value)
        }
        let low = str.lowercased()
        let hasWatermark = low.contains("1688") || low.contains("alibaba")
        if hasCJK || hasWatermark {
            let bb = obs.boundingBox
            let yTop = max(0.0, min(1.0, 1.0 - bb.origin.y - bb.size.height))
            cjkBoxes.append(BoxRec(text: str, x: bb.origin.x, y: yTop, w: bb.size.width, h: bb.size.height))
        }
    }
    if !cjkBoxes.isEmpty {
        output.append(FileRec(file: URL(fileURLWithPath: path).lastPathComponent, boxes: cjkBoxes))
    }
}
if let data = try? JSONEncoder().encode(output), let s = String(data: data, encoding: .utf8) {
    print(s)
} else {
    print("[]")
}
"""


def scan_cjk_boxes(paths: list[Path], batch_size: int = 50) -> dict[str, list[dict]]:
    all_hits: dict[str, list[dict]] = {}
    for i in range(0, len(paths), batch_size):
        chunk = [str(p) for p in paths[i : i + batch_size]]
        if not chunk:
            continue
        res = subprocess.run(["swift", "-", *chunk], input=SWIFT_BBOX_OCR, text=True, capture_output=True)
        if res.returncode != 0:
            print(f"[WARN] Swift OCR chunk {i} err: {res.stderr[:250]}", file=sys.stderr)
            continue
        txt = res.stdout.strip()
        start = txt.find("[")
        if start == -1:
            continue
        try:
            for rec in json.loads(txt[start:]):
                all_hits[rec["file"]] = rec["boxes"]
        except Exception as e:
            print(f"[WARN] OCR JSON parse err: {e}", file=sys.stderr)
    return all_hits


def is_outer_margin_box(b: dict) -> bool:
    cx = b["x"] + b["w"] * 0.5
    cy = b["y"] + b["h"] * 0.5
    return cy < 0.16 or cy > 0.84 or cx < 0.16 or cx > 0.84


def inpaint_cjk_boxes(img_path: Path, boxes: list[dict], pad_px: int = 12):
    bgr = cv2.imread(str(img_path))
    if bgr is None:
        return
    h, w = bgr.shape[:2]
    mask = np.zeros((h, w), dtype=np.uint8)
    for b in boxes:
        x1 = max(0, int(b["x"] * w) - pad_px)
        y1 = max(0, int(b["y"] * h) - pad_px)
        x2 = min(w, int((b["x"] + b["w"]) * w) + pad_px)
        y2 = min(h, int((b["y"] + b["h"]) * h) + pad_px)
        if x2 > x1 and y2 > y1:
            cv2.rectangle(mask, (x1, y1), (x2, y2), 255, -1)
    cleaned = cv2.inpaint(bgr, mask, 9, cv2.INPAINT_TELEA)
    cv2.imwrite(str(img_path), cleaned, [int(cv2.IMWRITE_JPEG_QUALITY), 92])


def load_font(size: int):
    for fp in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"]:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def add_english_spec_badge(img_path: Path, label: str = "CELYNORA OEM · SHILING FACTORY"):
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    draw = ImageDraw.Draw(im)
    max_tw = w - 80
    font = load_font(18)
    for sz in range(18, 11, -1):
        f = load_font(sz)
        bb = draw.textbbox((0, 0), label, font=f)
        if (bb[2] - bb[0]) <= max_tw:
            font = f
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            break
    else:
        bb = draw.textbbox((0, 0), label, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 18, 8
    bw, bh = tw + pad_x * 2, th + pad_y * 2
    bx, by = (w - bw) // 2, h - bh - 16
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=bh // 2, fill=(26, 26, 26), outline=(212, 175, 55), width=2)
    draw.text((bx + pad_x, by + pad_y - 2), label, fill=(248, 250, 252), font=font)
    im.save(img_path, format="JPEG", quality=92, optimize=True)


def run_codex_edit(src_path: Path, prompt: str, model: str) -> tuple[str, Path | None]:
    stem = src_path.stem
    cached = sorted(CODEX_DIR.glob(f"{stem}-*.png"))
    if cached:
        return "CACHED", cached[-1]
    cmd = [
        "codex-image-latest", "edit",
        "--image", str(src_path),
        "--prompt", prompt,
        "--out", str(CODEX_DIR),
        "--name", stem,
        "--model", model,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    combined = (res.stdout or "") + "\n" + (res.stderr or "")
    if res.returncode != 0:
        if any(tok in combined for tok in ("401", "403", "429", "Unauthorized", "rate_limit", "quota", "insufficient_quota")):
            return f"FATAL_QUOTA:{combined[:240]}", None
        return f"SKIP_ERR:{combined[:200]}", None
    produced = sorted(CODEX_DIR.glob(f"{stem}-*.png"))
    if not produced:
        return "NO_OUTPUT", None
    return "OK", produced[-1]


def save_800_rgb(png_path: Path, dst_jpg: Path):
    im = Image.open(png_path).convert("RGB")
    im.thumbnail((800, 800), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (800, 800), (255, 255, 255))
    canvas.paste(im, ((800 - im.width) // 2, (800 - im.height) // 2))
    canvas.save(dst_jpg, format="JPEG", quality=92, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-ai-edits", type=int, default=45)
    ap.add_argument("--model", default="gpt-image-2.6-sunburst")
    args = ap.parse_args()

    manifest = json.loads((RAW_DIR / "downloaded_images_manifest.json").read_text(encoding="utf-8"))
    title_map = {f"{it['key']}.jpg": it.get("title", "") for it in manifest.get("items", [])}

    norm_files = sorted(NORM_DIR.glob("*.jpg"))
    print(f"Step 3.1: Scanning {len(norm_files)} normalized JPEGs via Apple Swift Vision OCR...")
    hits = scan_cjk_boxes(norm_files)
    print(f"  Initial CJK/1688 detections: {len(hits)} / {len(norm_files)} images.")

    # Copy all files to LOC_DIR first so LOC_DIR holds all localized assets
    for nf in norm_files:
        dst = LOC_DIR / nf.name
        if not dst.exists():
            shutil.copy2(nf, dst)

    outer_only = []
    center_priority = []
    for fname, boxes in hits.items():
        if all(is_outer_margin_box(b) for b in boxes):
            outer_only.append((fname, boxes))
        else:
            # Prioritize top paperpackage / jinmo items
            pri = 0 if fname.startswith("cn-") else 2
            center_priority.append((pri, fname, boxes))
    center_priority.sort(key=lambda x: (x[0], x[1]))

    # Layer 1: Clean outer margins via OpenCV Telea inpaint (preserve center photo)
    for fname, boxes in outer_only:
        inpaint_cjk_boxes(LOC_DIR / fname, boxes, pad_px=14)
    print(f"Layer 1: Cleaned {len(outer_only)} outer-margin CJK images via OpenCV Telea inpaint.")

    # Layer 2: Targeted codex-image-latest edits for top hero center-text images (parallelized cleanly)
    ai_ok = 0
    ai_skipped = 0
    stop_event = threading.Event()
    lock = threading.Lock()
    target_heroes = center_priority[: args.max_ai_edits]
    print(f"Layer 2: Translating up to {len(target_heroes)} priority center-text photos via codex-image-latest ({args.model}, workers=4)...")

    def do_one(item):
        _, fname, _ = item
        if stop_event.is_set():
            return fname, "HALTED", None
        src = NORM_DIR / fname
        dst = LOC_DIR / fname
        title_zh = title_map.get(fname, "")
        prompt = (
            "Keep the exact same women's handbag, silhouette, leather or suede texture, stitching, hardware, colors, product angle, lighting and studio layout unchanged. "
            "Translate ALL Chinese characters and promo labels into clean accurate English B2B fashion typography at the same positions, or replace them with clean seamless studio background. "
            "Remove any 1688 or Alibaba watermarks. Zero Chinese characters anywhere."
        )
        status, out_png = run_codex_edit(src, prompt, args.model)
        if status.startswith("FATAL_QUOTA:"):
            stop_event.set()
            return fname, status, None
        if out_png is not None:
            save_800_rgb(out_png, dst)
            return fname, status, out_png
        return fname, status, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for fname, status, out_png in pool.map(do_one, target_heroes):
            with lock:
                if status.startswith("FATAL_QUOTA:"):
                    print(f"  Fail-fast quota/auth halt on {fname}: {status}", flush=True)
                elif out_png is not None:
                    ai_ok += 1
                    print(f"  AI translated ({ai_ok}/{len(target_heroes)}): {fname} [{status}]", flush=True)
                elif status != "HALTED":
                    ai_skipped += 1
                    print(f"  Skipped {fname}: {status[:120]}", flush=True)
    quota_halted = stop_event.is_set()

    # Layer 3: Re-scan ALL localized files and sweep every remaining CJK bbox cleanly
    loc_files = sorted(LOC_DIR.glob("*.jpg"))
    sweep_ops = 0
    badged = 0
    for pass_num in range(1, 6):
        rem = scan_cjk_boxes(loc_files)
        if not rem:
            print(f"Pass {pass_num}: 0 remaining CJK/1688 detections across all {len(loc_files)} localized images!")
            break
        print(f"Layer 3 Pass {pass_num}: Cleaning {len(rem)} remaining images with CJK boxes...")
        for fname, boxes in rem.items():
            target = LOC_DIR / fname
            inpaint_cjk_boxes(target, boxes, pad_px=14 + pass_num * 4)
            sweep_ops += 1
            if pass_num == 1 and len(boxes) >= 2:
                add_english_spec_badge(target, "CELYNORA OEM · SHILING FACTORY")
                badged += 1

    final_rem = scan_cjk_boxes(loc_files)
    summary = {
        "total_images": len(loc_files),
        "initial_cjk_hits": len(hits),
        "clean_originals": len(norm_files) - len(hits),
        "layer1_outer_cleaned": len(outer_only),
        "layer2_ai_translated": ai_ok,
        "layer2_ai_skipped": ai_skipped,
        "quota_halted": quota_halted,
        "layer3_sweep_ops": sweep_ops,
        "layer3_english_badged": badged,
        "remaining_cjk": list(final_rem.keys()),
        "remaining_cjk_count": len(final_rem),
    }
    AUDIT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Localization complete: ZH_COUNT={len(final_rem)} -> {AUDIT_JSON}")
    if final_rem:
        print("Remaining CJK files:", final_rem)
        sys.exit(1)


if __name__ == "__main__":
    main()
