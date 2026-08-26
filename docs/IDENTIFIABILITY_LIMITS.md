# Limites Théoriques Fondamentales de l'Identifiabilité (Phase G)
**Document :** docs/IDENTIFIABILITY_LIMITS.md  
**Rôle :** Contribution Épistémique et Théorique Principale  
**Date :** 2026-08-21  

---

## 1. Qu'est-il Fondamentalement Impossible de Déduire d'une Tablette Numérique ?

1. **L'Ordre Chronologique des Calculs Non Écrits :**  
   Une tablette préservant uniquement une grille statique de résultats ne contient aucune trace temporelle. Si $y = (a+b)(a-b) = a^2 - b^2$, il est **théoriquement indécidable** de déterminer si le scribe a d'abord calculé $a+b$ ou s'il a consulté une table de carrés.
2. **La Nature du Support Mental / Matériel des Calculs :**  
   Les nombres ne conservent pas la trace de l'instrument : table d'abaque à jetons, table de poussière, calcul mental ou rouleau auxiliaire d'argile non cuite.

---

## 2. Quels Résultats Dépendent Inévitablement d'un Choix de Langage (DSL) ?

* **La formulation syntaxique du programme :**  
  La présence de la primitive `SQUARE` sélectionne la forme développée $x^2 - y^2$, tandis que son absence sélectionne la forme factorisée $(x+y)(x-y)$.
* **L'arbitrage entre opérations de même complexité :**  
  Le choix entre $x + x$ et $2 \cdot x$ est gouverné à 100% par le prior $\pi(\text{ADD})$ vs $\pi(\text{MUL})$.

---

## 3. Quels Résultats Dépendent Purement des Données Observées ?

* **Les Invariants Algébriques Objectifs :**  
  Le degré d'homogénéité (quadratique, linéaire), la symétrie par permutation des arguments $f(a, b) = f(b, a)$, et la convexité sont **invariants par rapport au DSL, aux priors et aux représentations $R_1..R_6$**.
* **La Séparation Signal / Bruit :**  
  La distinction entre une table procédurale et une suite de nombres aléatoires ou un tableau modulaire non-linéaire ($0.2\%$ de faux positifs sur 500 problèmes).

---

## 4. La Frontière entre Inférence Computationnelle et Historiographie

```text
DONNÉES NUMÉRIQUES (D) ──> INVARIANTS ALGÉBRIQUES ET CLASSES FONCTIONNELLES (F, Phi)
                                             │
                        ┌────────────────────┴────────────────────┐
                        ▼                                         ▼
           [ INFÉRENCE COMPUTATIONNELLE ]              [ HISTORIOGRAPHIE ]
           • Degré mathématique                        • Cursus des écoles de scribes
           • Symétries                                 • Terminologie akkadienne / sumérienne
           • Taux d'erreur matériel                   • Pratiques d'arpentage mésopotamiennes
           • Non-identifiabilité procédurale           • Contexte sociologique d'Eduba
```
L'inférence computationnelle s'arrête rigoureusement aux classes d'équivalence $\mathcal{F}$. L'attribution d'un sens historique relève de l'analyse philologique et contextuelle humaine.
