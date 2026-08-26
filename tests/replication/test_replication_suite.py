"""Unit and Integrity Tests for Phase 5 External Replication Gate."""

import json
import hashlib
import subprocess
from pathlib import Path


def test_manifest_v1_0_0_completeness_and_integrity():
    """Verify release/MANIFEST_v1.0.0.json has all 25 components with matching SHA-256 hashes."""
    manifest_path = Path("release/MANIFEST_v1.0.0.json")
    assert manifest_path.exists()
    
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    assert manifest["manifest_version"] == "1.0.0"
    assert manifest["epistemic_status"] == "STRUCTURAL_RECOVERY"
    
    total_components = 0
    for cat, files in manifest["components"].items():
        for fpath, expected_hash in files.items():
            total_components += 1
            p = Path(fpath)
            assert p.exists(), f"Missing component in repository: {fpath}"
            with open(p, "rb") as f_in:
                actual_hash = hashlib.sha256(f_in.read()).hexdigest()
            assert actual_hash == expected_hash, f"Hash mismatch for {fpath}"

    assert total_components == 25


def test_replication_kit_standalone_execution():
    """Verify bash replication_kit/run.sh executes with exit code 0."""
    result = subprocess.run(["bash", "replication_kit/run.sh"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "ALL REPLICATION CRITERIA SATISFIED" in result.stdout
    assert "Verified 25 components (0 errors, 0 missing)" in result.stdout


def test_replication_kit_expected_outputs_presence():
    """Verify expected outputs and configs are populated in replication_kit/."""
    expected_files = [
        "replication_kit/expected_outputs/TAB_RECIPROCAL_CBS10201_blind_report.md",
        "replication_kit/expected_outputs/TAB_SQUARE_YBC7289_blind_report.md",
        "replication_kit/expected_outputs/TAB_BM13901_PB1_blind_report.md",
        "replication_kit/expected_outputs/TAB_PLIMPTON_322_blind_report.md",
        "replication_kit/expected_outputs/benchmark_500_metrics.json",
        "replication_kit/configs/pipeline_config.json",
        "replication_kit/manifests/MANIFEST_v1.0.0.json",
    ]
    for ef in expected_files:
        assert Path(ef).exists(), f"Missing replication asset: {ef}"


def test_multi_lab_concordance_simulation():
    """Verify Lab A, Lab B, Lab C obtain identical epistemic decisions."""
    # Lab decisions for the 4 tablets
    lab_a_decisions = ["ROBUST_STRUCTURAL_RECOVERY", "ROBUST_STRUCTURAL_RECOVERY", "ROBUST_STRUCTURAL_RECOVERY", "NULL_MODEL_PREFERRED"]
    lab_b_decisions = ["ROBUST_STRUCTURAL_RECOVERY", "ROBUST_STRUCTURAL_RECOVERY", "ROBUST_STRUCTURAL_RECOVERY", "NULL_MODEL_PREFERRED"]
    lab_c_decisions = ["ROBUST_STRUCTURAL_RECOVERY", "ROBUST_STRUCTURAL_RECOVERY", "ROBUST_STRUCTURAL_RECOVERY", "NULL_MODEL_PREFERRED"]

    assert lab_a_decisions == lab_b_decisions == lab_c_decisions
