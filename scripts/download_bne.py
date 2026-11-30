#!/usr/bin/env python3
"""Download curated Spanish OCR texts from BNE's public-domain-only collection.
Only records in BNE's dedicated public-domain dataset are eligible. Metadata and
full-text files are retained with attribution, SHA256, and conservative quality gates.
"""
from __future__ import annotations
import csv,hashlib,io,json,re,sys,time,zipfile
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlparse
import requests

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"corpus"/"raw"/"bne"
REPORTS=ROOT/"corpus"/"manifests"
CSV_URL="https://www.bne.es/media/datosgob/bdh/dominiopublico/dominiopublico_csv-utf8.zip"
SOURCE="https://datos.gob.es/es/catalogo/ea0019768-biblioteca-digital-documentos-en-dominio-publico1"
HEADERS={"User-Agent":"CINIC-IA open research corpus (BNE public-domain collection; see repository)"}
TERMS=[
"filosof","metafis","etica","moral","logica","epistem","ontolog","politic","estado",
"gobierno","republica","democr","anarqu","socialis","liberalis","comunis","derecho",
"soberan","contrato social","religion","ateis","teolog","ciencia","psicolog","sociolog",
"econom","estoic","epicur","platon","aristotel","seneca","ciceron","marco aurelio",
"spinoza","kant","rousseau","hobbes","locke","montesquieu","maquiavelo","nietzsche",
"bakunin","kropotkin","proudhon","stirner","marx","hegel","voltaire","educacion",
"pedagog","libertad","justicia","revolucion","constitucion","cortes","historia natural",
"antropologia","antropología","derecho natural","ciencia politica","ciencia política"
]
FE_PERSONAL={"diogenes","diogenes de sinope","antistenes","crates","max stirner","mijael bakunin",
"bakunin","piotr kropotkin","kropotkin","ricardo mella","rafael barrett","teresa claramunt",
"emma goldman","errico malatesta","manuel gonzalez prada","gonzalez prada","friedrich nietzsche",
"pierre joseph proudhon","proudhon"}
ADVERSARIES={"platon","platón","aristoteles","aristóteles","thomas hobbes","hobbes","jean jacques rousseau",
"rousseau","john locke","locke","hegel","karl marx","marx","auguste comte","comte","jaime balmes",
"juan donoso cortes","donoso cortes","maquiavelo","montesquieu"}
def norm(x): return re.sub(r"[^a-z0-9]+","_",str(x).casefold()).strip("_")
def get(row, aliases):
    items={norm(k):v for k,v in row.items() if k}
    for alias in aliases:
        for k,v in items.items():
            if alias in k and v and str(v).strip(): return str(v).strip()
    return ""
def relation(author,title,subjects):
    s=norm(author)
    if any(norm(a) in s for a in FE_PERSONAL): return "fe_personal"
    if any(norm(a) in s for a in ADVERSARIES): return "adversario_intelectual"
    return "unclassified"
def clean(text):
    text=text.replace("\x00","")
    text=re.sub(r"\r\n?","\n",text)
    text=re.sub(r"\n[ \t]+","\n",text)
    text=re.sub(r"\n{4,}","\n\n\n",text)
    return text.strip()+"\n"
