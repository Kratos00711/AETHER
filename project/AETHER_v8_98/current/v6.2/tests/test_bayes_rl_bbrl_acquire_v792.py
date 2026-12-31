import urllib.error
from aether_v6.bayes_rl_bbrl_acquire_v792 import request_with_retry, retry_delay, AcquisitionError

class Resp:
    def __init__(self): self.status=200

def test_retry_delay_honors_retry_after_and_caps():
    assert retry_delay(2,"3.5")==3.5
    assert retry_delay(10,None)==8.0

def test_transient_http_error_retries_then_succeeds():
    calls=[]; sleeps=[]
    def opener(req,timeout):
        calls.append(req.full_url)
        if len(calls)==1: raise urllib.error.HTTPError(req.full_url,503,"busy",{"Retry-After":"0"},None)
        return Resp()
    out=request_with_retry("https://api.github.com/test",opener=opener,sleep=sleeps.append)
    assert out.status==200 and len(calls)==2 and sleeps==[0.0]

def test_permanent_http_error_does_not_retry():
    calls=[]
    def opener(req,timeout):
        calls.append(1); raise urllib.error.HTTPError(req.full_url,404,"missing",{},None)
    try: request_with_retry("https://api.github.com/test",opener=opener,sleep=lambda _:None)
    except AcquisitionError as e: assert "404" in str(e)
    else: assert False
    assert len(calls)==1

def test_network_error_exhausts_bounded_retries():
    calls=[]
    def opener(req,timeout): calls.append(1); raise urllib.error.URLError("offline")
    try: request_with_retry("https://api.github.com/test",opener=opener,retries=2,sleep=lambda _:None)
    except AcquisitionError as e: assert "3 attempts" in str(e)
    else: assert False
    assert len(calls)==3

def test_end_to_end_acquisition_uses_sha_addressed_archive(tmp_path):
    import io, json, zipfile
    from aether_v6.bayes_rl_bbrl_acquire_v792 import acquire_bbrl_source_v792
    sha="a"*40
    mem=io.BytesIO()
    with zipfile.ZipFile(mem,"w") as z:
        z.writestr("BBRL-main/CMakeLists.txt","cmake_minimum_required(VERSION 3.15)\n")
        z.writestr("BBRL-main/src/agent.cpp","class BFS3Agent {};\n")
    archive=mem.getvalue()
    class Response:
        def __init__(self,payload,url): self.payload=payload; self.url=url
        def __enter__(self): return self
        def __exit__(self,*a): return False
        def read(self,n=-1): return self.payload if n < 0 else self.payload[:n]
        def geturl(self): return self.url
    calls=[]
    def opener(req,timeout):
        calls.append(req.full_url)
        if "/commits/" in req.full_url:
            return Response(json.dumps({"sha":sha}).encode(),req.full_url)
        return Response(archive,"https://codeload.github.com/mcastron/BBRL/legacy.zip/"+sha)
    out=acquire_bbrl_source_v792(tmp_path/"src",opener=opener,sleep=lambda _:None)
    assert out["resolved_commit_sha"]==sha
    assert calls[1].endswith("/zipball/"+sha)
    assert (tmp_path/"src"/"AETHER_BBRL_ACQUISITION_v792.json").is_file()
    assert out["native_semantic_parity_established"] is False
