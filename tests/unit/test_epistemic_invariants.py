"""Tests for Phase 0 epistemic invariants and boundary isolation."""

import ast
from pathlib import Path
import pytest
from pydantic import ValidationError
from src.typing import (
    EpistemicCategory,
    EpistemicValue,
    HistoricalStatus,
    DiscoveryStatus,
)


def test_observed_value_immutability():
    """Verify that an OBSERVED EpistemicValue cannot be modified in place."""
    obs = EpistemicValue.observed(value="2,30", source_id="PLIMPTON_322_L1_C1", confidence=0.95)
    
    assert obs.category == EpistemicCategory.OBSERVED
    assert obs.value == "2,30"
    assert obs.source_ids == ("PLIMPTON_322_L1_C1",)
    assert obs.confidence == 0.95
    
    # Attempting in-place mutation must raise ValidationError
    with pytest.raises(ValidationError):
        obs.value = "2,31"  # type: ignore

    with pytest.raises(ValidationError):
        obs.category = EpistemicCategory.DERIVED  # type: ignore


def test_deterministic_derivation_provenance():
    """Verify that derivation creates a new instance while chaining provenance."""
    obs = EpistemicValue.observed(value="2,30", source_id="TAB_42_C1")
    derived = obs.derive(
        new_value=150,
        transformation_name="sexagesimal_to_int",
        assumptions=["ASM-REP-001"],
    )
    
    # Original remains strictly OBSERVED and untouched
    assert obs.category == EpistemicCategory.OBSERVED
    assert obs.value == "2,30"
    
    # Derived has correct category, new value, and chains provenance
    assert derived.category == EpistemicCategory.DERIVED
    assert derived.value == 150
    assert derived.source_ids == ("TAB_42_C1",)
    assert "ASM-REP-001" in derived.applied_assumptions
    assert derived.transformation_name == "sexagesimal_to_int"


def test_synthesis_never_imports_historical():
    """Enforce epistemic boundary: src/synthesis must NEVER import src/historical."""
    synthesis_dir = Path("src/synthesis")
    historical_package_name = "historical"

    py_files = list(synthesis_dir.rglob("*.py"))
    
    for file_path in py_files:
        with open(file_path, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=str(file_path))
            
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert historical_package_name not in alias.name, (
                        f"Epistemic violation: {file_path} imports {alias.name} from historical module!"
                    )
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    assert historical_package_name not in node.module, (
                        f"Epistemic violation: {file_path} imports from {node.module} in historical module!"
                    )


def test_discovery_status_invariants():
    """Verify discovery statuses include failure and dependency modes."""
    assert DiscoveryStatus.NOT_ESTABLISHED == "NOT_ESTABLISHED"
    assert DiscoveryStatus.NULL_MODEL_PREFERRED == "NULL_MODEL_PREFERRED"
    assert DiscoveryStatus.DSL_DEPENDENT == "DSL_DEPENDENT"
    assert DiscoveryStatus.PRIOR_DEPENDENT == "PRIOR_DEPENDENT"
