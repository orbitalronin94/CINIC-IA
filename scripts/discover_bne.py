#!/usr/bin/env python3
"""Discover relevant records in BNE's explicitly public-domain dataset (CC-BY 4.0).
This script indexes metadata only; it does not treat catalogue rows as downloaded texts.
"""
from __future__ import annotations
import csv, io, json, re, sys, time, zipfile
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"corpus"/"discovery"/"bne-candidates.json"
ZIP_URL="https://www.bne.es/media/datosgob/bdh/dominiopublico/dominiopublico_csv-utf8.zip"
SOURCE="https://datos.gob.es/es/catalogo/ea0019768-biblioteca-digital-documentos-en-dominio-publico1"
HEADERS={"User-Agent":"CINIC-IA research corpus discovery (BNE public-domain dataset; see github.com/orbitalronin94/CINIC-IA)"}
TERMS=[
 "filosof","metafis","etica","moral","logica","epistem","ontolog","politic","estado",
 "gobierno","república","republica","democr","anarqu","socialis","liberalis","comunis",
 "derecho natural","derecho politico","derecho político","soberan","contrato social",
 "religion","religión","ateis","teolog","ciencia","psicolog","sociolog","econom",
 "estoic","epicur","platon","aristotel","seneca","ciceron","marco aurelio","lucrecio",
 "spinoza","kant","rousseau","hobbes","locke","montesquieu","maquiavelo","nietzsche",
 "bakunin","kropotkin","proudhon","stirner","marx","hegel","voltaire","rousseau",
 "educacion","educación","instruccion","instrucción","pedagog","libertad","justicia",
 "revolucion","revolución","constitucion","constitución","democracia","cortes"
]
def norm(s):
    return re.sub(r"[^a-z0-9]+","_",s.casefold()).strip("_")
def pick(row, aliases):
    normalized={norm(k):v for k,v in row.items() if k}
    for alias in aliases:
        for key,value in normalized.items():
            if alias in key and value and str(value).strip():
                return str(value).strip()
    return ""
def main():
    OUT.parent.mkdir(parents=True,exist_ok=True)
    s=requests.Session();s.headers.update(HEADERS)
    print("Downloading BNE public-domain metadata CSV...")
    response=s.get(ZIP_URL,timeout=180);response.raise_for_status()
    raw=response.content
    if not raw.startswith(b"PK"):
        raise RuntimeError("BNE metadata endpoint did not return a ZIP archive")
    zf=zipfile.ZipFile(io.BytesIO(raw))
    names=[n for n in zf.namelist() if n.lower().endswith(".csv")]
    if not names: raise RuntimeError("No CSV found in BNE metadata ZIP")
    candidates=[]; total=0; seen=set()
    for name in names:
        with zf.open(name) as stream:
            wrapper=io.TextIOWrapper(stream,encoding="utf-8-sig",errors="replace",newline="")
            sample=wrapper.read(8192); wrapper.seek(0)
            try: dialect=csv.Sniffer().sniff(sample,delimiters=";,\t")
            except csv.Error: dialect=csv.excel
            reader=csv.DictReader(wrapper,dialect=dialect)
            for row in reader:
                total+=1
                title=pick(row,["title","titulo","titulo_preferido","dc_title","bib_title"])
                if not title: continue
                blob=" ".join(str(v) for v in row.values() if v).casefold()
                if not any(term in blob for term in TERMS): continue
                identifier=pick(row,["ark","identifier","identificador","id_bne","control_number","uri"])
                item_url=pick(row,["url_ocr","ocr_url","text_url","url_text","url_txt","texto_completo","fulltext","url_objeto","url_digital","url"])
                key=identifier or item_url or title.casefold()
                if key in seen: continue
                seen.add(key)
                author=pick(row,["creator","author","autor","dc_creator"])
                date=pick(row,["date","fecha","publication_date","fecha_publicacion"])
                subjects=pick(row,["subject","materia","dc_subject","tema"])
                language=pick(row,["language","idioma","dc_language"])
                candidates.append({
                    "source_id":"bne:"+key,"title":title,"author":author or "No identificado en metadatos",
                    "publication_date":date,"subjects":subjects,"language":language,
                    "catalogue_record":identifier,"text_or_object_url":item_url or None,
                    "source_dataset":SOURCE,"source_dataset_license":"CC-BY-4.0",
                    "source_dataset_rights_statement":"BNE states this dataset contains digitised works in the public domain and permits free reuse under BNE CC-BY terms.",
                    "rights_status":"approved_pd_es" if language.casefold() in ("spa","es","español","spanish","") else "review_required",
                    "download":False,
                    "philosophical_relation":"unclassified",
                    "review_note":"BNE public-domain collection; verify item language, OCR target, author/translator and any modern editorial contribution before enabling download."
                })
    candidates.sort(key=lambda x:(x["title"].casefold(),x["author"].casefold()))
    payload={
      "generated_at":datetime.now(timezone.utc).isoformat(),"source":"BNE Digital public-domain metadata CSV",
      "source_url":SOURCE,"dataset_license":"CC-BY-4.0","dataset_total_rows":total,
      "candidate_count":len(candidates),"downloaded_count":0,"accepted_count":0,
      "policy":"Metadata discovery only. No full text is downloaded and no candidate is counted as accepted.",
      "field_names_note":"BNE metadata headers vary; text_or_object_url is best-effort field detection and must be checked before text acquisition.",
      "candidates":candidates
    }
    OUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"BNE_ROWS={total} RELEVANT_CANDIDATES={len(candidates)} DOWNLOADED=0 ACCEPTED=0 FILE={OUT}")
    return 0 if candidates else 1
if __name__=="__main__": raise SystemExit(main())
