from pathlib import Path
import subprocess, json, time, os, signal, hashlib, sys
from parse_bbrl_result_v894 import parse_experiment
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'current' / 'v6.2' / 'src' / 'aether_v6'))
from resource_sampling_v670 import ProcessTreeSampler
ROOT=Path(__file__).resolve().parent; BIN=ROOT/'bin'/'BBRL-DDS'; ZLIB=ROOT/'bin'/'BBRL-zlib'
LOG=ROOT/'logs'; PARSED=ROOT/'parsed'; LOG.mkdir(exist_ok=True); PARSED.mkdir(exist_ok=True)
benchmarks={'GC':('GC-distrib.dat','UGC-distrib.dat','v895-GC-30mdp-safe'),'GDL':('GDL-distrib.dat','UGDL-distrib.dat','v895-GDL-30mdp-safe'),'Grid':('Grid-distrib.dat','UGrid-distrib.dat','v895-Grid-30mdp-safe')}
records=[]
def run(label,args,timeout=90):
    cmd=[str(x) for x in args]; outpath=LOG/f'{label}.stdout'; errpath=LOG/f'{label}.stderr'; sampler=ProcessTreeSampler(); t0=time.monotonic()
    p=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timed=False
    try:
        while p.poll() is None:
            sampler.sample(p.pid)
            if time.monotonic()-t0 > timeout:
                timed=True; os.killpg(p.pid,signal.SIGTERM)
                try: p.wait(timeout=5)
                except subprocess.TimeoutExpired: os.killpg(p.pid,signal.SIGKILL); p.wait()
                break
            time.sleep(.025)
        out,err=p.communicate()
    finally: sampler.sample(p.pid); sampler.close()
    dt=time.monotonic()-t0; outpath.write_bytes(out); errpath.write_bytes(err); (LOG/f'{label}.command.txt').write_text(' '.join(cmd)+'\n')
    rec={'label':label,'command':cmd,'exit_code':p.returncode,'timeout':timed,'wall_seconds':dt,'peak_rss_bytes':sampler.peak_rss_bytes,'rss_method':sampler.rss_method,'rss_samples':sampler.samples,'peak_cpu_seconds':sampler.peak_cpu_seconds,'cpu_method':sampler.cpu_method,'stdout_sha256':hashlib.sha256(out).hexdigest(),'stderr_sha256':hashlib.sha256(err).hexdigest()}
    records.append(rec)
    if timed or p.returncode!=0: raise RuntimeError(f'{label} failed: {rec}; stderr={err.decode(errors="replace")[-1500:]}')
    return rec
for b,(accurate,inaccurate,exp) in benchmarks.items():
  for tag,prior in [('accurate',accurate),('inaccurate',inaccurate)]:
    stem=f'v897-{b}-BFS3-K1-C2-D15-{tag}'; agent=f'data/agents/{stem}.dat'; result=f'data/results/{stem}.dat'
    run(stem+'_offline',[BIN,'--offline_learning','--seed',897000+len(records),'--agent','BFS3Agent','--K','1','--C','2','--D','15','--mdp_distribution','DirMultiDistribution','--mdp_distribution_file',f'data/distributions/{prior}','--compress_output','--output',agent],90)
    run(stem+'_decompress_agent',[ZLIB,'--decompress',agent+'.zz'],30)
    run(stem+'_run',[BIN,'--run_experiment','--seed',897100+len(records),'--experiment','--experiment_file',f'data/experiments/{exp}.dat.zz','--agent','BFS3Agent','--agent_file',agent,'--K','1','--C','2','--D','15','--n_threads','1','--compress_output','--safe_simulations','--refresh_frequency','60','--backup_frequency','900','--output',result],90)
    run(stem+'_decompress_result',[ZLIB,'--decompress',result+'.zz'],30)
    parsed=parse_experiment(ROOT/result); checks={'mdp_count_30':parsed['mdp_count']==30,'rlist_count_30':parsed['rlist_count']==30,'next_mdp_30':parsed['next_mdp']==30,'reward_lengths_250':all(x==250 for x in parsed['reward_lengths']),'gamma_095':abs(parsed['gamma']-.95)<1e-12,'horizon_250':parsed['horizon']==250,'safe_simulations_true':parsed['safe_simulations'] is True,'no_trailing_bytes':parsed['trailing_bytes']==0}
    if not all(checks.values()): raise RuntimeError(f'parser failure {stem}: {checks}')
    summary={'benchmark':b,'prior_condition':tag,'prior_file':prior,'agent':'BFS3Agent','K':1,'C':2,'D':15,'test_experiment':exp,'test_experiment_sha256':hashlib.sha256((ROOT/'data/experiments'/f'{exp}.dat').read_bytes()).hexdigest(),'parsed':parsed,'checks':checks,'all_checks_pass':all(checks.values())}
    (PARSED/f'{stem}.json').write_text(json.dumps(summary,indent=2)+'\n')
summary={'pilot_id':'AETHER-v8.97-BFS3-paired-prior-resource-pilot','classification':'LOW_PARAMETER_NATIVE_AGENT_PILOT_NOT_PAPER_REPRODUCTION','agent':'BFS3Agent','parameters':{'K':1,'C':2,'D':15},'mdps_per_condition':30,'paired_test_set':'byte-identical v8.95 experiment per benchmark; accurate/inaccurate prior only changes offline distribution','resource_measurement':'psutil sampled process-tree RSS and cumulative CPU; sampled peak, 25ms polling; not OS-exact high-water mark','all_runs':records,'all_parser_checks_pass':True}
(ROOT/'V8_97_BFS3_RSS_PILOT_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'conditions':6,'commands':len(records),'all_parser_checks_pass':True,'rss_available':all(r['peak_rss_bytes'] is not None for r in records)},indent=2))
