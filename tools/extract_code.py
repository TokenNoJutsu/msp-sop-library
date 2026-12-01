#!/usr/bin/env python3
"""Copy fenced code blocks out of SOP Markdown so linters can read them.

Usage: python3 tools/extract_code.py --lang powershell --out extracted curated/ community/ templates/

Only copies text. Nothing extracted is ever run: the CI job passes these files
to PSScriptAnalyzer, which parses them without executing them.
Exit 0 always; prints one line per file written and a total.
"""
import argparse
import re
import sys
from pathlib import Path

ALIASES = {
    "powershell": {"powershell", "ps1", "ps", "pwsh", "posh"},
}
SUFFIX = {"powershell": ".ps1"}
FENCE = re.compile(r"^(?P<indent> {0,3})(?P<fence>`{3,}|~{3,})\s*(?P<info>[^`\s]*)[^\n]*$")


def blocks(text):
    """Yield (info, start_line, body) for each fenced block (CommonMark-style fences)."""
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        fence, info, start = m.group("fence"), m.group("info").lower(), i + 1
        body = []
        i += 1
        while i < len(lines):
            close = re.match(r"^ {0,3}(`{3,}|~{3,})\s*$", lines[i])
            if close and close.group(1)[0] == fence[0] and len(close.group(1)) >= len(fence):
                break
            body.append(lines[i])
            i += 1
        yield info, start, "\n".join(body)
        i += 1


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", required=True, choices=sorted(ALIASES))
    ap.add_argument("--out", required=True)
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    names = ALIASES[a.lang]
    count = 0
    for root in a.paths:
        root = Path(root)
        files = [root] if root.is_file() else sorted(x for x in root.rglob("*.md") if x != root / "README.md")
        for f in files:
            for n, (info, line, body) in enumerate(blocks(f.read_text(encoding="utf-8")), 1):
                if info not in names or not body.strip():
                    continue
                safe = re.sub(r"[^A-Za-z0-9._-]+", "_", str(f.with_suffix("")))
                dest = out / f"{safe}__L{line}{SUFFIX[a.lang]}"
                dest.write_text(body + "\n", encoding="utf-8")
                print(f"{f}:{line} -> {dest}")
                count += 1
    print(f"{count} {a.lang} block(s) extracted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
