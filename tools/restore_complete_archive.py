"""Verify every download part and reconstruct the exact original AETHER ZIP."""
import argparse,hashlib,json,shutil,stat,zipfile,os
from pathlib import Path
from archive_common import ROOT,digest_file,safe_destination

def restore(parts_dir,output_dir,extract=False,manifest_path=None):
    parts_dir=Path(parts_dir).resolve();output=Path(output_dir).resolve()
    if output.exists() and any(output.iterdir()):raise ValueError('Use a new empty output directory')
    output.mkdir(parents=True,exist_ok=True)
    mp=Path(manifest_path) if manifest_path else parts_dir/'RELEASE_PARTS.json'
    if not mp.exists():mp=ROOT/'archive/RELEASE_PARTS.json'
    manifest=json.loads(mp.read_text(encoding='utf-8'))
    trusted=json.loads((ROOT/'archive/RELEASE_PARTS.json').read_text(encoding='utf-8'))
    if manifest!=trusted:raise ValueError('Parts manifest does not match the repository manifest')
    target=safe_destination(output,manifest['source_name'])
    temporary=target.with_suffix(target.suffix+'.assembling')
    if target.exists() or temporary.exists():raise FileExistsError('Output already exists')
    total=0;overall=hashlib.sha256()
    try:
        with temporary.open('xb') as dest:
            for record in manifest['parts']:
                part=safe_destination(parts_dir,record['name'])
                if part.stat().st_size!=record['asset_bytes'] or digest_file(part)!=record['asset_sha256']:
                    raise ValueError('Download checksum mismatch: '+record['name'])
                h=hashlib.sha256();size=0
                with zipfile.ZipFile(part) as z:
                    with z.open(record['payload_member']) as source:
                        while block:=source.read(1024*1024):
                            h.update(block);overall.update(block);size+=len(block);total+=len(block);dest.write(block)
                if size!=record['payload_bytes'] or h.hexdigest()!=record['payload_sha256']:
                    raise ValueError('Payload mismatch: '+record['name'])
                print('Verified and joined '+record['name'],flush=True)
        if total!=manifest['source_bytes'] or overall.hexdigest()!=manifest['source_sha256']:
            raise ValueError('Original archive checksum mismatch')
        temporary.rename(target)
    except BaseException:
        if temporary.exists():temporary.unlink()
        raise
    print('PASS: byte-exact original archive restored: '+str(target))
    if extract:
        folder=output/'AETHER_COMPLETE_PROJECT'
        with zipfile.ZipFile(target) as z:
            for member in z.infolist():
                safe_destination(folder,member.filename)
                if stat.S_ISLNK(member.external_attr>>16):raise ValueError('Refusing symbolic-link extraction')
            for member in z.infolist():
                path=safe_destination(folder,member.filename)
                if member.is_dir():path.mkdir(parents=True,exist_ok=True);continue
                path.parent.mkdir(parents=True,exist_ok=True)
                with z.open(member) as source,path.open('xb') as dest:shutil.copyfileobj(source,dest,1024*1024)
        print('Extracted original folder tree: '+str(folder))
    return target

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--parts-dir',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--extract',action='store_true')
    a=p.parse_args();restore(a.parts_dir,a.output_dir,a.extract)
