"""Download the complete-archive release parts and verify every SHA-256."""
import argparse,json,hashlib,urllib.request
from pathlib import Path
from archive_common import ROOT,digest_file,safe_destination

RELEASE_BASE='https://github.com/Kratos00711/aether-research/releases/download/archive-2026-12-07/'

def download(output):
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((ROOT/'archive/RELEASE_PARTS.json').read_text(encoding='utf-8'))
    for record in manifest['parts']:
        target=safe_destination(output,record['name'])
        if target.exists():
            if target.stat().st_size==record['asset_bytes'] and digest_file(target)==record['asset_sha256']:
                print('Already verified: '+target.name);continue
            raise FileExistsError('Existing file has a different checksum: '+str(target))
        temporary=target.with_suffix(target.suffix+'.downloading')
        if temporary.exists():raise FileExistsError('Partial download already exists: '+str(temporary))
        h=hashlib.sha256();total=0
        try:
            request=urllib.request.Request(RELEASE_BASE+record['name'],headers={'User-Agent':'AETHER-archive-downloader'})
            with urllib.request.urlopen(request,timeout=60) as source,temporary.open('xb') as dest:
                while block:=source.read(1024*1024):dest.write(block);h.update(block);total+=len(block)
            if total!=record['asset_bytes'] or h.hexdigest()!=record['asset_sha256']:
                raise ValueError('Downloaded asset integrity mismatch: '+record['name'])
            temporary.rename(target)
        except BaseException:
            if temporary.exists():temporary.unlink()
            raise
        print('Downloaded and verified: '+target.name,flush=True)
    target=output/'RELEASE_PARTS.json'
    text=json.dumps(manifest,indent=2)+'\n'
    if target.exists() and json.loads(target.read_text(encoding='utf-8'))!=manifest:
        raise FileExistsError('Existing parts manifest differs')
    if not target.exists():target.write_text(text,encoding='utf-8')
    print('All nine archive parts are ready for tools/restore_complete_archive.py.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-dir',type=Path,required=True)
    download(p.parse_args().output_dir)
