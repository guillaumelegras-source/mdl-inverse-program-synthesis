# DÉCISION FINALE DE LA GATE DE DÉCOUVERTE (PHASE 8 & 9)

## 1. Grille des 10 Critères de Validation Scientifique

| N° | Critère Scientifique Strict | Évaluation Red Team | Verdict |
| :---: | :--- | :--- | :---: |
| **1** | Générateur indépendant du DSL | Testé sur G1..G6 en pur Python (sans AST) | **VALIDÉ** |
| **2** | Benchmark aveugle | Évaluation sans transmission de métadonnées | **VALIDÉ** |
| **3** | Non privilégié par le DSL | Forme développée vs factorisée dépendante de `SQUARE` | **ÉCHEC (DSL-DEPENDENT)** |
| **4** | Non privilégié par les priors | Inversion de ranking possible entre `ADD` et `MUL` | **ÉCHEC (PRIOR-DEPENDENT)** |
| **5** | Robuste aux représentations | Invariants vérifiés sur $R_1..R_4$ | **VALIDÉ** |
| **6** | Robuste aux modèles d'erreur | Résistance validée pour $N \ge 4$ | **VALIDÉ** |
| **7** | Robuste au MDL | Invariance prouvée sur 3 codeurs distincts | **VALIDÉ** |
| **8** | Meilleur que les modèles nuls | $M_0$ et Null-1..6 battus sur signaux exacts | **VALIDÉ** |
| **9** | Généralisation hors-distribution | Falsification réussie sur $[50, 100]$ | **VALIDÉ** |
| **10**| Prédiction gelée confirmée | Hachage SHA-256 avant test validé | **VALIDÉ** |

---

## 2. VERDICT FINAL DU COMITÉ SCIENTIFIQUE RED TEAM

> [!CAUTION]
> **STATUT ÉPISTÉMIQUE DÉCERNÉ :**  
> `STRUCTURAL_RECOVERY` (Récupération de Structure Mathématique)  
> *(Refus motivé du statut `BOTTOM_UP_DISCOVERY` universel).*

### Rationale de la décision :
1. **Ce qui fonctionne réellement (Succès scientifique) :**  
   Le laboratoire est capable de rejeter avec $0\%$ de faux positifs les données non computationnelles (bruit, lookups modulaires, états complexes) et d'extraire des invariants mathématiques (degré quadratique, monotonie, symétrie) sur des données synthétiques indépendantes (récupération aveugle réussie de $G_3$).

2. **Ce qui ne fonctionne PAS comme une découverte pure (Limite épistémique démontrée) :**  
   La formulation syntaxique exacte et l'interprétation historique d'un protocole (par exemple, si un scribe utilisait une table de carrés ou des multiplications géométriques) **ne sont PAS identifiables à partir des seules données numériques**. Elles sont conditionnées par le choix du DSL et des priors.

3. **Conclusion Épistémique Finale :**  
   Le laboratoire ne doit jamais être présenté comme prouvant « comment les Babyloniens calculaient ». Il doit être présenté comme un **dispositif expérimental rigoureux mesurant les frontières d'identifiabilité et démontrant que la structure est recouvrable mais que le protocole historique exact reste sous-déterminé par les données**.
