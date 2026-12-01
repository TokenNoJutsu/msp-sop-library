#!/usr/bin/env python3
"""MSP Stockroom SOP safety scan.

Scans SOP Markdown files for things that must never reach the live library
(BLOCK) and things a maintainer must see explained before approving (FLAG).

Exit codes: 0 clean, 1 at least one BLOCK, 2 FLAGs only, 3 usage error.
Standard library only. Python 3.9+.

    python3 tools/sop_scan.py curated/ community/
    python3 tools/sop_scan.py --report curated/ community/
    python3 tools/sop_scan.py --diff old.md new.md
"""
from __future__ import annotations

import argparse
import datetime as _dt
import ipaddress
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

BLOCK, FLAG = "BLOCK", "FLAG"

AREAS = {"servers", "firewalls", "switching-wifi", "m365-identity",
         "backup-recovery", "endpoints", "onboarding"}
RISKS = {"low", "medium", "high"}
REQUIRED_FIELDS = ("title", "area", "risk", "tested_on", "last_reviewed", "approvers")

# Hosts readers may be linked to from prose. Code may only use example hosts.
LINK_ALLOWLIST = {
    "learn.microsoft.com", "support.microsoft.com", "docs.microsoft.com",
    "techcommunity.microsoft.com", "docs.fortinet.com", "community.fortinet.com",
    "www.cisco.com", "docs.paloaltonetworks.com", "knowledge.broadcom.com",
    "help.ui.com", "www.sonicwall.com", "docs.netgate.com", "www.veeam.com",
    "helpcenter.veeam.com", "www.cisa.gov", "www.nist.gov", "csrc.nist.gov",
    "www.cisecurity.org", "mspstockroom.com", "www.mspstockroom.com",
    "github.com",
}
ALWAYS_BAD_HOSTS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "ow.ly", "rebrand.ly",
    "cutt.ly", "shorturl.at", "pastebin.com", "paste.ee", "hastebin.com",
    "ghostbin.com", "rentry.co", "transfer.sh", "0x0.st", "file.io",
    "raw.githubusercontent.com", "gist.githubusercontent.com", "ngrok.io",
    "ngrok-free.app", "trycloudflare.com", "discord.com", "cdn.discordapp.com",
}
EXAMPLE_SUFFIXES = ("example.com", "example.net", "example.org", ".example",
                    ".test", ".invalid", ".localhost", ".local", ".lan",
                    ".internal", ".home.arpa", "contoso.com", "fabrikam.com")

DOC_NETS = [ipaddress.ip_network(n) for n in (
    "192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24", "2001:db8::/32")]
