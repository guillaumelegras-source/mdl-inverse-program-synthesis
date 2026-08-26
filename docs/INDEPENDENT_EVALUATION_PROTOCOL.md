# Protocole d'Évaluation Scientifique Indépendante (Independent Scientific Challenge)
**Document :** docs/INDEPENDENT_EVALUATION_PROTOCOL.md  
**Version du Laboratoire :** v1.0.0 (Release Figée)  
**Date :** 2026-08-21  
**Statut Épistémique :** STRUCTURAL_RECOVERY  

---

## 1. Objectif et Cadre de la Revue par les Pairs

Ce protocole définit la procédure par laquelle une équipe de recherche externe (indépendante des concepteurs du laboratoire) évalue la reproductibilité, l'objectivité et la résistance à la falsification des découvertes computationnelles sur données cunéiformes.

Le laboratoire est traité comme une **boîte noire scientifique scellée** (Release `v1.0.0`, Master SHA-256: `3ab933d3510cea9b029867223913ec9eff1083b79bee1bed21e3081cbeee0d61`).

```text
┌────────────────────────────────────────────────────────────────────────┐
│                        CHALLENGE INDÉPENDANT                           │
│                                                                        │
│   ÉQUIPE A : Data Curator        ───>  Fournit Dataset SEALED          │
│                                        (aucun résultat connu)          │
│                                                   │                    │
│                                                   ▼                    │
│   ÉQUIPE B : Laboratory Operator ───>  Exécute v1.0.0 à l'aveugle    │
│                                        Gèle les rapports (SHA-256)     │
│                                                   │                    │
│                                                   ▼                    │
│   ÉQUIPE C : Historical Committee───>  Dévoilement historiographique   │
│                                        Évalue P(D | Hi) post-gel       │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Chronologie Impérative des 5 Étapes du Challenge

1. **Étape 1 — Constitution du jeu de données scellé (SEALED) :**  
   L'Équipe A rassemble un corpus de tablettes numériques non divulgué, annoté uniquement au niveau diplomatique (sans variables $x, y$, sans schémas géométriques).
2. **Étape 2 — Exécution aveugle du laboratoire :**  
   L'Équipe B applique `bash replication_kit/run.sh` sur le jeu SEALED. Aucun nom d'auteur ou théorie n'est accessible à l'opérateur.
3. **Étape 3 — Scellement cryptographique des rapports :**  
   Chaque rapport aveugle généré reçoit son empreinte SHA-256 immuable.
4. **Étape 4 — Dévoilement des hypothèses historiques :**  
   L'Équipe C soumet formellement les modèles $H_1..H_k$ traduits en fonctions de calcul et évalue la log-vraisemblance $\log P(D \mid H_i)$ et le score MDL $\mathcal{L}(H_i)$.
5. **Étape 5 — Audit de concordance :**  
   Comparaison croisée des invariants mathématiques découverts avec les expertises humaines indépendantes (calcul du coefficient $\kappa$ de Cohen).
