# Protocole de Reproductibilité Scientifique et Audit Trail (Phase I)
**Document :** docs/REPRODUCIBILITY_PROTOCOL.md  
**Rôle :** Spécification d'Exécution Indépendante Bit-à-Bit  
**Date :** 2026-08-21  

---

## 1. Environnement et Dépendances Figées
* **Langage :** Python $\ge 3.10$ standard
* **Dépendances :** `pydantic >= 2.0`, `pytest >= 8.0`
* **Zéro dépendance non déclarée** : tous les modules de calcul d'invariants, de pré-enregistrement, de synthèse et de métrologie utilisent exclusivement la bibliothèque standard et Pydantic.

---

## 2. Commandes de Reproduction Complète

```bash
# 1. Vérification de la suite complète des 54 tests
pytest -v

# 2. Exécution du benchmark indépendant aveugle (500 problèmes)
python3 experiments/benchmark_500.py

# 3. Exécution du pipeline aveugle sur corpus historique réel (corpus_v1)
python3 experiments/historical_blind_pipeline.py

# 4. Exécution du banc de test Red Team adversarial
python3 experiments/red_team_harness.py
```

---

## 3. Manifeste des Sceaux Cryptographiques (SHA-256)

| Fichier / Rapport | Sceau SHA-256 Pré-enregistré |
| :--- | :--- |
| `reports/TAB_RECIPROCAL_CBS10201_blind_report.md` | `b0f70ba36edc` |
| `reports/TAB_SQUARE_YBC7289_blind_report.md` | `569aa1f05c3b` |
| `reports/TAB_BM13901_PB1_blind_report.md` | `9c2baa0b79f9` |
| `reports/TAB_PLIMPTON_322_blind_report.md` | `b42a081bc0be` |
