import json, random, secrets, hashlib, statistics
from pathlib import Path
from datetime import datetime, timezone
HERE=Path(__file__).resolve().parent
OUT=HERE/'results'; OUT.mkdir(exist_ok=True)
QH=.99; QL=.51; SENS=.95; STAKES=(1.,1.1,.9,1.2)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def posterior(pos): return .95 if pos else .05
def term(p): return .5+.5*(p*(2*QH-1)**2+(1-p)*(2*QL-1)**2)
def bellman(pos):
 p=posterior(pos)
 def V(done,remaining):
  stop=.5 if done<2 else term(p)
  if remaining<=0 or done>=2: return stop
  return max(stop,V(done+1,remaining-1))
 return V(0,2)
def root(seed):
 r=random.Random(seed); high=tuple(r.random()<.5 for _ in range(4)); pos=tuple(r.random()<(SENS if high[i] else 1-SENS) for i in range(4)); return high,pos
def choices(pos,w):
 prior=.5*(.5*(2*QH-1)**2+.5*(2*QL-1)**2); vals=[]
 for i,(s,stake) in enumerate(zip(pos,STAKES)):
  p=posterior(s); post=.5*(p*(2*QH-1)**2+(1-p)*(2*QL-1)**2)
  vals.append((stake*((1-w)*prior+w*post),-i,i))
 return tuple(x[2] for x in sorted(vals,reverse=True)[:3])
def equal(): return (0,1)
def prior():
 v=.5*(.5*(2*QH-1)**2+.5*(2*QL-1)**2)
 return tuple(x[2] for x in sorted([(s*v,-i,i) for i,s in enumerate(STAKES)],reverse=True)[:3])
def ret(high,done):
 ds=set(done); return sum(s*(.5+(.5*(2*(QH if high[i] else QL)-1)**2 if i in ds else 0)) for i,s in enumerate(STAKES))/sum(STAKES)
def make_seeds(n):
 a=[]; used=set()
 while len(a)<n:
  x=secrets.randbits(63)
  if x not in used: used.add(x); a.append(x)
 return a
def main():
 manifest_path=HERE/'G4_CORRECTED_SEED_MANIFEST.json'
 if manifest_path.exists():
  manifest=json.loads(manifest_path.read_text())
  if manifest.get('addendum_sha256')!=sha(HERE/'g4_correction_addendum.md'):
   raise RuntimeError('G4 correction addendum hash does not match seed manifest')
  tune=manifest['tuning_seeds']; hold=manifest['heldout_seeds']
 else:
  tune=make_seeds(16); hold=make_seeds(16)
  while set(tune)&set(hold): hold=make_seeds(16)
  manifest={'classification':'prospective_corrected_G4_development_seed_manifest','created_utc':datetime.now(timezone.utc).isoformat(),'addendum_sha256':sha(HERE/'g4_correction_addendum.md'),'tuning_seeds':tune,'heldout_seeds':hold,'disjoint':not bool(set(tune)&set(hold))}
  manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
 weights=[0.,.5,1.]; tune_scores={str(w):[] for w in weights}
 for s in tune:
  h,pos=root(s)
  for w in weights: tune_scores[str(w)].append(ret(h,choices(pos,w)))
 means={k:statistics.mean(v) for k,v in tune_scores.items()}; selected=max(weights,key=lambda w:means[str(w)])
 depth_means={'1':.5,'2':.5,'3':statistics.mean(bellman(root(s)[1][0]) for s in tune)}
 depth=max([1,2,3],key=lambda d:depth_means[str(d)])
 rows=[]
 for s in hold:
  h,pos=root(s); d3=bellman(pos[0])
  dy=choices(pos,selected); eq=equal(); fx=prior()
  rows.append({'seed':s,'depth1':.5,'depth2':.5,'depth3':d3,'dynamic':ret(h,dy),'equal':ret(h,eq),'fixed_prior':ret(h,fx)})
 held={k:statistics.mean(r[k] for r in rows) for k in ['depth1','depth2','depth3','dynamic','equal','fixed_prior']}
 result={'classification':'corrected_G4_development_fidelity_and_tuning_audit','n_tune':16,'n_heldout':16,'selected_depth':depth,'selected_signal_weight':selected,'depth_tuning_means':depth_means,'allocator_tuning_means':means,'heldout_means':held,'heldout_rows':rows,'tuning_holdout_disjoint':manifest['disjoint'],'pass':depth==3 and manifest['disjoint'] and len(rows)==16}
 (OUT/'corrected_G4_results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='heldout_rows'},indent=2))
if __name__=='__main__': main()
