from __future__ import annotations
import ast
from pathlib import Path

source = Path("scripts/prepare_marperworld_sana_lora_dataset.py").read_text(encoding="utf-8")
tree = ast.parse(source)
wanted = {"kind_for", "caption_for"}
nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
assert {node.name for node in nodes} == wanted
scope = {"Path": Path}
exec(compile(ast.Module(body=nodes, type_ignores=[]), "<caption-functions>", "exec"), scope)
kind_for, caption_for = scope["kind_for"], scope["caption_for"]

cases = [
    ("art/1796372465213.jpg", "The Throne of the Tithe", "sacrificial taxation and ritual economy"),
    ("art/1796372474784.jpg", "The Price of Sanctuary", "refuge, coercion and the price of belonging"),
    ("art/1796372486476.jpg", "The Hunter and the Last Vial", "demon hunter and relics"),
    ("art/scene_02_the_market_of_dead_gods.png", "The Market of Dead Gods", "night market and relic trade"),
]
for path, subject, expected in cases:
    caption = caption_for(path, subject, kind_for(subject))
    assert subject in caption, (subject, caption)
    assert expected in caption, (expected, caption)
    assert caption.count(kind_for(subject)) == 1, (subject, caption)
print(f"PASS: {len(cases)} semantic caption regression cases")
