import json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
code='''import sys,json,time\nsys.path.insert(0,sys.argv[1])\nfrom triage_b.arena_deep_stateful import StatefulSpec,ExactStatefulDP\nh=int(sys.argv[2]); s=StatefulSpec("bench",h,((1.,1.),(.8,1.2)),1.,.02,.1,.2,1.)\nt=time.perf_counter(); d=ExactStatefulDP(s); v=d.value(remaining=h); print(json.dumps({"horizon":h,"value":v,"states":d._v.cache_info().currsize,"runtime_seconds":time.perf_counter()-t}))'''
rows=[]
for h in (4,8,16,32):
 t=time.perf_counter()
 try:
  r=subprocess.run([sys.executable,'-c',code,str(ROOT/'src'),str(h)],capture_output=True,text=True,timeout=20)
  if r.returncode==0: rows.append(json.loads(r.stdout.strip().splitlines()[-1]))
  else: rows.append({'horizon':h,'status':'error','stderr':r.stderr[-2000:]})
 except subprocess.TimeoutExpired:
  rows.append({'horizon':h,'status':'timeout','timeout_seconds':20})
  break
rows_out={'classification':'development_exact_dp_feasibility_benchmark','instance':'2-context stateful Arena-Deep v2, Beta priors (1,1),(.8,1.2)','results':rows}
out=ROOT/'results/trackB/dev/stateful_arena_deep_dp_benchmark.json'; out.write_text(json.dumps(rows_out,indent=2)+'\n')
print(json.dumps(rows_out,indent=2))
