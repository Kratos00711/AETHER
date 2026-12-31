"""Verify all original archive-member bytes without running project code."""
import argparse
from pathlib import Path
from archive_common import ROOT,read_file_map,verify_record

def verify(root=ROOT):
    data=read_file_map(root)
    paths=set();total=0
    for n,record in enumerate(data['files'],1):
        if record['original_path'] in paths:raise ValueError('Duplicate original member')
        paths.add(record['original_path']);total+=verify_record(record,root)
        if n%2000==0:print(f'Verified {n} members',flush=True)
    if len(paths)!=data['member_count']:raise ValueError('Member count mismatch')
    print(f'PASS: {len(paths)} original members; {total:,} exact bytes verified.')
    return len(paths),total

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository',type=Path,default=ROOT)
    args=parser.parse_args();verify(args.repository)
