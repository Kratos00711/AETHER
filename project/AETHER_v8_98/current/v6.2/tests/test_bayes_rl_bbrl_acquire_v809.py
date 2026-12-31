import io, json, zipfile
import pytest
from aether_v6.bayes_rl_bbrl_acquire_v809 import (
    AcquisitionError, _sha_from_atom, acquire_bbrl_source_v809, resolve_commit_sha,
)

SHA="0123456789abcdef0123456789abcdef01234567"

class Response(io.BytesIO):
    def __init__(self, body, url):
        super().__init__(body); self.url=url
    def geturl(self): return self.url
    def __enter__(self): return self
    def __exit__(self,*args): self.close()

def source_zip():
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:
        z.writestr("BBRL/CMakeLists.txt","cmake_minimum_required(VERSION 3.10)\\nproject(BBRL)\\n")
        z.writestr("BBRL/LICENSE.md","GNU GENERAL PUBLIC LICENSE\\nVersion 2, June 1991\\n")
        z.writestr("BBRL/src/SBOSSAgent.cpp","class SBOSSAgent {};\\n")
    return b.getvalue()

def test_atom_sha_parser_requires_full_commit():
    atom=(f'<feed><entry><id>tag:github.com,2008:Grit::Commit/{SHA}</id></entry></feed>').encode()
    assert _sha_from_atom(atom)==SHA
    assert _sha_from_atom(b"<feed><id>abc</id></feed>") is None

def test_resolver_falls_back_from_rest_to_atom():
    atom=f'<feed><entry><id>tag:github.com,2008:Grit::Commit/{SHA}</id></entry></feed>'.encode()
    def opener(req,timeout):
        if "api.github.com" in req.full_url: raise OSError("api unavailable")
        return Response(atom,req.full_url)
    resolved, attempts=resolve_commit_sha(opener=opener,retries=0,sleep=lambda _:None)
    assert resolved==SHA
    assert [x["status"] for x in attempts]==["failed","resolved"]

def test_acquisition_reuses_same_sha_for_archive_fallbacks(tmp_path):
    archive=source_zip()
    seen=[]
    def opener(req,timeout):
        url=req.full_url; seen.append(url)
        if "/commits/master" in url:
            return Response(json.dumps({"sha":SHA}).encode(),url)
        if "api.github.com" in url and "/zipball/" in url:
            raise OSError("REST archive unavailable")
        if "github.com/mcastron/BBRL/archive/" in url:
            raise OSError("github archive unavailable")
        if "codeload.github.com" in url:
            return Response(archive,url)
        raise AssertionError(url)
    dest=tmp_path/"source"
    report=acquire_bbrl_source_v809(dest,opener=opener,retries=0,sleep=lambda _:None)
    assert report["resolved_commit_sha"]==SHA
    assert report["archive_endpoint_selected"]=="codeload_zip"
    assert report["source_acquired"] is True
    assert report["native_execution_performed"] is False
    assert (dest/"AETHER_BBRL_SOURCE_INGEST_MANIFEST_v786.json").is_file()
    assert all(SHA in u for u in seen if "zipball" in u or "/archive/" in u or "/zip/" in u)

def test_no_commit_sha_never_downloads_archive():
    def opener(req,timeout):
        return Response(b'{"sha":"not-a-full-sha"}',req.full_url)
    with pytest.raises(AcquisitionError):
        resolve_commit_sha(opener=opener,retries=0,sleep=lambda _:None)
