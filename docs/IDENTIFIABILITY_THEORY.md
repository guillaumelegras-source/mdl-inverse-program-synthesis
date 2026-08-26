# Théorie de l'Identifiabilité des Protocoles Computationnels Anciens
**Document :** docs/IDENTIFIABILITY_THEORY.md  
**Auteur :** Laboratoire d'Inférence Épistémique & Red Team Scientifique  
**Date :** 2026-08-20  

---

## 1. Cadre Mathématique et Définitions Formelles

Soit une tablette d'argile mésopotamienne contenant des données tabulaires observées. Nous formalisons l'ensemble des objets mathématiques du problème inverse :

1. **Données Observées ($D$)** :  
   $$D = \{ (x_i, y_i) \}_{i=1}^N \in \mathcal{X}^N \times \mathcal{Y}^N$$
   où $\mathcal{X}$ et $\mathcal{Y}$ sont les domaines de valeurs extraits via une projection de représentation $R(D_{\text{raw}})$.

2. **Protocole Procédural ($P$)** :  
   Un protocole $P = (s_1, s_2, \dots, s_k) \in \mathcal{P}$ est un graphe orienté acyclique (DAG) ou un AST d'instructions atomiques décrivant la suite chronologique et syntaxique exacte des calculs effectués par le scribe.

3. **États Latents Intermédiaires ($Z$)** :  
   $$Z = (z_1, z_2, \dots, z_{k-1}) \in \mathcal{Z}$$
   La séquence des résultats numériques intermédiaires produits par chaque étape $s_j$ du protocole $P$ avant d'obtenir la sortie $y$.

4. **Canal d'Erreur Documentaire ($E$)** :  
   $$P(D \mid P, Z, E) = \prod_{i=1}^N P(y_i \mid P(x_i), E_i)$$
   Un modèle stochastique caractérisant les omissions, effacements d'argile, confusions de signes cunéiformes et erreurs de retenue sexagésimale.

5. **Classe d'Équivalence Fonctionnelle ($\mathcal{F}$)** :  
   $$\mathcal{F}(P) = \{ P' \in \mathcal{P} \mid \forall x \in \mathcal{X}, \; P'(x) = P(x) \}$$
   L'ensemble des programmes distincts syntaxiquement qui calculent rigoureusement la même fonction mathématique.

6. **Classe d'Équivalence Historique ($\mathcal{H}$)** :  
   $$\mathcal{H}(P) = \{ P' \in \mathcal{P} \mid \text{Context}(P') \equiv_{\text{hist}} \text{Context}(P) \}$$
   L'ensemble des protocoles qui partagent non seulement la même fonction, mais également des opérations mentalement et métrologiquement plausibles dans le contexte scribal d'une époque donnée.

---

## 2. Taxonomie des Niveaux d'Identifiabilité

Soit $P(P \mid D)$ la distribution de probabilité a posteriori sur l'espace des protocoles :

```text
Identifiabilité Forte (P)   ──>  P(P | D) -> delta_{P*}       (Unique AST identifié)
          │
          ▼
Identifiabilité Fonctionnelle (F) ──> P(F | D) -> delta_{F*} (Fonction identifiée, syntaxe ambiguë)
          │
          ▼
Identifiabilité Structurelle (Phi) ──> P(Phi | D) -> delta_{Phi*} (Invariants identifiés, fonction sous-déterminée)
          │
          ▼
Non-Identifiabilité Totale (0) ──> H(Phi | D) ~ H(Phi)       (Données incapables d'informer la structure)
```

### 2.1 Identifiabilité Forte (Protocole Procédural Unique)
**Définition :** Le protocole syntaxique exact $P^*$ est identifié de manière univoque sans ambiguïté procédurale.  
**Condition Mathématique :**
$$\lim_{N \to \infty} P(P^* \mid D) = 1 \quad \iff \quad \forall P \neq P^*, \; \mathcal{D}_{\text{KL}}(P(D \mid P^*) \parallel P(D \mid P)) > 0 \quad \text{et} \quad L(P^*) < L(P)$$
*Théorème d'indiscernabilité :* Si deux protocoles $P_1, P_2 \in \mathcal{F}$ coïncident sur tout le domaine $\mathcal{X}$ et ont des états latents $Z_1, Z_2$ non préservés sur la tablette, l'identifiabilité forte est **strictement impossible** à partir de $D$ seul.

### 2.2 Identifiabilité Faible / Fonctionnelle
**Définition :** La fonction mathématique sous-jacente $f^* \in \mathcal{F}$ est identifiée, mais la suite exacte des opérations élémentaires reste sous-déterminée.  
**Condition Mathématique :**
$$P(\mathcal{F}^* \mid D) = \sum_{P \in \mathcal{F}^*} P(P \mid D) \ge 1 - \epsilon$$

### 2.3 Identifiabilité Structurelle (Invariants Mathématiques $\Phi$)
**Définition :** Les propriétés algébriques invariantes $\Phi(P)$ (ex: homogénéité de degré $k$, commutativité, symétrie, lois de conservation) sont certaines, même si la fonction exacte n'est connue que sur un sous-espace.  
**Condition Mathématique :**
$$H(\Phi(P) \mid D) = - \sum_{\phi} P(\Phi = \phi \mid D) \log_2 P(\Phi = \phi \mid D) \le \eta \ll H_{\text{prior}}(\Phi)$$

### 2.4 Non-Identifiabilité
**Définition :** L'incertitude a posteriori sur les propriétés computationnelles est identique à l'incertitude a priori. Les données numériques n'apportent aucun gain d'information mutuelle $I(\Phi; D) \approx 0$.

---

## 3. Réponse Théorique Fondamentale

> **Théorème de Sous-Détermination Documentaire :**  
> Les tablettes cunéiformes ne contenant que les entrées $X$ et les résultats finaux $Y$ (sans consignation des calculs intermédiaires $Z$), **l'identifiabilité forte est mathématiquement indécidable**.  
> Le système d'inférence peut au mieux atteindre **l'Identifiabilité Fonctionnelle ou Structurelle**, prouvant formellement que l'attribution d'un protocole algorithmique unique relève d'une convention de représentation ou d'un prior historique externe, et non d'une déduction purement observationnelle.
