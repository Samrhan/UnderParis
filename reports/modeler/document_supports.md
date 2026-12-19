# Appuis du rail tirés des documents déposés : essai W (2026-12-14)

Lot : faits « rail » des apports agy (24) et opus (59), plus les catégories de profondeur des livrets d'accessibilité.
Ils sont tous vérifiés (verdict accord ou imprécis). Rien n'est installé en production : V reste en place et
l'adoption relève de D-032.

## 1. Traduction

Le code est dans `pipeline/inference/document_supports.py` (table `TRANSLATION`, une ligne par fait avec son motif).

- **Volume** : 106 faits traduits (et non 98 comme écrit dans la première version de ce rapport : erreur de
  compte, la somme des mécanismes ci-dessous fait 106).
  - Mécanismes : 7 ancrages de station, 3 ancrages de point, 3 écarts, 38 bornes, 2 cotes prises dans un ancrage,
    5 confirmations, 48 écartés.
  - Aucun fait en désaccord n'est utilisé.
  - Le dossier d'essai est
    `<dossier de travail>/essais/appuis_W/`. Il contient : ancrages, points, écarts,
    bornes, `translation.csv`.
- **Nouveaux ancrages de station**
  - Nationale M6 : quai à 8,67 m au-dessus de la rue (escaliers mécaniques), σ document 1,0 m.
  - Villejuif-Louis Aragon M7 : quai à environ 8 m de profondeur, σ 1,0 m.
  - Pont de Sèvres M9 : quai à environ 7 m de profondeur, σ 1,0 m.
  - Gare d'Austerlitz M10 : 10 m, objet inconnu, σ 3 m.
  - Créteil-L'Échat M8 : rail à 37,49 ± 0,15 m. C'est la cote du quai, 38,40 m, dont « NGF » est écrit, moins la
    différence quai − rail lue sur la même figure (0,91 m).
- **Groupes d'ancrages existants complétés**
  - Bagneux M4 : quai à 6 m (projet), σ 1,5 m. La médiane du groupe ne change pas.
  - Val de Fontenay RER A : profondeur du quai, Dh = 5,7 m. Le groupe passe de 56,09 à 56,36 m.
- **Points (Génie civil 1921, fig. 18, boulevard Haussmann)**
  - Ce sont des profondeurs, calculées comme la différence entre la cote du sol et celle du rail sur la même figure :
    L3 6,64 m, L9 11,86 m, L12 16,37 m.
  - Le repère des cotes n'est pas nommé : aucune cote absolue n'entre (faits a_017 à a_020 écartés).
- **Écarts**
  - a_025 : L3 − L9 = 5,22 ± 0,5 m ; a_026 : L9 − L12 = 4,51 ± 0,5 m.
  - Les gardes des croisements 90 et 91 sont réduites à 4,22 m et 3,51 m.
  - Val de Fontenay : RER E − RER A = 6,5 m entre quais, soit 6,68 ± 0,33 m entre rails.
- **Quai → rail** : la hauteur de quai type est une **valeur type** (M 0,85 ; RER A 1,10 ; RER E 0,92), pas une mesure.
- **Plages (livrets « peu profonde / moyenne / très profonde », plus « plus de X m »)**
  - Elles deviennent des **bornes souples** : pénalité nulle à l'intérieur de la plage, quadratique en σ au-delà.
  - Une plage n'est pas un point ; un ancrage pris au milieu de la plage inventerait une préférence.
  - La borne porte sur le rail : bornes du livret + hauteur de quai type.
  - σ de la borne = √(σ_sol² + 0,25² + 0,1²).
  - Le mécanisme est nouveau dans `adjustment.System.soft_bound`. Sans borne, le résultat est identique au bit près
    (test).
