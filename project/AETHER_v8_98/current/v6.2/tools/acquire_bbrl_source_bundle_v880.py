#!/usr/bin/env python3
"""Acquire immutable BBRL source and PLOS S2/S3 artifacts in a networked environment.

Default tag 2.0 is a candidate only. Review the source revision against the paper
before calling it the historical experiment source. This script does not build
or execute BBRL.
"""
from __future__ import annotations
import argparse, datetime as dt, json, sys, urllib.request, zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from aether_v6.bayes_rl_bbrl_source_intake_v871 import (
    REPO_API, DEFAULT_RELEASE_TAG, SUPPLEMENTS, extract_source_zip,
    build_intake_record,
)

UA="AETHER-BBRL-Research-Reproducibility/8.80"
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/vnd.github+json"})
    with urllib.request.urlopen(req,timeout=45) as r: return json.loads(r.read().decode()),r.geturl()
def download(url,path):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/vnd.github+json"})
    with urllib.request.urlopen(req,timeout=90) as r:
        final=r.geturl(); data=r.read()
    Path(path).write_bytes(data)
    return final,len(data)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--tag",default=DEFAULT_RELEASE_TAG,help="candidate release tag (default: 2.0)")
    ap.add_argument("--output",type=Path,required=True,help="new output directory")
    a=ap.parse_args(); out=a.output.resolve()
    if out.exists() and any(out.iterdir()): ap.error("output directory must be absent or empty")
    out.mkdir(parents=True,exist_ok=True)
    evidence={"schema":"aether.bbrl.acquisition_attempt.v880","tag_requested":a.tag,"steps":[]}
    try:
        release,release_api=get_json(f"{REPO_API}/releases/tags/{a.tag}")
        tag=release.get("tag_name")
        if tag != a.tag: raise RuntimeError(f"release tag mismatch: expected {a.tag}, got {tag}")
        commit,commit_api=get_json(f"{REPO_API}/commits/{tag}")
        sha=commit.get("sha","")
        if len(sha)!=40 or any(c not in "0123456789abcdef" for c in sha): raise RuntimeError("GitHub did not return a full immutable commit SHA")
        archive=out/"BBRL_source_commit.zip"
        archive_url,archive_bytes=download(f"{REPO_API}/zipball/{sha}",archive)
        source=out/"source_tree"; archive_info=extract_source_zip(archive,source)
        supp_urls={}; supp_paths={}
        for role,meta in SUPPLEMENTS.items():
            url=f"https://journals.plos.org/plosone/article/file?id={meta['doi']}&type=supplementary"
            path=out/f"{role}.pdf"; final,n=download(url,path)
            supp_urls[role]=final; supp_paths[role]=path
        timestamp=dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00","Z")
        record=build_intake_record(release_tag=tag,commit_sha=sha,archive_path=archive,
            source_root=source,s2_path=supp_paths["S2"],s3_path=supp_paths["S3"],
            release_api_url=release_api,commit_api_url=commit_api,
            archive_url=archive_url,supplement_urls=supp_urls,retrieved_at_utc=timestamp)
        evidence.update({"release_metadata":{"tag":tag,"published_at":release.get("published_at"),
            "html_url":release.get("html_url"),"target_commitish":release.get("target_commitish")},
            "commit_sha":sha,"archive_bytes":archive_bytes,"archive_extraction":archive_info,
            "intake_record":record,"acquisition_complete":record["valid_artifact_intake"]})
    except Exception as exc:
        evidence["acquisition_complete"]=False
        evidence["error_type"]=type(exc).__name__; evidence["error"]=str(exc)
    (out/"BBRL_SOURCE_INTAKE_v880.json").write_text(json.dumps(evidence,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"acquisition_complete":evidence["acquisition_complete"],"output":str(out),
                      "error":evidence.get("error")}))
    return 0 if evidence["acquisition_complete"] else 2
if __name__=="__main__": raise SystemExit(main())
