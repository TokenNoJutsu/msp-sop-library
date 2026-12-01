#!/usr/bin/env python3
"""Check the scanner against planted samples.

Every file in tests/samples/bad is named <category>__<what>.md and must produce
at least one finding of that category. Every file in tests/samples/good must
produce no findings at all. Also checks that the real curated/, community/ and templates/ are clean.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import sop_scan  # noqa: E402

fails = 0
bad = sorted((ROOT / "tests/samples/bad").glob("*.md"))
for p in bad:
    want = p.stem.split("__")[0]
    got = sop_scan.scan_doc(str(p), p.read_text(encoding="utf-8"))
    cats = {f.category for f in got}
    if want not in cats:
        fails += 1
        print(f"MISSED  {p.name}: wanted {want}, got {sorted(cats) or 'nothing'}")
good = sorted((ROOT / "tests/samples/good").glob("*.md")) + sorted((ROOT / "curated").rglob("*.md")) \
    + sorted(x for x in (ROOT / "community").rglob("*.md") if x != ROOT / "community/README.md") \
    + sorted((ROOT / "templates").glob("*.md"))
for p in good:
    got = sop_scan.scan_doc(str(p), p.read_text(encoding="utf-8"))
    if got:
        fails += 1
        for f in got:
            print(f"FALSE+  {p.relative_to(ROOT)}:{f.line} [{f.category}] {f.message}")
print(f"{len(bad)} planted samples, {len(good)} clean files, {fails} problem(s)")
sys.exit(1 if fails else 0)