- **Choix d'ambiguïté**
  - Ligne 11 en 1936 : rien n'est pris. Les objets sont hétérogènes et les stations sont déjà tenues à ± 0,5 m par les
    cotes de 1935.
  - Nanterre-Préfecture (20 m) : écarté, car la voie superposée concernée n'est pas désignée.
  - Corvisart : écarté (station aérienne).
  - Quai de la Rapée : écarté (rue d'accès non située).
  - Saint-Ouen et les autres stations M14 nord : confirmations, même valeur que l'appui en place.
  - Faits écartés parce que la profondeur est comptée depuis une dalle, une « gare » ou un objet non précisé : 0012,
    0147, 0098, 0078, m1_vdf_001 à 003.

## 2. Calculs

Trois calculs, tous avec la validation croisée complète et les réglages D-030 :

- **W** : V + ancrages + points + écarts + bornes ;
- **Wa** : la même chose sans les bornes ;
- **V** : la production.

Les 176 stations de V sont communes aux trois calculs.

| | V | Wa | W | seuil |
|---|---|---|---|---|
| médiane (m) | 1,9258 | 1,9325 | 1,9080 | ≤ 1,9758 |
| moyenne (m) | 2,7691 | 2,7607 | 2,6894 | ≤ 2,8191 |
| biais (m) | +0,2338 | +0,2246 | **+0,3299** | \|b\| < 0,30 |
| facteur σ | 1,4250 | 1,4151 | 1,3891 | ≤ 1,72 |
| retraits | 2 (M13, 222 et 410) | 2, les mêmes | 2, les mêmes | ≤ 4, aucun ordre écrit |
| ordres écrits non tenus | 0 | 0 | 0 | 0 |
| écarts dans 2σ | 13/13 | 16/16 (max 1,50σ, ec_010) | 16/16 | tous |
| violation dure max | 1e-7 | 8e-8 | 1e-7 | |
| stations communes empirées de plus de 2 m | – | 0 (aucune de plus de 1 m) | 1 : Rue Crozatier M1 +2,01 | mécanisme documenté |
| ordres inversés par deux profondeurs publiées | 3 | 3 | 3 | |
| bornes de livret hors plage (> 2σ) | 25 (8) | 25 (8) | 19 (3) | information |

Contrôles de réalisme du rail sur W et Wa (gardes de croisement, sol et eau, pentes du graphe) : 0 violation. Ils ont
été rejoués sur des copies, avec `pipeline.checks` pointé vers le dossier d'essai. La chaîne complète (features
canoniques) n'a pas été rejouée, donc ce point reste non établi.

**Validation croisée des nouveaux appuis** (modèle sans l'appui, moins la valeur publiée ; mêmes valeurs à 0,1 m près
dans Wa et W) :

| appui | erreur | lecture |
|---|---|---|
| Créteil M8 | −0,28 | concordant |
| Austerlitz M10 | +1,08 | dans son σ de 3 m |
| Pont de Sèvres M9 | −1,21 | concordant |
| Villejuif-LA M7 | −4,33 | information nouvelle ; une fois l'appui présent, le résidu est d'environ 0,3 m |
| Nationale M6 | **−6,30** | voir ci-dessous |
| Haussmann L3 | +1,88 | |
| Haussmann L9 | +1,39 | |
| Haussmann L12 | −0,04 | |

Écarts : a_025 +0,06σ, a_026 −0,20σ, vdf_014 −0,52σ. Havre-Caumartin M3 s'améliore de 1,35 m.

**Aucun nouvel appui n'est retiré.** Une seule tension, à Nationale M6 :

- le rail ajusté vaut 51,10 m pour un appui à 55,63 ± 1,98 m, soit un résidu de 4,5 m (2,3σ) ;
- la cause est la rampe vers Place d'Italie : nœuds « surface » cités à 185 m, cote documentée de Place d'Italie à
  53,65 m, plus la courbure ;
- V plaçait le viaduc à 1,5 m au-dessus de la rue, ce qui est peu réaliste pour un viaduc (rail type à 7 m) : l'appui
  corrige V, sans y parvenir entièrement.

