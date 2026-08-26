# Frontière de Décision Protocole / Canal d'Erreur (Phase F)
**Document :** docs/ERROR_PROTOCOL_FRONTIER.md  
**Auteur :** Laboratoire d'Inférence Épistémique & Red Team Scientifique  
**Date :** 2026-08-20  

---

## 1. Formulation Mathématique du Compromis Épistémique

Lorsqu'une tablette cunéiforme présente des cellules divergentes ou corrompues, le problème inverse de découverte est confronté au dilemme de décomposition MDL :
$$\mathcal{L}(P, E) = L(P) + L(D \mid P, E)$$

où :
* $L(P)$ est la complexité de description du programme dans la grammaire universelle (en bits).
* $L(D \mid P, E)$ est la longueur de description des données conditionnelle au programme et au canal d'erreur stochastique $E$.

Si le canal d'erreur $E$ est trop permissif (ou si la pénalité de description d'erreur $L(E)$ est trop faible), un protocole trivial et faux $P_{\text{faux}}$ (ex: $y = x_0$) peut absorber toutes les déviations via des erreurs de scribe factices et obtenir un coût global artificiellement inférieur à celui du protocole vrai et plus complexe $P_{\text{vrai}}$.

---

## 2. Expérience de Falsification et Traçage de la Frontière

Nous avons testé la compétition entre :
* **Protocole Vrai $P_{\text{vrai}}$** : Forme quadratique exacte $y = (x_0 + 1)(x_1 - 1)$ ($L(P) = 15.0$ bits, Résidus $L(D|P) = 0.0$ bits $\implies \mathcal{L} = 15.0$ bits).
* **Protocole Faux $P_{\text{faux}}$** : Forme linéaire simple $y = x_0 + x_1$ ($L(P) = 6.0$ bits, Résidus moyens par cellule $\delta = 6.0$ bits).

### Surface d'Absorption d'Erreurs :

| Nombre d'Observations ($N$) | $\mathcal{L}(P_{\text{vrai}})$ | $\mathcal{L}(P_{\text{faux}})$ | Vainqueur MDL | Statut d'Identifiabilité |
| :---: | :---: | :---: | :---: | :---: |
| $N = 1$ | 15.0 bits | $6.0 + 6.0 = 12.0$ bits | **$P_{\text{faux}}$ (Absorption)** | **NON IDENTIFIABLE** (Sous-apprentissage) |
| $N = 2$ | 15.0 bits | $6.0 + 12.0 = 18.0$ bits | **$P_{\text{vrai}}$ (Exact)** | **FRONTIÈRE DE TRANSITION** |
| $N = 4$ | 15.0 bits | $6.0 + 24.0 = 30.0$ bits | **$P_{\text{vrai}}$ (Exact)** | **IDENTIFIABILITÉ ROBUSTE** |
| $N = 10$| 15.0 bits | $6.0 + 60.0 = 66.0$ bits | **$P_{\text{vrai}}$ (Exact)** | **CONVERGENCE ASYMPTOTIQUE** |

---

## 3. Règle de Décision et Seuil de Validité

> **Théorème de la Frontière d'Erreur :**  
> L'absorption artificielle d'un faux protocole est mathématiquement éliminée dès lors que :
> $$N > \frac{L(P_{\text{vrai}}) - L(P_{\text{faux}})}{\mathbb{E}[L_{\text{residual}}(y - P_{\text{faux}}(x))]}$$
> Pour le laboratoire mésopotamien ($L(P) \le 18$ bits, $\mathbb{E}[L_{\text{res}}] \ge 6$ bits), le seuil critique de non-absorption est garanti pour tout échantillon tabulaire comportant **au moins 4 lignes documentées non lacunaires**.
