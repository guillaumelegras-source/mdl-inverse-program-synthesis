# Appendix C: Open Science & Reproducibility Checklist

## 1. Compliance Checklist
* [x] **Repository Public Link:** `https://github.com/cuneiform-epistemic-lab/cuneiform-protocols`
* [x] **OSF Pre-Registration:** Public registry placeholder bound prior to benchmark execution.
* [x] **Zenodo DOI Placeholder:** Dedicated DOI assignment for permanent artifact archival.
* [x] **Open License:** Creative Commons Attribution 4.0 International (CC-BY 4.0).
* [x] **Standalone Replication Kit:** Single-command execution script `replication_kit/run.sh`.
* [x] **Multi-Platform Support:** Validated on Linux (Ubuntu 22.04 LTS x86_64) and macOS (Apple Silicon ARM64).
* [x] **Zero Network Dependency:** 100% offline local computation with zero remote API calls.

## 2. Single-Command Reproduction
```bash
git clone https://github.com/cuneiform-epistemic-lab/cuneiform-protocols.git
cd cuneiform-protocols
bash replication_kit/run.sh
```
