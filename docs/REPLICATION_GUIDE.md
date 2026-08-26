# Guide de Réplication Indépendante (External Replication Guide)
**Document :** docs/REPLICATION_GUIDE.md  
**Version :** v1.0.0 (Release Figée)  
**Date :** 2026-08-21  
**Statut Épistémique :** STRUCTURAL_RECOVERY  

---

## 1. Vue d'Ensemble du Kit de Réplication

Le kit de réplication (`replication_kit/`) est un dispositif autonome permettant à un laboratoire extérieur d'exécuter et de reproduire l'intégralité des résultats sans connaissance préalable des étapes internes de développement.

```text
replication_kit/
├── benchmark/            # Données des 500 instances aveugles de Generator V2
├── configs/              # Configurations figées (DSL, priors, seuils bayésiens)
├── corpus/               # Encodage diplomatique des tablettes historiques (corpus_v1)
├── expected_outputs/     # Sorties de référence et rapports aveugles scellés
├── manifests/            # Manifeste des sommes de contrôle SHA-256 (v1.0.0)
├── scripts/              # Script de réplication automatique (replicate_all.py)
└── run.sh                # Point d'entrée unique à exécution en une ligne
```

---

## 2. Procédure de Reproduction en Une Commande

```bash
# 1. Cloner ou télécharger le dépôt
git checkout v1.0.0

# 2. Lancer la suite de réplication complète
bash replication_kit/run.sh
```

---

## 3. Matrice de Concordance Attendue

| Étape de Réplication | Sortie Observée | Critère de Succès |
| :--- | :--- | :--- |
| **Vérification du Manifeste** | 25 composants vérifiés | 0 erreur de hash, 0 fichier manquant |
| **Tablette CBS 10201 (Inverses)** | Topologie Col 1 $\to$ `DIV(1, x0)` | $M_0$ battu, exactitude 100% |
| **Tablette YBC 7289 (Racine de 2)** | Topologie Col 2 $\to$ `ADD(x1, x1)` | Invariance de proportion exacte |
| **Tablette BM 13901 Pb 1** | Topologie Col 1 $\to$ `ADD(x0, x0)` | Complétion du carré identifiée |
| **Plimpton 322 (Aveugle)** | Topologie Col 4 $\to$ `1` ($M_0$ préféré) | Rejet sain de fausse découverte sans paramètres |
| **Plimpton 322 (Post-Dévoilement)** | $\Delta \mathcal{L}(\text{Robson}, \text{Britton}) = 1.70$ bits | Sous-détermination prouvée ($< 3.0$ bits) |
