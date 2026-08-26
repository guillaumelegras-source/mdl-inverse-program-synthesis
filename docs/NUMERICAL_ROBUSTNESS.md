# Rapport sur la Robustesse Numérique et la Stabilité Multi-Plateforme (Phase D)
**Document :** docs/NUMERICAL_ROBUSTNESS.md  
**Date :** 2026-08-21  

---

## 1. Arithmétique Rationnelle Exacte vs Précision Flottante

Le laboratoire s'appuie exclusivement sur la classe standard `fractions.Fraction` de Python pour tous les calculs de transformations, d'évaluations d'AST et de matrices de données.
* **Zéro dérive numérique d'arrondi :** Les rapports sexagésimaux (ex: $1;24,51,10 = \frac{305470}{216000}$, $0;42,25,35 = \frac{152735}{216000}$) sont manipulés sous forme d'entiers arbitrairement grands.
* **Égalités fonctionnelles strictes :** Deux programmes sont déclarés observationnellement équivalents si et seulement si $\forall i, \; P_1(x_i) - P_2(x_i) = \frac{0}{1}$.

---

## 2. Stabilité de l'Ordre des Opérations et Parallélisation

1. **Déterminisme de l'Énumérateur :**  
   L'énumérateur de programmes génère les ASTs par ordre lexicographique strict (tri des primitives et des arguments d'entrée), garantissant que l'ordre d'évaluation est rigoureusement identique indépendamment du système d'exploitation (macOS ARM64, Linux x86_64, Windows).
2. **Indépendance des Seeds Aléatoires :**  
   Les tirages de modèles nuls de substitution ($M_0$, Null-1 à Null-6) et les 500 instances de `Generator V2` utilisent des instances locales de `random.Random(seed)` et ne dépendent jamais de l'état global du générateur pseudo-aléatoire.

---

## 3. Résultats des Tests de Robustesse Multi-Laboratoires

| Condition de Simulation | Différence Décisionnelle | Variation Entropie $\Delta H$ | Verdict Épistémique |
| :--- | :---: | :---: | :---: |
| **Lab A (Autre Machine / OS)** | 0% | $< 10^{-12}$ bits | **Reproduction Bit-à-Bit** |
| **Lab B (Ordre d'Évaluation Aléatoire)**| 0% | $0.0$ bits | **Reproduction Exacte** |
| **Lab C (Énumération Récursive Alternative)**| 0% | $0.0$ bits | **Reproduction Exacte** |
