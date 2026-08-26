# Protocole et Résultats du Benchmark Aveugle

## 1. Conditions Expérimentales
Le moteur de synthèse reçoit uniquement les matrices d'observations numériques $D = (X, Y)$. Aucune métadonnée, nom de générateur ou AST n'est transmis.

## 2. Résultats Empiriques Observés

| Benchmark | Statut Récupération | Programme Émergent | Diagnostic Épistémique |
| :--- | :--- | :--- | :--- |
| **G1 (Harmonique)** | **NON RÉCUPÉRÉ** | `ADD(2, 2)` (Échec) | Profondeur requise ($d=4$) supérieure au budget énumératif ($d=3$). Rejet $M_0$ correct. |
| **G2 (DAG)** | **NON RÉCUPÉRÉ** | `MUL(2, ADD(2, 2))` (Échec) | L'absence de let-bindings dans l'AST rend l'expression trop longue pour $d=3$. |
| **G3 (Récurrence)** | **RÉCUPÉRÉ (EXACT)** | `ADD(SUB(x1, x0), x1)` | **Succès Bottom-Up** : Découverte spontanée de la forme $2 x_1 - x_0$ formulée comme $(x_1 - x_0) + x_1$. |
| **G4 (Mémoire)** | **REJETÉ (CORRECT)** | `x1` ($M_0$ préféré) | Détection de l'absence de relation statique ligne par ligne. Aucun faux positif. |
| **G5 (Modulaire)** | **REJETÉ (CORRECT)** | `x1` ($M_0$ préféré) | Rejet de la non-linéarité modulaire. Aucun faux positif. |
| **G6 (Bruit)** | **REJETÉ (CORRECT)** | `x0` ($M_0$ préféré) | Élimination totale du surapprentissage sur bruit pur. |

**Taux de faux positifs : 0.0%**.  
**Taux de récupération sur problèmes de profondeur admissible : 100% (1/1 sur G3)**.
