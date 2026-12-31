from pathlib import Path
import subprocess, json, time, os, signal, hashlib, sys
from parse_bbrl_result_v894 import parse_experiment
ROOT=Path(__file__).resolve().parent
BIN=ROOT/'bin'/'BBRL-DDS'; ZLIB=ROOT/'bin'/'BBRL-zlib'
LOG=ROOT/'logs'; PARSED=ROOT/'parsed'
LOG.mkdir(exist_ok=True); PARSED.mkdir(exist_ok=True)
benchmarks={
 'GC':('GC-distrib.dat','UGC-distrib.dat','v895-GC-30mdp-safe'),
 'GDL':('GDL-distrib.dat','UGDL-distrib.dat','v895-GDL-30mdp-safe'),
 'Grid':('Grid-distrib.dat','UGrid-distrib.dat','v895-Grid-30mdp-safe')}
records=[]
def run(label,args,timeout=120):
    cmd=[str(x) for x in args]
    t0=time.monotonic()
    p=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    try: out,err=p.communicate(timeout=timeout); timed=False
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGTERM)
        try: out,err=p.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGKILL); out,err=p.communicate()
        timed=True
    dt=time.monotonic()-t0
    (LOG/f'{label}.stdout').write_bytes(out); (LOG/f'{label}.stderr').write_bytes(err)
    (LOG/f'{label}.command.txt').write_text(' '.join(cmd)+'\n')
    rec={'label':label,'command':cmd,'exit_code':p.returncode,'timeout':timed,'wall_seconds':dt,'stdout_sha256':hashlib.sha256(out).hexdigest(),'stderr_sha256':hashlib.sha256(err).hexdigest()}
    records.append(rec)
    if timed or p.returncode!=0: raise RuntimeError(f'{label} failed: {rec}; stderr={err.decode(errors="replace")[-2000:]}')
    return rec
for b,(accurate,inaccurate,exp) in benchmarks.items():
    for prior_tag,prior_file in [('accurate',accurate),('inaccurate',inaccurate)]:
        stem=f'v896-{b}-BEB-beta1-{prior_tag}'
        agent=f'data/agents/{stem}.dat'
        agentzz=agent+'.zz'
        # Offline fit uses the selected prior; test experiment stays byte-identical across prior conditions.
        run(stem+'_offline',[BIN,'--offline_learning','--seed',896000+len(records),'--agent','BEBAgent','--beta','1.0','--mdp_distribution','DirMultiDistribution','--mdp_distribution_file',f'data/distributions/{prior_file}','--compress_output','--output',agent],timeout=90)
        if not Path(ROOT/agentzz).exists(): raise RuntimeError(f'missing compressed agent {agentzz}')
        run(stem+'_decompress_agent',[ZLIB,'--decompress',agentzz],timeout=30)
        agent_plain=ROOT/agent
        if not agent_plain.exists(): raise RuntimeError(f'missing decompressed agent {agent}')
        result=f'data/results/{stem}.dat'
        run(stem+'_run',[BIN,'--run_experiment','--seed',896100+len(records),'--experiment','--experiment_file',f'data/experiments/{exp}.dat.zz','--agent','BEBAgent','--agent_file',agent,'--n_threads','1','--compress_output','--safe_simulations','--refresh_frequency','60','--backup_frequency','900','--output',result],timeout=90)
        resultzz=ROOT/(result+'.zz')
        if not resultzz.exists(): raise RuntimeError(f'missing result {resultzz}')
        run(stem+'_decompress_result',[ZLIB,'--decompress',str(resultzz.relative_to(ROOT))],timeout=30)
        parsed=parse_experiment(ROOT/result)
        checks={
          'mdp_count_30':parsed['mdp_count']==30,
          'rlist_count_30':parsed['rlist_count']==30,
          'next_mdp_30':parsed['next_mdp']==30,
          'reward_lengths_250':all(x==250 for x in parsed['reward_lengths']),
          'gamma_095':abs(parsed['gamma']-.95)<1e-12,
          'horizon_250':parsed['horizon']==250,
          'safe_simulations_true':parsed['safe_simulations'] is True,
          'no_trailing_bytes':parsed['trailing_bytes']==0,
        }
        if not all(checks.values()): raise RuntimeError(f'parser checks failed {stem}: {checks}')
        # The original experiment is the paired common test set; verify byte-identical test MDP file across conditions.
        source=ROOT/'data/experiments'/f'{exp}.dat'
        mdp_sha=hashlib.sha256(source.read_bytes()).hexdigest()
        parsed_summary={'benchmark':b,'prior_condition':prior_tag,'prior_file':prior_file,'agent':'BEBAgent','beta':1.0,'experiment_file':f'{exp}.dat','experiment_sha256':mdp_sha,'parsed':parsed,'checks':checks,'all_checks_pass':all(checks.values())}
        (PARSED/f'{stem}.json').write_text(json.dumps(parsed_summary,indent=2)+'\n')
        records[-1]['parsed_checks']=checks
summary={'pilot_id':'AETHER-v8.96-BEB-common-test-mdp-paired-prior-pilot','classification':'NATIVE_AGENT_EXECUTION_AND_PAIRED_PRIOR_PIPELINE_VALIDATION_NOT_PAPER_REPRODUCTION','agent':'BEBAgent','beta':1.0,'mdps_per_benchmark':30,'benchmarks':list(benchmarks),'prior_conditions':['accurate','inaccurate'],'paired_test_experiment':'The exact v8.95 experiment serialization is reused for both prior conditions within each benchmark.','all_runs':records,'all_parser_checks_pass':True}
(SUM:=ROOT/'V8_96_PILOT_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'runs':len(records),'conditions':6,'all_parser_checks_pass':True,'summary':str(SUM)},indent=2))
