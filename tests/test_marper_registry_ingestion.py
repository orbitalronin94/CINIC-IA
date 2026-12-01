#!/usr/bin/env python3
"""Small regression test for the Marper registry ingestion script."""
import json, subprocess, sys, tempfile
from pathlib import Path

SCRIPT=Path("scripts/update_marper_master_registry.py")
with tempfile.TemporaryDirectory() as td:
    root=Path(td); registry=root/"registry.json"; candidates=root/"candidates"
    block=candidates/"artifact"/"block_01"; block.mkdir(parents=True)
    (block/"001_test.jpg").write_bytes(b"fake-jpeg-bytes")
    (block/"manifest.json").write_text(json.dumps({
        "batch":1,"block":1,"status":"success","guidance_scale":4.3,
        "model_id":"test-model","assets":[{"id":"001_test","file":"output/block_01/001_test.jpg",
        "width":768,"height":1152,"bytes":15,"seconds":2.5}]
    }))
    reg={"cards":[{"id":"001","status":"IDEA","candidates":[{"block":i,"status":"NOT_STARTED"} for i in range(1,21)]}]}
    registry.write_text(json.dumps(reg))
    audit=root/"audit.json"; audit.write_text(json.dumps({"candidates":[
        {"card_id":"001_test","block":1,"technical_flags":[]}
    ]}))
    subprocess.run([sys.executable,str(SCRIPT),"--registry",str(registry),
        "--candidates",str(candidates),"--audit",str(audit),"--write"],check=True)
    updated=json.loads(registry.read_text())
    c=updated["cards"][0]["candidates"][0]
    assert c["status"]=="GENERATED" and c["technical_qa"]=="PASS"
    assert len(c["sha256"])==64 and updated["cards"][0]["status"]=="GENERATED"
print("registry ingestion test passed")
