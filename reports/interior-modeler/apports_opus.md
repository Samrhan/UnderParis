# Apports lus par Opus (deuxième lot, D-031) : intégration aux pôles

Modeleur d'intérieurs, 2026-12-14. Ce lot couvre trois choses :

- les faits lus par Opus et retenus par le Vérificateur (`data/interim/document-reader/apports_opus_retenus.jsonl`, 506 faits) ;
- les liaisons écrites restées manquantes au premier lot ;
- les niveaux de la ligne 14 à Saint-Lazare.

Il n'y a eu aucun accès réseau, aucun commit et aucune question. `data/canonical/` n'a été touché que par la régénération de `canonical`.

## Ce qui a été fait

1. **Lot généralisé** (`pipeline/export/hub_interiors.py`)
   - La garde de chargement couvre les deux lots (`BATCHES_CONTRIBUTIONS` : `agy_ap_` et `opus_`). Un fait d'apport non retenu, par exemple `opus_anciens_a_003`, fait échouer le chargement de la table qui le cite.
   - La mention de provenance devient « lu par Opus, vérifié » ou « lu par Opus, accepté par échantillon ». Elle est reprise dans `doc_text`, dans le suivi (`contributions` : source, page, citation de 12 mots au plus) et au rapport des pôles.
2. **Cotes**
   - Nouvelle clé `cotes: [haut, bas]` dans `written_checks.yaml`. La dénivelée est **calculée** comme la différence de deux cotes (`dz_of_elevations`), et le chargement échoue si les deux cotes ne viennent pas du même document et de la même page.
   - Aucune cote n'est convertie en NGF ni prise comme altitude. Un test vérifie qu'aucun champ `ngf` ne cite une cote dont l'unité n'écrit pas « NGF ».
3. **Contrôles écrits**
   - 22 entrées ont été ajoutées à `written_checks.yaml` (57 au total), et un fait est ajouté à `auber_ordre_rer_a_m3`.
   - Deux annotations sont complétées :
     - salle des pas perdus de la Gare de l'Est : 1931, 2 250 m², au-dessus de la voûte de la ligne 7 ;
     - trottoirs roulants d'Invalides : second trottoir de 168 m, 1988.
   - Comme au premier lot, tout est **comparé, jamais corrigé**.
4. **Liaisons verticales écrites absentes d'OSM**
   - Nouvelle table `data/interim/hubs/vertical_links_written.yaml` et nouveau mécanisme `vertical_links`, avec le suivi `vertical_links_written` dans `poles.json` et une section au rapport des pôles.
   - Le dessin est pâle (`suppose: true`, méthode `heuristic`).
   - La position est choisie et dite : au milieu du quai cité, ou au droit de l'accès OSM nommé (le plus proche du bas).
   - La dénivelée est celle du **modèle** (relief IGN au point moins le bas), jamais une valeur écrite.
   - Le dessin n'ajoute ni nœud ni arc : le graphe piéton ne change pas.
   - Une liaison est refusée, avec son motif, dans quatre cas : bas sur un quai supposé (D-029.3), position non écrite, accès ou bout absent, dénivelée nulle.
5. **Saint-Lazare M14** : diagnostic et correction, dans la section suivante.
6. **Tri** (`pipeline/export/contributions_opus_sorting.py`)
   - Il écrit `data/interim/interior-modeler/contributions_opus_sorting.json`. Pour chaque fait : station, pôle, entrées qui le citent ou motif, et `rail` avec son groupe.
   - Le tri du lot 1 lit aussi la nouvelle table, ainsi que les sources de `KNOWN_ORDERS` et de `WRITTEN_OVERHANGS` pour les deux lots.

## Saint-Lazare M14 : d'où venait l'incohérence

Avant correction, le modèle donnait 7,68 m de la rue (32,01) à la salle « -4 » (24,33), puis 11,53 m de la salle au quai « -5 » (12,80).

**L'erreur venait des pôles, pas du rail.**

- Le quai M14 (`osm:way:680572853`, 12,80 m, méthode `elevation_document`) est cohérent avec l'EIA EOLE 2018 : quai « +13,62 env. », rail « +12,66 env. ».
- La salle est bien rapprochée : l'espace OSM `osm:way:683348985` est à l'aplomb des quais M14, un level au-dessus d'eux, et le document écrit « salle au-dessus des quais » (agy_ap_0224).

