# Résultats du Test de Fuite et de Biais du DSL (Phase 4)

## 1. Protocole de Confrontation
Évaluation de la cible $y = x_0^2 - x_1^2$ sur 3 DSLs structurellement distincts :
- **DSL-A (Minimal)** : `{ADD, SUB, MUL, DIV, COPY, CONST, INPUT}`
- **DSL-B (Sans MUL)** : `{ADD, SUB, DIV, COPY, CONST, INPUT}`
- **DSL-C (Enrichi)** : `{ADD, SUB, MUL, DIV, SQUARE, RECIPROCAL, COPY, CONST, INPUT}`

## 2. Mesures Quantitatives

| Métrique | DSL-A (Minimal) | DSL-B (Sans MUL) | DSL-C (Enrichi Historique) |
| :--- | :--- | :--- | :--- |
| **Espace Exploré ($N_{\text{prog}}$)** | 20,812 | 9,468 | 53,135 |
| **Meilleur Programme** | `MUL(ADD(x0, x1), SUB(x0, x1))` | `ADD(x0, x1)` (incomplet) | `SUB(SQUARE(x0), SQUARE(x1))` |
| **Coût Total MDL (bits)** | **9.13 bits** | 20.31 bits | **7.23 bits** |
| **Forme Algébrique Émergente** | **Factorisée** : $(x_0+x_1)(x_0-x_1)$ | N/A | **Développée** : $x_0^2 - x_1^2$ |

## 3. Découverte Scientifique Majeure
> **Conclusion Red Team :** La découverte de la « méthode de calcul » (forme développée babylonienne vs factorisation géométrique) **n'est pas une propriété des données mais un artefact pur de la présence de la primitive `SQUARE` dans le DSL**.  
> La forme algébrique est classée irrévocablement : **`DSL-DEPENDENT`**.
