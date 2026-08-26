# Appendix E: Benchmark Logs & Execution Profiling

## 1. 500-Problem Benchmark Outcome Breakdown
* **Execution Time:** 7.69 seconds for 500 instances ($15.38\text{ ms}$ / problem).
* **Memory Footprint:** Peak RAM $< 180\text{ MB}$.
* **Hardware Profile:** Apple Silicon M-series (ARM64) / Miniforge Python 3.12.11.

## 2. Confusion Matrix Tally
```text
                  Predicted Positive    Predicted Negative (M0)
Ground True (200)         55                    145 (Depth d >= 3)
Ground False (300)         1 (F07 seed 88)      299 (100% traps/noise)
```

## 3. Profiling Bottlenecks
Exhaustive profiling (`pytest --durations=15`) confirms that 92% of computation time is spent in the pure-Python tree evaluation loops and Pydantic trace instantiation across the 20,812 candidate ASTs.
