#!/usr/bin/env python3
"""Source-grounded classification of v7.28 RNG-bearing experiment scripts.

This is a review inventory, not a runtime launcher detector or authorization
mechanism. It reads source text and writes a deterministic JSON report.
"""
from __future__ import annotations
import argparse, ast, hashlib, json
from pathlib import Path

CLASSIFICATIONS = {
    "experiments/g2_plugin_estimator_calibration.py": ("synthetic_calibration", "Runs seeded Monte Carlo calibration cases on exact finite latent-world models; writes calibration results. Development calibration, not a registered comparator launcher."),
    "experiments/g2_tie_robust_interval_calibration_v6_4.py": ("synthetic_calibration", "Runs seeded Monte Carlo coverage/width calibration over configured sample sizes; writes development calibration output."),
    "experiments/uct_coverage_multiplicity_sensitivity_v645.py": ("posthoc_resampling_analysis", "Loads v6.44 records and performs paired cluster bootstrap/multiplicity sensitivity; no environment or UCT search construction in this source."),
    "experiments/uct_coverage_robust_association_audit_v639.py": ("posthoc_resampling_analysis", "Loads v6.38 policy-map audit data and computes bootstrap association intervals; no new environment/search execution."),
    "experiments/uct_disagreement_predictive_value_v648.py": ("posthoc_model_and_resampling_analysis", "Loads existing checkpoint-derived data and fits grouped predictive models with seeded resampling; no new UCT search."),
    "experiments/uct_effort_adjusted_replication_analysis_v644.py": ("posthoc_resampling_analysis", "Loads and hash-verifies completed v6.44 checkpoints, then computes run metrics and bootstrap uncertainty; it does not launch UCT."),
    "experiments/uct_hierarchical_bootstrap_v636.py": ("posthoc_resampling_analysis", "Loads existing v6.35 nested UCT records and performs hierarchical bootstrap; no fresh environment/search run."),
    "experiments/uct_metric_inference_review_v646.py": ("posthoc_resampling_analysis", "Loads and verifies checkpoint/source data and performs estimand/inference sensitivity with bootstrap; no new UCT search."),
    "experiments/uct_nested_precision_inference_v637.py": ("posthoc_resampling_analysis", "Loads existing v6.37 world-replicate records and computes world-cluster bootstrap intervals; no new environment/search run."),
    "experiments/uct_oracle_action_quality_audit_v647.py": ("posthoc_oracle_reanalysis", "Loads and verifies v6.44 candidate/policy checkpoints, reconstructs latent environments for exact oracle labels, and reanalyses saved policies; does not rerun UCT search."),
    "experiments/uct_policy_observability_audit_v638.py": ("development_search_replay", "Constructs environments and runs UCTLeafRolloutSampler over a deterministic replay of the v6.37 seed design; this is actual algorithm execution, explicitly described as development replay, not independent replication or confirmatory."),
    "experiments/uct_policy_visitation_instrumentation_v640.py": ("development_search_replay", "Constructs environments and runs UCTLeafRolloutSampler to capture visitation/policy instrumentation under the same deterministic v6.37 seed design; development replay, not independent replication or confirmatory."),
    "experiments/uct_precision_plan_v643.py": ("posthoc_precision_planning", "Loads verified v6.41 run-level records and bootstraps projected precision/sample size; planning analysis, not an experiment launch."),
    "experiments/uct_realized_return_external_outcome_v649.py": ("development_outcome_evaluation", "Loads verified saved UCT policy maps, reconstructs latent environments, and generates separate seeded Monte Carlo evaluation draws to estimate realized returns; it executes evaluation rollouts but does not rerun UCT search."),
    "experiments/uct_within_world_runlevel_audit_v641.py": ("posthoc_resampling_analysis", "Loads existing v6.40 run-level records and computes within-world association/bootstrap analyses; no new UCT search."),
}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument('--output', type=Path, default=None)
    a=ap.parse_args(); root=a.root.resolve()
    source_inventory=json.loads((root/'diagnostics/launcher_seed_audit_v728.json').read_text())
    entries=[]
    for item in source_inventory['experiment_seed_generators']:
        rel=item['path']
        if rel not in CLASSIFICATIONS:
            raise SystemExit(f'unclassified RNG-bearing experiment source: {rel}')
        path=root/rel; raw=path.read_bytes(); text=raw.decode('utf-8')
        try: tree=ast.parse(text)
        except SyntaxError as exc: raise SystemExit(f'parse error {rel}: {exc}')
        category, rationale=CLASSIFICATIONS[rel]
        entries.append({
            'path':rel, 'sha256':hashlib.sha256(raw).hexdigest(),
            'classification':category, 'source_review':rationale,
            'has_main_guard':'if __name__' in text,
            'rng_calls':item.get('seed_generation_calls',[]),
            'direct_registered_family_pipeline_calls':item.get('direct_launch_calls',[]),
            'source_declares_confirmatory':('confirmatory' in ast.get_docstring(tree, clean=False).lower() if ast.get_docstring(tree) else False),
            'runtime_execution_reviewed':False,
        })
    report={
      'schema':'aether.rng-source-review.v729', 'status':'source_review_complete_runtime_unverified',
      'source_inventory_schema':source_inventory.get('schema'),
      'review_scope':'All 15 RNG-bearing Python experiment scripts identified by the v7.28 static inventory.',
      'counts':{k:sum(e['classification']==k for e in entries) for k in sorted({e['classification'] for e in entries})},
      'experiment_sources_reviewed':len(entries), 'entries':entries,
      'limitations':[
        'Classification is based on source inspection and declared dataflow; scripts were not executed.',
        'This inventory does not establish actual runtime reachability, seed consumption, preregistration, or confirmatory authorization.',
        'The two UCT replay scripts and v6.49 realized-return evaluation perform new development computation and must not be described as post-hoc-only analysis.',
        'Static discovery can miss notebooks, shell launchers, dynamic imports, generated code, and external orchestration.'
      ],
      'confirmatory_authorization':False,
    }
    out=a.output or (root/'diagnostics/experiment_rng_source_review_v729.json')
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'output':str(out),'reviewed':len(entries),'counts':report['counts'],'status':report['status']},indent=2))
if __name__=='__main__': main()
