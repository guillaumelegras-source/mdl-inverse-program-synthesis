# Mises à jour proposées pour Paper A — à valider avant application

**Statut:** Option **C appliquée** le 26 août 2026. `paper/main.tex` est v1.2.0. Run B archivé dans `results/paper_a_option_b/`. Ne plus relancer `scripts/build_definitive_paper_A.py`.  
**Source des chiffres:** `results/paper_a/study_summary.json` (replay du 26 août 2026, 26.3 s, seeds figés `seed_base=10000`).  
**Commande:** `python experiments/run_paper_a_study.py --max-n 5000`

Protocole rejoué: DSL_0 = {ADD, SUB, MUL, DIV, COPY}, constantes {1, 2}, profondeur **d ≤ 2**, 6 lignes train, bruit discret **ε = 0.05** (drift / carry / slip, base 10), MDL two-part + **Δ = 3.0 bits** vs M0, classes positives = cohorte « recoverable » 40 % du paper.

---

## 1. Décision demandée

Trois options; je recommande **B**.

| Option | Contenu | Effet |
| :--- | :--- | :--- |
| **A. Cosmétique** | Remplacer uniquement les tableaux/figures par les vrais comptages, garder la taxonomie et le récit « 98 % ». | **À refuser.** Les 98 % ne sont pas dans cette expérience. |
| **B. Alignement honnête (recommandé)** | Garder le fil rouge (limites d’identifiabilité, refus conservateur, canaux discrets). Corriger équations, labels de cohortes, métriques, baselines, claims Kraft / invariance / GMM. | Paper plus faible en apparence, beaucoup plus solide. |
| **C. Relabel + rerun** | Recaler F19 (bruit d’échelle sur une addition) et F16 (seuil ≈ identité) hors de la classe négative, puis relancer. | FPR chuterait fortement; à faire seulement si tu acceptes de changer la taxonomie *avant* le gel. |

Option **B appliquée**. Le texte n’est **pas gelé** tant que tu n’as pas relu `paper/main.tex`. Pas de dépôt arXiv / GitHub tant que tu n’as pas validé.

---

## 2. Résultats réels (à mettre dans le paper si B)

### 2.1 MDL proposé, N-sweep (préfixes stratifiés d’un même tirage N=5000)

Les CIs sont des **Wilson 95 %** calculés sur des **entiers**. N=50 n’est plus interpolé.

| N | TP | FP | TN | FN | PPV | Rec | FPR |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 8 | 6 | 24 | 12 | 57.1 % [32.6, 78.6] | 40.0 % [21.9, 61.3] | 20.0 % [9.5, 37.3] |
| 100 | 17 | 12 | 48 | 23 | 58.6 % [40.7, 74.5] | 42.5 % [28.5, 57.8] | 20.0 % [11.8, 31.8] |
| 250 | 41 | 29 | 121 | 59 | 58.6 % [46.9, 69.4] | 41.0 % [31.9, 50.8] | 19.3 % [13.8, 26.4] |
| **500** | **81** | **58** | **242** | **119** | **58.3 % [50.0, 66.1]** | **40.5 % [33.9, 47.4]** | **19.3 % [15.3, 24.2]** |
| 1000 | 161 | 116 | 484 | 239 | 58.1 % [52.2, 63.8] | 40.3 % [35.6, 45.1] | 19.3 % [16.4, 22.7] |
| 2500 | 396 | 297 | 1203 | 604 | 57.1 % [53.4, 60.8] | 39.6 % [36.6, 42.7] | 19.8 % [17.9, 21.9] |
| **5000** | **788** | **576** | **2424** | **1212** | **57.8 % [55.1, 60.4]** | **39.4 % [37.3, 41.6]** | **19.2 % [17.8, 20.7]** |

AUROC global N=5000: **0.578**. Accuracy: **64.2 %**. F1: **0.47**.

