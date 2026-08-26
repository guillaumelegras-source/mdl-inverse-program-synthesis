# Rapport sur les Résultats Négatifs et Limites d'Identifiabilité (Phase H)
**Document :** docs/NEGATIVE_RESULTS.md  
**Rôle :** Publication Intégrale des Échecs, Pièges et Dépendances Épistémiques  
**Date :** 2026-08-21  

---

## 1. Échecs d'Inférence et Données Non Identifiables

### 1.1 Plimpton 322 sous DSL Minimal sans Paramètres Cachés
* **Résultat :** Sous $DSL_0$ minimal (profondeur $\le 2$) sans les paramètres latents $(p, q)$, le moteur échoue à trouver une relation fermée sur les 15 lignes et déclare `NULL_MODEL_PREFERRED` ($BF = 5.0 \cdot 10^{-4}$).
* **Valeur Épistémique :** Le système refuse d'halluciner une fausse formule quadratique simple pour expliquer un tableau de 15 triplets complexes.

### 1.2 Inversion de Ranking sur l'Arithmétique Élémentaire
* **Résultat :** Sur la cible $y = 2x$, le modèle dominant bascule de `ADD(x, x)` à `MUL(2, x)` dès que le prior modifie le coût relatif des opérateurs de $\\pm 2.0$ bits.
* **Valeur Épistémique :** Démonstration formelle que le choix d'opérateurs arithmétiques dans un modèle est `PRIOR-DEPENDENT`.

### 1.3 Forme Factorisée vs Forme Développée sur la Différence de Carrés
* **Résultat :** Le passage de $DSL_{\text{minimal}}$ (sans `SQUARE`) à $DSL_{\text{enrichi}}$ (avec `SQUARE`) fait basculer la solution de `MUL(ADD(x0, x1), SUB(x0, x1))` à `SUB(SQUARE(x0), SQUARE(x1))`.
* **Valeur Épistémique :** La "méthode historique" reconstruite n'est qu'un reflet du compresseur choisi.

---

## 2. Tableau Synthétique des Limites du Système

| Phénomène | Cause Mathématique | Conséquence Méthodologique |
| :--- | :--- | :--- |
| **Sous-détermination des traces latentes $Z$** | Clay ne stocke que les entrées/sorties | Impossibilité de trancher l'ordre exact des calculs |
| **Consanguinité DSL / Solution** | Le DSL dicte la grammaire de compression | Les protocoles émergents sont conditionnés par la grammaire |
| **Absorption d'erreurs sur petits échantillons ($N < 4$)** | Le canal d'erreur offre des degrés de liberté | Risque d'adopter un faux modèle simple sur $N \le 3$ |
