#!/usr/bin/env python3
"""Full MARPER V3 tournament using Anima Turbo 1.1 Q4 and one persistent sd-server per seed."""
import os, re, json, time, base64, hashlib, subprocess, urllib.request, urllib.error
from pathlib import Path
from PIL import Image, ImageDraw

SPEC = Path("art/spec/MARPER-MD-TORNEO-EXTENSO-V3.md")
BLOCK = int(os.environ.get("SEED_BLOCK", "1"))
BASE = 2026113000 + BLOCK * 100000
OUT = Path("output") / f"MARPER-ANIMA-TURBO-SEED-{BLOCK:02d}"
SERVER = "http://127.0.0.1:1234"
MODEL = {
    "recipe": "anima",
    "models": {
        "diffusion_model": "diffusion_models/anima-turbo-v1.1-Q4_0.gguf",
        "llm": "text_encoders/Qwen3-0.6B-Base.Q8_0.gguf",
        "vae": "vae/qwen_image_vae.safetensors"
    }
}
STYLE = "MARPER-GOTHIC-SEINEN-CYBERPUNK-03"
PALETTE = "Palette only: ink black #0a0a0f, bone white #e8d5a3, gothic parchment #c9b896, copper #c47b3a, blood red #8a2f2f, teal neon #00e5c7, purple corrupted #3a1a5a, gold #d9a441, gothic violet #2a1a3a, candle orange #ff8c2e."
ARENAS = [
    ("Arena griega", "Ancient Greek myth combat arena, broken marble columns fused with neon circuitry, cracked marble floor with subtle purple fissures, distant classical ruins, dramatic sky, broad empty lower-center combat floor."),
    ("Arena nórdica", "Norse myth combat arena, snow-covered stone landscape, enormous Yggdrasil tree in the distance with glowing circuit branches, purple aurora across a cold sky, broad empty lower-center snowfield."),
    ("Arena egipcia", "Egyptian myth combat arena, ancient temple court, distant pyramids threaded with fine circuits, monumental balance scale silhouette in the background, copper sun haze, broad empty lower-center stone floor."),
    ("Arena japonesa", "Japanese myth combat arena, ancient temple and torii gates fused with fine circuitry, separated sun and moon in the sky, restrained teal and gold light with distant purple corruption, broad empty lower-center courtyard.")
]

def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:70]

def load_assets():
    text = SPEC.read_text(encoding="utf-8")
    heads = list(re.finditer(r"(?m)^###\s+(.+)$", text))
    assets = []
    for i, m in enumerate(heads):
        h = m.group(1).strip()
        start = m.end()
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        chunk = text[start:end]
        section = int(h.split(".")[0]) if re.match(r"\d+\.", h) else 0
        keep = (section <= 13 and "Prompt" in h) or section in (14, 15) or (section == 16 and bool(re.match(r"16\.[1-5]\b", h)))
        if not keep:
            continue
        blocks = re.findall(r"```\s*\n(.*?)\n```", chunk, re.S)
        if blocks:
            cat = "characters" if section <= 13 else ("enemies" if section == 14 else ("objects" if section == 15 else "backgrounds"))
            raw_prompt = blocks[0].strip()
            parts = re.split(r"(?im)^\s*Negative:\s*", raw_prompt, maxsplit=1)
            positive = parts[0].strip()
            negative = parts[1].strip() if len(parts) > 1 else "worst quality, low quality, blurry, jpeg artifacts, text, watermark, signature, extra arms, extra legs, deformed hands"
            assets.append({"category": cat, "name": slug(h), "heading": h, "prompt": positive, "negative_prompt": negative})
    for h, p in ARENAS:
        assets.append({"category": "backgrounds", "name": slug(h), "heading": h,
            "prompt": f"STYLE SEED: {STYLE} - BACKGROUND. Gothic seinen cyberpunk, dark gothic cathedral cyberpunk, Victorian gothic decay + neon, detailed dark moody wide view. {p} Empty center for characters, no characters, no text. {PALETTE}"})
    if len(assets) != 40:
        raise RuntimeError(f"Expected 40 V3 assets, parsed {len(assets)}: " + ", ".join(a["heading"] for a in assets))
    return assets

