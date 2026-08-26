# Spécification Scientifique Formelle
## Laboratoire Expérimental d'Inférence de Protocoles Computationnels Cunéiformes

### 1. Positionnement Épistémologique

Ce système n'a pas pour objectif de prouver une hypothèse historique particulière sur les mathématiques mésopotamiennes (par exemple l'interprétation trigonométrique, génératrice de triplets ou algorithmique réciproque de Plimpton 322).

Son but exclusif est de fournir un **laboratoire expérimental formel** permettant de :
1. Mesurer ce qui peut être mathématiquement et computationnellement inféré à partir d'observations matérielles et textuelles lacunaires.
2. Quantifier rigoureusement l'impact des choix d'encodage, des espaces de primitives (DSL), des priors probabilistes, des modèles d'erreurs de scribes et des métriques d'évaluation.
3. Établir les limites d'identifiabilité des structures génératrices et maintenir l'ensemble des familles de modèles observationalement équivalents sans élimination arbitraire.
4. Échouer proprement ou conclure à la suprématie du modèle nul non computationnel $M_0$ lorsque les données ne justifient pas l'inférence d'un algorithme structuré.

---

### 2. Définitions Formelles Fondamentales

#### 2.1 Observation ($O$)
Une unité élémentaire d'information extraite d'un support archéologique :
$$O = \langle \text{id}, \text{line}, \text{pos}, \mathcal{A}, \text{lacuna}, \text{correction}, \text{metadata} \rangle$$
où :
- $\mathcal{A} = \{ (r_i, p_i) \}_{i=1}^k$ est l'ensemble fini des lectures ou interprétations possibles ($r_i$) pondérées par des degrés de confiance ou probabilités épigraphiques ($p_i$, avec $\sum p_i = 1$).
- $\text{lacuna} \in \{\text{NONE}, \text{PARTIAL}, \text{TOTAL}\}$ indique l'état de conservation physique du support.
- $\text{correction}$ indique toute trace d'effacement, de surcharge ou de correction de scribe observée sur l'argile.

#### 2.2 Artefact ($A$)
Un document ou tablette physique composé d'un ensemble structuré d'observations :
$$A = \langle \text{id}, \text{provenance}, \text{dating}, \text{genre}, \{ O_j \}_{j=1}^N \rangle$$

#### 2.3 Représentation ($R$)
Une transformation déterministe et explicitement versionnée projetant l'espace des observations $\mathcal{O}$ vers un espace de travail formel $\mathcal{D}_R$ :
$$R_k : \mathcal{O} \to \mathcal{D}_{R_k}$$
Exemples de représentations :
- $R_1$ : Représentation symbolique brute (transcription morphologique / signes cunéiformes).
- $R_2$ : Représentation numérique entière / sexagésimale flottante.
- $R_3$ : Représentation positionnelle normalisée (base 60 absolue ou relative).
- $R_4$ : Représentation typée (quantités métrologiques, dimensions géométriques, ratios sans unité).

**Propriété fondamentale :** $R_k(D) \neq D$. La représentation est une transformation documentée et ne modifie jamais les données sources $D$.

#### 2.4 Protocole / Programme ($P$)
Un graphe acyclique dirigé (DAG) d'opérations formelles $P \in \mathcal{L}$ exécuté dans un langage spécifique $\mathcal{L}$ (DSL) :
$$P : X \xrightarrow{Z} Y$$
où $X$ représente les paramètres d'entrée ou générateurs initiaux, $Z = (z_1, z_2, \dots, z_m)$ représente les états intermédiaires latents (non gravés sur la tablette finale), et $Y$ représente les sorties générées.

#### 2.5 État Latent ($Z$)
Un ensemble de valeurs ou structures intermédiaires calculées au cours du protocole mais non directement inscrites sur la surface observée finale de la tablette :
$$Z = \{ z_t = f_t(X, z_{<t}) \}_{t=1}^m$$

#### 2.6 Canal d'Erreur ($E$) et Modèle d'Erreur ($P(E \mid C)$)
Un opérateur stochastique indépendant modélisant les divergences entre la sortie théorique d'un protocole $Y$ et les observations $D$ :
$$D = Y \oplus E$$
Le modèle d'erreur quantifie $P(E \mid C)$ où $C$ est le contexte scribal (omission, duplication, transposition de signe, erreur de table de réciproques, erreur de retenue sexagésimale, approximation).

#### 2.7 Modèle ($M$) et Famille de Modèles ($\mathcal{F}$)
Un modèle complet est le quadruplet :
$$M = \langle P, \mathcal{L}, P(E), \pi \rangle$$
Une famille de modèles $\mathcal{F} = \{ M_1, \dots, M_k \}$ regroupe des modèles partageant des invariants structurels (par exemple même squelette algorithmique mais paramétrisations ou décompositions distinctes).

#### 2.8 Modèle Nul ($M_0$)
Le modèle nul de référence représentant l'hypothèse qu'aucune procédure computationnelle générative ne sous-tend les données au-delà des régularités statistiques marginales, spatiales ou tabulaires :
$$M_0 : D \sim \text{StatModel}(\theta_{\text{null}})$$

#### 2.9 Équivalences Formelles
- **Équivalence Syntactique ($P_1 \equiv_{\text{syn}} P_2$)** : Identité stricte des arbres syntaxiques (AST) après renommage canonique des registres.
- **Équivalence Observationnelle ($P_1 \equiv_{\text{obs}} P_2$)** : $\forall x \in \mathcal{D}_{\text{obs}}, \quad P_1(x) = P_2(x)$. Les programmes coïncident sur les entrées observées, même s'ils divergent ailleurs.
- **Équivalence Fonctionnelle ($P_1 \equiv_{\text{fn}} P_2$)** : $\forall x \in \mathcal{D}_{\text{total}}, \quad P_1(x) = P_2(x)$. Les programmes calculent rigoureusement la même fonction mathématique.
- **Équivalence Structurelle ($P_1 \equiv_{\text{struct}} P_2$)** : Isomorphisme des graphes de dépendance causale (DAG) indépendamment du choix des primitives atomiques.

#### 2.10 Identifiabilité ($\mathcal{I}$)
Une propriété computationnelle $\Phi(P)$ est dite :
- **Identifiable** si pour tous les modèles $M_i, M_j$ ayant une probabilité a posteriori significative ($P(M_i \mid D) > \epsilon$), $\Phi(P_i) = \Phi(P_j)$.
- **Ambiguë** si $\Phi$ prend un nombre fini de valeurs distinctes parmi les modèles compétitifs.
- **Non-identifiable** si l'entropie a posteriori $H(\Phi(P) \mid D) \approx H(\Phi(P))$.

#### 2.11 Prédiction ($Pred$) et Falsification
Une prédiction est un ensemble de valeurs et de propriétés structurelles attendues sur un sous-ensemble de données non observées ou une tablette masquée $D_{\text{test}}$ :
$$Pred(M, D_{\text{test}}) = \langle \hat{Y}, \text{Confidence}, \text{FrozenTimestamp} \rangle$$
Une prédiction gelée avant test est déclarée `CONFIRMED`, `PARTIALLY_CONFIRMED`, `FALSIFIED` ou `UNDETERMINED`.

#### 2.12 Découverte Scientifique Robuste ($	ext{Discovery}$)
Une découverte structurelle n'est validée que si l'ensemble des critères d'invariance, de supériorité face à $M_0$ et de robustesse est formellement vérifié.