**Stations qui bougent de plus de 2 m (V → W)** : 23 stations, toutes sans appui (les appuis en place bougent de
0,65 m au plus). Le mécanisme est chaque fois une borne de livret :

- M8 ouest (Balard +4,1, Lourmel +4,1, Boucicaut +5,0, Commerce +4,1) suit Félix Faure (+5,2, « moyenne »). La Motte-Picquet M8 gagne 3,2 m en validation croisée.
- M8 est (Montgallet +6,6, Ledru-Rollin +4,1, Faidherbe +2,7, Chemin Vert +2,2, Daumesnil, Reuilly-Diderot) se propage
  à M1 et à M6 par les gardes. C'est ce qui fait remonter Rue Crozatier M1 de 2,0 m en validation croisée.
- M7 centre (Sully-Morland +5,9, Pont Marie +5,0, Pont Neuf +2,1, Châtelet M7 +2,5).
- Danube M7bis +3,4, Assemblée nationale M12 +2,1 (le point v4_x_001 gagne 5,2 m), Picpus, Bel-Air.

Dans Wa, seule Villejuif-LA bouge de plus de 2 m, sous l'effet de son propre appui.

**Contradictions des bornes avec le modèle**

- Dans W, trois bornes restent au-delà de 2σ :
  - Montgallet : 3,6 m sous la plage ;
  - Danube : 9,3 m sous la plage, σ 4,5 m (relief) ;
  - Assemblée nationale : 2,4 m sous la plage.
- Sans la station, le modèle sort de la plage dans 22 cas sur 38 : Montgallet 9,6 m, Félix Faure 6,1 m, Sully-Morland
  6,9 m, Danube 12,7 m.
- Les livrets disent des stations M7 et M8 bien moins profondes que le modèle. Ce que fixe le modèle à ces endroits :
  - les gardes sous M1 et M6, qui sont des valeurs types ;
  - les points M1 de 1900.

## 3. Recommandation

- **Adopter Wa** (D-032) : 7 valeurs d'ancrage, 3 points Haussmann, 3 écarts.
  - Wa passe tous les seuils du critère B. Rien n'empire de plus de 1 m. Les retraits sont identiques à V.
  - Nationale est à signaler dans la décision : appui gardé à 2,3σ, contradiction notée.
- **Ne pas adopter les bornes de livret maintenant.**
  - W améliore la médiane, la moyenne et le facteur σ.
  - Mais W franchit le seuil de biais : +0,33 pour 0,30.
  - Ce biais vient pour l'essentiel de la correction d'erreurs négatives (La Motte-Picquet M8, Assemblée nationale) :
    c'est un défaut de forme plus qu'une dégradation. Le seuil n'est pas modifié pour autant.
  - Trois bornes restent à plus de 2σ.
  - À la place, publier le respect des catégories de livret comme contrôle (25 hors plage dans V et Wa) et instruire
    M7 et M8 centre avant de les réintroduire comme contraintes.
- Le code des bornes souples peut rester. Il est testé, inactif sans `--bounds`, et identique au bit près sans borne.

## 4. Tests et fichiers

