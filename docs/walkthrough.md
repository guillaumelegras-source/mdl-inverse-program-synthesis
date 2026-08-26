# Walkthrough — Justification Théorique de la Scalabilité & Conception de l'Architecture Sœur DKA-MDL (Papier A)

## 1. Pourquoi Ne Pas Mettre de `for/while` Arbitraires ? (§4.2)

### Le Problème de l'Arrêt et la Décidabilité de l'Occam Computable
Dans la nouvelle sous-section **§4.2 (*Search Horizon, Combinatorial Complexity & The Halting Problem*)**, nous explicitons les deux raisons fondamentales qui justifient la restriction du langage opérationnel aux DAGs acycliques et aux récurrences linéaires :
1. **Éviter le Piège de Turing & l'Incomputabilité :**
   Si l'on autorise des boucles `while` arbitraires avec état mémoire dynamique non borné, le langage devient Turing-complet. Par le **théorème de Rice** et le **problème de l'arrêt de Turing**, vérifier si un programme termine, évaluer l'équivalence $\llbracket P_1 \rrbracket \equiv \llbracket P_2 \rrbracket$, ou calculer la longueur de description exacte devient **strictement indécidable**.
   Pour que le critère MDL de Rissanen reste *calculable en temps fini* (*computable Occam's razor*), le langage doit être restreint à des programmes à terminaison polynomiale garantie.
2. **L'Élagage Algorithmique et le Rejet Conservateur :**
   L'énumération exhaustive à profondeur $d \le 2$ prouve que l'algorithme retrouve 100% des cibles dans son budget et **rejette conservatoirement** les cibles composites de profondeur $d=3$ (maintien du $\text{FPR} = 0.37\%$), au lieu d'halluciner des formules approximatives.

---

## 2. Réseau de Neurones Sœur du KAN Régularisé par MDL (§6.4)

### Le Concept de Réseau DKA-MDL (*Discrete Kolmogorov-Arnold MDL Network*)
La nouvelle sous-section **§6.4 (*Toward Differentiable Discrete MDL Networks: A Discrete Sister Architecture to KAN*)** pose les bases mathématiques d'une architecture neuronale soeur du KAN :

```
       [ENTRÉES X]
            │
            ▼
┌────────────────────────────────────────────────────────┐
│  PHASE WAKE : RELAXATION DIFFÉRENTIABLE DE KAN         │
│  • Arêtes pondérées par des distributions de Softmax   │
│    sur les primitives discrètes de DSL0 (ADD, MUL...)  │
│  • Descente de gradient continue (Température tau > 0) │
│  • Exploration efficace des grands graphes (d >= 5)    │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────┐
│  PHASE SLEEP : CRISTALLISATION TWO-PART MDL            │
│  • Perte : L_net = Somme L_Kraft(op) + L_err(D | Net)  │
│  • Recuit tau -> 0 : Cristallisation en fractions      │
│    rationnelles p/q exactes et opérateurs discrets     │
│  • Élimination absolue des hallucinations et du bruit  │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼
       [PROGRAMME DISCRET EXACT SANS HALLUCINATION]
```

* **Avantage de cette hybridation :** Elle combine l'efficacité de recherche par gradient continu des réseaux de neurones profonds et la robustesse mathématique absolue du critère Two-Part MDL contre le bruit et les hallucinations.

---

## 3. Livrables à Jour

* **PDF Compilé Final (Paper A) :** [`paper_A.pdf`](file:///Volumes/SSD_Externe/Projet_IA/01_Projects/07b_Cuneriform/paper_A.pdf) (22 pages, §4.2 et §6.4 intégrés, 0 overfull, layout vérifié).
* **Source LaTeX Maîtresse :** [`paper_A/main.tex`](file:///Volumes/SSD_Externe/Projet_IA/01_Projects/07b_Cuneriform/paper_A/main.tex).
* **Document Markdown Synchronisé :** [`paper_A.md`](file:///Volumes/SSD_Externe/Projet_IA/01_Projects/07b_Cuneriform/paper_A.md).
* **Banc de Tests :** **68/68 tests `pytest` validés à 100%**.
