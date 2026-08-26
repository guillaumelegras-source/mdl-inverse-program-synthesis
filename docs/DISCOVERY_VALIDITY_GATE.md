# RAPPORT D'AUDIT RED TEAM — DISCOVERY VALIDITY GATE
**Document :** DISCOVERY_VALIDITY_GATE.md  
**Rôle :** Scientific Red Team & Contre-Expertise Épistémique  
**Date :** 2026-08-20  
**Statut :** VERROU ÉPISTÉMIQUE STRICT  

---

## Question 1 : Les 50 tests sont-ils des tests logiciels ou des tests scientifiques ?

**Réponse : 82% logiciels, 18% méthodologiques, 0% validation scientifique empirique externe.**

* **Tests de non-régression logicielle (41/50) :** Vérifient l'immutabilité Pydantic, la sérialisation des manifests, l'absence d'exceptions, le chaînage d'objets et la non-importation statique de modules.
* **Tests de cohérence méthodologique interne (9/50) :** Vérifient que les formules mathématiques codées (somme des posteriors = 1.0, calcul de complexité MDL) s'exécutent sans bug.
* **Ce qu'aucun test ne démontre :** Aucun des 50 tests ne prouve que le système peut extraire un protocole inconnu à partir de données réelles bruitées sans que ce protocole n'ait été mathématiquement injecté dans le test.

---

## Question 2 : Les benchmarks sont-ils indépendants du DSL de découverte ?

**Réponse : NON.**

* La suite historique $S_1..S_9$ a été conçue en utilisant les fonctions algébriques directes ($x^2 - y^2$, $x \cdot y$, $x / y$).
* Bien que $DSL_0$ ait été expurgé de la primitive atomique `SQUARE`, la fonction de test $S_1$ calcule exactement une combinaison booléenne/rationnelle de degré 2 qui est le point d'atterrissage exact de l'énumérateur de profondeur 3 (`SUB(MUL(x0, x0), MUL(x1, x1))`).
* Le benchmark et le moteur partagent le même espace d'hypothèses arithmétiques commutatives sur $\mathbb{Q}$.

---

## Question 3 : Le générateur synthétique utilise-t-il le même langage que le moteur ?

**Réponse : DANS LES BENCHMARKS S1..S9, OUI. DANS LE MODULE BLIND EXPERIMENTAL, PARTIELLEMENT.**

* Dans `src/synthetic/benchmark_suite.py`, les générateurs utilisent des expressions polynomiales Python directes correspondant trait pour trait aux opérateurs de l'AST.
* Dans `src/synthetic/independent_generators.py` (récemment introduit), des générateurs à états discrets et modulaires ont été écrits, mais ils n'ont pas encore été soumis à l'épreuve du feu d'une confrontation systématique avec mesure de taux de faux positifs/négatifs.

---

## Question 4 : Les priors peuvent-ils sélectionner artificiellement une famille de modèles ?

**Réponse : OUI, MASSIVEMENT.**

* La fonction de log-prior est linéaire en la profondeur et les poids de primitives :
  $$\log P(M) = -\lambda \cdot \text{depth}(M) - \sum w_i$$
* Un prior attribuant un malus $w_{\text{MUL}} = 1.5$ et un bonus $w_{\text{ADD}} = -0.5$ fait basculer le ranking en faveur de $x + x$ contre $2 \cdot x$.
* Si un opérateur historique ($x^2$, $1/x$) reçoit un bonus a priori, l'inférence sélectionne ce modèle non pas parce que les données le requièrent, mais parce que le prior compense un mauvais ajustement.

---

## Question 5 : Le modèle d'erreur peut-il sauver un mauvais protocole ?

**Réponse : OUI, C'EST LE RISQUE DE SUR-COMPENSATION (ERROR ABSORPTION).**

* Dans le modèle $P(E \mid C)$, chaque divergence entre la prédiction et l'observation est absorbée par une probabilité d'erreur $P(\text{sub})$ ou $P(\text{shift}_{60})$.
* Pour $N$ petit ($N \le 6$), un faux protocole $P_{\text{faux}}$ prédisant 5 valeurs correctes sur 6 grâce à un décalage sexagésimal obtient une log-vraisemblance de $-7.8$ bits, ce qui lui permet de battre un protocole exact plus complexe.
* Le modèle d'erreur agit comme un réservoir de degrés de liberté non contraints.

---

## Question 6 : Le MDL dépend-il du choix du codage ?

**Réponse : OUI, LE MDL N'EST JAMAIS ABSOLU MAIS RELATIF À LA GRAMMAIRE DU COMPRESSEUR.**

* Dans `MDLEngine.encode_ast_bits`, le coût d'un nœud opérateur est fixé à $2.0 + 2.5 = 4.5$ bits, et une constante à $6.0$ bits.
* Si l'on adopte un codage universel de Huffman basé sur les fréquences d'opérateurs ou un codage uniforme de longueur fixe, les longueurs de code $L(M)$ changent du tout au tout, inversant l'ordre de préférence entre deux modèles compétiteurs proches.
* L'affirmation d'un "MDL indépendant" est une approximation : il s'agit d'un codage préfixe arbitraire parmi une infinité de codages possibles.

---

## Question 7 : La topologie des colonnes est-elle réellement inférée ou seulement optimisée ?

**Réponse : ELLE EST OPTIMISÉE PAR SCAN ÉNUMÉRATIF, PAS INFÉRÉE CAUSALEMENT.**

* Le module `UnsupervisedTopologySynthesizer` se contente d'itérer sur les $C$ colonnes, de fixer la colonne $c$ comme variable dépendante $Y$ et les $C-1$ autres comme $X$, puis de chercher le programme ayant le plus bas MDL.
* Sur une relation linéaire exacte ($X_0 = X_1 + X_2$), les trois topologies ($X_0 = X_1 + X_2$, $X_1 = X_0 - X_2$, $X_2 = X_0 - X_1$) ont **rigoureusement le même score MDL (3.68 bits)**.
* Le système ne peut donc pas déterminer la flèche causale réelle ($X_1, X_2 \to X_0$ vs $X_0, X_2 \to X_1$) sans introduire une hypothèse supplémentaire non mathématique.

---

## VERDICT DE LA GATE DE DÉCOUVERTE (PHASE 1)

L'état actuel du laboratoire démontre une **excellente rigueur logicielle**, mais **zéro preuve empirique de découverte bottom-up**.

Toute conclusion historique ou scientifique affirmant que le système a "découvert" les mathématiques babyloniennes est **méthodologiquement invalide à ce stade**.

Le passage aux Phases 2 à 9 est impératif pour éprouver le laboratoire contre sa propre falsification.
