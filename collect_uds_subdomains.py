#!/usr/bin/env python3
"""
Collect subdomains of uds.app using Google dork:
  site:*.uds.app -www -help -store -blog -learn

Usage:
  python3 collect_uds_subdomains.py

Requires: requests (pip install requests)
Results are written to uds_subdomains.txt
"""

import re
import sys
import time

try:
    import requests
except ImportError:
    print("Install requests: pip install requests", file=sys.stderr)
    sys.exit(1)

QUERY = "site:*.uds.app -www -help -store -blog -learn"
EXCLUDED = {"www", "help", "store", "blog", "learn"}
DOMAIN = "uds.app"
OUTPUT_FILE = "uds_subdomains.txt"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

SUBDOMAIN_RE = re.compile(
    r'https?://([a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)\.uds\.app'
)


def fetch(url: str) -> str:
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        return r.text
    except Exception as e:
        print(f"  Error: {e}", file=sys.stderr)
        return ""


def extract_subdomains(html: str) -> set[str]:
    return {m.lower() for m in SUBDOMAIN_RE.findall(html) if m.lower() not in EXCLUDED}


def search_google(query: str, max_pages: int = 10) -> set[str]:
    found: set[str] = set()
    for page in range(max_pages):
        start = page * 10
        url = (
            f"https://www.google.com/search"
            f"?q={requests.utils.quote(query)}&start={start}&num=10"
        )
        print(f"Google page {page + 1}...")
        html = fetch(url)
        if not html or "unusual traffic" in html.lower():
            break
        new = extract_subdomains(html)
        found.update(new)
        print(f"  +{len(new)} subdomains (total {len(found)})")
        if not new:
            break
        time.sleep(2)
    return found


def search_bing(query: str, max_pages: int = 10) -> set[str]:
    found: set[str] = set()
    for page in range(max_pages):
        url = (
            f"https://www.bing.com/search"
            f"?q={requests.utils.quote(query)}&first={page * 10 + 1}"
        )
        print(f"Bing page {page + 1}...")
        html = fetch(url)
        if not html:
            break
        new = extract_subdomains(html)
        found.update(new)
        print(f"  +{len(new)} subdomains (total {len(found)})")
        if not new:
            break
        time.sleep(2)
    return found


def main() -> None:
    print(f"Query: {QUERY}\n")
    all_subdomains: set[str] = set()

    print("=== Google ===")
    all_subdomains.update(search_google(QUERY))

    print("\n=== Bing ===")
    all_subdomains.update(search_bing(QUERY))

    sorted_subs = sorted(all_subdomains)

    print(f"\nTotal unique subdomains: {len(sorted_subs)}")
    for s in sorted_subs:
        print(f"  {s}.{DOMAIN}")

    from datetime import date
    with open(OUTPUT_FILE, "w") as f:
        f.write(f"# UDS.app subdomains collected via: {QUERY}\n")
        f.write(f"# Total: {len(sorted_subs)}\n")
        f.write(f"# Collected: {date.today()}\n\n")
        for s in sorted_subs:
            f.write(f"{s}.{DOMAIN}\n")

    print(f"\nSaved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
