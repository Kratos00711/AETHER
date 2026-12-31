from pathlib import Path
import subprocess, json, time, os, signal, hashlib
from parse_bbrl_result_v894 import parse_experiment
ROOT=Path(__file__).resolve().parent; BIN=ROOT/'bin'/'BBRL-DDS'; ZLIB=ROOT/'bin'/'BBRL-zlib'
LOG=ROOT/'logs'; PARSED=ROOT/'parsed'; LOG.mkdir(exist_ok=True); PARSED.mkdir(exist_ok=True)
benchmarks=[('GC','v895-GC-30mdp-safe',896110),('GDL','v895-GDL-30mdp-safe',896120),('Grid','v895-Grid-30mdp-safe',896130)]
records=[]; summary=[]
def run(label,cmd,timeout=90):
 t=time.monotonic(); p=subprocess.Popen([str(x) for x in cmd],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 try: out,err=p.communicate(timeout=timeout); timed=False
 except subprocess.TimeoutExpired:
  os.killpg(p.pid,signal.SIGTERM)
  try: out,err=p.communicate(timeout=5)
  except subprocess.TimeoutExpired: os.killpg(p.pid,signal.SIGKILL); out,err=p.communicate()
  timed=True
 (LOG/f'{label}.stdout').write_bytes(out); (LOG/f'{label}.stderr').write_bytes(err); (LOG/f'{label}.command.txt').write_text(' '.join(map(str,cmd))+'\n')
 r={'label':label,'exit_code':p.returncode,'timeout':timed,'wall_seconds':time.monotonic()-t,'stdout_sha256':hashlib.sha256(out).hexdigest(),'stderr_sha256':hashlib.sha256(err).hexdigest()}; records.append(r)
 if timed or p.returncode: raise RuntimeError(f'{label}: {r}: {err.decode(errors="replace")[-1500:]}')
for b,exp,seed in benchmarks:
 pair=[]
 for prior in ('accurate','inaccurate'):
  stem=f'v896c-{b}-BEB-beta1-{prior}'; agent=f'data/agents/v896-{b}-BEB-beta1-{prior}.dat'; result=f'data/results/{stem}.dat'
  run(stem+'_run',[BIN,'--run_experiment','--seed',str(seed),'--experiment','--experiment_file',f'data/experiments/{exp}.dat.zz','--agent','BEBAgent','--agent_file',agent,'--n_threads','1','--compress_output','--safe_simulations','--refresh_frequency','60','--backup_frequency','900','--output',result])
  run(stem+'_decompress',[ZLIB,'--decompress',result+'.zz'],30)
  parsed=parse_experiment(ROOT/result)
  checks={'mdp_count_30':parsed['mdp_count']==30,'rlist_count_30':parsed['rlist_count']==30,'next_mdp_30':parsed['next_mdp']==30,'reward_lengths_250':all(x==250 for x in parsed['reward_lengths']),'gamma_095':abs(parsed['gamma']-.95)<1e-12,'horizon_250':parsed['horizon']==250,'safe_true':parsed['safe_simulations'],'no_trailing_bytes':parsed['trailing_bytes']==0}
  if not all(checks.values()): raise RuntimeError(f'{stem} checks {checks}')
  returns=[sum(r*(.95**i) for i,r in enumerate(v)) for v in parsed['reward_vectors']]
  rec={'benchmark':b,'prior':prior,'run_seed':seed,'test_experiment_sha256':hashlib.sha256((ROOT/'data/experiments'/f'{exp}.dat').read_bytes()).hexdigest(),'parsed':parsed,'checks':checks,'discounted_returns':returns,'mean_discounted_return':sum(returns)/len(returns),'all_checks_pass':all(checks.values())}
  (PARSED/f'{stem}.json').write_text(json.dumps(rec,indent=2)+'\n'); pair.append(rec)
 summary.append({'benchmark':b,'same_seed':seed,'same_test_mdp_file':pair[0]['test_experiment_sha256']==pair[1]['test_experiment_sha256'],'accurate_mean':pair[0]['mean_discounted_return'],'inaccurate_mean':pair[1]['mean_discounted_return'],'mean_difference_accurate_minus_inaccurate':pair[0]['mean_discounted_return']-pair[1]['mean_discounted_return'],'accurate_returns':pair[0]['discounted_returns'],'inaccurate_returns':pair[1]['discounted_returns']})
out={'pilot_id':'AETHER-v8.96c-BEB-common-random-seed-paired-prior-pilot','classification':'CONTROLLED_NATIVE_AGENT_EXECUTION_AND_PAIRED_PRIOR_SENSITIVITY_DIAGNOSTIC_NOT_PAPER_REPRODUCTION','agent':'BEBAgent','beta':1.0,'mdps_per_benchmark':30,'run_seed_paired_within_benchmark':True,'test_mdp_file_byte_identical_within_pair':True,'benchmarks':summary,'runs':records,'all_parser_checks_pass':True}
(ROOT/'V8_96C_PAIRED_SEED_SUMMARY.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'run_count':len(records),'all_parser_checks_pass':True,'benchmarks':[{k:v for k,v in x.items() if k not in ('accurate_returns','inaccurate_returns')} for x in summary]},indent=2))
