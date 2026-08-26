# Registre Central des Hypothèses (Assumptions Registry)

Ce registre répertorie de façon exhaustive toutes les hypothèses structurelles, métrologiques, arithmétiques, probabilistes et algorithmiques utilisées par les différents modules du laboratoire.

Chaque expérience doit déclarer la liste exacte des identifiants d'hypothèses qu'elle active (`active_assumptions`).

---

### Structure d'une Entrée de Registre

| Champ | Type | Description |
| :--- | :--- | :--- |
| **ID** | `str` | Identifiant canonique (ex: `ASM-REP-001`, `ASM-DSL-002`) |
| **Module** | `str` | Module concerné (`representation`, `dsl`, `prior`, `error_model`, `inference`) |
| **Nom** | `str` | Intitulé court et explicite |
| **Description** | `str` | Définition formelle de l'hypothèse et de ses conséquences |
| **Statut Historique** | `enum` | `NEUTRAL` (hypothèse générale), `HISTORICALLY_ATTESTED` (prouvée par d'autres textes), `SPECULATIVE` (modèle spécifique) |
| **Pénalité de Complexité** | `float` | Coût épistémique / pénalité de description MDL (en bits ou log-prior) |
| **Impact Espace** | `str` | Réduction ou expansion de l'espace de recherche |

---

### Hypothèses Fondatrices Actuelles

#### 1. Représentation (`ASM-REP`)

- **`ASM-REP-001` : Valeurs Sexagésimales Flottantes**
  - *Description :* Les nombres cunéiformes sont interprétés en base 60 sans ordre de grandeur absolu fixé (absence de virgule sexagésimale flottante explicite).
  - *Statut :* `HISTORICALLY_ATTESTED`
  - *Pénalité :* 0.0 bits
  - *Impact :* Autorise la multiplication/division par $60^k$ sans modification de la valeur canonique.

- **`ASM-REP-002` : Ordre Tabulaire Linéaire (Ligne par Ligne)**
  - *Description :* La lecture des tablettes tabulaires procède ligne par ligne de gauche à droite ou de droite à gauche.
  - *Statut :* `HISTORICALLY_ATTESTED`
  - *Pénalité :* 0.0 bits
  - *Impact :* Espace d'ordonnancement restreint aux topologies de grilles.

- **`ASM-REP-003` : Positionalité Stricte par Colonne**
  - *Description :* Chaque colonne d'une tablette conserve un rôle sémantique uniforme sur l'ensemble des lignes.
  - *Statut :* `NEUTRAL`
  - *Pénalité :* 1.0 bits
  - *Impact :* Élimine les protocoles changeant de définition de colonne en cours de route.

---

#### 2. Espace de Primitives et DSL (`ASM-DSL`)

- **`ASM-DSL-001` : Arithmétique Rationnelle Exacte**
  - *Description :* Les opérations arithmétiques internes opèrent sur $\mathbb{Q}$ (fractions exactes) avant conversion ou arrondissement sexagésimal.
  - *Statut :* `NEUTRAL`
  - *Pénalité :* 0.0 bits
  - *Impact :* Évite les erreurs d'arrondi dues aux flottants IEEE-754.

- **`ASM-DSL-002` : Primitives d'Algèbre de Base (Add, Sub, Mul, Reciprocal)**
  - *Description :* Disponibilité des quatre opérations rationnelles élémentaires.
  - *Statut :* `HISTORICALLY_ATTESTED`
  - *Pénalité :* 2.0 bits par primitive
  - *Impact :* Espace polynomial élémentaire.

- **`ASM-DSL-003` : Primitive Table de Réciproques Sexagésimale ($1/x$)**
  - *Description :* L'inversion n'est accessible que pour les nombres réguliers (diviseurs de $60^k$).
  - *Statut :* `HISTORICALLY_ATTESTED`
  - *Pénalité :* 1.5 bits
  - *Impact :* Restreint les divisions valides aux nombres réguliers.

---

#### 3. Modèle d'Erreur (`ASM-ERR`)

- **`ASM-ERR-001` : Indépendance Conditionnelle des Erreurs de Scribes**
  - *Description :* La probabilité d'une erreur de copie sur une case $(i, j)$ est conditionnellement indépendante des autres cases sachant le contexte scribal.
  - *Statut :* `NEUTRAL`
  - *Pénalité :* 0.0 bits
  - *Impact :* Factorisation $P(E \mid C) = \prod P(e_{ij} \mid c_{ij})$.

- **`ASM-ERR-002` : Coût d'Erreur Proportionnel à la Distance Graphique / Sexagésimale**
  - *Description :* Une omission d'un clou (signe 1 vs 10) ou une retenue non propagée a une probabilité supérieure à une corruption aléatoire arbitraire.
  - *Statut :* `HISTORICALLY_ATTESTED`
  - *Pénalité :* 0.5 bits
  - *Impact :* Gradient de vraisemblance sur les erreurs plausibles.

---

#### 4. Modèles Nuls (`ASM-NULL`)

- **`ASM-NULL-001` : Préservation des Distributions Marginales**
  - *Description :* Le modèle nul de référence $M_0$ génère des valeurs respectant les distributions empiriques des colonnes sans relation causale entre elles.
  - *Statut :* `NEUTRAL`
  - *Pénalité :* 0.0 bits
  - *Impact :* Baseline statistique minimale pour valider tout protocole.
