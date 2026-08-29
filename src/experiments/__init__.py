"""Paper A study helpers."""

from src.experiments.paper_a_study import (
    N_SWEEP,
    MAX_N,
    InstanceOutcome,
    wilson_interval,
    two_proportion_ztest,
    gmm_bic,
    evaluate_instance,
    confusion,
    summarize_confusion,
    auroc,
    roc_points,
    pr_points,
    family_breakdown,
    metrics_from_outcomes,
    stratified_prefix,
    run_study,
)

__all__ = [
    "N_SWEEP",
    "MAX_N",
    "InstanceOutcome",
    "wilson_interval",
    "two_proportion_ztest",
    "gmm_bic",
    "evaluate_instance",
    "confusion",
    "summarize_confusion",
    "auroc",
    "roc_points",
    "pr_points",
    "family_breakdown",
    "metrics_from_outcomes",
    "stratified_prefix",
    "run_study",
]