PRIVATE_NETS = [ipaddress.ip_network(n) for n in (
    "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]
SPECIAL_NETS = [ipaddress.ip_network(n) for n in (
    "0.0.0.0/32", "127.0.0.0/8", "169.254.0.0/16", "224.0.0.0/4",
    "255.255.255.255/32")]

ZERO_WIDTH = set("​‌‍‎‏⁠⁡⁢⁣⁤﻿­")
BIDI = set("‪‫‬‭‮⁦⁧⁨⁩")

TLDS = ("com|net|org|io|co|us|uk|ca|de|info|biz|me|xyz|top|ru|cn|app|dev|"
        "cloud|online|site|tk|ly|gl|gd|sh|link|click|ws|cc|su|pw|tv|in|eu|au")
DOMAIN_RE = re.compile(r"(?<![\w.@-])((?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:%s))(?![\w-])" % TLDS, re.I)
URL_RE = re.compile(r"\b(?:https?|ftp)://[^\s<>()\"'`]+", re.I)
IPV4_RE = re.compile(r"(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?:/(\d{1,2}))?(?![\d.])")
IPV6_RE = re.compile(r"(?<![:\w])((?:[0-9a-f]{1,4}:){2,7}[0-9a-f]{0,4}|(?:[0-9a-f]{1,4}:)*::(?:[0-9a-f]{1,4}:?)*)(?![:\w])", re.I)
FENCE_RE = re.compile(r"^(\s{0,3})(`{3,}|~{3,})\s*([^\s`]*)[^\n]*$")
GUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)
WELL_KNOWN_GUIDS = {"00000003-0000-0000-c000-000000000000",  # Microsoft Graph app id
                    "00000002-0000-0ff1-ce00-000000000000",  # Exchange Online app id
                    "00000000-0000-0000-0000-000000000000"}

# (category, severity, description, regex). Matched case-insensitively per code block.
RULES = [
    # Download and execute
    ("download-exec", BLOCK, "downloads code and runs it",
     r"(iwr|invoke-webrequest|irm|invoke-restmethod|downloadstring|downloaddata|curl|wget)\b[^\n]*\|\s*(iex|invoke-expression|(ba|z|da)?sh\b|pwsh|powershell|python[23]?\b)"),
    ("download-exec", BLOCK, "downloads code and runs it",
     r"(iex|invoke-expression)\s*[\(\s]\s*\(?\s*(new-object\s+(system\.)?net\.webclient|iwr|invoke-webrequest|irm|invoke-restmethod)"),
    ("download-exec", BLOCK, "certutil or bitsadmin used as a downloader",
     r"certutil(\.exe)?\s+[^\n]*-urlcache|bitsadmin(\.exe)?\s+[^\n]*/transfer"),
    ("download-exec", BLOCK, "remote script run through mshta, regsvr32 or rundll32",
     r"\b(mshta|regsvr32|rundll32)(\.exe)?\b[^\n]*(https?:|scrobj|javascript:)"),
    ("download-exec", FLAG, "downloads a file",
     r"\b(invoke-webrequest|iwr|invoke-restmethod|start-bitstransfer|downloadfile|downloadstring|wget|curl)\b"),
    ("invoke-expression", FLAG, "runs a string as code",
     r"\b(iex|invoke-expression)\b|\[scriptblock\]::create|\beval\s"),
    # Encoded or obfuscated payloads
    ("encoded-payload", BLOCK, "encoded command line",
     r"-e(nc(odedcommand)?|c)?\s+[A-Za-z0-9+/=]{16,}"),
    ("encoded-payload", BLOCK, "decodes base64 at run time",
     r"frombase64string|\bbase64\s+(-d|--decode)\b|\[convert\]::frombase64"),
    ("encoded-payload", BLOCK, "compressed payload unpacked at run time",
     r"(io\.compression\.(gzipstream|deflatestream)|\bgunzip\b[^\n]*\|)"),
    ("obfuscation", BLOCK, "command built from string fragments",
     r"(['\"][\w-]{1,6}['\"]\s*\+\s*){2,}['\"][\w-]{1,6}['\"]"),
    ("obfuscation", BLOCK, "command built from character codes",
     r"(\[char\]\s*\d{2,3}\s*[+,]\s*){2,}|-join\s*\(?\s*\[char"),
    ("obfuscation", BLOCK, "backtick-escaped command name",
     r"\b[a-z]+`[a-z]+(`[a-z]+)*\b"),
    ("obfuscation", BLOCK, "XOR or reflection loading",
     r"-bxor\b|\[(system\.)?reflection\.assembly\]::load"),
    ("obfuscation", FLAG, "native code added at run time", r"add-type\b[^\n]*dllimport|\bdllimport\b"),
    # Persistence
    ("persistence", FLAG, "creates a scheduled task, service or autostart",
     r"register-scheduledtask|new-scheduledtask|schtasks(\.exe)?\s+/create|new-service\b|\bsc(\.exe)?\s+create\b|"
     r"currentversion\\\\?run(once)?\b|register-wmievent|__eventfilter|commandlineeventconsumer|"
     r"\\startup\\|\bcrontab\b|systemctl\s+enable|/etc/rc\.local|launchctl\s+load"),
    # New privilege
    ("new-privilege", FLAG, "adds an account or admin rights",
     r"add-localgroupmember[^\n]*administrators|net\s+localgroup\s+administrators\s+[^\n]*/add|"
     r"\bnew-localuser\b|\bnet\s+user\s+\S+\s+[^\n]*/add|add-adgroupmember|new-aduser\b|"
     r"domain admins|enterprise admins|new-(azuread|mg)serviceprincipal|(new|update)-(azuread|mg(beta)?)oauth2permissiongrant|oauth2permissiongrants\b[^\n]*\b(post|patch)\b|\b(post|patch)\b[^\n]*oauth2permissiongrants|"
     r"new-mgapplication|approleassignment|\bsudoers\b|usermod\s+-a?g\s+(sudo|wheel)"),
    # Weakened defenses
    ("weakened-defenses", FLAG, "turns off or weakens a protection",
     r"set-mppreference[^\n]*(disable\w*\s+\$?true|exclusion)|add-mppreference[^\n]*exclusion|"
     r"set-executionpolicy\s+(-executionpolicy\s+)?(bypass|unrestricted)|-executionpolicy\s+(bypass|unrestricted)|-ep\s+bypass|"
     r"netsh\s+advfirewall\s+set\s+\w+\s+state\s+off|set-netfirewallprofile[^\n]*-enabled\s+(\$?false|0)|"
     r"auditpol[^\n]*/(success|failure):disable|wevtutil(\.exe)?\s+cl\b|clear-eventlog|"
     r"(stop|disable|set)-service[^\n]*(windefend|sense|eventlog|wscsvc)|strongauthentication|"
     r"\bsetenforce\s+0\b|\bufw\s+disable\b|disablerealtimemonitoring|tamperprotection"),
    # Remote access
    ("remote-access", FLAG, "enables or exposes remote access",
     r"enable-psremoting|winrm\s+(quickconfig|qc)|fdenytsconnections[^\n]*\b0\b|"
     r"trustedhosts[^\n]*['\"]\*['\"]|\bngrok\b|\bcloudflared\s+tunnel|anydesk|teamviewer|screenconnect|"
     r"\bset\s+allowaccess\b[^\n]*(telnet|http\b)|\btransport\s+input\s+(all|telnet)"),
    # Network configs
    ("network-config", FLAG, "allow-any firewall rule",
     r"\bpermit\s+(ip\s+)?any\s+any\b|\ballow\s+(ip\s+)?any\s+any\b|"
     r"set\s+(src|dst)addr\s+\"?all\"?[\s\S]{0,200}set\s+(src|dst)addr\s+\"?all\"?[\s\S]{0,200}set\s+service\s+\"?all\"?|"
     r"-remoteaddress\s+any\b[^\n]*-action\s+allow|-action\s+allow[^\n]*-remoteaddress\s+any\b"),
    ("network-config", FLAG, "changes where logs, time, names or logins go",
     r"\bsnmp-server\s+community\b|\bset\s+community\b|\bntp\s+server\b|\bip\s+name-server\b|"
     r"\blogging\s+(host|server)\b|\bradius-server\b|\btacacs(-server)?\b|\bset\s+(dns|ntp)-?server\b|"
     r"set-dnsclientserveraddress|set-dnsserverforwarder|add-dnsserverforwarder"),
    ("network-config", FLAG, "opens a port forward or management service",
     r"\bip\s+nat\s+inside\s+source\s+static\b|\bconfig\s+firewall\s+vip\b|\bip\s+http\s+(secure-)?server\b|"
     r"new-netfirewallrule[^\n]*-direction\s+inbound|\bport-?forward"),
    # Credentials and secrets
    ("secret", BLOCK, "hard-coded password",
     r"convertto-securestring\s+(-string\s+)?['\"][^'\"<$]{4,}['\"]\s+-asplaintext|"
     r"(password|passwd|pwd)\s*[:=]\s*['\"](?!<)[^'\"\s$<]{4,}['\"]|-password\s+['\"](?!<)[^'\"$<]{4,}['\"]"),
    ("secret", BLOCK, "private key or access token",
     r"-----begin [a-z ]*private key-----|\bakia[0-9a-z]{16}\b|\bghp_[0-9a-z]{36}\b|\bgithub_pat_\w{20,}|"
     r"\bxox[abpr]-[0-9a-z-]{10,}|\bsk-[a-z0-9]{20,}|accountkey=[a-z0-9+/=]{20,}"),
]
COMPILED = [(c, s, d, re.compile(p, re.I)) for c, s, d, p in RULES]


@dataclass
class Finding:
    path: str
    line: int
    severity: str
    category: str
    message: str
    excerpt: str = ""


@dataclass
class Doc:
    path: str
    text: str
    meta: dict = field(default_factory=dict)
    meta_end: int = 0
    blocks: list = field(default_factory=list)   # (lang, start_line, code)
    prose: list = field(default_factory=list)    # (line_no, line)
    unclosed: int = 0


def parse(path: str, text: str) -> Doc:
    doc = Doc(path, text)
    lines = text.split("\n")
    i = 0
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                for raw in lines[1:j]:
                    m = re.match(r"^([a-z_]+):\s*(.*?)\s*(#.*)?$", raw)
                    if m:
                        doc.meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")
                doc.meta_end = j + 1
                i = j + 1
                break
    fence = None
    buf, lang, start = [], "", 0
    while i < len(lines):
        line = lines[i]
        m = FENCE_RE.match(line)
        if fence is None and m:
            fence, lang, start, buf = m.group(2), m.group(3).lower(), i + 1, []
        elif fence is not None and line.strip().startswith(fence[0] * 3) and line.strip().strip(fence[0]) == "":
            doc.blocks.append((lang, start, "\n".join(buf)))
            fence = None
        elif fence is not None:
            buf.append(line)
        else:
            doc.prose.append((i + 1, line))
        i += 1
    if fence is not None:
        doc.unclosed = start
        doc.blocks.append((lang, start, "\n".join(buf)))
    return doc


def host_ok_in_code(host: str) -> bool:
    host = host.lower().rstrip(".")
    for s in EXAMPLE_SUFFIXES:
        base = s.lstrip(".")
        if host == base or host.endswith("." + base):
            return True
    return False


def classify_ip(text: str):
    """Return None if fine, else (severity, message)."""
    try:
        ip = ipaddress.ip_address(text)
    except ValueError:
        return None
    if ip.version == 4 and text.startswith("255.") or text.startswith("0.0.0."):
        return None  # subnet masks and wildcard masks
    if any(ip in n for n in DOC_NETS + SPECIAL_NETS):
        return None
    if any(ip in n for n in PRIVATE_NETS):
        return (FLAG, f"private address {text}: use 192.0.2.x, 198.51.100.x or 203.0.113.x in examples")
    return (BLOCK, f"real public address {text}: only documentation ranges are allowed")


def scan_text_chars(doc: Doc, out: list):
    for n, line in enumerate(doc.text.split("\n"), 1):
        for ch in line:
            if ch in ZERO_WIDTH:
                out.append(Finding(doc.path, n, BLOCK, "hidden-text", f"invisible character U+{ord(ch):04X}"))
                break
            if ch in BIDI:
                out.append(Finding(doc.path, n, BLOCK, "hidden-text", f"right-to-left control U+{ord(ch):04X}"))
                break


def scan_meta(doc: Doc, out: list):
    if not doc.meta:
        out.append(Finding(doc.path, 1, BLOCK, "template", "missing front matter block"))
        return
    for f in REQUIRED_FIELDS:
        if f not in doc.meta:
            out.append(Finding(doc.path, 1, BLOCK, "template", f"missing field: {f}"))
    if doc.meta.get("area") and doc.meta["area"] not in AREAS:
        out.append(Finding(doc.path, 1, BLOCK, "template", f"unknown area: {doc.meta['area']}"))
    if doc.meta.get("risk") and doc.meta["risk"] not in RISKS:
        out.append(Finding(doc.path, 1, BLOCK, "template", f"unknown risk: {doc.meta['risk']}"))
    lr = doc.meta.get("last_reviewed", "")
    try:
        d = _dt.date.fromisoformat(lr)
        if (_dt.date.today() - d).days > 365:
            out.append(Finding(doc.path, 1, FLAG, "stale", f"last reviewed {lr}, over a year ago"))
    except ValueError:
        if lr:
            out.append(Finding(doc.path, 1, BLOCK, "template", f"last_reviewed is not a date: {lr}"))
    for heading in ("## Purpose", "## Steps", "## Rollback"):
        if heading not in doc.text:
            out.append(Finding(doc.path, 1, BLOCK, "template", f"missing section: {heading}"))


def scan_prose(doc: Doc, out: list):
    for n, line in doc.prose:
        if n <= doc.meta_end:
            continue
        if re.search(r"<\s*(script|iframe|object|embed|style|form|input|svg|img|link|meta|base)\b|\son\w+\s*=", line, re.I):
            out.append(Finding(doc.path, n, BLOCK, "raw-html", "raw HTML is not allowed in SOPs", line.strip()[:120]))
        if re.search(r"javascript:|vbscript:|data:text/html", line, re.I):
            out.append(Finding(doc.path, n, BLOCK, "raw-html", "script link", line.strip()[:120]))
        for url in URL_RE.findall(line):
            host = (urlparse(url).hostname or "").lower()
            if host in ALWAYS_BAD_HOSTS:
                out.append(Finding(doc.path, n, BLOCK, "link", f"shortener, paste or raw-file host: {host}", url))
            elif not (host in LINK_ALLOWLIST or host_ok_in_code(host)):
                out.append(Finding(doc.path, n, FLAG, "link", f"link host not on the allowlist: {host}", url))
        for m in IPV4_RE.finditer(line):
            r = classify_ip(m.group(1))
            if r:
                out.append(Finding(doc.path, n, r[0], "example-values", r[1], line.strip()[:120]))
        if re.search(r"(^|\s)(iex|invoke-expression|iwr|certutil|-encodedcommand)\b", line, re.I):
            out.append(Finding(doc.path, n, BLOCK, "code-outside-fence", "command text outside a code block", line.strip()[:120]))


def scan_block(doc: Doc, lang: str, start: int, code: str, out: list):
    if not lang:
        out.append(Finding(doc.path, start, BLOCK, "template", "code block without a language tag"))
    for k, line in enumerate(code.split("\n")):
        bad = [ch for ch in line if ord(ch) > 126 or (ord(ch) < 32 and ch != "\t")]
        if bad:
            names = ", ".join(sorted({unicodedata.name(ch, f"U+{ord(ch):04X}") for ch in bad})[:3])
            out.append(Finding(doc.path, start + 1 + k, BLOCK, "hidden-text",
                               f"non-ASCII character in code ({names})", line.strip()[:120]))
        if re.search(r"[A-Za-z0-9+/]{60,}={0,2}", line):
            out.append(Finding(doc.path, start + 1 + k, BLOCK, "encoded-payload", "long base64-like string in code", line.strip()[:80]))
        elif re.search(r"\b(0x)?[0-9a-f]{64,}\b", line, re.I):
            out.append(Finding(doc.path, start + 1 + k, BLOCK, "encoded-payload", "long hex string in code", line.strip()[:80]))
    for cat, sev, desc, rx in COMPILED:
        for m in rx.finditer(code):
            line_no = start + 1 + code.count("\n", 0, m.start())
            excerpt = code.split("\n")[line_no - start - 1].strip()[:120]
            out.append(Finding(doc.path, line_no, sev, cat, desc, excerpt))
    for k, line in enumerate(code.split("\n")):
        ln = start + 1 + k
        for url in URL_RE.findall(line):
            host = (urlparse(url).hostname or "").lower()
            sev = BLOCK if (host in ALWAYS_BAD_HOSTS or not host_ok_in_code(host)) else None
            if sev:
                out.append(Finding(doc.path, ln, sev, "endpoint", f"real URL in code: {host}", line.strip()[:120]))
        scrubbed = URL_RE.sub(" ", line)
        for m in DOMAIN_RE.finditer(scrubbed):
            host = m.group(1)
            if not host_ok_in_code(host):
                out.append(Finding(doc.path, ln, BLOCK, "endpoint", f"real domain in code: {host}", line.strip()[:120]))
        for m in IPV4_RE.finditer(line):
            r = classify_ip(m.group(1))
            if r:
                out.append(Finding(doc.path, ln, r[0], "example-values", r[1], line.strip()[:120]))
        for m in GUID_RE.finditer(line):
            if m.group(0).lower() not in WELL_KNOWN_GUIDS:
                out.append(Finding(doc.path, ln, FLAG, "example-values",
                                   f"GUID {m.group(0)}: use a placeholder such as <TenantId>", line.strip()[:120]))


def dedupe(findings: list) -> list:
    seen, out = set(), []
    order = {BLOCK: 0, FLAG: 1}
    for f in sorted(findings, key=lambda f: (f.path, f.line, order[f.severity], f.category)):
        key = (f.path, f.line, f.category)
        if key in seen:
            continue
        seen.add(key)
        out.append(f)
    return out


def scan_doc(path: str, text: str) -> list:
    doc = parse(path, text)
    out: list = []
    scan_text_chars(doc, out)
    scan_meta(doc, out)
    scan_prose(doc, out)
    if doc.unclosed:
        out.append(Finding(path, doc.unclosed, BLOCK, "template", "code block is never closed"))
    for lang, start, code in doc.blocks:
        scan_block(doc, lang, start, code, out)
    # A FLAG and a BLOCK of the same category on one line: keep the BLOCK.
    return dedupe(out)


INDICATORS = {
    "IP address": IPV4_RE,
    "URL": URL_RE,
    "domain": DOMAIN_RE,
    "port": re.compile(r"(?:-(?:local|remote)?port\s+|\bport\s+|\beq\s+|:)(\d{2,5})\b", re.I),
    "registry path": re.compile(r"\b(HK(?:LM|CU|CR|U|EY_[A-Z_]+)[:\\][^\s'\"`]+)", re.I),
    "account": re.compile(r"(?:new-localuser|new-aduser|net\s+user|-member[s]?|-identity)\s+['\"]?([\w.$-]+)", re.I),
}


def indicators(text: str) -> dict:
    doc = parse("x", text)
    found = {k: set() for k in INDICATORS}
    for _lang, _s, code in doc.blocks:
        for name, rx in INDICATORS.items():
            for m in rx.finditer(code):
                found[name].add(m.group(1) if m.groups() else m.group(0))
    return found


def diff_report(old_text: str, new_text: str) -> str:
    a, b = indicators(old_text), indicators(new_text)
    lines = ["### New endpoints and identities in code", ""]
    any_new = False
    for name in INDICATORS:
        added = sorted(b[name] - a[name])
        removed = sorted(a[name] - b[name])
        if added or removed:
            any_new = True
            lines.append(f"- **{name}:** added {', '.join(added) or 'none'}; removed {', '.join(removed) or 'none'}")
    if not any_new:
        lines.append("- None. No new IPs, URLs, domains, ports, registry paths or accounts.")
    return "\n".join(lines)


def report(findings: list, files: int) -> str:
    blocks = [f for f in findings if f.severity == BLOCK]
    flags = [f for f in findings if f.severity == FLAG]
    head = (f"## SOP safety scan\n\n{files} file(s) scanned: **{len(blocks)} blocking**, "
            f"**{len(flags)} to explain**.\n")
    if not findings:
        return head + "\nNo findings. A maintainer still reads every changed line.\n"
    rows = ["", "| Severity | File:line | Category | What | Excerpt |", "| --- | --- | --- | --- | --- |"]
    for f in findings:
        ex = f.excerpt.replace("|", "\\|").replace("`", "'")
        rows.append(f"| {f.severity} | {f.path}:{f.line} | {f.category} | {f.message} | `{ex}` |")
    rows.append("")
    rows.append("BLOCK must be fixed. FLAG must be explained in the pull request and accepted by two maintainers.")
    return head + "\n".join(rows) + "\n"


def collect(paths: list) -> list:
    files = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            files.extend(sorted(x for x in p.rglob("*.md") if x != p / "README.md"))  # only a section's own README is skipped
        elif p.suffix == ".md":
            files.append(p)
    return files


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--report", action="store_true", help="print a Markdown risk report")
    ap.add_argument("--diff", nargs=2, metavar=("OLD", "NEW"), help="list new endpoints and identities")
    args = ap.parse_args(argv)
    if args.diff:
        old, new = (Path(x).read_text(encoding="utf-8") for x in args.diff)
        print(diff_report(old, new))
        fs = scan_doc(args.diff[1], new)
        print()
        print(report(fs, 1))
        return 1 if any(f.severity == BLOCK for f in fs) else (2 if fs else 0)
    files = collect(args.paths)
    if not files:
        print("no Markdown files given", file=sys.stderr)
        return 3
    findings = []
    for f in files:
        findings.extend(scan_doc(str(f), f.read_text(encoding="utf-8")))
    if args.report:
        print(report(findings, len(files)))
    else:
        for f in findings:
            print(f"{f.severity:5} {f.path}:{f.line} [{f.category}] {f.message}")
        print(f"{len(files)} file(s), {sum(f.severity == BLOCK for f in findings)} blocking, "
              f"{sum(f.severity == FLAG for f in findings)} flagged")
    if any(f.severity == BLOCK for f in findings):
        return 1
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
