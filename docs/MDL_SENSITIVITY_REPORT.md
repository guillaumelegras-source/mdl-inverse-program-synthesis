# Rapport de Sensibilité aux Codeurs MDL (Phase 7)

## 1. Comparaison de Trois Schémas de Codage
1. **Codeur Structurel** : pénalité croissante avec la profondeur de l'arbre syntaxique.
2. **Codeur Uniforme** : allocation fixe de 3.0 bits par nœud AST.
3. **Codeur Universel d'Elias** : allocation logarithmique $2 \log_2(1+k) + 4.0$ bits.

## 2. Résultats de Convergence

| Schéma de Codage | Modèle Vainqueur | Stabilité de Ranking |
| :--- | :--- | :--- |
| **Structurel** | `ADD(x0, x0)` | Référence |
| **Uniforme** | `ADD(x0, x0)` | $\rho = 1.0$ (Identique) |
| **Universel** | `ADD(x0, x0)` | $\rho = 1.0$ (Identique) |

La structure minimale dominante est invariante par rapport aux variations de grammaires de compression usuelles.
