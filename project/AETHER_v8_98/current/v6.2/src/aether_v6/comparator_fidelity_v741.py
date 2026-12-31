"""Source-to-implementation fidelity classifications for AETHER comparators (v7.41).

These are bounded engineering judgments, not independent peer review or a claim
that a baseline is universally canonical across all problem classes.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class FidelityFinding:
    method_id: str
    classification: str
    source_reference: str
    implementation_paths: tuple[str, ...]
    supported_core: tuple[str, ...]
    material_deviations: tuple[str, ...]
    admissible_claim: str
    blocked_claim: str

FINDINGS = (
    FidelityFinding("bmps", "restricted_paper_task_with_declared_protocol_variants",
        "Callaway et al. (2018), Learning to select computations, UAI; arXiv:1711.06892",
        ("src/aether_v6/bmps.py", "src/aether_v6/bmps_protocol.py", "src/aether_v6/bmps_pipeline_v691.py"),
        ("feature-linear metalevel policy over VOI1/VPI/VPI_sub/cost features", "constrained policy weights", "Bayesian optimization over policy weights", "separate training/selection/test episode streams"),
        ("single-parameter task is narrower than the paper's domain-general demonstrations", "multi-option protocol declares GP kernel, acquisition, candidate pool and seed strategy as implementation choices", "selection budget wording is ambiguous and is exposed as per_candidate or pooled_total variant", "posterior feature estimates are Monte Carlo with finite-sample error"),
        "Restricted Beta-Bernoulli BMPS task implementation with explicit protocol variant and separated data partitions.",
        "Do not claim a full reproduction of all BMPS domains or exact paper settings without resolving protocol choices and independently checking the paper's full experimental specification."),
    FidelityFinding("dynamic_voc", "restricted_gaussian_tree_dynamic_voc_variant",
        "Callaway et al. (2018), Learning to select computations; general metareasoning VOC formulation",
        ("src/aether_v6/voc.py", "src/aether_v6/voc_reference.py", "src/aether_v6/voc_pipeline_v683_v684.py"),
        ("Gaussian leaf beliefs with noisy observations", "dynamic root-group value uses nested posterior expectation", "candidate computations selected by estimated VOC", "deterministic quadrature reference for restricted model"),
        ("fixed partitioned Gaussian tree is not a general computation graph or metalevel MDP", "dynamic inner value is a restricted nested expectation, not a general multi-step planner", "MC scoring and all-zero quadrature stopping are distinct modes", "nonpositive_mc is explicitly a heuristic and not the exact all-zero rule"),
        "A restricted Gaussian-tree dynamic-VOC comparator; exact quadrature can serve as a model-specific numerical reference.",
        "Do not label it general dynamic VOC, generic optimal metareasoning, or general MCTS."),
    FidelityFinding("ids", "bayesian_ids_structure_with_monte_carlo_estimation",
        "Russo & Van Roy (2014/2017), Learning to Optimize via Information-Directed Sampling, NeurIPS 2014 / Operations Research 2018",
        ("src/aether_v6/bandit_baselines.py", "src/aether_v6/ids_quadrature.py", "src/aether_v6/bandit_pipeline_v681_v682.py"),
        ("Bayesian posterior over independent Beta-Bernoulli arms", "expected regret gap and information about optimal arm", "two-point action mixture optimization", "action sampled from the selected randomized mixture"),
        ("production comparator uses Monte Carlo posterior integration", "deterministic quadrature reference exists but is not the default production path", "restricted independent Beta-Bernoulli model rather than general Bayesian IDS model class"),
        "Restricted Bayesian IDS implementation for independent Beta-Bernoulli arms, with Monte Carlo estimation and an independent quadrature reference.",
        "Do not claim exact/general IDS or transfer its fidelity to unrelated model classes."),
    FidelityFinding("vids", "variance_information_proxy_variant",
        "Russo & Van Roy (2017/2018), IDS information measures; implementation's variance proxy is explicitly documented in source",
        ("src/aether_v6/bandit_baselines.py", "src/aether_v6/bandit_pipeline_v681_v682.py"),
        ("same posterior expected-regret component as IDS", "variance of conditional expected reward given optimal arm used as information proxy", "two-point mixture optimization and randomized action"),
        ("uses variance-based information proxy rather than mutual information", "Monte Carlo posterior estimates", "restricted independent Beta-Bernoulli setting"),
        "A variance-information IDS variant (V-IDS) in the stated Beta-Bernoulli setting.",
        "Do not conflate with mutual-information IDS or describe the information objective as identical."),
    FidelityFinding("kg", "restricted_exact_one_step_beta_bernoulli_kg",
        "Frazier, Powell & Dayanik (2009), The Knowledge-Gradient Policy for Correlated Normal Beliefs; Frazier, Powell & Dayanik (2008), A Knowledge-Gradient Policy for Sequential Information Collection",
        ("src/aether_v6/bandit_baselines.py", "src/aether_v6/bandit_pipeline_v681_v682.py"),
        ("selects arm maximizing expected one-observation increment in terminal best posterior mean", "closed-form Beta-Bernoulli posterior update", "exact one-step index for the independent-arm model"),
        ("independent Beta-Bernoulli arms rather than correlated normal beliefs", "myopic one-step index, not an exact finite-horizon Bayes-optimal policy", "no generalized correlated-belief KG implementation"),
        "Exact one-step KG index for independent Beta-Bernoulli arms.",
        "Do not claim correlated-normal KG or multi-step optimality."),
    FidelityFinding("bamcp", "root_sampled_ba_uct_core_with_restricted_rollout",
        "Guez, Silver & Dayan (2012), Efficient Bayes-Adaptive Reinforcement Learning using Sample-Based Search, NeurIPS; expanded JAIR 2013 Bayes-Adaptive Monte-Carlo Planning",
        ("src/aether_v6/bamcp.py", "src/aether_v6/bamcp_chain.py", "src/aether_v6/search_pipeline_v687_v688.py"),
        ("one posterior model sampled at each simulation root and held fixed through simulation", "UCT over Bayes-adaptive sufficient-statistic history states", "finite-horizon planning and rollout completion", "planner simulation counts checked against requested budget"),
        ("finite Beta-Bernoulli Arena and delayed Chain Arena domains", "fixed B1 rollout policy; no online rollout learning", "does not implement all optimizations/variants from the paper such as lazy sampling as a separately audited feature", "measures search calls only; downstream realized evaluation is separate"),
        "Root-sampled BA-UCT/BAMCP-core comparator for the stated finite Beta-Bernoulli environments, with a fixed rollout policy.",
        "Do not claim a full reproduction of every BAMCP paper feature or general benchmark coverage."),
)


def fidelity_registry() -> dict:
    def plain(value):
        if isinstance(value, tuple): return [plain(x) for x in value]
        if isinstance(value, list): return [plain(x) for x in value]
        if isinstance(value, dict): return {k:plain(v) for k,v in value.items()}
        return value
    return {"schema":"aether.comparator-fidelity-registry.v1",
            "scope":"bounded source-to-code engineering review; not independent review",
            "findings":[plain(asdict(x)) for x in FINDINGS]}


def validate_fidelity_registry(registry: dict) -> tuple[str, ...]:
    if not isinstance(registry, dict) or registry.get("schema") != "aether.comparator-fidelity-registry.v1":
        raise ValueError("unsupported fidelity registry")
    findings=registry.get("findings")
    if not isinstance(findings,list): raise ValueError("findings must be a list")
    ids=[]
    for item in findings:
        if not isinstance(item,dict): raise ValueError("finding must be a mapping")
        for key in ("method_id","classification","source_reference","admissible_claim","blocked_claim"):
            if not isinstance(item.get(key),str) or not item[key].strip(): raise ValueError(f"finding missing {key}")
        for key in ("implementation_paths","supported_core","material_deviations"):
            if not isinstance(item.get(key),list) or not item[key]: raise ValueError(f"finding {key} must be non-empty")
        ids.append(item["method_id"])
    if len(ids)!=len(set(ids)): raise ValueError("duplicate method_id")
    return tuple(ids)