Z-test précision N=500 vs N=5000: **Z = 0.11, p = 0.91**. À formuler: *on ne détecte pas de différence*; **pas** « cela prouve l’invariance ».

### 2.2 Baselines réellement exécutées (même énumération d=2, N=5000)

| Architecture | PPV | Rec | FPR |
| :--- | ---: | ---: | ---: |
| Beam L1 sans MDL (accepte si L1 < L1 de la moyenne) | 49.3 % | 78.0 % | 53.5 % |
| Égalité exacte, sans canaux d’erreur | 92.9 % | 21.6 % | 1.1 % |
| Two-Part MDL (Δ=3 bits) | 57.8 % | 39.4 % | 19.2 % |

Le contrast paper (beam 41 % / exact 4 % / MDL 98 %) **n’est pas reproductible**. Le contrast *qualitatif* tient: le beam sur-apprend, l’égalité exacte est cassée par un seul slip, le MDL tolère le bruit sur les programmes **expressibles**.

### 2.3 Lecture par famille (N=5000) — c’est le vrai résultat scientifique

**Récupérés à d=2 (rappel ~100 % même avec ε=0.05):**

- F03 Fibonacci teacher-forced `y = x0+x1`: 182/182
- F04 Lucas teacher-forced (même opérateur ADD): 182/182
- F11 `y = 2 x0`: 182/182
- F05 `y = 2 y_{k-1}+1`: 169/182 — souvent via `MUL(x,2)` + slip +1 (le canal d’erreur **absorbe** le biais affine)

**Non récupérés (hors grammaire / trop profonds), donc FN attendus:**

- F02 cross-ratio 4 variables: 0/182
- F06 `x0²−x1²`: 0/182
- F07 triangulaire: 0/182
- F08 Héron (√ hors DSL_0): 1/182
- F12 `(x0/x1)²`: 0/182
- F14 produit trilinéaire: 0/182
- F13 `x0 · 60^{-e}`: 72/181 (seulement les exposants encodables sans constante 60)

**Refus conservateur qui marche (FPR ≈ 0):**

- F20 bruit blanc: **0/500**
- F18 contradiction: **0/333**
- F09 accumulateur latent: **0/300**
- F10 moyenne glissante: **0/300**
- F01 moyenne harmonique: 2/300
- F17 carte chaotique: 5/334

**Faux positifs dominants (expliquent presque tout le FPR 19 %):**

- F19 « trap » d’échelle sur `x0+x1`: **333/333**. Le canal de drift est *fait* pour ça: ce n’est pas un piège, c’est une addition bruitée.
- F16 seuil `y = x0 · I(x0≥θ)`: **225/300**. Souvent proche de `COPY(x0)` quand peu de points sont sous le seuil.

576 FP ≈ 333 (F19) + 225 (F16) + 18 (reste). Sur le **vrai** bruit non structuré, FPR = 0.

Entropie postérieure: BIC1=15758 vs BIC2=13533 (ΔBIC≈2225, 2 composantes préférées) mais seulement 12 % des problèmes ont H<0.5 bit et 11 % H>3. La « transition de phase bimodale nette » du draft n’est **pas** observée. Histogramme réel: `paper/figures/fig7_entropy_histogram.png`.

---

## 3. Corrections de texte (si tu valides B)

### Titre / abstract
- Retirer « precision converges to 98.03 % », FPR 0.37 %, Z=0.0974 « proving invariance », ΔBIC=709.1 comme preuve de régimes.
- Remplacer par les chiffres §2.1 et: *bounded recall is a search-depth effect; white-noise FPR is 0; most remaining FPR is label-mismatch (F16, F19).*

### Table 1 DSL_0
- Enlever COMPARE du tableau opérationnel (le synthétiseur n’en a pas).
- Dire clairement que `C_init = {1,2}` (pas n’importe quel rationnel à l’énumération).

### Table 2 / appendix familles
Aligner les équations sur le générateur réel (`src/synthetic/generator_v2.py`):

