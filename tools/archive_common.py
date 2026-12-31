"""Standard-library helpers for exact AETHER archive preservation.

These functions read publication data. They never import the research project.
"""
from pathlib import Path, PurePosixPath
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]

def digest_file(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def safe_destination(root,relative):
    parts=PurePosixPath(relative).parts
    if not parts or PurePosixPath(relative).is_absolute() or '..' in parts or any(':' in p or '\\' in p for p in parts):
        raise ValueError('Unsafe archive path')
    root=Path(root).resolve()
    target=root.joinpath(*parts).resolve()
    if not target.is_relative_to(root):raise ValueError('Path escapes output directory')
    return target

def read_file_map(root=ROOT):
    return json.loads((Path(root)/'archive/FILE_MAP.json').read_text(encoding='utf-8'))

def payload_segments(record,root=ROOT):
    if record['storage']=='file':
        yield safe_destination(root,record['repository_path'])
    elif record['storage']=='chunks':
        for chunk in record['chunks']:yield safe_destination(root,chunk['path'])
    else:raise ValueError('Unknown storage mode')

def verify_record(record,root=ROOT):
    total=0;h=hashlib.sha256()
    for path in payload_segments(record,root):
        with path.open('rb') as f:
            while block:=f.read(1024*1024):total+=len(block);h.update(block)
    if total!=record['bytes'] or h.hexdigest()!=record['sha256']:
        raise ValueError('Content mismatch: '+record['original_path'])
    return total
