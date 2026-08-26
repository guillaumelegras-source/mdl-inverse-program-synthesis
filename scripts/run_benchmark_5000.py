"""DEPRECATED for Paper A. Canonical study: experiments/run_paper_a_study.py
Do not use these metrics for the manuscript; they were not generated from the Paper A protocol.
"""
import time
import math
import json
from concurrent.futures import ProcessPoolExecutor
from src.dsl.dsl import DSL
from src.synthesis.enumerative import EnumerativeSynthesizer
from src.synthetic.generator_v2 import GeneratorV2Suite, ProblemInstance

def compute_auroc(y_true, y_scores):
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
    points = sorted(zip(recalls, precisions))
    area = 0.0
    for i in range(len(points) - 1):
        r1, p1 = points[i]
        r2, p2 = points[i+1]
        area += (r2 - r1) * (p1 + p2) / 2.0
    return max(area, 0.0)

def evaluate_prob(prob):
    input_dim = len(prob.train_inputs[0])
    dsl = DSL.minimal_arithmetic(input_dim=input_dim)
    synth = EnumerativeSynthesizer()
    synth_res = synth.synthesize(
        dsl=dsl,
        inputs=[list(x) for x in prob.train_inputs],
        targets=list(prob.train_targets),
        max_depth=2,
        dataset_id=prob.problem_id,
    )
    passed_null = synth_res.null_comparison.passed_null_test
    bf = synth_res.null_comparison.bayes_factor_vs_m0
    best_cand = synth_res.best_candidate
    gt_identifiable = prob.is_ground_truth_identifiable
    decision_recovered = (passed_null and best_cand is not None and best_cand.is_exact_fit)
    score = math.log10(max(bf, 1e-12))
    return gt_identifiable, decision_recovered, score

def run_5000():
    print("Generating 5000 benchmark problems...")
    problems = []
    
    # 2000 Recoverable (F02..F08, F11..F14)
    rec_fams = ["F02_RATIONAL_CROSS_RATIO", "F03_LINEAR_RECURRENCE_FIBO", "F04_LINEAR_RECURRENCE_LUCAS", 
                "F05_ARITHMETICO_GEOMETRIC", "F06_DAG_SHARED_QUADRATIC", "F07_DAG_TRIANGULAR", 
                "F08_DAG_HERON_AREA", "F11_GEOMETRIC_SCALING", "F12_GEOMETRIC_SIMILARITY", 
                "F13_METROLOGICAL_TABLE_60", "F14_METROLOGICAL_CAPACITY_GUR"]
    for i in range(2000):
        fam = rec_fams[i % len(rec_fams)]
        problems.append(GeneratorV2Suite.generate_family_problem(fam, seed=10000 + i, num_train=6, num_test=2))

    # 1500 Ambiguous (F01, F09, F10, F15, F16)
    amb_fams = ["F01_RATIONAL_HARMONIC", "F09_HIDDEN_STATE_ACCUMULATOR", "F10_HIDDEN_STATE_MOVING_AVERAGE",
                "F15_DISCRETE_MODULAR_RESIDUE", "F16_PIECEWISE_STEP_FUNCTION"]
    for i in range(1500):
        fam = amb_fams[i % len(amb_fams)]
        problems.append(GeneratorV2Suite.generate_family_problem(fam, seed=20000 + i, num_train=6, num_test=2))

    # 1000 Impossible (F17, F18, F19)
    imp_fams = ["F17_CHAOTIC_EXPONENTIAL_TRAP", "F18_CONTRADICTORY_EQUIVALENCE_TRAP", "F19_STRUCTURED_SPURIOUS_NOISE"]
    for i in range(1000):
        fam = imp_fams[i % len(imp_fams)]
        problems.append(GeneratorV2Suite.generate_family_problem(fam, seed=30000 + i, num_train=6, num_test=2))

    # 500 Noise (F20)
    for i in range(500):
        problems.append(GeneratorV2Suite.generate_family_problem("F20_PURE_EMPIRICAL_NOISE", seed=40000 + i, num_train=6, num_test=2))

    print(f"Executing parallel evaluation on {len(problems)} problems...")
    t0 = time.time()
    with ProcessPoolExecutor() as executor:
        results = list(executor.map(evaluate_prob, problems))
    t1 = time.time()

    y_true = [1 if r[0] else 0 for r in results]
    y_pred = [1 if r[1] else 0 for r in results]
    y_scores = [r[2] for r in results]

    tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 1)
    fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 1)
    tn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 0)
    fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 0)

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
    accuracy = (tp + tn) / len(problems)
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    print("=" * 70)
    print(f"BENCHMARK RESULTS ON N = 5000 (Evaluated in {t1 - t0:.2f} s)")
    print("=" * 70)
    print(f"TP = {tp}, FP = {fp}, TN = {tn}, FN = {fn}")
    print(f"Precision : {precision*100:.2f}% (TP={tp}, FP={fp})")
    print(f"Recall    : {recall*100:.2f}% (TP={tp}, FN={fn})")
    print(f"FPR       : {fpr*100:.2f}% (FP={fp}, Negatives={fp+tn})")
    print(f"Accuracy  : {accuracy*100:.2f}%")
    print(f"F1 Score  : {f1:.4f}")
    print("=" * 70)

if __name__ == "__main__":
    run_5000()
