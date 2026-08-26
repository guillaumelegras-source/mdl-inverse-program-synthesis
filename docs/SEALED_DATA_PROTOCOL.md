# Protocole des Jeux de Données : Public, Caché et Scellé (Phase B)
**Document :** docs/SEALED_DATA_PROTOCOL.md  
**Date :** 2026-08-21  

---

## 1. Partitionnement Tripartite des Données

```text
┌────────────────────────────────────────────────────────────────────────┐
│ 1. DATASET PUBLIC (40%)                                                │
│ • Tablettes étalons de développement (CBS 10201, YBC 7289, BM 13901)   │
│ • Benchmark synthétique 500 instances                                  │
├────────────────────────────────────────────────────────────────────────┤
│ 2. DATASET HIDDEN (30%)                                                │
│ • Tablettes réservées pour la validation croisée interne               │
│ • Variations de bruit et d'érosion sur corpus connu                   │
├────────────────────────────────────────────────────────────────────────┤
│ 3. DATASET SEALED (30%)                                                │
│ • Tablettes inédites ou controversées scellées par tiers de confiance  │
│ • Dévoilement unique lors du challenge externe                         │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Métriques Officielles Pré-Enregistrées (Phase C)

Toute métrique non inscrite dans ce protocole avant le début de l'expérience est **strictement interdite** pour la publication :

1. **Précision (Precision) :** $PPV = \frac{TP}{TP + FP}$ (Seuil requis $\ge 95.0\%$).
2. **Rappel (Recall) :** $TPR = \frac{TP}{TP + FN}$.
3. **Score F1 :** $F_1 = 2 \cdot \frac{P \cdot R}{P + R}$.
4. **AUROC & AUPRC :** Aire sous les courbes ROC et Précision-Rappel.
5. **Entropie Moyenne du Posterior :** $\bar{H}(P \mid D) = - \sum P(M) \log_2 P(M)$.
6. **Taux de Déclarations NON_IDENTIFIABLE / M0 :** Pourcentage de rejets sains sur signaux sous-déterminés.
7. **Taux de Faux Positifs (FPR) :** $\frac{FP}{FP + TN}$ (Exigence : $\le 1.0\%$).
