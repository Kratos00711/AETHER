"""Canonical instrumented VOC episode pipeline (v6.83-v6.84).

Preserves GaussianBanditTree.run semantics while exposing separate inference,
environment-update, scoring and evaluation-record phases. Development only.
"""
from __future__ import annotations

from typing import Any
import numpy as np

from .voc import GaussianBanditTree
from .voc_reference import voc_quadrature_reference
from .baseline_instrumentation_v668 import ExecutionContext, canonical_fingerprint
from .comparator_pipeline_v680 import (
    PhaseCall, PhaseMeasurement, PipelinePlan, run_comparator_pipeline,
)


def make_voc_execution_context(
    *, seed: int, groups, means, variances, noise_variance: float,
    budget: int, kind: str, score_backend: str, stop_rule: str,
    budget_mode: str = "equal_simulation",
) -> ExecutionContext:
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    payload = {
        "kind": "gaussian_tree_voc_development_world",
        "seed": seed,
        "groups": [list(map(int, g)) for g in groups],
        "means": [float(x) for x in means],
        "variances": [float(x) for x in variances],
        "noise_variance": float(noise_variance),
        "budget": int(budget), "kind_of_voc": kind,
        "score_backend": score_backend, "stop_rule": stop_rule,
    }
    seed_manifest = {"kind": "development_voc_seed", "seeds": [seed]}
    return ExecutionContext(
        condition_id=f"voc_{kind}_{score_backend}_budget{budget}",
        budget_mode=budget_mode,
        test_seed_block="development_only_single_episode",
        test_seed_manifest_sha256=canonical_fingerprint(seed_manifest),
        evaluation_world_manifest_sha256=canonical_fingerprint(payload),
        hardware_fingerprint=canonical_fingerprint({
            "platform": __import__("platform").platform(),
            "machine": __import__("platform").machine(),
            "processor": __import__("platform").processor(),
        }),
        software_fingerprint=canonical_fingerprint({
            "python": __import__("platform").python_version(),
            "numpy": np.__version__,
            "adapter": "aether_v6.voc_pipeline_v683_v684",
        }),
        algorithm_seed=seed,
    ).validate()