| Famille | Mettre dans le paper | Ne plus écrire |
| :--- | :--- | :--- |
| F02 | `y=(x0−x1)/(x2−x3)`, K=4, d=3 |  |
| F03 | teacher-forced `(y_{k-2}, y_{k-1}) → y_k` | suite scalaire K=1 |
| F04 | idem Lucas (fonctionnellement ADD, comme F03) | distinct si on laisse K=1 |
| F05 | `y_k = 2 y_{k-1}+1` |  |
| F08 | triangles héroniens, √ hors DSL_0, FN attendu | « recoverable d≤2 » |
| F13 | `y = x0 · 60^{-e}`, e∈{−2..2} | mantissa générique toujours recoverable |
| F14 | `y=x0 x1 x2` |  |
| F19 | **reclasser** en « recoverable bruité » ou changer f(·) | trap d’entropie |
| F20 | entiers Uniform{100..999} | U(0,1) continue |

### § résultats
- Remplacer TP=546 / FP=11 par TP=788 / FP=576 (N=5000) ou le bloc N=500.
- Recall 27.3 % → **39.4 %** (définition actuelle de la classe positive).
- Dire que 27 % du draft précédent venait d’un générateur *différent* (ADD déguisé en Fibonacci, Héron = ab/2, etc.).
- Kraft: les coûts ADD=1.5, COPY=0.5, … sont des **conventions de codage compositionnel**, pas une preuve que ∑ 2^{−L} ≤ 1 sur tout `P`. Soit on prouve Kraft, soit on relâche le mot « strictly satisfying ».
- Elias: `log2(1+|p|)+log2(1+|q|)` n’est pas un code d’Elias; dire « universal integer-style cost ».
- Seuil: le code utilise bien **3.0 bits** (plus l’ancien 5 bits gaussien).
- Couper ou reléguer en *future work* la sous-section DKA-MDL et les « diagnostic tests » PySR/KAN (non rejoués).
- fig8 / fig9 (sensibilité DSL / prior): **non régénérées** dans ce run; les PNG actuels restent des dessins. Soit on les retire, soit on relance un protocole dédié.

### § sample complexity
N = nombre d’**instances**, 6 lignes chacune. Ce n’est pas la sample complexity au sens PAC. Renommer en *stability of cohort metrics vs number of tasks*.

### GitHub
L’URL `cuneiform-epistemic-lab/cuneiform-protocols` n’existe pas. La retirer jusqu’au repo dédié. `arxiv_package/` a été supprimé (obsolète, titre différent).

---

## 4. Ce qui a été corrigé dans le code (déjà fait)

- Générateur 20 familles = équations du paper, plus les ASTs DSL.
- Un seul L(P) = `complexity_bits()` (table des primitives).
- Canaux discrets Paper A dans `IndependentErrorModel` (β=10, 60 encore détecté pour les tests compagnons).
- Décision = ΔMDL > 3 bits, plus `exact_fit`.
- Baselines beam L1 et exact match sur la **même** énumération.
- Figures empiriques depuis JSON: `paper/figures/fig3,4,5,6,7,10` et `fig_baselines.png`.
- Scripts périmés marqués DEPRECATED (`experiments/benchmark_500.py`, `scripts/run_benchmark_5000.py`, `scripts/generate_perfect_figures.py`).

Non rejoué (volontairement): sensibilité DSL/prior, KAN/PySR, Paper B.

---

## 5. Si tu valides B, prochain patch LaTeX

Je modifierai uniquement:

1. Abstract + tableaux métriques + baselines  
2. Taxonomie F03/F04/F08/F13/F19  
3. Formulation Kraft / Z-test / GMM  
4. Suppression DKA-MDL du corps (→ perspectives)  
5. Chemins figures vers `paper/figures/`  
6. Retrait du lien GitHub fantôme  

Sans changer le fil rouge: *synthèse inverse bornée, états latents non observés, MDL two-part, refus du bruit blanc, non-récupération hors grammaire.*
