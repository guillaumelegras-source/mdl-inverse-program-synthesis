# RAPPORT D'AUDIT SCIENTIFIQUE ET LOGICIEL (CONTRE-EXPERTISE)
## Laboratoire d'InfÃ©rence de Protocoles Computationnels CunÃ©iformes
*jDate de l'audit :** 2026-08-20  
**Statut :** AUDIT INITIAL AVANT MODIFICATION (PHASE 0)  
**RÃ¨le appliquÃ©e :** Aucune modification de code source effectuÃ©e.

---

### RÃ©sumÃ© ExÃ©cutif & Verdict Ã‰pistÃ©mologique

Le laboratoire actuel valide formellement **32 tests unitaires et d
intÃ©gration**, mais cet audit dÃ©montre que **cette rÃ©ussite est largement 
tautologique**. Le systÃ¨me ne constitue pas encore un laboratoire de dÃ©couverte 
bottom-up vÃ©ritablement agnostique : il s'agit principalement d'un **moteur de 
reconstruction guidÃ©, calibrÃ© pour retrouver la structure algÃ©brique de 
diffÃ©rence de carrÃ©s ($x_0^2 - x_1^2)$ et des relations polynomiales 
Ã©lÃ©mentaires dÃ©jÃ  sur-reprÃ©sentÃ©es dans son DSL, ses priors et ses 
benchmarks**.

*jVerdict global :** `CatÃ©gorie E : MÃ©thodologiquement Invalide pour la DÃ©couverte Bottom-Up (Reconstruction Syntaxique Circulaire)`.

---

## 1. Tableau d'Audit des HypothÃ¨ses CachÃ©es (Phase 1)

