# Traçabilité des Décisions et Arbres de Décision Épistémiques (Phase E)
**Document :** docs/DECISION_TRACEABILITY.md  
**Date :** 2026-08-21  

---

## 1. Arbre de Décision Canonique du Laboratoire

Pour chaque jeu de données tabulaires $D$, le laboratoire suit l'arbre de décision suivant :

```text
                           [ Données Observées D ]
                                      │
                                      ▼
                        [ Énumération DSL_0 à profondeur d ]
                                      │
                   ┌──────────────────┴──────────────────┐
                   ▼                                     ▼
        [ Modèle Exact Candidat Trouvé ]      [ Aucun Modèle Exact ]
                   │                                     │
                   ▼                                     ▼
      [ Calcul Longueur MDL : L(M) + L(D|M) ]  [ Test Modèle Nul M0 ]
                   │                                     │
                   ▼                                     ▼
        [ L(M) + L(D|M) < L(M0) ? ]             [ Score M0 ]
          │                    │                         │
         OUI                  NON                        ▼
          │                    │               [ NULL_MODEL_PREFERRED ]
          ▼                    ▼               (Aucune relation fermée)
  [ Test Falsification ]  [ M0 Préféré ]
  (Out-of-Distribution)
          │
          ▼
 [ Rejet Falsification Réussi ? ]
    │                      │
   OUI                    NON
    │                      │
    ▼                      ▼
[ STRUCTURAL_RECOVERY ]  [ AMBIGUOUS / OVERFIT ]
```

---

## 2. Audit Trail par Tablette Historique

### 1. `TAB_RECIPROCAL_CBS10201` (Table d'inverses)
- **Branche empruntée :** Modèle exact trouvé $\to$ `DIV(1, x0)` $\to$ MDL (8.5 bits) $\ll L(M_0)$ (96.4 bits) $\to$ Falsification réussie sur $x=64$.
- **Décision :** `ROBUST_STRUCTURAL_RECOVERY`.

### 2. `TAB_SQUARE_YBC7289` (Diagonale de carré)
- **Branche empruntée :** Relation de proportion linéaire exacte $\to$ `ADD(x1, x1)` / ratio $\to$ MDL $\ll L(M_0)$.
- **Décision :** `ROBUST_STRUCTURAL_RECOVERY`.

### 3. `TAB_BM13901_PB1` (Complétion du carré)
- **Branche empruntée :** Séquence d'étapes exactes $\to$ Relation quadratique intermédiaire identifiée $\to$ Falsification réussie.
- **Décision :** `ROBUST_STRUCTURAL_RECOVERY`.

### 4. `TAB_PLIMPTON_322` (Tablette controversée)
- **Branche empruntée :** Espace brut sans paramètres latents $(p, q) \to$ Aucun modèle de profondeur $\le 2$ ne compresse les 15 triplets $\to$ Score MDL supérieur à $M_0$.
- **Décision :** `NULL_MODEL_PREFERRED` (Refus sain de fausse découverte sous conditions aveugles).
