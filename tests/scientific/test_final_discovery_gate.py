"""Unit and Scientific Tests for Final Discovery Gate & Identifiability (Phase 3)."""

import pytest
from fractions import Fraction

from src.synthetic.generator_v2 import GeneratorV2Suite
from src.observation.synthetic_corpus import create_uncertainty_test_artifact
from src.representation.builder import RepresentationBuilder
from src.representation.models import RepresentationType
from src.validation.automated_invariants import AutomatedInvariantDiscoveryEngine
from src.experiments.preregistration import PreRegistrationEngine
from src.dsl.dsl import DSL
from src.inference.bayesian import PriorRegistry


def test_generator_v2_all_twenty_families():
    """Verify Generator V2 produces valid instances across all 20 families."""
    families = GeneratorV2Suite.ALL_FAMILIES
    assert len(families) == 20
    
    for fam in families:
        prob = GeneratorV2Suite.generate_family_problem(fam, seed=123, num_train=4, num_test=2)
        assert prob.family_id == fam
        assert len(prob.train_inputs) == 4
        assert len(prob.train_targets) == 4
        assert len(prob.test_inputs) == 2
        assert len(prob.test_targets) == 2


def test_representations_r5_and_r6_generation():
    """Verify R5 (floating mantissa-exponent) and R6 (continued fractions) representations."""
    artifact = create_uncertainty_test_artifact()
    
    # Build R5
    grid_r5 = RepresentationBuilder.build(artifact, RepresentationType.R5_FLOATING_EXPONENTIAL)
    assert grid_r5.representation_type == RepresentationType.R5_FLOATING_EXPONENTIAL
    assert len(grid_r5.cells) > 0
    c1_r5 = grid_r5.get_cell(1, 1)
    assert c1_r5.value is not None
    assert len(c1_r5.value) == 3 # (sign, log10, mantissa)

    # Build R6
    grid_r6 = RepresentationBuilder.build(artifact, RepresentationType.R6_RESIDUE_CONTINUED_FRACTION)
    assert grid_r6.representation_type == RepresentationType.R6_RESIDUE_CONTINUED_FRACTION
    assert len(grid_r6.cells) > 0
    c1_r6 = grid_r6.get_cell(1, 1)
    assert c1_r6.value is not None
    assert len(c1_r6.value) == 3 # (res60, res7, cf_terms)


def test_automated_invariant_discovery_homogeneity_and_symmetry():
    """Verify Automated Invariant Discovery extracts degree 2 and symmetry on quadratic forms."""
    dsl = DSL.minimal_arithmetic(input_dim=2)
    # Program: ADD(MUL(x0, x0), MUL(x1, x1)) -> x0^2 + x1^2 (quadratic and symmetric)
    progs = dsl.enumerate_programs(max_depth=3)
    quad_sym = next(p for p in progs if p.canonical_str() == "ADD(MUL(x0, x0), MUL(x1, x1))")
    
    rep = AutomatedInvariantDiscoveryEngine.extract_invariants(quad_sym)
    assert len(rep.discovered_invariants) == 4
    
    homog = next(i for i in rep.discovered_invariants if i.probe_id == "PROBE_HOMOGENEITY")
    assert homog.holds_strictly is True
    assert homog.interpreted_human_label == "degree_2_quadratic_homogeneity"

    sym = next(i for i in rep.discovered_invariants if i.probe_id == "PROBE_ARG_SYMMETRY")
    assert sym.holds_strictly is True
    assert sym.interpreted_human_label == "commutative_symmetric"


def test_cryptographic_preregistration_manifest():
    """Verify PreRegistrationEngine creates immutable SHA-256 seal."""
    matrix = [[Fraction(1, 1), Fraction(2, 1)], [Fraction(3, 1), Fraction(6, 1)]]
    dsl = DSL.minimal_arithmetic(input_dim=2)
    priors = PriorRegistry.ALL_STANDARD_PRIORS
    params = {"max_depth": 3, "timeout_sec": 10}

    record = PreRegistrationEngine.register_trial(
        trial_name="PHASE3_TRIAL_01",
        dataset_matrix=matrix,
        dsl=dsl,
        priors=priors,
        parameters=params,
    )

    assert record.manifest_id.startswith("REG_PHASE3_TRIAL_01_")
    assert len(record.global_master_hash) == 64
    assert record.target_metric == "STRUCTURAL_RECOVERY_AUROC"
