#!/usr/bin/env python3
"""Discover up to 5,000 Spanish-language philosophy/politics items on Internet Archive.
Download only items with explicit item-level reuse evidence and a usable TXT derivative.
Discovery is not legal approval: retain attribution and keep uncertain translations out of training.
"""
from __future__ import annotations
import hashlib, json, os, re, sys, time, zipfile, io
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
import requests

ROOT = Path(__file__).resolve().parents[1]
DISC = ROOT / "corpus/discovery/archive-org-candidates.json"
MANIFEST_DIR = ROOT / "corpus/manifests"
RAW = ROOT / "corpus/raw/archive_org"
API = "https://archive.org/advancedsearch.php"
META = "https://archive.org/metadata/"
BASE = "https://archive.org/download/"
TARGET = int(os.getenv("IA_CANDIDATE_TARGET", "5000"))
DOWNLOAD_LIMIT = int(os.getenv("IA_DOWNLOAD_LIMIT", "500"))
MIN_CHARS = 2500
TERMS = [
 "filosofía","filosofia","filosofía política","ética","etica","moral",
 "anarquismo","socialismo","comunismo","liberalismo","individualismo",
 "cinismo","estoicismo","epicureísmo","escepticismo","nihilismo",
 "metafísica","epistemología","lógica","sociología","psicología",
 "religión","ateísmo","teología","derecho natural","estado","democracia",
 "libertad","justicia","propiedad","revolución","educación","ciencia",
 "Platón","Aristóteles","Séneca","Cicerón","Epicuro","Marco Aurelio",
 "Spinoza","Kant","Hegel","Nietzsche","Schopenhauer","Stirner",
 "Bakunin","Kropotkin","Proudhon","Malatesta","Marx","Engels",
 "Hobbes","Locke","Rousseau","Maquiavelo","Voltaire","Hume",
 "Unamuno","Ortega y Gasset","Giner de los Ríos","Pi y Margall",
 "Pío Baroja","Fernando de los Ríos","Francisco Ferrer"
]
FIELDS = ["identifier","title","creator","date","year","language","mediatype",
          "licenseurl","rights","description","subject","collection","downloads","publisher"]
HEADERS = {"User-Agent":"CINIC-IA corpus research bot/1.0 (https://github.com/orbitalronin94/CINIC-IA)"}
# Explicitly reusable item-level declarations. Public Domain Mark and CC0 are strongest.
ALLOWED_LICENSES = (
 "creativecommons.org/publicdomain/mark/1.0",
 "creativecommons.org/publicdomain/zero/1.0",
 "creativecommons.org/licenses/by/4.0",
 "creativecommons.org/licenses/by/3.0",
 "creativecommons.org/licenses/by/2.0",
)
PD_PHRASES = ("public domain mark", "public domain", "dominio público", "dominio publico")
session = requests.Session()
session.headers.update(HEADERS)

def s(value):
    if isinstance(value, list): return " ; ".join(str(x) for x in value)
    return str(value or "")

def explicit_reuse(row):
    lic = s(row.get("licenseurl")).lower()
    rights = s(row.get("rights")).lower()
    if any(x in lic for x in ALLOWED_LICENSES): return True, "explicit_license_url:" + lic
    if any(x in rights for x in PD_PHRASES): return True, "explicit_rights_statement:" + rights[:500]
    return False, "no_explicit_reuse_evidence"

def search(term, page):
    q = f'mediatype:texts AND language:spa AND (title:"{term}" OR subject:"{term}" OR description:"{term}")'
    params = {"q":q,"fl[]":FIELDS,"rows":200,"page":page,"output":"json","sort[]":"downloads desc"}
    r = session.get(API, params=params, timeout=90)
    r.raise_for_status()
    return r.json()

def metadata(identifier):
    r = session.get(META + quote(identifier, safe=""), timeout=60)
    r.raise_for_status()
    return r.json()

def extract_text(data, filename):
    if filename.lower().endswith(".txt"):
        return data.decode("utf-8-sig", errors="replace")
    if filename.lower().endswith(".epub"):
        out=[]
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for n in z.namelist():
                if n.lower().endswith((".xhtml",".html",".htm")):
                    raw=z.read(n).decode("utf-8",errors="replace")
                    raw=re.sub(r"(?is)<(script|style).*?>.*?</\1>"," ",raw)
                    raw=re.sub(r"(?s)<[^>]+>"," ",raw)
                    raw=re.sub(r"&nbsp;"," ",raw)
                    raw=re.sub(r"&amp;","&",raw)
                    raw=re.sub(r"&lt;","<",raw)
                    raw=re.sub(r"&gt;",">",raw)
                    out.append(raw)
        return "\n\n".join(out)
    return ""