- `uv run pytest tests -q` : 604 passed, 1 skipped.
- Nouveaux tests : `tests/test_soft_bounds.py` (10) et `tests/test_document_supports.py` (9), écrits avant le code.
- **Tests modifiés (mes propres tests nouveaux, jamais un test d'acceptation)** :
  - `test_borne_rapproche_la_station` : la plage d'essai devient [34,5 ; 35,0] au lieu de [33 ; 34]. L'altitude a
    priori de la station d'essai est 32,5, donc l'ancienne plage ne testait pas le rappel. Les assertions n'ont pas
    changé.
  - Nombre de catégories de livret : 35 au lieu de 36. Le compte initial incluait le Quai de la Rapée (0369), qui est
    écarté.
- Code :
  - `pipeline/inference/adjustment.py` : `soft_bound`, `_solve_with_soft` ;
  - `pipeline/inference/altitudes.py` : options `--bounds` et `--extra-deviations`, rapport, validation croisée des bornes ;
  - `pipeline/inference/document_supports.py` : nouveau.
- Production (`data/interim`, `data/canonical`, `hub_interiors.py`) : non touchée.

## 5. Installation en production (Wa adopté, 2026-12-14)

**Ce qui entre dans la chaîne par défaut**
- La seule source de vérité est l'ensemble des faits retenus (`data/interim/document-reader/contributions_*_retenus.jsonl`)
  et des verdicts (`reports/verification/apports_*.json`).
- `TRANSLATION` ne porte plus aucune valeur lue, seulement l'interprétation : mécanisme, station, objet, sens,
  incertitude du document. Chaque valeur est lue dans le fait, corrigée par le Vérificateur s'il l'a corrigée
  (Austerlitz : sigma 3).
- `uv run python -m pipeline.inference.anchors` ajoute aux appuis de station les 7 valeurs du lot
  (`document_supports.anchors_station`, lot `apports_documents`). Il écrit aussi les 3 points du boulevard Haussmann dans
  `data/interim/anchors_points_documents.parquet`.
  - `anchors_points.parquet` (écrit par `tunnel_points`) n'est pas touché ; même empreinte, `f08f07e3…`.
- `pipeline.inference.altitudes` lit par défaut :
  - les deux fichiers de points (`anchors_rail`) ;
  - les 3 écarts du lot (`_read_all_deviations`, sans doublon d'identifiant si un dossier d'essai les répète).
- Les bornes restent inactives sans `--bounds`.
- Option d'attribution : `--no-document-supports` retire les écarts du lot. Un dossier `--anchors` sans fichier de
  points documents (appuis_S, appuis_W) n'en reçoit aucun point.
- Point placé par les croisements du graphe (`altitudes.crossings`, le même calcul que `crossings.parquet`) et non
  plus en lisant une sortie du calcul. Le dossier d'essai reconstruit avec le code refait est identique à `appuis_W`
  (ancrages, points, détail, écarts, bornes).

**Reproduction.** Le calcul de production (`uv run python -m pipeline.inference.altitudes`, paramètres par défaut,
sortie `data/interim/model/`) reproduit Wa au bit près :

| | production | Wa |
|---|---|---|
| empreinte des appuis | a94c68801b762bcb | a94c68801b762bcb |
| appuis | 184 | 184 |
| médiane | 1.9174109521887708 | idem |
| moyenne | 2.7304351011359267 | idem |
| biais | 0.1724082389107694 | idem |
| facteur σ | 1.415062648779433 | idem |
| retraits | 2 | 2 |
| écarts | 16 | 16 |
| ordres écrits non tenus | [] | [] |

`z_rail` : écart maximal 0,0 (altitudes et sigmas).

Ces valeurs portent sur les 184 appuis. Sur les 176 stations communes avec V : 1,9325 / 2,7607 / +0,2246 (section 2).

**Contrôles.**
- `uv run python -m pipeline.checks` : `0 violations`, code de sortie 0.
  - Les features canoniques n'ont pas été régénérées : la chaîne d'export reste à rejouer.
- `uv run pytest tests -q` : `2 failed, 617 passed, 1 skipped`. Les deux échecs sont `test_rail_non_integrated`, dans
  `tests/test_contributions_agy_hubs.py` et `tests/test_contributions_opus_hubs.py`.
  - Ces tests affirment qu'aucun appui ne cite un apport, ce qui décrit l'état d'avant D-032.
  - Ils appartiennent au lot des pôles ; je ne les ai pas modifiés.
  - Remplacement proposé : les seuls identifiants d'apports présents dans `anchors.parquet` doivent être ceux du lot
    `apports_documents` (mécanisme « ancrage » de `document_supports.TRANSLATION`). Agy : `agy_ap_0246`. Opus : 6
    identifiants. Les deux autres assertions (`written_floor_levels.yaml` sans citation, tri `rail`) restent valables.

**Tests de cette installation** (`tests/test_supports_documents_production.py`, 10 tests, écrits avant le code) :
- table sans valeur lue ;
- valeurs égales aux faits ;
- points aux croisements ;
- lot présent dans les appuis de production ;
- `anchors.build` reproductible (écritures détournées) ;
- points lus par défaut, et absents d'un dossier d'essai ;
- écarts par défaut sans doublon ;
- bornes inactives par défaut ;
- production conforme à Wa.

**Mes tests modifiés** (`tests/test_document_supports.py`, adaptés à l'installation) :
- La cote de Créteil se lit dans `anchors_station()` et non plus dans la table. Même assertion numérique.
- L'essai se compare aux appuis de production sans le lot (`_base_without_batch`), puisque la production le contient
  désormais. Mêmes assertions.

`anchors.build` sur une racine isolée sans les lots (cas de `test_saint_michel_anchors`) n'ajoute rien : le lot
est absent, ce n'est pas une erreur.

**Fichiers.**
- Modifiés : `pipeline/inference/document_supports.py`, `pipeline/inference/anchors.py`,
  `pipeline/inference/altitudes.py` et `pipeline/export/report.py` (une ligne de compte des points documents).
- Production régénérée :
  - `data/interim/anchors.parquet`, `anchors_detail.parquet`, `anchors_points_documents.parquet` (nouveau) ;
  - `data/interim/model/z_rail.parquet`, `crossings.parquet` ;
  - `reports/anchors.md`, `adjustment.md`, `cross_validation.json`, `crossings_removed.csv`.
- Sauvegarde de l'état d'avant :
  `<dossier de travail>/sauvegarde_prod_avant_D032/`.
- Non touchés : tables de pôles, `hub_interiors.py`, `data/canonical/`.

## 6. Décision proposée D-032 : appuis tirés des documents déposés (2026-12-14)

**Contexte.** Les documents déposés par l'utilisateur, lus par Antigravity et Opus et vérifiés (D-031), donnent
83 faits sur le rail et 35 catégories de profondeur de livrets d'accessibilité. Chacun reçoit une traduction écrite
(`pipeline/inference/document_supports.py`, table `TRANSLATION` : 106 faits).

- Les valeurs ne sont jamais recopiées : elles sont lues dans les faits retenus et leurs verdicts.
- Aucun fait en désaccord n'entre.
- Aucune cote d'un repère non écrit n'entre comme altitude : seule une cote où « NGF » est écrit, ou la différence de
  deux cotes d'une même figure.
- Le passage du quai au rail se fait par une hauteur de quai type, qui est une valeur type.

Les calculs ont tous été faits avec la validation croisée complète et les réglages D-030 :
- **W** : V + appuis + bornes ;
- **Wa** : W sans les bornes.

**Résultat** (176 stations communes avec V) :

| critère | seuil | V | Wa |
|---|---|---|---|
| erreur médiane | ≤ 1,9758 m | 1,9258 | 1,9325 |
| erreur moyenne | ≤ 2,8191 m | 2,7691 | 2,7607 |
| biais | < 0,30 m | +0,234 | +0,225 |
| facteur sigma | ≤ 1,72 | 1,425 | 1,415 |
| retraits | ≤ 4, aucun ordre écrit | 2 (ligne 13) | les mêmes 2 |
| écarts écrits | < 2 sigmas | 13 sur 13 | 16 sur 16, au plus −1,50 (ec_010) ; nouveaux +0,06, −0,20, −0,52 |
| ordres écrits non tenus | 0 | 0 | 0 |
| stations communes empirées de plus de 2 m | mécanisme documenté | – | aucune (aucune de plus de 1 m) |
| contrôles de réalisme | 0 | 0 | 0 |

**Nouveaux appuis et erreur de validation croisée** (modèle sans l'appui, moins la valeur publiée) :

| appui | erreur |
|---|---|
| Créteil-L'Échat M8 (cote NGF du quai moins la différence quai − rail de la figure) | −0,28 m |
| Gare d'Austerlitz M10 (objet non précisé, σ 3) | +1,08 m |
| Pont de Sèvres M9 | −1,21 m |
| Villejuif-Louis Aragon M7 | −4,33 m (information nouvelle ; une fois l'appui présent, le résidu est d'environ 0,3 m) |
| Nationale M6 | −6,30 m |
| boulevard Haussmann 1921, L3 | +1,88 m |
| boulevard Haussmann 1921, L9 | +1,39 m |
| boulevard Haussmann 1921, L12 | −0,04 m |

- Bagneux M4 et Val de Fontenay RER A reçoivent une valeur de plus : médiane, sigma élargi à la dispersion.
- Havre-Caumartin M3 s'améliore de 1,35 m.
- Aucun appui n'est retiré.

**Tension de Nationale (ligne 6).**
- L'appui (quai à 8,67 m au-dessus de la rue) donne un rail à 55,63 ± 1,98 m. L'ajustement s'arrête à 51,10 m :
  résidu de 4,5 m (2,3 sigmas).
- Ce qui le retient : la rampe vers Place d'Italie (nœuds en surface à 185 m, cote documentée de Place d'Italie à
  53,65 m) et la courbure.
- V plaçait ce viaduc à 1,5 m au-dessus de la rue, ce qui est peu réaliste (rail type d'un viaduc : 7 m). L'appui
  corrige V sans y parvenir entièrement.
- L'appui est gardé avec son sigma ; la contradiction est publiée.

**Pourquoi les bornes des livrets ne sont pas adoptées.**
- W améliore la médiane (1,9080), la moyenne (2,6894) et le facteur sigma (1,389).
- Mais W franchit le seuil de biais : +0,330 pour 0,30.
  - Ce biais vient surtout de la correction d'erreurs négatives : La Motte-Picquet M8 gagne 3,2 m, le point de la
    ligne 12 près d'Assemblée nationale 5,2 m.
  - Le seuil n'est pas modifié pour autant.
- Trois bornes restent à plus de 2 sigmas : Montgallet, Danube, Assemblée nationale.
- 23 stations sans appui bougent de plus de 2 m (M8 et M7 centre).
- Le point Rue Crozatier M1 empire de 2,0 m, par les gardes sous M1 à Reuilly-Diderot.
- Les livrets disent les stations M7 et M8 centre nettement moins profondes que le modèle, que tiennent des gardes
  types et les cotes de 1900. Ce désaccord est à instruire avant d'en faire une contrainte.
- Le mécanisme des bornes souples reste disponible (`--bounds`, inactif par défaut, sans effet au bit près sans borne).
- Le respect des catégories est publiable comme contrôle : 25 bornes sur 38 hors plage dans V comme dans Wa.

**Décision.** Wa devient le réglage de production : V plus 7 valeurs d'appui de station, 3 ancrages de pleine voie et
3 écarts, lus par défaut par `pipeline.inference.anchors` et `pipeline.inference.altitudes`. Les bornes des livrets
restent hors de la chaîne.

**Ce qui la renverserait.**
- Un contrôle de réalisme en violation sur les sorties de production, une fois la chaîne d'export rejouée.
- Une cote écrite à Nationale qui place le rail sous 52 m. Ou au contraire une cote écrite du profil entre Nationale et
  Place d'Italie, qui lèverait la tension et pourrait faire évoluer la rampe.
- Un verdict révisé sur un des faits utilisés : la table relit les verdicts à chaque construction et refuse un fait qui
  n'est plus « accord » ou « imprécis ».
- Pour les bornes : un réglage des gardes de M7 et M8 centre, ou des cotes publiées dans cette zone, qui ramènerait le
  biais de W sous 0,30 sans borne à plus de 2 sigmas. Il faudrait alors une nouvelle décision.
