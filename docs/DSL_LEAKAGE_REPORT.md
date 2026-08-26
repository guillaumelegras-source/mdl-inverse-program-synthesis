# Rapport sur les Fuites et Biais du DSL

## 1. Fuites Historiques Détectées
- **Primitive SQUARE** : La mise au carré atomique dans DSL_1_HISTORICAL réduit artificiellement le coût de description des triplets pythagoriciens de 2.2 bits par terme. Dans un DSL bottom-up pur, x^2 doit émerger comme MUL(x, x).
- **Primitive RECIPROCAL** : L'inversion atomique présuppose la maîtrise des tables d'inverses sans modéliser la recherche de diviseurs réguliers.

## 2. Réforme du DSL Minimal (DSL_0)
DSL_0 est épuré pour ne contenir que :
- CONST (littéraux entiers)
- INPUT (variables d'entrée)
- ADD (addition)
- SUB (soustraction)
- MUL (multiplication)
- DIV (division générale avec garde)
- COMPARE (comparaison d'ordre)
- COPY (identité)