OSM met les quais M14 (12,8 m) et M13 (21,1 m) au **même level -4**. Trois choses en découlaient :

- Le level -4 était « dissocié » : les quais M14 étaient écartés de l'échelle comme « attribution de ligne douteuse ».
- Le level -3 était interpolé entre M3 et M13 (24,33). La salle au-dessus des quais M14 héritait de cette valeur.
- Le plancher de plain-pied qui relie les deux quais prenait la **médiane des deux lignes** : 16,96 m, l'altitude d'aucune des deux.

Corrections, toutes dans `hub_interiors.py` :

- **Ordre écrit.** L'entrée `KNOWN_ORDERS` « M14 sous M13 » cite m3_112 (Wikipédia : la ligne 13 « passe au-dessus de celui de la ligne 14 »). Un ordre écrit lève désormais le doute sur la ligne : le level -4 est **dédoublé** (décision « confirme ») au lieu d'être dissocié.
- **Plain-pied.** Sur un level dédoublé, un plancher de plain-pied ne prend que les quais de son propre sous-niveau. En cas d'égalité entre sous-niveaux, le quai le plus proche en plan décide.
- **Surplomb.** Un plancher sans quai, situé un level au-dessus d'un sous-niveau bas, prend la valeur « quais du sous-niveau + hauteur d'un level ». Cette hauteur est la valeur type de 5 m, `heuristic`. La règle ne s'applique que si trois conditions sont réunies :
  - le surplomb est **écrit** (`WRITTEN_OVERHANGS`, ici agy_ap_0224) ;
  - le plancher est à 20 m au plus des quais bas ;
  - il est à 30 m de plus des quais hauts.

  Sans écrit, le cas est seulement rapporté comme candidat. Madeleine aurait été touchée, avec un level -1 à 20,31 au lieu de 23,86 : rien n'y a bougé.

Résultats :

| | rue | salle | quai |
|---|---|---|---|
| altitude | 32,01 | 17,80 | 12,80 |

- La salle est 14,21 m sous la rue et 5,0 m au-dessus du quai. L'ordre écrit est tenu.
- 60 objets changent, tous à Saint-Lazare. Aucune géométrie n'est modifiée.
  - Groupe de plain-pied du level -4 : 16,96 → 21,12 (+4,16 m, 20 objets).
  - Planchers du level -4 au-dessus des quais M14 : 21,12 → 12,80.
  - Level -3 au-dessus des quais M14 : 24,33 → 17,80 (−6,53 m).
  - Level -6, extrapolé désormais depuis -4,25 : 7,95 → 4,05.
  - Les volées raccordées suivent ces changements.
- Hors Saint-Lazare, les seuls autres changements d'altitude sont les nouvelles liaisons dessinées à Nation et à Denfert-Rochereau.

## Liaisons verticales

| liaison | statut | position | dénivelée du modèle |
|---|---|---|---|
| sl_m14_ascenseur_quai_1 (agy_ap_0226/0227, Saint-Lazare) | tracée, supposée | milieu du quai osm:way:680572853 | 20,59 m |
| sl_m14_ascenseur_quai_2 | tracée, supposée | milieu du quai osm:way:680572855 | 20,47 m |
| den_ascenseur_quai_nord_sortie_4 (agy_ap_0240) | tracée, supposée | accès OSM osm:node:3694768615 « 4 Boulevard Saint-Jacques (Les Catacombes) », le plus proche des quais RER B | 5,39 m |
| nat_escalier_mecanique_sortie_4 (agy_ap_0198) | tracée, supposée | accès osm:node:1286575311 « 4 Boulevard Voltaire » ; palier supposé au level -1 de l'échelle | 3,69 m (6,4 m en plan) |
| pso_escalier_mecanique_quai_saint_denis_sortie_3 (agy_ap_0407) | **refusée** | quais M13 supposés (D-029.3) | – |
| vla_ascenseurs_salle_quais, vla_escalier_mecanique_quai_salle (Opus 071, 072) | **refusées** | quais M7 supposés (D-029.3) | – |
| pds_escaliers_mecaniques (Opus 035, 036) | **refusée** | position non écrite | – |
| opera_acces_mecanise_quai_m7 (Opus anciens_b_019) | **refusée** | position non écrite ; 18 escaliers mécaniques déjà dans OSM à Opéra (doublon possible) | – |
| mag_ascenseur_acces_aqueduc (Opus 011) | **refusée** | niveau d'arrivée non écrit ; accès non nommé dans OSM | – |

