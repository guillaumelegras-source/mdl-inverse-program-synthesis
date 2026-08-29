"""Canonical Paper A study: Kraft MDL vs two baselines on the 20-family taxonomy."""

from __future__ import annotations

import json
import math
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Optional, Sequence

import numpy as np
from scipy.stats import norm

from src.dsl.dsl import DSL
from src.dsl.models import ASTNode, OpNode
from src.error_model.models import IndependentErrorModel
from src.null_models.m0 import NullModelM0
from src.synthetic.generator_v2 import GeneratorV2Suite, ProblemInstance

N_SWEEP = (50, 100, 250, 500, 1000, 2500, 5000)
MAX_N = N_SWEEP[-1]


@dataclass
class InstanceOutcome:
    problem_id: str
    family_id: str
    cohort: str
    y_true: int
    mdl_accept: int
    beam_accept: int
    exact_accept: int
    delta_mdl_bits: float
    best_program: str
    posterior_entropy_bits: float
    min_l1: float
    is_exact_fit: int


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    margin = z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))


def two_proportion_ztest(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float]:
    if n1 <= 0 or n2 <= 0:
        return (0.0, 1.0)
    p1, p2 = k1 / n1, k2 / n2
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1.0 - p) * (1.0 / n1 + 1.0 / n2))
    if se == 0.0:
        return (0.0, 1.0)
    z = (p1 - p2) / se
    pval = 2.0 * (1.0 - 0.5 * (1.0 + math.erf(abs(z) / math.sqrt(2.0))))
    return (z, pval)


def _l1(preds: Sequence[Any], targets: Sequence[Any]) -> float:
    total = 0.0
    for pred, tgt in zip(preds, targets):
        if pred is None or tgt is None:
            total += 1e6
            continue
        try:
            total += abs(float(tgt) - float(pred))
        except (TypeError, ValueError):
            total += 1e6
    return total


def _latents(ast: ASTNode, inputs: Sequence[Any]) -> list[Any]:
    values: list[Any] = []

    def walk(node: ASTNode) -> Any:
        if not isinstance(node, OpNode):
            return node.evaluate(inputs)
        args = [walk(arg) for arg in node.args]
        try:
            out = node.primitive(*args)
        except Exception:
            out = None
        values.append(out)
        return out

    walk(ast)
    return values


def _entropy_from_lengths(lengths: Sequence[float]) -> float:
    if not lengths:
        return 0.0
    m = min(lengths)
    weights = [math.pow(2.0, -(L - m)) for L in lengths]
    z = sum(weights)
    if z <= 0:
        return 0.0
    h = 0.0
    for w in weights:
        p = w / z
        if p > 0:
            h -= p * math.log2(p)
    return h


def gmm_bic(values: Sequence[float], n_components: int, seed: int = 0) -> float:
    x = np.asarray(values, dtype=float)
    n = len(x)
    if n < 4:
        return float("nan")
    if n_components == 1:
        mu = float(x.mean())
        var = float(max(x.var(), 1e-6))
        ll = float(np.sum(norm.logpdf(x, loc=mu, scale=math.sqrt(var))))
        return 2.0 * math.log(n) - 2.0 * ll
    mu = np.array([float(np.quantile(x, 0.2)), float(np.quantile(x, 0.8))], dtype=float)
    var = np.array([float(max(x.var(), 1e-6))] * 2)
    pi = np.array([0.5, 0.5])
    for _ in range(80):
        dens = np.stack(
            [pi[k] * norm.pdf(x, loc=mu[k], scale=math.sqrt(max(var[k], 1e-6))) for k in range(2)],
            axis=1,
        )
        dens = np.clip(dens, 1e-300, None)
        resp = dens / dens.sum(axis=1, keepdims=True)
        nk = resp.sum(axis=0)
        nk = np.clip(nk, 1e-6, None)
        pi = nk / n
        mu = (resp * x[:, None]).sum(axis=0) / nk
        var = (resp * (x[:, None] - mu) ** 2).sum(axis=0) / nk
        var = np.clip(var, 1e-6, None)
    ll = float(np.sum(np.log(dens.sum(axis=1))))
    n_params = 5  # 2 means, 2 vars, 1 weight
    return n_params * math.log(n) - 2.0 * ll


