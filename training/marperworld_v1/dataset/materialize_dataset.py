#!/usr/bin/env python3
"""Materialize image-bearing MarperWorld Actions artifacts into the dataset folder."""
import argparse, hashlib, json, os, pathlib, sys, urllib.request, urllib.error, zipfile, io
from PIL import Image, UnidentifiedImageError

ROOT = pathlib.Path(__file__).resolve().parent
MANIFEST = ROOT / "artifacts_manifest.json"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}

def request_bytes(url, token):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "MarperWorld-Dataset-Materializer",
    })
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()

def valid_image(data):
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.verify()
        with Image.open(io.BytesIO(data)) as im:
            return im.format, im.size
    except (UnidentifiedImageError, OSError, ValueError):
        return None, None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--include-model-artifacts", action="store_true")
    ap.add_argument("--limit", type=int, default=0, help="debug limit; 0 means all")
    args = ap.parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN with Actions read access.")
    artifacts = json.loads(MANIFEST.read_text(encoding="utf-8"))
    allowed = {"visual_or_mixed", "metadata_review", "other"}
    if args.include_model_artifacts:
        allowed.add("model_checkpoint")
    selected = [a for a in artifacts if not a["expired"] and a["category"] in allowed]
    if args.limit:
        selected = selected[:args.limit]
    out = ROOT / "review"
    out.mkdir(parents=True, exist_ok=True)
    dup = ROOT / "duplicates"
    dup.mkdir(parents=True, exist_ok=True)
    seen = {}
    manifest_path = ROOT / "manifest.jsonl"
    count_images = 0
    count_invalid = 0
    with manifest_path.open("a", encoding="utf-8") as mf:
        for i, artifact in enumerate(selected, 1):
            aid = str(artifact["id"])
            print(f"[{i}/{len(selected)}] {artifact['name']} ({artifact['size_mb']} MB)", flush=True)
            try:
                archive = request_bytes(artifact["archive_api_url"], token)
                with zipfile.ZipFile(io.BytesIO(archive)) as zf:
                    for member in zf.infolist():
                        if member.is_dir():
                            continue
                        suffix = pathlib.Path(member.filename).suffix.lower()
                        if suffix not in IMAGE_EXTS:
                            continue
                        data = zf.read(member)
                        fmt, dimensions = valid_image(data)
                        if not fmt:
                            count_invalid += 1
                            continue
                        sha = hashlib.sha256(data).hexdigest()
                        ext = suffix if suffix else "." + fmt.lower()
                        record = {
                            "sha256": sha, "artifact_id": artifact["id"],
                            "artifact_name": artifact["name"], "run_id": artifact["run_id"],
                            "member": member.filename, "bytes": len(data),
                            "format": fmt, "width": dimensions[0], "height": dimensions[1],
                            "status": "review_candidate"
                        }
                        if sha in seen:
                            record["status"] = "duplicate"
                            record["canonical_path"] = seen[sha]
                            target = dup / f"{sha}.duplicate.json"
                            target.write_text(json.dumps(record, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
                        else:
                            rel = pathlib.Path("review") / f"{sha}{ext}"
                            (ROOT / rel).write_bytes(data)
                            seen[sha] = rel.as_posix()
                            record["path"] = rel.as_posix()
                            count_images += 1
                        mf.write(json.dumps(record, ensure_ascii=False)+"\n")
            except (urllib.error.URLError, zipfile.BadZipFile, OSError) as exc:
                mf.write(json.dumps({"artifact_id": artifact["id"], "artifact_name": artifact["name"], "status": "download_error", "error": str(exc)}, ensure_ascii=False)+"\n")
                print(f"ERROR {aid}: {exc}", file=sys.stderr, flush=True)
    print(json.dumps({"artifacts_processed": len(selected), "unique_images_written": count_images, "invalid_images": count_invalid, "unique_hashes": len(seen)}, indent=2))

if __name__ == "__main__":
    main()
