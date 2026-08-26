"""DEPRECATED for Paper A. Canonical study: experiments/run_paper_a_study.py

from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import math
import time
from fractions import Fraction
from typing import Any

def compute_auroc(y_true, y_scores):
    # Mann-Whitney U test statistic for AUROC
    pos = [s for y, s in zip(y_true, y_scores) if y == 1]
    neg = [s for y, s in zip(y_true, y_scores) if y == 0]
    if not pos or not neg:
        return 0.5
    u = sum(1.0 for p in pos for n in neg if p > n) + sum(0.5 for p in pos for n in neg if p == n)
    return u / (len(pos) * len(neg))

def compute_auprc(y_true, y_scores):
    thresholds = sorted(list(set(y_scores)), reverse=True)
    precisions = []
    recalls = []
    total_pos = sum(y_true)
    if total_pos == 0:
        return 0.0
    for t in thresholds:
        tp = sum(1 for y, s in zip(y_true, y_scores) if y == 1 and s >= t)
        fp = sum(1 for y, s in zip(y_true, y_scores) if y == 0 and s >= t)
        prec = tp / (tp + fp) if (tp + fp) > 0 else 1.0
        rec = tp / total_pos
        precisions.append(prec)
        recalls.append(rec)
    
    # Trapezoidal integration
    points = sorted(zip(recalls, precisions))
    area = 0.0
    for i in range(len(points) - 1):
        r1, p1 = points[i]
        r2, p2 = points[i+1]
        area += (r2 - r1) * (p1 + p2) / 2.0
    return max(area, 0.0)


from src.dsl.dsl import DSL
from src.synthesis.enumerative import EnumerativeSynthesizer
from src.synthetic.generator_v2 import GeneratorV2Suite, ProblemInstance
from src.validation.automated_invariants import AutomatedInvariantDiscoveryEngine


def run_benchmark_500():
    print("Starting 500-Problem Blind Benchmark...")
    start_time = time.time()
    
    # 1. Generate 500 Problems
    problems: list[ProblemInstance] = []
    
    # 200 Recoverable (F02, F03, F04, F05, F06, F07, F08, F11, F12, F13, F14)
    rec_families = ["F02_RATIONAL_CROSS_RATIO", "F03_LINEAR_RECURRENCE_FIBO", "F04_LINEAR_RECURRENCE_LUCAS", 
                    "F05_ARITHMETICO_GEOMETRIC", "F06_DAG_SHARED_QUADRATIC", "F07_DAG_TRIANGULAR", 
                    "F08_DAG_HERON_AREA", "F11_GEOMETRIC_SCALING", "F12_GEOMETRIC_SIMILARITY", 
                    "F13_METROLOGICAL_TABLE_60", "F14_METROLOGICAL_CAPACITY_GUR"]
    for i in range(200):
        fam = rec_families[i % len(rec_families)]
        problems.append(GeneratorV2Suite.generate_family_problem(fam, seed=1000 + i, num_train=6, num_test=2))

    # 150 Ambiguous / Higher Depth (F01, F09, F10, F15, F16)
    amb_families = ["F01_RATIONAL_HARMONIC", "F09_HIDDEN_STATE_ACCUMULATOR", "F10_HIDDEN_STATE_MOVING_AVERAGE",
                    "F15_DISCRETE_MODULAR_RESIDUE", "F16_PIECEWISE_STEP_FUNCTION"]
    for i in range(150):
        fam = amb_families[i % len(amb_families)]
        problems.append(GeneratorV2Suite.generate_family_problem(fam, seed=2000 + i, num_train=6, num_test=2))

    # 100 Impossible / Traps (F17, F18, F19)
    imp_families = ["F17_CHAOTIC_EXPONENTIAL_TRAP", "F18_CONTRADICTORY_EQUIVALENCE_TRAP", "F19_STRUCTURED_SPURIOUS_NOISE"]
    for i in range(100):
        fam = imp_families[i % len(imp_families)]
        problems.append(GeneratorV2Suite.generate_family_problem(fam, seed=3000 + i, num_train=6, num_test=2))

    # 50 Pure Noise (F20)
    for i in range(50):
        problems.append(GeneratorV2Suite.generate_family_problem("F20_PURE_EMPIRICAL_NOISE", seed=4000 + i, num_train=6, num_test=2))

    print(f"Generated {len(problems)} benchmark instances.")

    # 2. Evaluate blind instances
    synthesizer = EnumerativeSynthesizer()
    
    y_true_procedural = []
    y_scores_bf = []
    y_pred_binary = []

    tp = 0
    fp = 0
    tn = 0
    fn = 0

    results_summary = []

    for idx, prob in enumerate(problems):
        input_dim = len(prob.train_inputs[0])
        dsl = DSL.minimal_arithmetic(input_dim=input_dim)
        
        synth_res = synthesizer.synthesize(
            dsl=dsl,
            inputs=[list(x) for x in prob.train_inputs],
            targets=list(prob.train_targets),
            max_depth=2,
            dataset_id=prob.problem_id,
        )

        passed_null = synth_res.null_comparison.passed_null_test
        bf = synth_res.null_comparison.bayes_factor_vs_m0
        best_cand = synth_res.best_candidate
        
        # Ground truth: is it structurally identifiable in DSL0
        gt_identifiable = prob.is_ground_truth_identifiable
        y_true_procedural.append(1 if gt_identifiable else 0)
        
        # Continuous score for ROC: log10(Bayes factor vs M0)
        score = math.log10(max(bf, 1e-12))
        y_scores_bf.append(score)
        
        decision_recovered = (passed_null and best_cand is not None and best_cand.is_exact_fit)
        y_pred_binary.append(1 if decision_recovered else 0)

        if gt_identifiable and decision_recovered:
            tp += 1
        elif not gt_identifiable and decision_recovered:
            fp += 1
        elif not gt_identifiable and not decision_recovered:
            tn += 1
        elif gt_identifiable and not decision_recovered:
            fn += 1

    elapsed = time.time() - start_time
    print(f"Completed evaluation in {elapsed:.2f} seconds.")

    # 3. Metrics Calculation
    total = len(problems)
    accuracy = (tp + tn) / total
    precision = tp / (tp + fp) if (tp + fp) > 0 else 1.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

    auroc = compute_auroc(y_true_procedural, y_scores_bf)
    auprc = compute_auprc(y_true_procedural, y_scores_bf)

    metrics = {
        "total_problems": total,
        "true_positives": tp,
        "false_positives": fp,
        "true_negatives": tn,
        "false_negatives": fn,
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "auroc": round(auroc, 4),
        "auprc": round(auprc, 4),
        "elapsed_seconds": round(elapsed, 2),
    }

    print("\n=== 500-BENCHMARK RESULTS ===")
    for k, v in metrics.items():
        print(f"  {k}: {v}")

    with open("results/benchmark_500_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)
    print("Saved metrics to results/benchmark_500_metrics.json")


if __name__ == "__main__":
    run_benchmark_500()