def http_json(method, path, payload=None, timeout=120):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(SERVER + path, data=data, method=method,
        headers={"Content-Type": "application/json"} if data is not None else {})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read()
        return json.loads(raw.decode("utf-8")) if raw else {}

def wait_server(proc, log):
    deadline = time.time() + 180
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"sd-server exited with code {proc.returncode}; see {log}")
        try:
            http_json("GET", "/sdcpp/v1/capabilities", timeout=5)
            print("SERVER_READY=1", flush=True)
            return
        except Exception:
            time.sleep(2)
    raise TimeoutError(f"sd-server did not become ready; see {log}")

def generate_one(prompt, negative_prompt, seed, first):
    body = {
        "prompt": prompt,
        "negative_prompt": negative_prompt,
        "width": 512,
        "height": 512,
        "seed": seed,
        "batch_count": 1,
        "sample_params": {
            "scheduler": "sgm_uniform",
            "sample_method": "euler",
            "sample_steps": 4,
            "guidance": {"txt_cfg": 1.0}
        },
        "preview": "none",
        "output_format": "png"
    }
    if first:
        body["model"] = MODEL
    submitted = http_json("POST", "/sdcpp/v1/img_gen", body, timeout=180)
    job_id = submitted.get("id")
    if not job_id:
        raise RuntimeError(f"Server did not return a job id: {submitted}")
    deadline = time.time() + 600
    last_report = 0
    while time.time() < deadline:
        job = http_json("GET", f"/sdcpp/v1/jobs/{job_id}", timeout=60)
        status = job.get("status")
        if status == "completed":
            images = (job.get("result") or {}).get("images") or []
            if not images or not images[0].get("b64_json"):
                raise RuntimeError(f"Completed job has no image payload: {job}")
            return base64.b64decode(images[0]["b64_json"])
        if status in ("failed", "cancelled"):
            raise RuntimeError(f"Generation {status}: {job.get('error')}")
        now = time.time()
        if now - last_report >= 30:
            print(f"GENERATION_WAIT job={job_id} status={status} elapsed={int(now-(deadline-600))}s", flush=True)
            last_report = now
        time.sleep(3)
    raise TimeoutError(f"Generation job {job_id} exceeded 10 minutes")

