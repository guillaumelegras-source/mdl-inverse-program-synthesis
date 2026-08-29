# Sensitivity artefacts (not the frozen protocol)

Headline numbers remain `results/paper_a/` at Δ=3 bits, ε=0.05, d≤2.

| File | What |
| :--- | :--- |
| `delta_sweep.json` | Re-threshold of the frozen N=5000 scores at Δ ∈ {1,3,5} |
| `eps_0/study_summary.json` | Regeneration at data-generating ε=0 |
| `eps_010/study_summary.json` | Regeneration at data-generating ε=0.10 |
| `d3/study_summary.json` | Enumeration at \(d_{\max}=3\) (same seeds; not the frozen protocol) |
| `sweep_summary.json` | Combined Δ/ε table |

Full `study_metrics.json` under sensitivity dirs are local (gitignored). Reproduce Δ/ε as above. Depth 3 (about 50 min, four workers):

```bash
python experiments/run_paper_a_study.py --max-n 5000 --jobs 4 --max-depth 3 --results-dir results/paper_a_sensitivity/d3
```
