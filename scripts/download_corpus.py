#!/usr/bin/env python3
"""Download only explicitly rights-approved Wikisource entries from sources.json."""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "corpus" / "sources.json"
OUT = ROOT / "corpus" / "raw" / "wikisource"
RECORDS = ROOT / "corpus" / "manifests"
API = "https://es.wikisource.org/w/api.php"
HEADERS = {"User-Agent": "CINIC-IA-corpus-acquisition/0.1 (research; reproducible source attribution)"}


def slug(value: str) -> str:
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "document"


def main() -> int:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    RECORDS.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update(HEADERS)
    records = []
    failures = []

    for item in data["sources"]:
        if not item.get("download") or item.get("rights_status") != "approved_pd_es":
            print(f"SKIP rights gate: {item['id']}")
            continue

        params = {
            "action": "query",
            "format": "json",
            "prop": "extracts|revisions",
            "rvprop": "ids",
            "rvlimit": 1,
            "explaintext": 1,
            "redirects": 1,
            "titles": item["page_title"],
        }
        try:
            response = session.get(API, params=params, timeout=60)
            response.raise_for_status()
            payload = response.json()
            pages = payload.get("query", {}).get("pages", {})
            page = next(iter(pages.values()), {})
            text = (page.get("extract") or "").strip()
            if not text or page.get("missing") is not None:
                raise RuntimeError(f"Empty or missing page: {page}")
            # Keep source text faithful; remove only excessive blank lines.
            text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
            path = OUT / f"{slug(item['id'])}.txt"
            path.write_text(text, encoding="utf-8")
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            records.append({
                "id": item["id"],
                "title": item["title"],
                "author": item["author"],
                "translator": item.get("translator"),
                "source_url": item["url"],
                "retrieved_url": response.url,
                "page_id": page.get("pageid"),
                "revision_id": page.get("revisions", [{}])[0].get("revid") if page.get("revisions") else None,
                "rights_status": item["rights_status"],
                "rights_note": item.get("rights_note"),
                "sha256": digest,
                "characters": len(text),
                "file": str(path.relative_to(ROOT)),
                "retrieved_at": datetime.now(timezone.utc).isoformat(),
            })
            print(f"OK {item['id']}: {len(text):,} chars sha256={digest[:16]}")
            time.sleep(1.0)
        except Exception as exc:
            failures.append({"id": item["id"], "error": str(exc)})
            print(f"ERROR {item['id']}: {exc}", file=sys.stderr)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (RECORDS / f"wikisource-{stamp}.json").write_text(
        json.dumps({"documents": records, "failures": failures}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    if not records:
        print("No approved source was downloaded.", file=sys.stderr)
        return 1
    if failures:
        print(f"Completed with {len(failures)} failures.", file=sys.stderr)
        return 2
    print(f"Downloaded {len(records)} source documents.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
