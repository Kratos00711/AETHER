"""Restore original archive members from the browseable repository snapshot."""
from pathlib import Path,PurePosixPath
import argparse,shutil
from archive_common import ROOT,read_file_map,safe_destination,payload_segments,verify_record

def restore(output,root=ROOT,include_git_history=False):
    output=Path(output).resolve()
    if output.exists() and any(output.iterdir()):raise ValueError('Output directory must be empty')
    output.mkdir(parents=True,exist_ok=True)
    data=read_file_map(root);count=0;skipped=0
    for record in data['files']:
        if '.git' in PurePosixPath(record['original_path']).parts and not include_git_history:
            skipped+=1;continue
        verify_record(record,root)
        dest=safe_destination(output,record['original_path'])
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open('xb') as f:
            for segment in payload_segments(record,root):
                with segment.open('rb') as source:shutil.copyfileobj(source,f,1024*1024)
        count+=1
    print(f'Restored {count} original member files. Embedded Git-history files skipped: {skipped}.')
    return count,skipped

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--include-git-history',action='store_true')
    a=p.parse_args();restore(a.output_dir,include_git_history=a.include_git_history)
