import time
import math
from concurrent.futures import ProcessPoolExecutor
from src.dsl.dsl import DSL
from src.synthesis.enumerative import EnumerativeSynthesizer
from src.synthetic.generator_v2 import GeneratorV2Suite, ProblemInstance

def evaluate_problem(prob):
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
    best_cand = synth_res.best_candidate
    gt_identifiable = prob.is_ground_truth_identifiable
    decision_recovered = (passed_null and best_cand is not None and best_cand.is_exact_fit)
    return gt_identifiable, decision_recovered

if __name__ == "__main__":
    t0 = time.time()
    probs = [GeneratorV2Suite.generate_family_problem("F02_RATIONAL_CROSS_RATIO", seed=1000+i, num_train=6, num_test=2) for i in range(100)]
    with ProcessPoolExecutor() as executor:
        results = list(executor.map(evaluate_problem, probs))
    t1 = time.time()
    print(f"Evaluated 100 problems in {t1 - t0:.2f} s ({(t1 - t0)/100*1000:.1f} ms / prob)")
