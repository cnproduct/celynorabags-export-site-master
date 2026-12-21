#!/usr/bin/env python3
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BAD = [re.compile(r"/Users/[a-zA-Z0-9._-]+/"), re.compile(r"ghp_[A-Za-z0-9]{20,}"), re.compile(r"sk-[A-Za-z0-9]{20,}")]
leaks = []
for p in ROOT.rglob("*"):
    if not p.is_file() or ".git" in p.parts or p.suffix.lower() in (".png",".jpg",".jpeg",".webp",".woff2",".gz",".zip"):
        continue
    if p.name == "verify_skill_security.py":
        continue
    t = p.read_text(encoding="utf-8", errors="ignore")
    for rx in BAD:
        if rx.search(t):
            leaks.append(f"{p.relative_to(ROOT)}:{rx.pattern}")
if leaks:
    print("LEAKS FOUND:", leaks, file=sys.stderr)
    sys.exit(1)
print("PASS: 0 leaks in celynorabags-export-site-master")