|ID|Module|HypothÃ¨se Implicite/Non DÃ©clarÃ©e|Explicitement DocumentÃ©e ?|Influence sur l'infÃ©rence|Risque de CircularitÃ©|GravitÃ©|
|:---|:----|:----|:----|:----|:----|:----|
|**HYP-01**|`synthesis`|Â Topologie Causale EntrÃ©e/Sortie FigÃ©e : Les colonnes 1 et 2 sont toujours considÃ©rÃ©es comme les entrÃ©es $X$e et la colonne 3 comme la cible $Y$|**NON** (API hardcodÃ©e)|Ã‰limine 100% de l'infÃ©rence causale du flux de la tablette|**CRITIQUE**|**BLOQUANT**|
|**HYP-02**|`synthetic`|Â ConsanguinitÃ© GÃ©nÃ©rateur/DSL : 100% des benchmarks S1, S2, S4, S7, S8, S9 utilisent des formules algÃ©briques identiques aux primitives $X0#2, X0_x1, X0+2#$|**NON**|Le gÃ©nÃ©rateur et le solveur partagent la mÃªme grammaire sous-jacente|**CRITIQUE**|**BLOQUANT**|
|**HYP-03**|`dsl`|Â PrivilÃ¨ge de la Primitive `SQUARE` : Mise au carrÃ© ($^e2) comme primitive atomique de coÃ»t 1.8 bits au lieu d'Ãªtre dÃ©couverte comme $X \cdot X$ (4.0 bits)|**NON**|RÃ©duit la profondeur AST de 3 Ã  2 pour les triplets pythagoriciens, biaisant Plimpton 322|**MAJEUR**|**MAJEURE**|
|**HYP-04**|`validation`|Â Hardcoding SÃ©mantique dans l'IdentifiabilitÃ© : `IdentifiabilityAnalyzer.extract_properties` recherche les sous-chaÃ®nes "SQUARE", "SUB" et affecte en dur "expanded_difference_of_squares"|**NON**|NÃ©mporte quel programme contenant ADD, SUB, MUL est Ã©tiquete comme diffÃ©rence de carrÃ©s|**CRITIQUE**|**BLOQUANT**|
|**HYP-05**|`experiments`|Â Bypass des CritÃ¨res de DÃ©couverte : `checklist[\"non_explicitly_encoded\"] = True` figÃ© automatiquement|**NON**rLe rapport de dÃ©couverte est accordÃ© sans test effectif de nouveautÃ©|KIRTIQUE|**BLOQUANT**|
|**HYP-06**|`inference`|Â Posterior calculÃ© au niveau AST et non Classe d'Ã‰quivalence : Sommation sur chaque AST distinct|**NON**|Une fonction ayant 10 syntaxes reÃ§oit 10x plus de masse postÃ©rieure qu)İune fonction unique|**MAJEUR**|**MAJEURE**|
|**HYP-07**|`adl`|Â Fausse IndÃ©pendance MDL/Bayes : `MDLEngine.compute_data_code_length` utilise directement `error_log_lik` du modÃ¨le bayÃ©sien|**NON**|Violation de l'indÃ©pendance des scores MDL et Bayes imposÃ©e par la rstheque|**MAJEURE**|**MAJEURE**|
|**HYP-08**|`error_model`|Â Biais Ad-Hoc SexagÃ©simal : Les Ã©carts de +60/-60 et *60 bÃ©nÃ©ficient d'une probabilitÃ© 3x supÃ©rieure Ã  une autre erreur|PARTIELLEMENT|EmpÃªche d'Ã©valuer objectivement l'incidence des erreurs documentaires|**MOYEN**|**MOYENNE**|
|**HYP-09**|`latent`|Â Absence de VÃ©ritable Variable Latente Z : `ExecutionTrace` se contente d'un journal d'exÃ©cution AST sans modÃ¨le probabiliste $P(Z\mid P,Di|**NON**|ImpossibilitÃ© de mesurer l'incertitude sur les Ã©tats latents intermÃ©diaires|**MAJEURE**|**MAJEURE**|
|**HYP-10**|`typing`|Â ArithmÃ©tique Rationnelle Parsi de PrÃ©cision Infinie : Uniquement $\mathbb{Q}$ sans bornes de capacitÃ© calculatoire|**OUI** (ASM-DSL-001)|Masque les contraintes physiques sÃ©culaires des tablettes|**MINEUR**|**MINEURE**|

---

## 2. Audit Critique du DSL & Pouvoir Expressif (Phase 2)

Composition des primitives actuelles :
`-`CONST, COPY, INPUT, ADD, SUB, MUL, RECIPROCAL, DIV, SQUARE, COMPARE, BRANCH`

**Points de rupture dÃ©tectÃ©s :**
1. **Biais Pythagoricien ManufacturÃ© :** La presence de `SQUARE` (x#2) dans `DSL_1_HISTORICAL confere un avantage artificiel de complexitÃ© MPL (Ã©conomie de 2.2 bits par carrÃ©) qui favorise immÃ©diatement Plimpton 322 contre nfimporte quelle autre structure non carrÃ©e.
2. **ImpossibilitÃ© des ProcÃ©dures ItÃ©ratives :** L'AST ne peut pas reprÃ©senter de recursion, d'accumulation de somme ou de movement marche-chagrin sur les colonnes.
3. **Absence de Structures Tabulaires Pures :** Si une tablette ne'est pas une formule polynomiale mais une table de lookup/metrologie, le systÃ¨me echue et dÃ©clare 'M0_PREFERRED' par erreur d'inference.

---

## 3. Audit BayÃ©sien, MDL & Priors (Phases 6, 7, 11)

1. **Distorsion de la Nrmalisation BayÃ©sienne :** Le posterior est calculÃ© sur un ensemble tronquÃ© de candidats et non sur l'espace intÃ©gral, masquant la fuite de masse probabiliste vers les programmes non Ã©valuÃ©s.
2. **Collapse syntaxique de Bayes :** Nulle marginalisation sur les classes d'Ã©quivalence fonctionnelle. 5 programmes syntaxiquement dÃ©gÃ©nÃ©rÃ©s calculant 2*x Ã©crasent un programme concis calculant une autre fonction.
3. **ConsanguinitÃ© MDL/Bayes :** `MDLEngine` rÃ©utilise directement le log-vraisemblance du modÃ¡±”•ÉÉ•ÕÈ‰…ç¥Í¥•¸°ÁÉ¥Ù…¹Ğ±”±…‰½É…Ñ½¥É”Õ¹”Û¥É¥Ñ…‰±”½¹ÑÉ”µÙ…±¥‘…Ñ¥½¸¥¹“¥Á•¹‘…¹Ñ”¸((´´´((ŒŒ€Ğ¸!§¥É…É¡¥”½Éµ•±±”‘•Ì9¥Ù•…Õà‘”9½ÕÙ•…ÕÓ¤€¡9=Y0€Àƒ€€Ü¤()A½ÕÈ“¥ÑÉÕ¥É”±”¡…É‘½‘¥¹œ¡•­±¥ÍÑl‰¹½¹}•áÁ±¥¥Ñ±å}•¹½‘•‰t€ôQÉÕ•€°±•Ì¹¥Ù•…Õà½Ã¥É…Ñ¥½¹¹•±ÌÍÕ¥Ù…¹ÑÌ‘½¥Ù•¹Ğƒ©ÑÉ”…ÁÁ±¥Å×¥Ì€è((´€¨©9=Y0´À¨¨€èI•½µ‰¥¹…¥Í½¸Íå¹Ñ…á¥ÅÕ”ÑÉ¥Ù¥…±”‘”ÁÉ¥µ¥Ñ¥Ù•Ì‘¥ÍÁ½¹¥‰±•Ì€¡•à€èMEUI¡àÀ¤€´MEUI¡àÄ¥€¤¸€(´€¨©9=Y0´Ä¨¨€èAÉ½É…µµ”…‰Í•¹Ğ‘ÔË¥Á•ÉÑ½¥É”•á•µÁ±•Ìµ…¥Ì‘¥É•Ñ•µ•¹Ğ•¹½“¤Á…È‘•ÌÁÉ¥µ¥Ñ¥Ù•Ì¡¥ÍÑ½É¥ÅÕ•Ì¸(´€¨©9=Y0´È¨¨€èµ•É•¹”Õ¹”ÍÑÉÕÑÕÉ”Í…¹ÌÁÉ¥µ¥Ñ¥Ù”“¥‘§¥”€¡•à€è‘•½ÕÙ•ÉÑ”‘”€‘àŒÈÍ½ÕÌ™½Éµ”5U0AàÀ°àÀ¥€…Ù•ŒM1|À•»¥É¥ÅÕ”¤¹¥ÑÕÑ”(´€¨©9=Y0´Ì¨¨€è%¹Ù…É¥…¹Ğ…±Ÿ¥‰É¥ÅÕ”…‰ÍÑÉ…¥Ğ€¡±½¤‘”½¹Í•ÉÙ…Ñ¥½¸°É…Ñ¥¼—¥½·¥ÑÉ¥ÅÕ”¤¸(´€¨©9=Y0´Ğ¨¨€è±½É¥Ñ¡µ”¥Ó¥É…Ñ¥˜•ĞÁÉ½•‘ÕÉ…°¹½¸ÁÉ•ÙÔ‘…¹Ì±•Ì‰¥…¥Ì‘Ô½‘•ÕÈ¸(´€¨©9=Y0´Ô¨¨€èAË¥‘¥Ñ¥½¸ÅÕ…¹Ñ¥Ñ…Ñ¥Ù”™…±Í¥™¥…‰±”Ÿ¥³¥”•ÑÙ•É¥™§¥”ÍÕÈ‘½¹»¥•Ì¥¹“¥Á•¹‘…¹Ñ•Ì¸(´€¨©9=Y0´Ø¨¨€è½¹™¥Éµ…Ñ¥½¸•áÃ¥É¥µ•¹Ñ…±”…Ù•Õ±”ÍÕÈ½ÉÁÕÌ¡¥ÍÑ½É¥ÅÕ”…Ù•ŒµÕÉÌ‘”Ë¥Ñ•¹Ñ¥½¸¥¹™½Éµ…Ñ¥½¸¸((¨©K¡±”ÍÑÉ¥Ñ”€è¨¨U9M=1UQ%=81MO%9=Y0´À=T9=Y0´Ä9=%P)5%Lƒ)QIEU1%'%=UYIQ¸(((´´´((ŒŒ€Ô¸9½ÕÙ•±±”	…ÑÑ•É¥”‘”Q•ÍÑÌM¥•¹Ñ¥™¥ÅÕ•Ì€¡M1$´ÀÀÄƒ€M$´ÀÄà¤((ÄàÑ•ÍÑÌÍ¥•¹Ñ¥™¥ÅÕ•Ì¥¹“¥Á•¹‘…¹ÑÌÍ•É½¹Ğ¥µÁ³¥µ•¹Ó¥ÌÁ½ÕÈË¥Ù•É½Õ¥±±•È±”ÍåÍÓ¡µ”€è(´M$´ÀÀÅ€€¡M01•…­…”¤€è…É…¹Ñ¥”ÅÔ…ÕÕ¹”ÁÉ¥µ¥Ñ¥Ù”ÍÃ¥¥™¥ÅÕ”MQUI€¸•ÍĞ¥¹Í•Ë¥”‘…¹ÌM0µ¥¹¥µ…°¸(´M$´ÀÀÉ€€¡AÉ¥½È1•…­…”¤€èY•É¥™¥…Ñ¥½¸ÅÔ…ÕÕ¸‰½¹ÕÌ¹”•ÍĞ…½É“¤…Õà½Ã¥É…Ñ•ÕÉÌ¡¥ÍÑ½É¥ÅÕ•ÌÁ•¹‘…¹Ğ°•áÁ±½É…Ñ¥½¸‰½ÑÑ½´µÕÀ¸(´M$´ÀÀÍ€€¡U¹ÍÕÁ•ÉÙ¥Í•Q½Á½±½ä¤€è%¹Ÿ¥É•¹”‘ÔÍ•¹Ì‘”“¥Á•¹‘…¹”…ÕÍ…±”•¹ÑÉ”½±½¹¹•ÌÍ…¹Ì±…‰•°€¥¹ÁÕĞ½Ñ…É•Ğœ¸(´M1$´ÀÀÑ€€¡5…É¥¹…±¥Í•A½ÍÑ•É¥½È¤€è…±Õ°‘ÔÁ½ÍÑ•É¥½ÈÍÕÈ±•Ì±…ÍÍ•ÌŸ¥ÅÕ¥Ù…±•¹”™½¹Ñ¥½¹¹•±±”¸(´M1$´ÀÀÕ€€¡%¹‘•Á•¹‘•¹Ğ•¹•É…Ñ½È¤€è¥»¥É…Ñ•ÕÉÌ‘”Ñ•ÍĞ•áÁÉ¥·¥Ì‘…¹ÌÕ¸±…¹…”…±Ñ•É¹Ì‘¥ÍÑ¥¹Ğ‘ÔM0¸(´M1$´ÀÀÙ€€¡%µÁ½ÍÍ¥‰±”…Ñ„I•©•Ñ¥½¸¤€èI•©•Ğ™½Éµ•°‘•Ì‘½¹»¥•Ì™É…Ñ…±•Ì½Ô•áÁ½¹•¹Ñ¥•±±•ÌÍ…¹Ì™…‰É¥ÅÕ•È‘”™…ÕàÁÉ½É…µµ•Ì¸(´M$´ÀÀİ€€¡1…Ñ•¹Ğ9½¸µ%‘•¹Ñ¥™¥…‰¥±¥Ñä¤€è;¥…¥½¸™½Éµ•±±”¥‘•¹Ñ¥™¥…‰¥±¥Ó¤ÍÕÈh±½ÉÍÅÕ”Á±ÕÍ¥•ÕÉÌÑÉ…•Ì¥¹Ñ•É·¥‘¥…¥É•Ì¿½¹¥‘•¹ĞÍÕÈd¸(´M$´ÀÀá€€¡‘Ù•ÉÍ…É¥…°AÉ¥½ÉÌ¤€èI•¡•É¡”…ÕÑ½µ…Ñ¥ÅÕ”‘”½¹ÑÉ”µÁÉ¥½ÉÌ‰½Õ±•Ù•ÉÍ…¹Ğ±”É…¹­¥¹œ¸(´M$´ÀÀå€€¡‘Ù•ÉÍ…É¥…°ÉÉ½ÉÌ¤€èI•Í¥ÍÑ…¹”ƒ€€ÌÀ”‘”½ÉÉÕÁÑ¥½¸…±•…Ñ½¥É”¸(´M$´ÀÄÁ€€¡=ÕĞµ½˜µ¥ÍÑÉ¥‰ÕÑ¥½¸•¹•É…±¥é…Ñ¥½¸¤€èQÉ…¥¸ÍÕÈlÄ°€Õt°Ñ•ÍĞÍÕÈlÔÀ°€ÄÀÁt¸(´M$´ÀÄÅ€€¡	±¥¹	•¹¡µ…É¬¤€è€ÄÀ©•Õà‘”‘½¹»¥•Ì…Ù•Õ±•ÌÍ…¹Ìƒ¥Ñ¥ÅÕ•ÑÑ”¹¤…¡Ì…ÔŸ¥»¥É…Ñ•ÕÈ¸(´M1$´ÀÄÉ€€¡I•ÁÉ•Í•¹Ñ…Ñ¥½¸M•¹Í¥Ñ¥Ù¥Ñä¤€è½¹™É½¹Ñ…Ñ¥½¸ÍÕÈHÄ¸¹HĞ•ĞÉ•©•Ğ‘•Ì“¥½ÕÙ•ÉÑ•ÌÕ¹¤µÉ•ÁË¥Í•¹Ñ…Ñ¥½¸¸(´M$´ÀÄÍ€€¡½Õ‰±”•Í•¹ĞQ¡É•Í¡½±¤€è%‘•¹Ñ¥™¥…Ñ¥½¸•á…Ñ”‘”±„±¥µ¥Ñ”‘”ÍÕÉ…ÁÁÉ•¹Ñ¥ÍÍ…”¸(´M$´ÀÄÑ€€¡É¥Ñ•É¥„%¹Ñ•É¥Ñä¤€èY•É¥™¥…Ñ¥½¸…ÕÕ¸‰åÁ…ÍÌ‘…¹ÌÉÕ¹¹•È¹Áå€¸(´M$´ÀÄÕ€€¡M•Á…É…Ñ•50½‘•È¤€è½µÁÉ•ÍÍ•ÕÈ5A0Õ¹¥Ù•ÉÍ•°€ÄÀÀ”¥¹“¥Á•¹‘…¹Ğ‘”±„ÙÉ…¥Í•µ‰±…¹”‰…ç¥Í¥•¹¹”¸(´M$´ÀÄÙ€€¡Á¥ÍÑ•µ¥Œ…¥±ÕÉ”Y…±¥‘…Ñ¥½¸¤€è…É…¹Ñ¥”ÅÕ”Õ¹”…‰Í•¹”‘”Í½±ÕÑ¥½¸¹”•ÍĞ©…µ…¥Ìµ…ÍÅ×¥”¸(´M$´ÀÄİ€€¡!¥‘‘•¸5½‘•±Ì	½Õ¹‘…Éä¤€èƒ%Ñ…¹£¥¥Ó¤Ñ½Ñ…±”‘•Ìµ½“¡±•Ì¡¥ÍÑ½É¥ÅÕ•Ì…Ù…¹Ğ•°‘•ÌÁË¥‘¥Ñ¥½¹Ì¸(´M$´ÀÄá€€¡•¹•É…°½ÉÁÕÌQÉ…¹Í™•È¤€èQÉ…¹Í™•ÉĞ‘”…Á…¥Ñ•ÌÍÕÈÕ¸‘½µ…¥¹”…É¥½±”½µ•ÑÉ½±½¥ÅÕ”‘¥™›¥É•¹Ğ¸((´´´((ŒŒ€Ø¸½¹±ÕÍ¥½¸€˜AÉ½¡…¥¹•Ìƒ%Ñ…Á•Ì)È)1½ÍÅÕ”±”½‘”Í½ÕÉ”Í•É„…±¥»¤ÍÕÈ•Ì€ÄàÉ¥Ó¡É•Ì°±”±…‰½É…Ñ½¥É”Á½ÕÉÉ„ÁÉ½‘Õ¥É”‘•ÌÁË¥‘¥Ñ¥½¹ÌÍ¥•¹Ñ¥™¥ÅÕ•Ì…å…¹ĞÕ¹”Û¥É¥Ñ…‰±”Ù…±•ÕÈƒ¥Á¥ÍÓ¥µ½±½¥ÅÕ”•Ğ¹½¸Õ¹”Í¥µÁ±”É•½¹ÍÑÉÕÑ¥½¸¥ÉÕ±…¥É”¸(