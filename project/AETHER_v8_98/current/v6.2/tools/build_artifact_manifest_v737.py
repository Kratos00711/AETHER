#!/usr/bin/env python3
"""Build a deterministic SHA-256 index of selected workspace evidence artifacts."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from aether_v6.artifact_manifest_v737 import build_artifact_manifest

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    ap.add_argument('--paths',nargs='+',required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args(); root=a.root.resolve()
    manifest=build_artifact_manifest(root,a.paths)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(a.output),'entries':len(manifest['entries']),'manifest_sha256':manifest['manifest_sha256']},indent=2))
if __name__=='__main__': main()
