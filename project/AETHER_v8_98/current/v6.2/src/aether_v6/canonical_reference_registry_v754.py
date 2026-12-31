"""Canonical reference-case registry; statuses deliberately separate source scope."""
from __future__ import annotations

REGISTRY = {
    "schema": "aether.canonical-comparator-reference-registry.v1",
    "classification": "development_only_source_anchored_reference_cases",
    "cases": [
        {"method": "BMPS", "source": "Callaway et al. (2018), UAI, Sec. 4.2",
         "source_url": "https://www.auai.org/uai2018/proceedings/papers/269.pdf",
         "case": "Bernoulli metalevel probability model: independent Beta(1,1) priors, Bernoulli posterior updates, computation cost lambda, terminal best posterior mean, h-1 computations and mandatory STOP",
         "status": "EXACT_SMALL_INSTANCE_MODEL_REPRODUCTION",
         "not_claimed": "BMPS learned policy reproduction or the paper's aggregate experimental result"},
        {"method": "IDS", "source": "Russo & Van Roy (2017/2018), Operations Research",
         "source_url": "https://doi.org/10.1287/opre.2017.1663",
         "case": "Two-arm independent Beta(1,1) posterior: optimal-arm probabilities, expected regret gaps, mutual information I(A*;Y_a), and variance proxy",
         "status": "ANALYTIC_TWO_ARM_REFERENCE",
         "not_claimed": "full paper simulation reproduction or general model-class coverage"},
        {"method": "KG", "source": "Frazier, Powell & Dayanik (2008/2009), KG policy papers",
         "source_url": "https://doi.org/10.1137/070693424",
         "case": "Independent Beta-Bernoulli one-observation KG computed by enumerating the two predictive outcomes",
         "status": "EXACT_RESTRICTED_BETA_BERNOULLI_REFERENCE",
         "not_claimed": "correlated-normal KG implementation or finite-horizon Bayes-optimality",
         "companion_source_case": "Independent-normal KG closed form is separately checked as a source-formula reference; it is not the production Beta-Bernoulli comparator."},
        {"method": "Dynamic VOC", "source": "AETHER restricted Gaussian-tree formulation; no one-to-one canonical published algorithm identified",
         "source_url": "https://www.auai.org/uai2018/proceedings/papers/269.pdf",
         "case": "Independent Gaussian leaves, fixed root partition, noisy observation, deterministic quadrature of the declared dynamic root value",
         "status": "INDEPENDENT_MODEL_SPECIFIC_NUMERICAL_REFERENCE_ONLY",
         "not_claimed": "canonical Dynamic VOC paper reproduction or general metalevel planning"},
        {"method": "BAMCP", "source": "Guez, Silver & Dayan (2012/2013), NeurIPS / JAIR",
         "source_url": "https://arxiv.org/abs/1205.3109",
         "case": "Exact Bayes-adaptive finite-horizon recursion on tiny AETHER Beta-Bernoulli Arena instances; compare root Q values with root-sampled search",
         "status": "MULTI_CASE_RESTRICTED_EXACT_ORACLE_CROSSCHECK",
         "not_claimed": "paper benchmark reproduction (Double-loop, Grid5, Grid10, Dearden maze) or full BAMCP implementation parity"},
    ],
    "external_review": "PENDING_NOT_OBTAINED",
    "confirmatory_eligibility": "DEVELOPMENT_ONLY",
}


def validate_registry(registry=REGISTRY):
    if registry.get("schema") != "aether.canonical-comparator-reference-registry.v1":
        raise ValueError("unsupported canonical reference registry")
    methods = [x.get("method") for x in registry.get("cases", [])]
    if len(methods) != 5 or len(set(methods)) != 5:
        raise ValueError("registry must contain exactly five unique comparator families")
    for item in registry["cases"]:
        for key in ("source", "source_url", "case", "status", "not_claimed"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f"reference case missing {key}")
    if registry.get("confirmatory_eligibility") != "DEVELOPMENT_ONLY":
        raise ValueError("reference registry cannot promote confirmatory eligibility")
    return True
