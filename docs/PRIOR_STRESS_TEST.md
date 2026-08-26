# Audit de Rupture sous Priors Adversariaux (Phase 5)

## 1. Expérience de Renversement de Ranking
Sur la relation $y = 2 x_0$ avec deux candidats compétiteurs :
- $M_1 = \text{ADD}(x_0, x_0)$ (Addition répétée)
- $M_2 = \text{MUL}(2, x_0)$ (Multiplication scalaire)

## 2. Résultats

| Prior Appliqué | Poids Spécifiques | Modèle Gagnant | Posterior $P(M \mid D)$ |
| :--- | :--- | :--- | :--- |
| **Prior $\pi_A$ (Anti-Multiplication)** | $w_{\text{MUL}} = +10.0, w_{\text{ADD}} = -2.0$ | **$M_1 : \text{ADD}(x_0, x_0)$** | 0.250 |
| **Prior $\pi_B$ (Anti-Addition)** | $w_{\text{ADD}} = +10.0, w_{\text{MUL}} = -2.0$ | **$M_2 : \text{MUL}(2, x_0)$** | 0.250 |

## 3. Verdict
Le système bascule à 100% son modèle dominant en fonction des pondérations de primitives.
**L'arbitrage entre addition et multiplication sur des constantes entières est `PRIOR-DEPENDENT`.**
