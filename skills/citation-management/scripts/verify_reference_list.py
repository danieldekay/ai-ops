#!/usr/bin/env python3
"""
verify_reference_list.py — audit a pasted / AI-drafted reference list.

Parses a numbered reference block (stdin or --file), then runs the mechanical
half of a citation audit on every entry:

  1. parse   —  [n] Title. Source URL: <url>   (also:  n. Title … <url>, bare titles)
  2. flag    —  LLM placeholder phrases ("no direct web URL available",
                "cite as independent research text", "TBD", "add source", …)
  3. verify  —  HTTP status, redirect target, <title> extraction per URL
  4. tier    —  publisher trust heuristic per domain (trusted academic / web /
                low-barrier-OA suspect)

The SEMANTIC half (searching exact titles, deciding fabrication, finding the
real source behind placeholders) is done by the agent on top of the JSON
output — this script never fabricates or guesses.

Usage:
  cat references.txt | python3 verify_reference_list.py
  python3 verify_reference_list.py --file references.txt
  python3 verify_reference_list.py --file references.txt --json > audit.json
  python3 verify_reference_list.py --file references.txt --no-http   # parse+flag only
"""

import argparse
import contextlib
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

# --- LLM placeholder phrases commonly found where a real URL should be ----
PLACEHOLDER_RE = re.compile(
    r"(no\s+direct\s+web\s+url|no\s+url|unavailable|independent\s+research\s+(text|document|paper)|"
    r"add\s+source|insert\s+(link|source|url)|tbd|to\s+be\s+added|todo|source\s+unknown|"
    r"n\.?a\.?|none|not\s+found|url\s+missing)",
    re.IGNORECASE,
)

# --- Publisher trust tiers (advisory heuristics, not a verdict) -----------
TIER1_DOMAINS = (
    "doi.org", "crossref.org", "openalex.org", "semanticscholar.org", "core.ac.uk",
    "jstor.org", "sciencedirect.com", "springer.com", "springeropen.com",
    "tandfonline.com", "taylorandfrancis.com", "wiley.com", "sagepub.com",
    "oup.com", "cambridge.org", "nature.com", "science.org", "pnas.org",
    "ieeexplore.ieee.org", "dl.acm.org", "ncbi.nlm.nih.gov", "pubmed.ncbi.nlm.nih.gov",
    "pmc.ncbi.nlm.nih.gov", "frontiersin.org", "plos.org", "mdpi.com",
    "repec.org", "ssrn.com", "ncej.org", "openalex.org", "doabooks.org", "oapen.org",
    "archive.org", "loc.gov", "archives.gov", "europeana.eu", "oercommons.org",
    "zenodo.org", "figshare.com", "osf.io", "dspace", "handle.net", "citeseerx",
)
TIER3_DOMAINS = (
    "pioneerpublisher.com", "ijisrt.com", "ijarp.org", "ijsrp.org", "ejmcm.com",
    "ijrpr.com", "wjert.org", "iiste.org", "ijser.org", "irjet.net", "eurchembull.com",
    "ijsred.com", "ijirt.org", "isroset.org", "ijeas.org", "ijstr.org", "athenaeumpub",
    "academicstrategy.net", "aipublications.com", "tspublisher", "grdjournals",
)

class TitleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = None

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True

    def handle_data(self, data):
        if self.in_title and self.title is None:
            self.title = data.strip()

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False


def parse_entry(line):
    """Return (number, title, url_raw) — url_raw may be a placeholder string."""
    line = line.strip().replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    if not line:
        return None

    m = re.match(r"^\s*\[?(\d{1,4})\]?\s*[.\)]?\s*(.*)$", line)
    number = int(m.group(1)) if m else None
    rest = m.group(2) if m else line

    # [n] Title. Source URL: <url>  — split on the LAST ".Source URL:" marker
    sep = re.search(r"\.?\s*source\s+url\s*:\s*", rest, re.IGNORECASE)
    if sep:
        title = rest[: sep.start()].strip().rstrip(".")
        url_raw = rest[sep.end():].strip()
    else:
        title = rest.strip().rstrip(".")
        url_raw = None
        # fallback: bare URL at end of line (markdown style "Title – https://…")
        trailing = re.search(r"(https?://\S+)\s*$", title)
        if trailing:
            url_raw = trailing.group(1)
            title = title[: trailing.start()].strip().rstrip(".")

    return number, title, url_raw


def extract_url(url_raw):
    if not url_raw:
        return None, None
    m = re.search(r"https?://[^\s<>\"']+", url_raw)
    if m:
        return m.group(0), None
    # no http(s) inside → placeholder text?
    if PLACEHOLDER_RE.search(url_raw):
        return None, url_raw.strip()[:160]
    return None, url_raw.strip()[:160]


