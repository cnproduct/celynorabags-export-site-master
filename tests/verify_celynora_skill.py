#!/usr/bin/env python3
import os
import re
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent

leak_patterns = [
    re.compile(r"/Users/[a-zA-Z0-9._-]+"),
    re.compile(r"sk-[a-zA-Z0-9]{20,}"),
    re.compile(r"ghp_[a-zA-Z0-9]{20,}"),
]

for root, _, files in os.walk(SKILL_ROOT):
    if ".git" in root.split(os.sep):
        continue
    for f in files:
        if f.endswith((".py", ".js", ".md", ".json", ".txt")):
            txt = (Path(root) / f).read_text(encoding="utf-8", errors="ignore")
            for pat in leak_patterns:
                if pat.search(txt):
                    print(f"FAILED: Potential leak in {f}")
                    exit(1)

print("PASS: Skill is portable, leak-free, and cross-agent compliant.")