def evaluate_instance(
    prob: ProblemInstance,
    max_depth: int = 2,
    noise_aware: bool = True,
) -> InstanceOutcome:
    input_dim = len(prob.train_inputs[0])
    dsl = DSL.minimal_arithmetic(input_dim=input_dim)
    programs = dsl.enumerate_programs(max_depth=max_depth)
    rows = [list(x) for x in prob.train_inputs]
    targets = list(prob.train_targets)

    error_model = IndependentErrorModel() if noise_aware else IndependentErrorModel(base_error_rate=1e-6)
    null_model = NullModelM0()

    mean_t = sum(float(t) for t in targets) / max(len(targets), 1)
    l1_mean = sum(abs(float(t) - mean_t) for t in targets)

    min_l1 = float("inf")
    any_exact = False
    best_mdl = float("inf")
    best_prog = "NONE"
    mdl_lengths: list[float] = []
    best_delta = -999.0

    for p in programs:
        preds = [p.evaluate(row) for row in rows]
        exact = all(pred is not None and pred == tgt for pred, tgt in zip(preds, targets))
        any_exact = any_exact or exact
        l1 = _l1(preds, targets)
        if l1 < min_l1:
            min_l1 = l1

        latent_rows = [_latents(p, row) for row in rows]
        log_lik, _ = error_model.score_sequence(preds, targets, latent_rows=latent_rows)
        l_p = p.complexity_bits()
        l_d = -log_lik / math.log(2.0)
        total = l_p + l_d
        mdl_lengths.append(total)
        if total < best_mdl:
            best_mdl = total
            best_prog = p.canonical_str()

    competitive = [L for L in mdl_lengths if L <= best_mdl + 12.0]
    entropy = _entropy_from_lengths(competitive if competitive else mdl_lengths)

    residuals = []
    # Recompute residuals for the best program is not required when passing candidate_mdl_bits.
    null = null_model.compare_candidate(
        candidate_log_lik=0.0,
        candidate_complexity_bits=0.0,
        candidate_residuals=[0.0] * len(targets),
        inputs=rows,
        targets=targets,
        candidate_mdl_bits=best_mdl if programs else 999.0,
    )
    mdl_accept = bool(null.passed_null_test)
    best_delta = null.delta_mdl_bits
    beam_accept = min_l1 + 1e-12 < l1_mean

    return InstanceOutcome(
        problem_id=prob.problem_id,
        family_id=prob.family_id,
        cohort=prob.cohort,
        y_true=1 if prob.is_ground_truth_identifiable else 0,
        mdl_accept=int(mdl_accept),
        beam_accept=int(beam_accept),
        exact_accept=int(any_exact),
        delta_mdl_bits=float(best_delta),
        best_program=best_prog,
        posterior_entropy_bits=round(entropy, 4),
        min_l1=round(min_l1 if min_l1 < 1e12 else 1e12, 4),
        is_exact_fit=int(any_exact),
    )


def confusion(y_true: Sequence[int], y_pred: Sequence[int]) -> dict[str, int]:
    tp = fp = tn = fn = 0
    for yt, yp in zip(y_true, y_pred):
        if yt and yp:
            tp += 1
        elif (not yt) and yp:
            fp += 1
        elif (not yt) and (not yp):
            tn += 1
        else:
            fn += 1
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn}


def summarize_confusion(cm: dict[str, int]) -> dict[str, Any]:
    tp, fp, tn, fn = cm["tp"], cm["fp"], cm["tn"], cm["fn"]
    total = tp + fp + tn + fn
    prec_n = tp + fp
    rec_n = tp + fn
    fpr_n = fp + tn
    precision = tp / prec_n if prec_n else 1.0
    recall = tp / rec_n if rec_n else 0.0
    fpr = fp / fpr_n if fpr_n else 0.0
    accuracy = (tp + tn) / total if total else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    p_lo, p_hi = wilson_interval(tp, prec_n) if prec_n else (0.0, 1.0)
    r_lo, r_hi = wilson_interval(tp, rec_n) if rec_n else (0.0, 1.0)
    f_lo, f_hi = wilson_interval(fp, fpr_n) if fpr_n else (0.0, 1.0)
    return {
        **cm,
        "n": total,
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "fpr": round(fpr, 6),
        "accuracy": round(accuracy, 6),
        "f1": round(f1, 6),
        "precision_ci95": [round(p_lo, 4), round(p_hi, 4)],
        "recall_ci95": [round(r_lo, 4), round(r_hi, 4)],
        "fpr_ci95": [round(f_lo, 4), round(f_hi, 4)],
    }


