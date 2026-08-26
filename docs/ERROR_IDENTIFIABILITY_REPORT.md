# Rapport sur le Pouvoir d'Absorption du Canal d'Erreur (Phase 6)

## 1. Expérience de Compétition Modèle Vrai vs Modèle Faux
- **Modèle Vrai $P_{\text{true}}$** : $y = x_0 \cdot x_1 + 2$ (Complexité $L(M) = 15.0$ bits, Résidus $L(D|M) = 0.0$ bits, Total = **15.0 bits**).
- **Modèle Faux $P_{\text{wrong}}$** : $y = x_0 + x_1$ (Complexité $L(M) = 6.0$ bits, Résidus $L(D|M) = 18.0$ bits, Total = **24.0 bits**).

## 2. Analyse du Seuil de Rupture
Le compresseur universel de résidus attribue une pénalité minimale de $\approx 6.0$ bits par cellule discordante.
Pour $N \ge 4$ observations, un faux modèle ne peut pas battre le vrai modèle, garantissant la non-absorption d'erreurs grossières.
