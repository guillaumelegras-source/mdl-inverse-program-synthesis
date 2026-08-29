#!/usr/bin/env python3
"""Canonical Paper A replay. Usage: python experiments/run_paper_a_study.py [--max-n 5000]."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.experiments.paper_a_study import N_SWEEP, run_study


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--max-n", type=int, default=5000)
    p.add_argument("--jobs", type=int, default=0, help="Process workers; 0 = serial, -1 = all cores")
    p.add_argument("--max-depth", type=int, default=2)
    p.add_argument("--noise-rate", type=float, default=0.05)
    p.add_argument("--results-dir", type=str, default="results/paper_a")
    args = p.parse_args()
    sweep = tuple(n for n in N_SWEEP if n <= args.max_n)
    payload = run_study(
        max_n=args.max_n,
        sweep=sweep,
        max_depth=args.max_depth,
        noise_rate=args.noise_rate,
        results_dir=args.results_dir,
        n_jobs=args.jobs,
    )
    print(f"elapsed_s={payload['elapsed_seconds']}")
    for n, block in payload["cohorts"].items():
        m = block["mdl"]
        print(
            f"N={n:>5}  PPV={m['precision']*100:6.2f}%  "
            f"Rec={m['recall']*100:6.2f}%  FPR={m['fpr']*100:6.2f}%  "
            f"TP/FP/TN/FN={m['tp']}/{m['fp']}/{m['tn']}/{m['fn']}"
        )
    print(f"wrote {args.results_dir}/study_metrics.json")


if __name__ == "__main__":
    main()