def auroc(y_true: Sequence[int], scores: Sequence[float]) -> float:
    pos = [s for y, s in zip(y_true, scores) if y == 1]
    neg = [s for y, s in zip(y_true, scores) if y == 0]
    if not pos or not neg:
        return 0.5
    u = sum(1.0 for p in pos for n in neg if p > n) + sum(0.5 for p in pos for n in neg if p == n)
    return u / (len(pos) * len(neg))


def roc_points(y_true: Sequence[int], scores: Sequence[float], max_points: int = 64) -> list[list[float]]:
    pairs = sorted(zip(scores, y_true), reverse=True)
    P = sum(y_true)
    N = len(y_true) - P
    if P == 0 or N == 0:
        return [[0.0, 0.0], [1.0, 1.0]]
    tp = fp = 0
    pts = [[0.0, 0.0]]
    for i, (_, y) in enumerate(pairs):
        if y:
            tp += 1
        else:
            fp += 1
        if i % max(len(pairs) // max_points, 1) == 0 or i == len(pairs) - 1:
            pts.append([fp / N, tp / P])
    if pts[-1] != [1.0, 1.0]:
        pts.append([1.0, 1.0])
    return pts


def pr_points(y_true: Sequence[int], scores: Sequence[float], max_points: int = 64) -> list[list[float]]:
    pairs = sorted(zip(scores, y_true), reverse=True)
    P = sum(y_true)
    if P == 0:
        return [[0.0, 1.0]]
    tp = fp = 0
    pts = []
    for i, (_, y) in enumerate(pairs):
        if y:
            tp += 1
        else:
            fp += 1
        prec = tp / (tp + fp)
        rec = tp / P
        if i % max(len(pairs) // max_points, 1) == 0 or i == len(pairs) - 1:
            pts.append([rec, prec])
    return pts


def family_breakdown(outcomes: Sequence[InstanceOutcome], pred_attr: str) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for o in outcomes:
        rec = out.setdefault(o.family_id, {"n": 0, "accept": 0, "y_true": 0})
        rec["n"] += 1
        rec["accept"] += int(getattr(o, pred_attr))
        rec["y_true"] += o.y_true
    return out


def metrics_from_outcomes(outcomes: Sequence[InstanceOutcome]) -> dict[str, Any]:
    y_true = [o.y_true for o in outcomes]
    mdl = summarize_confusion(confusion(y_true, [o.mdl_accept for o in outcomes]))
    beam = summarize_confusion(confusion(y_true, [o.beam_accept for o in outcomes]))
    exact = summarize_confusion(confusion(y_true, [o.exact_accept for o in outcomes]))
    scores = [o.delta_mdl_bits for o in outcomes]
    entropies = [o.posterior_entropy_bits for o in outcomes]
    return {
        "mdl": {**mdl, "auroc": round(auroc(y_true, scores), 4)},
        "beam_l1": beam,
        "exact_match": exact,
        "roc_points": roc_points(y_true, scores),
        "pr_points": pr_points(y_true, scores),
        "entropy": {
            "mean": round(float(np.mean(entropies)), 4) if entropies else 0.0,
            "bic1": round(gmm_bic(entropies, 1), 2) if len(entropies) >= 8 else None,
            "bic2": round(gmm_bic(entropies, 2), 2) if len(entropies) >= 8 else None,
            "identifiable_frac": round(sum(1 for e in entropies if e < 0.5) / len(entropies), 4)
            if entropies
            else 0.0,
            "underdetermined_frac": round(sum(1 for e in entropies if e > 3.0) / len(entropies), 4)
            if entropies
            else 0.0,
            "values": [round(e, 4) for e in entropies],
        },
        "by_family_mdl": family_breakdown(outcomes, "mdl_accept"),
    }


def stratified_prefix(problems: Sequence[ProblemInstance], n: int) -> list[ProblemInstance]:
    rec = [p for p in problems if p.cohort == "recoverable"]
    amb = [p for p in problems if p.cohort == "ambiguous"]
    trap = [p for p in problems if p.cohort == "trap"]
    noise = [p for p in problems if p.cohort == "noise"]
    n_rec = int(round(0.40 * n))
    n_amb = int(round(0.30 * n))
    n_trap = int(round(0.20 * n))
    n_noise = n - n_rec - n_amb - n_trap
    return rec[:n_rec] + amb[:n_amb] + trap[:n_trap] + noise[:n_noise]


def run_study(
    max_n: int = MAX_N,
    sweep: Sequence[int] = N_SWEEP,
    max_depth: int = 2,
    noise_rate: float = 0.05,
    seed_base: int = 10_000,
    num_train: int = 6,
    num_test: int = 2,
    results_dir: str | Path = "results/paper_a",
    n_jobs: int = 0,
) -> dict[str, Any]:
    results_path = Path(results_dir)
    results_path.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    problems = GeneratorV2Suite.generate_stratified_cohort(
        n=max_n,
        seed_base=seed_base,
        num_train=num_train,
        num_test=num_test,
        noise_rate=noise_rate,
    )

    if n_jobs and n_jobs != 1:
        from concurrent.futures import ProcessPoolExecutor
        from functools import partial

        workers = None if n_jobs <= 0 else n_jobs
        eval_fn = partial(evaluate_instance, max_depth=max_depth)
        with ProcessPoolExecutor(max_workers=workers) as ex:
            outcomes = list(ex.map(eval_fn, problems, chunksize=4))
    else:
        outcomes = [evaluate_instance(p, max_depth=max_depth) for p in problems]

    outcome_by_id = {o.problem_id: o for o in outcomes}
    cohorts: dict[str, Any] = {}
    for n in sweep:
        if n > max_n:
            continue
        subset_probs = stratified_prefix(problems, n)
        subset = [outcome_by_id[p.problem_id] for p in subset_probs]
        cohorts[str(n)] = metrics_from_outcomes(subset)

    n500 = cohorts.get("500", {})
    n5000 = cohorts.get(str(max_n), {})
    invariance = None
    if "mdl" in n500 and "mdl" in n5000:
        a, b = n500["mdl"], n5000["mdl"]
        z, p = two_proportion_ztest(a["tp"], a["tp"] + a["fp"], b["tp"], b["tp"] + b["fp"])
        invariance = {
            "z": round(z, 4),
            "p_value": round(p, 4),
            "note": "Two-proportion z-test on precision; failure to reject H0 is not a proof of equality.",
        }

    payload = {
        "protocol": "paper_A_option_C_v1" if max_depth == 2 else f"paper_A_option_C_v1_d{max_depth}",
        "max_depth": max_depth,
        "delta_mdl_bits": 3.0,
        "noise_rate": noise_rate,
        "positional_base": 10,
        "n_train": num_train,
        "n_test": num_test,
        "seed_base": seed_base,
        "dsl": "DSL_0_MINIMAL {ADD,SUB,MUL,DIV,COPY} CONST{1,2}",
        "elapsed_seconds": round(time.time() - t0, 2),
        "invariance_precision_500_vs_max": invariance,
        "cohorts": cohorts,
        "instances": [asdict(o) for o in outcomes],
    }
    out_json = results_path / "study_metrics.json"
    out_json.write_text(json.dumps(payload, indent=2))
    summary = {
        k: {
            "mdl": v["mdl"],
            "beam_l1": v["beam_l1"],
            "exact_match": v["exact_match"],
            "entropy": {kk: vv for kk, vv in v["entropy"].items() if kk != "values"},
            "by_family_mdl": v["by_family_mdl"],
        }
        for k, v in cohorts.items()
    }
    (results_path / "study_summary.json").write_text(
        json.dumps(
            {
                "protocol": payload["protocol"],
                "elapsed_seconds": payload["elapsed_seconds"],
                "invariance_precision_500_vs_max": invariance,
                "cohorts": summary,
            },
            indent=2,
        )
    )
    return payload