def main():
    found={}
    errors=[]
    for term in TERMS:
        if len(found) >= TARGET: break
        try:
            for page in range(1, 4):
                payload=search(term,page)
                resp=payload.get("response",{})
                docs=resp.get("docs",[])
                for row in docs:
                    ident=row.get("identifier")
                    if ident and ident not in found:
                        ok,evidence=explicit_reuse(row)
                        found[ident]={**row,"source_id":"archive.org:"+ident,
                          "catalogue_url":f"https://archive.org/details/{ident}",
                          "source":"Internet Archive Advanced Search",
                          "rights_evidence":evidence,
                          "rights_status":"metadata_reuse_evidence_found_review_translation_and_edition" if ok else "review_required",
                          "download":bool(ok),
                          "philosophical_relation":"unclassified"}
                        if len(found)>=TARGET: break
                if len(found)>=TARGET or len(docs)<200: break
                time.sleep(0.15)
            print(f"IA_SEARCH_OK term={term!r} candidates={len(found)}", flush=True)
        except Exception as e:
            errors.append({"term":term,"error":str(e)})
            print(f"IA_SEARCH_ERROR term={term!r} error={e}", flush=True)
        time.sleep(0.2)

    rows=sorted(found.values(),key=lambda x:(-int(x.get("downloads") or 0),s(x.get("title")).casefold()))
    DISC.parent.mkdir(parents=True,exist_ok=True)
    DISC.write_text(json.dumps({
      "generated_at":datetime.now(timezone.utc).isoformat(),"source":"Internet Archive Advanced Search",
      "target":TARGET,"candidate_count":len(rows),
      "explicit_reuse_evidence_count":sum(1 for x in rows if x["download"]),
      "downloaded_count":0,"accepted_count":0,"errors":errors,
      "policy":"Search results are candidates. Item-level license/rights evidence is required for acquisition; translation, edition, author death date, OCR quality and Spanish/EU status still require review.",
      "candidates":rows
    },ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"IA_CANDIDATES={len(rows)} EXPLICIT_REUSE={sum(1 for x in rows if x['download'])} ERRORS={len(errors)}",flush=True)

    downloaded=[]; failures=[]
    for candidate in (x for x in rows if x["download"]):
        if len(downloaded)>=DOWNLOAD_LIMIT: break
        ident=candidate["identifier"]
        try:
            md=metadata(ident)
            item=md.get("metadata",{})
            # Re-check rights on the authoritative item metadata, not just search index.
            ok,evidence=explicit_reuse(item)
            if not ok:
                failures.append({"identifier":ident,"error":"item_metadata_has_no_explicit_reuse_evidence"})
                continue
            files=md.get("files",[])
            usable=[]
            for f in files:
                name=f.get("name","")
                fmt=s(f.get("format")).lower()
                # IA commonly labels OCR derivatives as "DjVuTXT" (not
                # "DjVu text"). Trust the derivative filename extension rather
                # than a brittle format-label whitelist; EPUB is also supported.
                if name.lower().endswith((".txt", ".epub")):
                    size = int(f.get("size") or 0)
                    if 2_500 <= size <= 80_000_000:
                        usable.append(f)
            if not usable:
                failures.append({"identifier":ident,"error":"no_usable_txt_derivative"})
                continue
            # Prefer the largest TXT OCR derivative; fall back to EPUB.
            txt_files=[f for f in usable if f.get("name","").lower().endswith(".txt")]
            chosen=max(txt_files or usable,key=lambda f:int(f.get("size") or 0))
            url=BASE+quote(ident,safe="")+"/"+quote(chosen["name"],safe="")
            r=session.get(url,timeout=120);r.raise_for_status()
            body=extract_text(r.content,chosen["name"])
            body=re.sub(r"\r\n?","\n",body)
            body=re.sub(r"[ \t]+\n","\n",body)
            body=re.sub(r"\n{4,}","\n\n\n",body).strip()
            if len(body)<MIN_CHARS:
                failures.append({"identifier":ident,"error":f"text_too_short:{len(body)}"})
                continue
            creator=item.get("creator") or candidate.get("creator")
            if not creator:
                failures.append({"identifier":ident,"error":"missing_creator"})
                continue
            path=RAW/(re.sub(r"[^A-Za-z0-9._-]+","_",ident) + ".txt")
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(body+"\n",encoding="utf-8")
            digest=hashlib.sha256((body+"\n").encode("utf-8")).hexdigest()
            downloaded.append({
              "id":"archive.org:"+ident,"title":item.get("title") or candidate.get("title"),
              "author":s(creator),"translator":item.get("translator") or item.get("contributor"),
              "publication_date":item.get("date") or item.get("year"),
              "language":s(item.get("language") or candidate.get("language")),
              "source":"Internet Archive","source_url":f"https://archive.org/details/{ident}",
              "download_url":url,"file":str(path.relative_to(ROOT)),"sha256":digest,
              "characters":len(body),"archive_identifier":ident,"archive_file":chosen["name"],
              "rights_status":"metadata_reuse_evidence_found_review_translation_and_edition",
              "rights_evidence":evidence,"licenseurl":s(item.get("licenseurl")),
              "rights_statement":s(item.get("rights"))[:1000],
              "philosophical_relation":"unclassified",
              "review_required":["verify_author_and_death_date_for_Spain","verify_translator_and_translation_rights",
                                 "verify_edition_and_ocr","semantic_relevance_and_deduplication"]
            })
            print(f"IA_DOWNLOADED {ident} chars={len(body)}",flush=True)
            time.sleep(0.25)
        except Exception as e:
            failures.append({"identifier":ident,"error":str(e)[:500]})
            print(f"IA_DOWNLOAD_ERROR {ident}: {e}",flush=True)

    MANIFEST_DIR.mkdir(parents=True,exist_ok=True)
    manifest={"generated_at":datetime.now(timezone.utc).isoformat(),"source":"Internet Archive",
      "records":downloaded,"downloaded_count":len(downloaded),"failed_or_skipped_count":len(failures),
      "failures":failures,"note":"A file downloaded under explicit item-level reuse metadata is not yet legally or semantically approved for Spanish training. Translation and edition rights must be reviewed separately."}
    out=MANIFEST_DIR/f"archive-org-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    out.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    from collections import Counter
    failure_counts=Counter(x.get("error","unknown") for x in failures)
    print(f"IA_FAILURE_BREAKDOWN={json.dumps(failure_counts,ensure_ascii=False)}",flush=True)
    print(f"IA_DOWNLOAD_TOTAL={len(downloaded)} FAILURES={len(failures)} MANIFEST={out}",flush=True)
    # A successful run must have acquired at least one full text.
    return 0 if downloaded else 2
if __name__=="__main__": raise SystemExit(main())
