#!/usr/bin/env python3
"""Re-threshold frozen Paper A instances at Δ ∈ {1, 3, 5} bits. No re-enumeration."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.experiments.paper_a_study import confusion, summarize_confusion, wilson_interval

THRESHOLDS = (1.0, 3.0, 5.0)
FROZEN = ROOT / "results" / "paper_a" / "study_metrics.json"
OUT_DIR = ROOT / "results" / "paper_a_sensitivity"


def metrics_at(instances: list[dict], delta: float) -> dict:
    y_true = [int(x["y_true"]) for x in instances]
    y_pred = [int(float(x["delta_mdl_bits"]) > delta) for x in instances]
    return summarize_confusion(confusion(y_true, y_pred))


def family_fp(instances: list[dict], delta: float) -> dict[str, dict]:
    counts: dict[str, dict[str, int]] = defaultdict(lambda: {"n": 0, "accept": 0, "fp": 0})
    for x in instances:
        fam = x["family_id"]
        counts[fam]["n"] += 1
        acc = int(float(x["delta_mdl_bits"]) > delta)
        counts[fam]["accept"] += acc
        if acc and int(x["y_true"]) == 0:
            counts[fam]["fp"] += 1
    return dict(counts)


def main() -> None:
    payload = json.loads(FROZEN.read_text())
    instances = payload["instances"]
    assert len(instances) == 5000, len(instances)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = {}
    for delta in THRESHOLDS:
        m = metrics_at(instances, delta)
        rows[str(delta)] = {
            **m,
            "rule": f"accept iff delta_mdl_bits > {delta}",
            "by_family_fp": {
                k: v
                for k, v in family_fp(instances, delta).items()
                if v["fp"] > 0
            },
        }
        print(
            f"Δ={delta:g}  PPV={m['precision']*100:.1f}%  "
            f"Rec={m['recall']*100:.1f}%  FPR={m['fpr']*100:.2f}%  "
            f"TP/FP/TN/FN={m['tp']}/{m['fp']}/{m['tn']}/{m['fn']}"
        )
    # sanity: Δ=3 must match frozen headline
    frozen = payload["cohorts"]["5000"]["mdl"]
    got = rows["3.0"]
    assert got["tp"] == frozen["tp"] and got["fp"] == frozen["fp"], (got, frozen)
    out = {
        "source": "results/paper_a/study_metrics.json",
        "n": 5000,
        "max_depth": 2,
        "noise_rate": 0.05,
        "note": "Scoring model unchanged; only the M0 margin is re-applied.",
        "thresholds": rows,
        "wilson_frozen_check": wilson_interval(got["tp"], got["tp"] + got["fp"]),
    }
    (OUT_DIR / "delta_sweep.json").write_text(json.dumps(out, indent=2))
    print(f"wrote {OUT_DIR / 'delta_sweep.json'}")


if __name__ == "__main__":
    main()