def fetch_title(url, timeout=12):
    """Return (status, final_url, page_title). status 0 = unreachable/invalid."""
    # only http(s) are ever opened — never file:, data:, or custom schemes
    if urllib.parse.urlparse(url).scheme not in ("http", "https"):
        return 0, url, None
    # pi-lens-ignore: B310 -- scheme allowlist enforced two lines above; fetching arbitrary http(s) URLs by design
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # pi-lens-ignore: B310
            status = resp.getcode() or 0
            final = resp.geturl()
            ctype = resp.headers.get("Content-Type", "")
            title = None
            if "html" in ctype:
                body = resp.read(40000)
                with contextlib.suppress(Exception):
                    text = body.decode("utf-8", "replace")
                    p = TitleParser()
                    p.feed(text)
                    title = html.unescape(p.title or "")[:120] or None
            return status, final, title
    except urllib.error.HTTPError as e:
        return e.code, url, None
    except (urllib.error.URLError, OSError, ValueError):
        return 0, url, None


def tier_of(url):
    if not url:
        return None
    host = url.split("/")[2].lower() if "//" in url else ""
    if any(d in host for d in TIER1_DOMAINS):
        return "1-trusted-academic"
    if any(d in host for d in TIER3_DOMAINS):
        return "3-low-barrier-oa"
    if host.endswith((".edu", ".gov", ".ac.uk")):
        return "1-trusted-academic"
    return "2-web-neutral"


def check_entry(entry, do_http):
    num, title, url_raw = entry
    url, placeholder = extract_url(url_raw)
    out = {
        "n": num,
        "title": title,
        "url": url,
        "url_raw": url_raw,
        "placeholder": bool(placeholder),
        "placeholder_text": placeholder,
        "tier": tier_of(url),
    }
    if not do_http or not url:
        out.update({"status": "PENDING" if url else "NO_URL", "final_url": None, "page_title": None})
        return out
    status, final, page_title = fetch_title(url)
    if status == 0:
        out.update({"status": "DEAD", "final_url": None, "page_title": None})
    elif status in (401, 403, 429):
        out.update({"status": f"HTTP {status} (likely bot-block, verify via search)", "final_url": final, "page_title": page_title})
    elif 200 <= status < 400:
        out.update({"status": "OK", "final_url": final, "page_title": page_title})
    else:
        out.update({"status": f"HTTP {status}", "final_url": final, "page_title": page_title})
    return out


def main():
    ap = argparse.ArgumentParser(description="Mechanical audit of a pasted reference list.")
    ap.add_argument("--file", "-f", help="read the reference list from a file instead of stdin")
    ap.add_argument("--json", action="store_true", help="emit JSON (one object per line is avoided; single JSON array)")
    ap.add_argument("--no-http", action="store_true", help="only parse + flag placeholders; skip network checks")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    try:
        if args.file:
            with open(args.file, encoding="utf-8") as fh:
                lines = fh.read().splitlines()
        else:
            lines = sys.stdin.read().splitlines()
    except OSError as err:
        print(f"Cannot read input: {err}", file=sys.stderr)
        sys.exit(1)

    entries = [e for e in (parse_entry(ln) for ln in lines) if e]
    if not entries:
        print("No reference entries parsed.", file=sys.stderr)
        sys.exit(1)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(lambda e: check_entry(e, not args.no_http), entries))

    if args.json:
        print(json.dumps({"entries": results}, ensure_ascii=False, indent=2))
        return

    print(f"{'n':>4}  {'status':<44}  {'tier':<18}  url / title")
    print("-" * 120)
    for r in results:
        tag = r["status"]
        if r["placeholder"]:
            tag = f"PLACEHOLDER → {r['placeholder_text']}"
        elif r["status"] == "NO_URL" or r["status"] == "PENDING":
            tag = "NO_URL → search exact title"
        print(f"{r['n']:>4}  {tag[:44]:<44}  {(r['tier'] or '-'):<18}  {r['url'] or '-'}")
        if r["page_title"]:
            print(f"         page title: {r['page_title'][:100]}")
        if r.get("final_url") and r["final_url"] != r["url"]:
            print(f"         → {r['final_url'][:120]}")

    flags = [r for r in results if r["placeholder"] or r["status"] in ("NO_URL", "PENDING", "DEAD") or r["status"].startswith("HTTP 4")]
    print("-" * 120)
    if not flags:
        print("All entries have URLs resolving to HTTP 2xx/3xx. Semantic verification still recommended.")
    else:
        print(f"{len(flags)} entries need agent attention (placeholder / missing URL / dead / bot-blocked / 4xx):")
        for r in flags:
            print(f"  [{r['n']}] {r['title'][:90]}")


if __name__ == "__main__":
    main()