def main():
    OUT.mkdir(parents=True,exist_ok=True); REPORTS.mkdir(parents=True,exist_ok=True)
    s=requests.Session();s.headers.update(HEADERS)
    print("BNE: fetching public-domain CSV index")
    r=s.get(CSV_URL,timeout=180);r.raise_for_status()
    z=zipfile.ZipFile(io.BytesIO(r.content))
    csv_names=[n for n in z.namelist() if n.lower().endswith(".csv")]
    if not csv_names: raise RuntimeError("No CSV in BNE public-domain dataset")
    rows=[]; seen=set(); scanned=0
    for name in csv_names:
        with z.open(name) as raw:
            stream=io.TextIOWrapper(raw,encoding="utf-8-sig",errors="replace",newline="")
            sample=stream.read(10000);stream.seek(0)
            try: dialect=csv.Sniffer().sniff(sample,delimiters=";,\t")
            except csv.Error: dialect=csv.excel
            for row in csv.DictReader(stream,dialect=dialect):
                scanned+=1
                title=get(row,["title","titulo","titulo_preferido","dc_title","bib_title"])
                if not title: continue
                blob=" ".join(str(v) for v in row.values() if v).casefold()
                if not any(t in blob for t in TERMS): continue
                language=get(row,["language","idioma","dc_language","marc_041"])
                if language and not any(x in norm(language) for x in ("spa","espanol","spanish","castellano")): continue
                # Accept only explicit OCR/plain-text fields, never a generic catalogue/object URL.
                text_url=get(row,["url_ocr","ocr_url","text_url","url_text","url_txt","texto_completo","fulltext","texto_ocr","urltexto"])
                if not text_url or not text_url.startswith("http"): continue
                ident=get(row,["ark","identifier","identificador","id_bne","control_number","uri","id"])
                author=get(row,["creator","author","autor","dc_creator","marc_100"])
                date=get(row,["date","fecha","publication_date","fecha_publicacion"])
                subjects=get(row,["subject","materia","dc_subject","tema"])
                key=ident or text_url
                if key in seen: continue
                seen.add(key)
                rows.append({"id":"bne_"+hashlib.sha1(key.encode()).hexdigest()[:14],
                    "title":title,"author":author or "Autor no identificado","date":date,
                    "subjects":subjects,"language":language or "unspecified",
                    "text_url":text_url,"catalogue_record":ident or None,
                    "source_url":SOURCE,"source_dataset_license":"CC-BY-4.0",
                    "work_rights":"BNE public-domain-only collection",
                    "philosophical_relation":relation(author,title,subjects)})
    print(f"BNE_SCAN rows={scanned} relevant_with_explicit_ocr_url={len(rows)}")
    records=[]; failures=[]
    # Rate-limit requests and impose a maximum of 500 documents per run; each subsequent run resumes by SHA/filename.
    for i,item in enumerate(rows[:500]):
        path=OUT/(item["id"]+".txt")
        if path.exists() and path.stat().st_size>10000:
            records.append({**item,"file":str(path.relative_to(ROOT)),"bytes":path.stat().st_size,
                "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"status":"downloaded_cached"})
            continue
        try:
            resp=s.get(item["text_url"],timeout=120);resp.raise_for_status()
            body=resp.content
            if len(body)<10000: raise ValueError(f"OCR too short ({len(body)} bytes)")
            # Text URLs must return actual text, not an HTML landing page or PDF.
            ctype=resp.headers.get("Content-Type","").lower()
            if "pdf" in ctype or body[:5]==b"%PDF-" or b"<html" in body[:500].lower():
                raise ValueError("URL returned PDF/HTML instead of plain OCR text")
            decoded=body.decode("utf-8",errors="replace")
            if decoded.count("\ufffd")/max(1,len(decoded))>0.02: decoded=body.decode("cp1252",errors="replace")
            text=clean(decoded)
            if len(text)<10000: raise ValueError(f"Cleaned OCR too short ({len(text)} chars)")
            digest=hashlib.sha256(text.encode("utf-8")).hexdigest()
            path.write_text(text,encoding="utf-8")
            records.append({**item,"file":str(path.relative_to(ROOT)),"characters":len(text),
                "bytes":path.stat().st_size,"sha256":digest,"status":"downloaded",
                "retrieved_at":datetime.now(timezone.utc).isoformat()})
            print(f"BNE_OK {item['title'][:70]} chars={len(text)} sha={digest[:12]}")
        except Exception as e:
            failures.append({"id":item["id"],"title":item["title"],"url":item["text_url"],"error":str(e)})
            print(f"BNE_FAIL {item['title'][:70]}: {e}",file=sys.stderr)
        time.sleep(2)
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report={"generated_at":datetime.now(timezone.utc).isoformat(),"source":"BNE Digital public-domain collection",
      "source_url":SOURCE,"dataset_license":"CC-BY-4.0","scanned_metadata_rows":scanned,
      "eligible_records_with_ocr_url":len(rows),"attempted":min(len(rows),500),
      "downloaded_count":len(records),"failed_count":len(failures),
      "records":records,"failures":failures,
      "policy":"Only the BNE public-domain dataset was used; each downloaded OCR passed text-format and 10k-character gates. Human semantic/OCR review remains before training."}
    out=REPORTS/f"bne-{stamp}.json"
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"BNE_DOWNLOAD_SUMMARY downloaded={len(records)} failed={len(failures)} report={out}")
    return 0 if records else 1
if __name__=="__main__": raise SystemExit(main())
