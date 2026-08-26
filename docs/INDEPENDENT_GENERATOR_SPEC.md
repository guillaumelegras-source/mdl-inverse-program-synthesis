# Spécification des Générateurs Indépendants (G1 à G6)

## 1. Principe d'Isolation
Les générateurs G1 à G6 sont définis en pur Python standard sans importer ni utiliser l'AST, les primitives ou les structures du DSL de synthèse.

## 2. Définition Formelle des 6 Familles

| Famille | Identifiant | Description Mathématique | Métalangage Interne |
| :--- | :--- | :--- | :--- |
| **G1** | `G1_Harmonic` | Moyenne harmonique : $y = \frac{2 x_0 x_1}{x_0 + x_1}$ | Rationnel exact avec dénominateur composite |
| **G2** | `G2_DAG` | Graphe à sous-expression partagée : $t = x_0 - x_1$, $y = (t+1)(t-1)$ | DAG à 4 nœuds avec réutilisation de variable |
| **G3** | `G3_Recurrence` | Récurrence linéaire d'ordre 2 : $u_t = 2 u_{t-1} - u_{t-2}$ | Machine d'état itérative sans formule fermée pré-câblée |
| **G4** | `G4_StatefulMemory` | Accumulation d'état à mémoire : $y_t = y_{t-1} + x_{0,t} x_{1,t}$ | Registre d'état persistant entre lignes |
| **G5** | `G5_ModularLookup` | Correspondance modulaire discrète : $y = (60 x_0 + x_1) \pmod{360}$ | Table de lookup métrologique périodique |
| **G6** | `G6_NoiseTrap` | Bruit uniforme non corrélé : $y \sim \mathcal{U}(100, 999)$ | Générateur pseudo-aléatoire pur (Mersenne Twister) |
