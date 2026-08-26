# Peer Review & External Challenge Appendix (Phase G)

**Manuscript Reference:** *On the Identifiability Limits of Computational Protocols in Ancient Cuneiform Mathematics*  
**Auditing Standard:** Open Science Framework / Nature Computational Science Artifact Guidelines  
**Status:** STRUCTURAL_RECOVERY Verified  

---

## 1. Cryptographic Checklist for Peer Reviewers

1. **Software Immutability:** Verify that `release/MANIFEST_v1.0.0.json` matches the git commit tree with Master Hash `3ab933d3510cea9b029867223913ec9eff1083b79bee1bed21e3081cbeee0d61`.
2. **Blind Execution:** Execute `bash replication_kit/run.sh` to confirm that all 4 historical blind audit reports are reproduced with identical SHA-256 seals.
3. **Benchmark Verification:** Run `pytest -v` to confirm 100% pass rate across the full 62-test verification battery.
4. **Epistemic Invariance:** Inspect `docs/HISTORICAL_IDENTIFIABILITY_MATRIX.md` to verify that no historical narrative is claimed as an autonomous algorithmic discovery.
