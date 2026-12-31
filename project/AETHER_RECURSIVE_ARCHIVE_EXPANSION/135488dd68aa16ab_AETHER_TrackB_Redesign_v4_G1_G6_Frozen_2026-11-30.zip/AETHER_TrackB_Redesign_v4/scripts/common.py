from __future__ import annotations
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]

def load_manifest():
    return json.loads((ROOT/'configs'/'development_seed_manifest_v4.json').read_text())

def seeds(label: str):
    return [int(x['seed']) for x in load_manifest()['roots'][label]]

def write_json(path: pathlib.Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')