def contact(paths, target, cols=4):
    w = h = 256
    label = 30
    rows = (len(paths) + cols - 1) // cols
    im = Image.new("RGB", (cols*w, rows*(h+label)), (25,24,31))
    d = ImageDraw.Draw(im)
    for i, p in enumerate(paths):
        a = Image.open(p).convert("RGB")
        a.thumbnail((w-8,h-8))
        x = (i%cols)*w + (w-a.width)//2
        y = (i//cols)*(h+label) + (h-a.height)//2
        im.paste(a,(x,y))
        d.text(((i%cols)*w+4,(i//cols)*(h+label)+h+3),p.stem[:32],fill=(235,225,195))
    im.save(target, quality=90)

def main():
    for c in ("characters","enemies","objects","backgrounds","contact-sheets"):
        (OUT/c).mkdir(parents=True,exist_ok=True)
    assets = load_assets()
    model_files = [Path("anima-models/diffusion_models/anima-turbo-v1.1-Q4_0.gguf"), Path("anima-models/text_encoders/Qwen3-0.6B-Base.Q8_0.gguf"), Path("anima-models/vae/qwen_image_vae.safetensors")]
    model_sha256 = {str(p): sha256_file(p) for p in model_files}
    manifest = {
        "tournament":"MARPER Anima Turbo 1.1 CPU persistent-server V3",
        "seed_block":BLOCK,"base_seed":BASE,
        "model":"Anima Turbo 1.1 2B GGUF Q4_0",
        "text_encoder":"Qwen3-0.6B-Base Q8_0 GGUF","vae":"qwen_image_vae.safetensors",
        "model_sha256":model_sha256,"model_snapshot":"JoyFusionAI/gguf-anima + JoyFusionAI/gguf-components (pinned by SHA256)",
        "engine":"stable-diffusion.cpp sd-server native async API",
        "model_license":"CircleStone Labs Non-Commercial License v1.2; non-commercial use only",
        "cpu_build":"portable x86_64 baseline; GGML_NATIVE=OFF; AVX/AVX2/AVX512 disabled",
        "model_load_policy":"one persistent server process; weight residency TTL disabled (-1)",
        "spec":str(SPEC),"style_seed":STYLE,"resolution":"512x512 native",
        "steps":4,"sampler":"euler","guidance_txt_cfg":1.0,"assets":[],"failures":[]
    }
    log_path = OUT / "sd-server.log"
    env = os.environ.copy()
    env.setdefault("OMP_NUM_THREADS","4")
    env.setdefault("OPENBLAS_NUM_THREADS","4")
    started = time.time()
    model_configured = False
    with log_path.open("w",encoding="utf-8") as log:
        proc = subprocess.Popen(
            ["./sd-build-generic/bin/sd-server","--model-dir","anima-models","--listen-ip","127.0.0.1",
             "--listen-port","1234","--weight-residency-ttl","-1",
             "--max-pending-jobs","2","--log-level","info"],
            stdout=log,stderr=subprocess.STDOUT,env=env
        )
        try:
            wait_server(proc, log_path)
            for i,a in enumerate(assets,1):
                seed = BASE + i*7919
                prompt = "masterpiece, best quality, safe, " + a["prompt"]
                negative_prompt = a["negative_prompt"]
                if a["category"] in ("characters","enemies","objects"):
                    prompt += "\nOn a perfectly flat, uniform, solid magenta (#FF00FF) background, no shadow, no floor, no props, no ground line."
                else:
                    prompt += "\nNo characters, no people, no creatures, no text. Wide environment composition with empty center."
                prompt += "\n" + PALETTE + " Maintain exact MARPER Gothic Seinen Cyberpunk visual identity."
                target = OUT/a["category"]/f"{i:02d}_{a['name']}.png"
                t0 = time.time()
                print(f"[{BLOCK:02d}] {i}/40 {a['category']}/{a['name']} seed={seed}",flush=True)
                error = None
                for attempt in (1,2):
                    try:
                        raw = generate_one(prompt,negative_prompt,seed,first=(not model_configured))
                        target.write_bytes(raw)
                        model_configured = True
                        with Image.open(target) as im:
                            im.verify()
                        error = None
                        break
                    except Exception as exc:
                        error = str(exc)
                        print(f"RETRY={attempt} ERROR={error}",flush=True)
                        if attempt == 1:
                            time.sleep(5)
                elapsed = round(time.time()-t0,2)
                if error:
                    manifest["failures"].append({"index":i,"heading":a["heading"],"seed":seed,"error":error,"elapsed_seconds":elapsed})
                    print(f"FAILED={i}/40 error={error}",flush=True)
                    continue
                manifest["assets"].append({"index":i,"category":a["category"],"name":a["name"],
                    "heading":a["heading"],"seed":seed,"prompt":prompt,"file":str(target),
                    "elapsed_seconds":elapsed,"bytes":target.stat().st_size})
                print(f"SAVED={target} elapsed={elapsed:.2f}s total={time.time()-started:.1f}s",flush=True)
            manifest["elapsed_seconds"] = round(time.time()-started,1)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
    for c in ("characters","enemies","objects","backgrounds"):
        paths = sorted((OUT/c).glob("*.png"))
        if paths:
            contact(paths,OUT/"contact-sheets"/f"{c}.jpg",3 if c=="characters" else 4)
    manifest["completed_assets"] = len(manifest["assets"])
    manifest["failed_assets"] = len(manifest["failures"])
    (OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT/"README.md").write_text(
        f"# MARPER Anima Turbo 1.1 — Seed {BLOCK:02d}\n\n"
        f"- Model: Anima Turbo 1.1 2B GGUF Q4_0\n"
        f"- Runtime: persistent stable-diffusion.cpp sd-server CPU\n"
        f"- Model loading: once per seed job; residency TTL disabled\n"
        f"- Specification: V3\n- Planned assets: 40\n"
        f"- Completed: {manifest['completed_assets']}\n- Failed: {manifest['failed_assets']}\n"
        f"- Native resolution: 512x512 (no fake 1024 resize)\n"
        f"- Elapsed seconds: {manifest['elapsed_seconds']}\n",encoding="utf-8")
    print(f"TOURNAMENT_SEED_DONE={BLOCK:02d} ASSETS={manifest['completed_assets']} FAILED={manifest['failed_assets']} ELAPSED={manifest['elapsed_seconds']}",flush=True)
    if manifest["failures"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
