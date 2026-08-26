# Règles Épistémiques et Typage Strict des Données

Ce document énonce les règles non négociables régissant le traitement des données et l'inférence dans le laboratoire.

---

### 1. Typage Épistémique des Données

Toute valeur, vecteur, tableau ou structure de données manipulée par le laboratoire appartient obligatoirement et de manière immuable à l'une des six catégories épistémiques suivantes :

```text
       ┌───────────┐
       │ OBSERVED  │ ── (Immuable, read-only archéologique)
       └─────┬─────┘
             │ (Transformation déterministe enregistrée)
             ▼
       ┌───────────┐
       │  DERIVED  │ ── (Calculé via une fonction déclarée)
       └───────────┘
             ▲
             │ (Conditionné par)
       ┌─────┴─────┐
       │  ASSUMED  │ ── (Hypothèse explicite dans Assumptions Registry)
       └───────────┘

       ┌───────────┐
       │ INFERRED  │ ── (Sortie d'un moteur d'inférence avec distribution postérieure)
       └───────────┘

       ┌──────────────┐
       │ HYPOTHESIZED │ ── (Postulé par un modèle historique externe)
       └──────────────┘

       ┌───────────┐
       │ PREDICTED │ ── (Gelé temporellement avant accès aux données de test)
       └───────────┘
```

#### Définitions des Catégories
1. **`OBSERVED`** : Donnée textuelle ou épigraphique brute issue directement du support archéologique ou d'une collation moderne publiée. 
   - *Règle absolue :* Ne peut jamais être mutée, normalisée en place, corrigée silencieusement ou complétée.
2. **`DERIVED`** : Donnée résultant d'une projection purement déterministe appliquée à une donnée `OBSERVED` (ex. conversion en base 10 d'une chaîne sexagésimale explicite).
   - *Règle :* Doit obligatoirement conserver le pointeur d'audit vers l'identifiant source (`source_ids`) et la fonction appliquée.
3. **`ASSUMED`** : Paramètre ou postulat injecté dans l'expérience (ex. supposer que la colonne 1 représente l'aire et la colonne 2 le côté).
   - *Règle :* Doit être enregistré dans `docs/assumptions_registry.md` avec son coût épistémique.
4. **`INFERRED`** : Structure, DAG, formule ou valeur d'état latent reconstruite par le moteur probabiliste ou symbolique.
   - *Règle :* Doit obligatoirement être accompagnée de ses métriques (posterior, MDL, sensibilité).
5. **`HYPOTHESIZED`** : Modèle ou procédure proposé dans la littérature assyriologique/historique pour expliquer le corpus.
   - *Règle :* Ne doit jamais être injecté dans `src/synthesis/` comme primitive ou biais non déclaré.
6. **`PREDICTED`** : Valeur générée par un modèle entraîné sur un split d'entraînement ($D_{\text{train}}$) et exportée avec un hash cryptographique et un horodatage avant consultation de $D_{\text{test}}$.

---

### 2. Règles de Transition et Interdictions Strictes

#### 2.1 Immutabilité de l'Observation
- Aucun module ne peut écraser un objet de type `OBSERVED`.
- Si une lecture est ambiguë, elle doit être représentée par une collection pondérée d'alternatives :
  $$\text{Observation}(\text{alternatives}=[(A, p_1), (B, p_2)])$$
- Le moteur ne doit jamais forcer arbitrairement une alternative sous prétexte de faciliter l'exécution d'un algorithme.

#### 2.2 Zéro Correction Silencieuse
- Une coquille manifeste de scribe, une omission ou une erreur de calcul constatée sur la tablette reste une donnée `OBSERVED` intacte.
- La correction ne peut exister que dans l'espace `INFERRED` via le canal d'erreur :
  $$D_{\text{observed}} = Y_{\text{protocol}} \oplus E_{\text{error}}$$

#### 2.3 Cloisonnement du Module Historique
- Le package `src/synthesis/` ne doit **jamais** importer `src/historical/`.
- Un test unitaire d'analyse statique de l'AST du code valide cette absence totale de dépendance à chaque build.

#### 2.4 Préservation des Modèles Concurrents
- Lorsque plusieurs programmes $P_1, P_2, \dots, P_k$ atteignent des scores observationnels ou postérieurs proches ($|\Delta \log P| \le \tau$), ils forment un faisceau de modèles équivalents.
- Il est strictement interdit d'élire un modèle unique en éliminant silencieusement ses rivaux.

#### 2.5 L'Échec est une Mesure Scientifique Nominale
- Si l'espace de recherche n'identifie aucun programme supérieur au modèle nul $M_0$, le système retourne `NULL_MODEL_PREFERRED`.
- Une non-convergence ou une absence de solution est une mesure scientifique et ne doit jamais être masquée sous un contournement ad-hoc.
