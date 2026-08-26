# Audit du Moteur MDL et Compresseur Indépendant

## 1. Séparation Stricte du Codage
Le code de données L(D|M) est désormais calculé par un compresseur universel d'entropie sur les résidus discrétisés, sans aucun partage de code avec la fonction error_log_lik de Bayes.
