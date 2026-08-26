# Règles du Défi Aveugle et Séparation des Rôles (Phase A)
**Document :** docs/BLIND_CHALLENGE_RULES.md  
**Date :** 2026-08-21  

---

## 1. Séparation Tripartite Stricte des Équipes

Pour prévenir tout biais de confirmation ou fuite d'information (data leakage), trois équipes indépendantes opèrent sans communication directe pendant l'expérience :

### 1.1 Équipe A — Curateurs de Données (Data Curators)
* **Responsabilité :** Transcrire diplomatiquement les tablettes archéologiques sous format `Observation` ($R_1$).
* **Restrictions :**
  - Interdiction formelle d'utiliser des notations algébriques modernes ($a^2+b^2=c^2$).
  - Interdiction de consulter les résultats d'inférence du laboratoire.
  - Interdiction de communiquer avec l'Équipe C avant la fin de l'Étape 3.

### 1.2 Équipe B — Opérateurs du Laboratoire (Laboratory Operators)
* **Responsabilité :** Exécuter le pipeline de synthèse sur la machine hôte sans modifier le code source.
* **Restrictions :**
  - Aucun accès à la littérature historiographique sur les tablettes du jeu SEALED.
  - Interdiction de modifier les seuils de décision bayésiens ou la grammaire $DSL_0$.
  - Obligation de publier les rapports d'audit avec leur sceau SHA-256.

### 1.3 Équipe C — Comité Historique et Philologique (Historical Committee)
* **Responsabilité :** Fournir les hypothèses historiographiques formelles $H_i$ et évaluer la plausibilité contextuelle.
* **Restrictions :**
  - Aucune transmission d'hypothèse avant le scellement cryptographique des rapports de l'Équipe B.
  - Interdiction de modifier une hypothèse $H_i$ après observation des résultats de vraisemblance.

---

## 2. Protocole de Falsification et Sanctions Épistémiques
Si une fuite d'information est constatée entre l'Équipe A/C et l'Équipe B, l'évaluation est déclarée **méthodologiquement nulle et non avenue**.
