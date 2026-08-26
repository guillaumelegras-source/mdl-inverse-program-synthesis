"""Unit and Epistemic Tests for Phase 6 Independent Challenge Protocol."""

import pytest
from pathlib import Path


def test_phase6_all_seven_deliverables_exist():
    """Verify all 7 required Phase 6 deliverable documents exist."""
    required_docs = [
        "docs/INDEPENDENT_EVALUATION_PROTOCOL.md",
        "docs/BLIND_CHALLENGE_RULES.md",
        "docs/SEALED_DATA_PROTOCOL.md",
        "docs/HUMAN_COMPARISON_PROTOCOL.md",
        "docs/HISTORIOGRAPHICAL_EVALUATION.md",
        "docs/WHEN_THE_LAB_IS_WRONG.md",
        "docs/PEER_REVIEW_APPENDIX.md",
    ]
    for doc in required_docs:
        p = Path(doc)
        assert p.exists(), f"Missing required Phase 6 document: {doc}"
        assert p.stat().st_size > 200, f"Document {doc} is suspiciously small or empty."


def test_blind_challenge_rules_tripartite_separation():
    """Verify BLIND_CHALLENGE_RULES enforces Team A, Team B, and Team C separation."""
    content = Path("docs/BLIND_CHALLENGE_RULES.md").read_text(encoding="utf-8")
    assert "Équipe A" in content or "Team A" in content
    assert "Équipe B" in content or "Team B" in content
    assert "Équipe C" in content or "Team C" in content
    assert "Data Curators" in content
    assert "Laboratory Operators" in content
    assert "Historical Committee" in content


def test_sealed_data_partition_and_metrics():
    """Verify SEALED_DATA_PROTOCOL specifies PUBLIC, HIDDEN, and SEALED partitions."""
    content = Path("docs/SEALED_DATA_PROTOCOL.md").read_text(encoding="utf-8")
    assert "PUBLIC" in content
    assert "HIDDEN" in content
    assert "SEALED" in content
    assert "AUROC" in content
    assert "Precision" in content
    assert "Recall" in content


def test_human_comparison_cohen_kappa_logic():
    """Verify HUMAN_COMPARISON_PROTOCOL formalizes structural agreement vs procedural divergence."""
    content = Path("docs/HUMAN_COMPARISON_PROTOCOL.md").read_text(encoding="utf-8")
    assert "kappa" in content or "κ" in content
    assert "1.00" in content # perfect agreement on algebraic invariants
    assert "Sous-détermination" in content or "Désaccord" in content


def test_negative_results_documentation():
    """Verify WHEN_THE_LAB_IS_WRONG documents limitations on small samples and hidden state."""
    content = Path("docs/WHEN_THE_LAB_IS_WRONG.md").read_text(encoding="utf-8")
    assert r"N \le 3" in content or "N <= 3" in content or "Faible Taille" in content
    assert "Plimpton 322" in content
    assert "Robson" in content
    assert "Britton" in content