- **Part de supposé ajoutée** : 4 objets, soit 3 gaines d'ascenseur (46,45 m de hauteur cumulée) et 1 escalier mécanique (6,4 m en plan). Aucun nœud ni arc n'est ajouté.
- Pour Saint-Lazare, la direction servie par chaque quai OSM n'est pas attribuée.
- **Liaisons manquantes** :
  - les 5 refusées du tableau ;
  - Nationale (2 escaliers mécaniques de 8,67 m) et Saint-Maur-Créteil (2 ascenseurs), dont le pôle n'est pas exporté.

## Contrôles du lot Opus (modèle − écrit ; rien n'est corrigé)

| contrôle | écrit | modèle | verdict |
|---|---|---|---|
| gde_cotes_pas_perdus_1931 (45.73 − 42.13, p. 69) | 3,60 | 2,07 | **−1,53, désaccord** (sol de référence IGN sans doute plus bas que le vestibule) |
| gde_ordre_pas_perdus_m7 / m5_m4 / m7_m4 | ordres | +4,25 / +5,66 / +4,49 | tenus |
| gdn_niveau_* (rue 0, quais RER B et M5 au niveau -3) | numérotation | quais à 11,04 et 11,46 m sous la rue, 3,7 et 3,8 m par niveau | rapporté |
| sl_m14_* (rue 0, salle -4, quai -5) | numérotation | 14,21 et 19,21 m sous la rue | ordre tenu |
| pc / pdc / so / mso_profondeur_quai_m14 | 20 / 26 / 18,3 / 21 | 20,67 / 24,63 / 18,42 / 20,32 | +0,67 / **−1,37** / +0,12 / −0,68 |
| pds_denivele_voirie_quai | 7 | 7,89 | +0,89 |
| vla_denivele_voirie_quai | 8 | 13,21 | **+5,21** (quai supposé D-029 ; même sens que le Vérificateur, 4,3 m) |
| auber_fouille_rer_a | au plus 36 | 29,98 | tenu |
| rep_ordre_m3/m5/m8/m9_m11, hdv_ordre_m1_m11, cda_ordre_m7_m9 | ordres | tous positifs | tenus (Hôtel de Ville et Chaussée d'Antin sur quais supposés) |
| vdf_cotes_rer_e_rer_a (64,4 − 57,9 = 6,5), vdf_ordre_rer_e_rer_a | 6,5 | – | **non contrôlés** : pas de quai RER E dans le modèle (Vérificateur : rails 5,78) |

## Faits pour les altitudes du rail : listés, non intégrés

Le tri marque `rail: true` sur 59 faits. 12 d'entre eux ne servent qu'à des contrôles qui ne corrigent rien : les profondeurs M14 nord, Pont de Sèvres, Villejuif, Auber et Val de Fontenay. Aucun ne figure dans `anchors.parquet` ni dans `written_floor_levels.yaml` (testé).

- **Bd Haussmann, L3/L9/L12** (Génie civil 1921, fig. 18 à 20) : anciens_a_017 à 020 et 022 à 026. Les différences sont 5,22 et 4,51 ; les profondeurs 6,64, 11,86 et 16,37.
- **Créteil-L'Échat** : projets_080 à 084.
  - Quai +38,40 NGF, salle +32,91 NGF et rue +34,24 NGF sont écrits.
  - Les rails à 37,48 et 37,50 portent « env. », sans NGF écrit.
  - Le pôle n'est pas exporté.
- **Nationale** : anciens_b_012, 8,67 m de la rue aux quais. Le modèle diffère d'environ 6 m (viaduc).
- **Nanterre-Préfecture** : projets_137, écart d'environ 5 m.
- **Assemblée nationale** : travaux_114, écart de 4,3 m.
- **Villejuif-Louis Aragon** : projets_070 et 111, écart de 4,3 m.
- **Bagneux** : projets_053, écart de 3,1 m.
- **Ligne 11 en 1936** : anciens_b_002 à 009.
- Autres faits listés :
  - classes de profondeur des livrets de la M12 ;
  - Château de Vincennes ;
  - Châtillon-Montrouge et Arcueil-Cachan ;
  - Saint-Maur-Créteil ;
  - 10 profondeurs ou dénivelées hors des groupes du Vérificateur.

## Volumes

- **Pôles** : 6 326 objets, contre 6 322 au lot 1 (+3 ascenseurs, +1 escalier mécanique), et 16 791 altitudes. Les nœuds (9 541) et les arcs (14 026) ne changent pas.
- **Faits Opus cités** : 42 sur 506. Les 464 autres ont chacun leur motif dans le tri. Les plus fréquents :
  - 190 : équipement de livret sans position ;
  - 66 projets et 14 historiques ;
  - 60 : aucun objet sûr ;
  - 25 : dimension d'ouvrage de ligne ;
  - 24 : pôle non exporté ;
  - 12 : cote sans objet rapprochable.
- **Lot 1** : 90 faits intégrés au lieu de 88, cités désormais par les liaisons.

## Sorties exactes des commandes

- `uv run python -m pipeline.export.hub_interiors` → code 0 :
  - « 196 pôles exportés, 201 sans intérieur (30 s) » ;
  - « pôles : 6326 objets ({'couloir': 3424, 'escalier': 1403, 'escalier_mecanique': 685, 'salle': 566, 'ascenseur': 248}), 16791 altitudes, 9541 nœuds, 14026 arcs ».
- `uv run python -m pipeline.export.contributions_opus_sorting` → code 0 :
  - « 506 faits : non intégré 464, intégré 42 » ;
  - « rail : 59 faits listés à part (dont 12 comparés par un contrôle) » ;
  - « rattachés : 3 sur 122 sans station_id ».
- `uv run python -m pipeline.export.contributions_agy_sorting` → code 0 :
  - « 493 faits : non intégré 403, intégré 90 » ;
  - « rattachés : 102 sur 139 sans station_id ».
- `uv run python -m pipeline.export.canonical` → code 0 : « canonique : 44602 objets, 116008 altitudes, 16601 nœuds, 21590 arcs, 1356 sources, 4556 faits ».
- `uv run python -m pipeline.checks` → code 0 : « 0 violations ».
- `uv run pytest -q` → code 0 : « 585 passed, 1 skipped, 52 warnings in 24.73s ».
  - Au lot 1, le résultat était 575 passed. Les 10 tests de plus sont ceux de `tests/test_contributions_opus_hubs.py`, écrits avant le code.

## Tests modifiés

Le seul test existant modifié est `tests/test_contributions_agy_hubs.py::test_table_controles`. Il accepte désormais `elevations` comme forme écrite d'un contrôle `dz`. Son intention reste tenue : chaque contrôle de dénivelée porte une valeur, une borne ou une plage écrite. `elevations` en est une, calculée de deux cotes écrites dont le chargement vérifie qu'elles viennent du même document et de la même page.

Aucun test des catacombes n'a été touché.

## Doutes et choix

- **Gare du Nord** : l'étage 0 est pris comme la surface, parce que le texte compte « 5 niveaux » dont la surface et le +1.
- **Magenta** : les niveaux -1 et -2 du document (48,00 et 43,50) ne sont pas rapprochés, car OSM numérote Magenta en -4, -5 et -7.
- **Denfert-Rochereau** : l'accès retenu est l'un des trois « 4 Boulevard Saint-Jacques », celui qui est le plus proche des quais. Le nom OSM « (Les Catacombes) » n'a rien à voir avec la couche catacombes.
- **Auber** : les dimensions de 1972 (39 × 19 × 230 m) et celles de v4_ra (40 × 20 × 250 m) sont gardées toutes les deux, en note.
- **Val de Fontenay** : le désaccord 64,4 contre 62 m est gardé en note.
- **République** : SA200 (niveau -1) n'est rapproché d'aucune salle OSM.
