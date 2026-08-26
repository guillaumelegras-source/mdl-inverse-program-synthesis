"""Tests for Phase 7: S1..S9 Synthetic Benchmark Suite Generation and Verification."""

from src.synthetic import SyntheticBenchmarkSuite


def test_synthetic_suite_generates_all_nine_benchmarks():
    """Verify generation and structural integrity of all S1..S9 benchmark items."""
    suite = SyntheticBenchmarkSuite.generate_all(seed=42)
    
    expected_keys = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"]
    for key in expected_keys:
        assert key in suite
        item = suite[key]
        assert item.benchmark_id == key
        assert len(item.artifact.observations) > 0
        assert item.hidden_ground_truth is not None

    # S1 check
    s1 = suite["S1"]
    assert s1.hidden_ground_truth.generator_id == "GEN_S1_EXACT"
    assert s1.hidden_ground_truth.true_protocol_ast_str == "SUB(MUL(x0, x0), MUL(x1, x1))"

    # S4 check (systematic errors recorded)
    s4 = suite["S4"]
    assert len(s4.hidden_ground_truth.injected_errors) == 1
    assert s4.hidden_ground_truth.injected_errors[0]["line"] == 3

    # S7 check (observational equivalence trap)
    s7 = suite["S7"]
    assert "ADD(x0, 2)" in s7.hidden_ground_truth.competing_equivalent_asts