def run_voc_comparator_episode(
    tree: GaussianBanditTree,
    budget: int,
    *,
    kind: str = "static",
    samples: int = 12000,
    seed: int = 0,
    stop_on_nonpositive: bool = False,
    stop_rule: str | None = None,
    score_backend: str = "mc",
    zero_tolerance: float = 1e-9,
    context: ExecutionContext | None = None, evaluation_contract=None,
    evaluation_method_id: str | None = None, execution_stage: str = "development",
) -> tuple[dict[str, Any], Any]:
    """Run one VOC episode through the canonical comparator pipeline.

    The caller supplies an already-constructed tree. A defensive copy is used
    so the input tree remains unchanged. Native work counts candidate-leaf VOC
    evaluations, not posterior draws or environment observations.
    """
    from .evaluation_entrypoint_guard_v721 import preflight_entrypoint
    preflight_entrypoint(evaluation_contract=evaluation_contract,
        evaluation_method_id=evaluation_method_id, execution_stage=execution_stage)
    if not isinstance(tree, GaussianBanditTree):
        raise TypeError("tree must be a GaussianBanditTree")
    if isinstance(budget, bool) or not isinstance(budget, (int, np.integer)) or budget < 0:
        raise ValueError("budget must be a nonnegative integer")
    if kind not in ("static", "dynamic"):
        raise ValueError("kind must be 'static' or 'dynamic'")
    if score_backend not in ("mc", "quadrature"):
        raise ValueError("score_backend must be 'mc' or 'quadrature'")
    if stop_rule is None:
        stop_rule = "nonpositive_mc" if stop_on_nonpositive else "fixed"
    if stop_rule not in ("fixed", "all_zero", "nonpositive_mc"):
        raise ValueError("invalid stop_rule")
    if stop_rule == "all_zero" and score_backend != "quadrature":
        raise ValueError("all_zero stopping requires score_backend='quadrature'")
    if not np.isfinite(zero_tolerance) or zero_tolerance < 0:
        raise ValueError("zero_tolerance must be finite and nonnegative")
    if isinstance(samples, bool) or not isinstance(samples, (int, np.integer)) or samples < 2:
        raise ValueError("samples must be an integer >= 2")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")

    # Clone posterior state; caller-owned input remains untouched.
    work = GaussianBanditTree(
        tree.groups, tree.mu.copy(), tree.var.copy(), tree.noise
    )
    work.n = tree.n.copy()
    if context is None:
        context = make_voc_execution_context(
            seed=seed, groups=work.groups, means=work.mu, variances=work.var,
            noise_variance=work.noise, budget=int(budget), kind=kind,
            score_backend=score_backend, stop_rule=stop_rule,
        )
    if context.algorithm_seed != seed:
        raise ValueError("context algorithm_seed must match episode seed")
    context.validate()

    state: dict[str, Any] = {
        "rng": None, "selected": [], "stopped": False, "stop_score": None,
        "scores": None, "leaf_evaluations": 0, "result": None,
    }
    method_id = f"voc_{kind}"

    def measurement(*, actions=0, native=False, native_count=None, episodes=None, notes=""):
        return PhaseMeasurement(
            counts=({"inference_actions": int(actions)} if actions > 0 else {}),
            test_episodes=episodes,
            native_work_unit="voc_leaf_computations" if native else None,
            native_work_count=int(native_count if native_count is not None else actions) if native else None,
            notes=notes,
        )

    phases: list[PhaseCall] = [
        PhaseCall(
            "setup",
            lambda: state.update(rng=np.random.default_rng(seed)),
            lambda _r: measurement(notes="Initialized VOC episode RNG and isolated posterior copy."),
        )
    ]

    for t in range(int(budget)):
        def infer(t=t):
            if state["stopped"]:
                state["active_decision"] = False
                state["scores"] = np.zeros(len(work.mu), dtype=float)
                return {"leaf": 0, "scores": state["scores"].copy(), "skipped": True}
            state["active_decision"] = True
            if score_backend == "quadrature":
                scores = np.asarray([
                    voc_quadrature_reference(
                        work.groups, work.mu, work.var, work.noise, leaf, kind=kind
                    )
                    for leaf in range(len(work.mu))
                ], dtype=float)
                leaf = int(np.argmax(scores))
            else:
                leaf, scores = work.choose_computation(
                    kind, samples=int(samples), seed=seed + t * 104729
                )
            state["scores"] = np.asarray(scores, dtype=float)
            state["leaf_evaluations"] += len(work.mu)
            return {"leaf": int(leaf), "scores": state["scores"].copy()}

        def infer_measure(result, t=t):
            count = len(work.mu) if state.get("active_decision", False) else 0
            # Attach the episode-total native work once; inference_actions is
            # additive over all actual candidate-leaf evaluations.
            return PhaseMeasurement(
                notes=f"Scored {count} candidate leaves at decision {t + 1}; episode total is recorded once in scoring."
            )

        phases.append(PhaseCall(
            "inference", infer, infer_measure,
            when=lambda: not state["stopped"],
        ))

        def environment(t=t):
            if not state.get("active_decision", False):
                return None
            scores = state["scores"]
            best = float(scores[int(np.argmax(scores))])
            if stop_rule == "all_zero" and np.all(np.abs(scores) <= zero_tolerance):
                state["stopped"] = True
                state["stop_score"] = float(np.max(np.abs(scores)))
                return None
            if stop_rule == "nonpositive_mc" and best <= 0:
                state["stopped"] = True
                state["stop_score"] = best
                return None
            leaf = int(np.argmax(scores))
            y = work.posterior_predictive(leaf, state["rng"])
            work.observe(leaf, y)
            state["selected"].append((leaf, float(y), best))
            return (leaf, float(y), best)

        phases.append(PhaseCall(
            "environment", environment,
            lambda _r, t=t: PhaseMeasurement(notes=f"VOC posterior observation/update at decision {t + 1}."),
            when=lambda: bool(state.get("active_decision", False)),
        ))

        if state["stopped"]:
            break

    def scoring():
        state["result"] = {
            "selected": list(state["selected"]),
            "stopped": bool(state["stopped"]),
            "stopped_nonpositive": bool(state["stopped"] and stop_rule == "nonpositive_mc"),
            "stopped_all_zero": bool(state["stopped"] and stop_rule == "all_zero"),
            "stop_rule": stop_rule,
            "score_backend": score_backend,
            "stop_score": state["stop_score"],
            "computations_used": len(state["selected"]),
            "computation_budget": int(budget),
            "budget_exhausted": len(state["selected"]) == int(budget),
            "root_values": work.static_root_values().tolist(),
            "dynamic_root_values": work.dynamic_root_values(
                samples=max(20000, int(samples)), seed=seed ^ 0xD1A6
            ).tolist(),
            "posterior_means": work.mu.tolist(),
            "posterior_variances": work.var.tolist(),
        }
        return state["result"]

    # The run is a planner/search call, not an evaluated environment episode.
    # Attach its aggregate native count once to scoring; never fabricate
    # test_episodes or add one copy per repeated inference phase.
    scoring_measure = lambda _r: measurement(
        actions=state["leaf_evaluations"],
        native=(state["leaf_evaluations"] > 0),
        native_count=state["leaf_evaluations"],
        notes="Episode-total candidate-leaf evaluations recorded once; this is not a held-out environment test episode.",
    )
    phases.append(PhaseCall("scoring", scoring, scoring_measure))

    required = ("setup", "scoring")
    required_fields = ["end_to_end_wall_seconds"]
    if budget > 0:
        required = ("setup", "inference", "environment", "scoring")
        required_fields.extend(("inference_actions", "native_work_unit", "native_work_count"))
    plan = PipelinePlan(
        required_phases=required,
        single_phase_count_fields=("inference_actions", "native_work_count"),
        required_resource_fields=tuple(required_fields),
    )
    _outputs, assembled = run_comparator_pipeline(
        method_id=method_id, context=context, phases=phases, plan=plan,
        evaluation_contract=evaluation_contract, execution_stage=execution_stage,
    )
    if budget > 0 and assembled.record.native_work_count != assembled.record.inference_actions:
        raise RuntimeError("VOC native leaf-computation count disagrees with extracted inference_actions")
    return dict(state["result"]), assembled
