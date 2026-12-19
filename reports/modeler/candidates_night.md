# Candidats tirés des lots de faits de la nuit du 14 décembre

Je n'ai lancé aucun calcul : ni `pipeline.inference.altitudes`, ni `anchors`, ni export. Les valeurs « modèle » sont
celles de la dernière exécution : z_rail.parquet, et l'ordre et sa source lus dans croisements.parquet. Rien
n'entre dans le calcul sans un verdict « accord » du Vérificateur, qui relira ces candidats à l'aveugle.

Lots lus, faits un par un :
- `invalides_stalingrad` (ist_eq_001 à 067, hl_089 à 093) ;
- `boulevards` (bvd_eq) ;
- `saint_lazare_opera` (slo_eq) ;
- `concorde_madeleine` (cma_eq) ;
- `gare_de_l_est` (gde_eq) ;
- `maillot_clichy` (mcl_eq) ;
- `denfert_rochereau` (den_eq) ;
- `gare_d_austerlitz` (aus_eq) ;
- `bastille` (bas_eq) ;
- ainsi que les rapports `reports/documentalist/*_equipment.md`.

Pour une citation tronquée, j'ai relu la phrase dans le fichier en cache (data/raw), sans réseau : pymupdf pour les
PDF, texte de la page pour Wikipédia.

## 1. Écarts entre lignes : aucun candidat nouveau

Je n'ai écrit aucun `ec_012`. Aucune piste ne donne une dénivelée écrite de quai à quai (ou de rail à rail) qui ne
soit pas déjà un écart du lot. Détail :

| Piste | Faits | Ce qui est écrit | Modèle actuel | Décision |
|---|---|---|---|---|
| Invalides, M8 → M13 | hl_090, ist_eq_015, hl_089, ist_eq_037, ist_eq_024 | Relu dans le PDF (bulletin 1975-07, p. 15) : escalier mécanique de 4,74 m d'élévation « pour les voyageurs arrivant sur le quai direction Balard de la ligne 8 et se dirigeant vers les deux quais de la ligne 14 ». | Rails M13 − M8 = 9,12 m (21,54 / 12,42) | Écarté. Le départ est un quai, l'arrivée n'en est pas un : l'escalier va vers les quais, la suite du parcours n'est pas écrite. Une passerelle dessert les quais des deux lignes (ist_eq_024), donc il peut y avoir une descente après l'escalier. Les textes disent seulement M8 « légèrement plus bas » et « à un niveau inférieur ». Les 9,12 m du modèle paraissent trop forts, mais rien d'écrit ne donne la valeur. Il faudrait une coupe cotée. |
| Réaumur - Sébastopol, rails M4 − M3 | bvd_eq_030 | « entre les niveaux des rails des deux lignes est égale à 4,50 (28,78 m. — 24,28 m.) » (Biens, p. 352) | 5,89 m aux stations, 5,77 à 5,81 m au croisement | Pas de nouvel identifiant : double emploi. Ce sont les deux mêmes cotes que ec_006 (Génie civil 1903, fig. 18), donc le même écart. Je l'ajoute seulement comme recoupement dans or_024. ec_006 compte encore « +0,5 m, projet non confirmé » ; ce livre décrit l'ouvrage. Si le coordinateur l'accepte, ce supplément pourrait tomber, après un nouveau verdict (ec_006 est jugé, je n'y touche pas). |
| Gare de l'Est, quais M5/M7 − quai M4 | gde_eq_030 (37), gde_eq_031 (31) | Étiquettes rondes au mètre sur le schéma des accès de 1975 : 37 et 31, soit 6 m de quai à quai | Rails M5 − M4 = 6,79 m, M7 − M4 = 5,93 m | Pas de nouvel identifiant : même écart que ec_009 et ec_010 (Génie civil 1906, 6,00 m au rail), qui sont jugés. Deux équations pour une même grandeur la compteraient deux fois. Le schéma de 1975 confirme l'état construit, ce qui pourrait justifier de retirer le « +0,5 m projet » de ec_009 et ec_010 (décision et nouveau verdict à prendre). Autre réserve : l'étiquette « (31) » est rattachée à la station M4 par le Documentaliste. |
| Opéra, M7 → M3 | slo_eq_066, slo_eq_071 | Escalier mécanique de 4,78 m (version 1972 : 4,80 m) « pour les voyageurs quittant le quai » La Villette, en passant sous les voies de la ligne 7 | Rails M7 − M3 = −5,88 m | Écarté, comme demandé. Le parcours passe sous les voies de la ligne 7 : il descend avant de monter, ce n'est pas un écart de quai à quai. |
| Opéra, cotes cerclées | slo_eq_075 à 077 | 29, 23, 21 et « quais M8 à 20 » sur un schéma simplifié | — | Écarté. Le schéma ne porte aucune cote de quai M3 ou M7 : 21 est un couloir. ec_007 (M3 − M8) vient déjà d'un autre document. |
| Réaumur, escalier de 6,15 m | bvd_eq_017 à 021 | Couloir du quai L3 Lilas vers le quai L4 Orléans ; l'ancien parcours descendait deux volées puis montait 6, 16, 16 et 15 marches | — | Écarté : ce n'est pas de quai à quai, et la hauteur des marches n'est pas écrite. |
| Gare de l'Est, escaliers de 6 m | gde_eq_019 | Du quai M4 vers un couloir de sortie | — | Écarté : un quai vers un couloir. |
| Austerlitz | aus_eq_012 à 019, aus_eq_031 | Cotes de 1977 de la ligne 10 (quai 21,70) ; la cote 31,11 est la tête de l'escalier « vers ligne 5 », pas un quai M5 ; poutres M5 à 40,30 dans un autre document (1906) | — | Écarté : pas deux cotes de deux lignes sur la même figure. |
| Denfert | den_eq_028, 029 | Dessous de l'égout de la gare de Sceaux au niveau de l'extrados du tunnel M6 | — | Pas de valeur écrite : l'écart demanderait des épaisseurs types. La phrase sert d'ordre (or_036). |
| Strasbourg - Saint-Denis | bvd_eq_009, 010, 012 | Niveaux B2 L4, B3 L8, B4 L9 ; « hauteur entre les deux niveaux : non écrite » | M8 et M9 tous deux à 31,27 m | Écarté, aucune hauteur. Le modèle met pourtant à la même altitude deux stations superposées : c'est faux. Sans croisement en plan, l'ordre ne peut rien imposer non plus (voir § 2). Il faudrait un écart écrit. |

## 2. Ordres écrits : 8 candidats nouveaux (or_055 à or_062)

Ils suivent la même forme et la même règle de lieu que le lot. Le module garde désormais les identifiants : un
candidat déjà écrit ou jugé garde le sien, et les nouveaux viennent à la suite.

| Id | Lieu (rayon) | Écrit | Faits | Modèle : croisements (distance au centre), source, z dessus / z dessous |
|---|---|---|---|---|
| or_055 | sud de Saint-Lazare (250 m) | RER A au-dessus de M14 | slo_eq_051 (phrase relue) | 237, 238, 648, 649 (163 à 168 m), layer_osm, accord : 13,5 / 7,8 |
| or_056 | sud de Saint-Lazare (250 m) | M9 au-dessus de M14 | slo_eq_051 | 85, 86 (166 m), layer_osm, accord : 22,8 / 7,8 |
| or_057 | après Saint-Lazare (250 m) | M3 au-dessus de M14 | slo_eq_052 | 242, 652 (22 à 25 m), layer_osm, accord : 27,4 / 8,8 |
| or_058 | après Saint-Lazare (250 m) | M13 au-dessus de M14 | slo_eq_052 | 218, 219, 239, 570 (84 à 90 m), layer_osm, accord : 21,4 / 8,7. Les croisements M13 × M14 à 375 m et à 653 m (Liège, au nord) restent hors du rayon. |
| or_059 | entonnement ouest d'Haussmann - Saint-Lazare (250 m) | M14 au-dessus de RER E | slo_eq_055 (EIA 2018, projet) | 240, 241, 650, 651 (59 à 64 m), layer_osm et layer_osm_contradictoire, accord : 8,7 / 0,2. Concorde avec ec_008 (M14 − RER E = 9,23 m, jugé). |
| or_060 | Porte Maillot (250 m) | RER C au-dessus de M1 | mcl_eq_035 (phrase relue : nouvelles voies de 1937 sous la boucle puis sous l'ancienne Petite Ceinture, où passe le RER C) | 277, 278, 431, 432 (148 à 156 m), layer_osm, accord : 34,3 / 28,5 |
| or_061 | Porte de Clichy (300 m) | RER C au-dessus de M14 | mcl_eq_074 (Travaux 2015, relu ; projet) | 331, 332, 645, 646 (67 à 72 m), layer_osm et layer_osm_contradictoire, accord : 29,1 / 6,9 |
| or_062 | Porte de Clichy, boucle de la ligne 13 (250 m, tronçon) | M13 au-dessus de M14 | mcl_eq_074 | 8 croisements de 26 à 189 m, layer_osm et profondeur_type, accord : 23,0 à 23,2 / 6,1 à 6,6. Tronçon motivé : le tunnel passe sous plusieurs voies de la boucle. Un groupe à 318–323 m reste hors du rayon. |

Ordres écrits nouveaux qui ne créent aucune contrainte, faute de croisement en plan dans le rayon :
- Strasbourg - Saint-Denis, M8 au-dessus de M9 (bvd_eq_009, 012, 010) : croisements à 841 m et plus. Les stations
  sont superposées à l'aplomb, mais les tracés ne se croisent pas en plan.
- Arts et Métiers, M3 au-dessus de M11 (bvd_eq_036, tableau de niveaux sans référence) : premier croisement à 514 m.
  Le raccordement de service (bvd_eq_033 à 035) passe au-dessus de la M11 et sous la M3 ; c'est cohérent, mais ce
  n'est pas une voie de ligne.
- Bastille, M1 au-dessus de M8 (bas_eq_057 : station M8 « la plus profonde ») : premier croisement à 1 446 m.

Il faudrait pour ces trois lieux un écart écrit entre les deux rails.

Faits nouveaux ajoutés comme recoupement à des candidats non jugés :
- or_024 (Réaumur) : bvd_eq_031, bvd_eq_030 ;
- or_034 (Bastille M5/M8) : bas_eq_057 ;
- or_035 (Denfert M4/M6) : den_eq_038 ;
- or_036 (Denfert RER B/M6) : den_eq_028, den_eq_029.

Faits concordants avec des candidats déjà jugés, que je n'ai pas modifiés :
- slo_eq_053 (M14 sous M12 avant Madeleine) avec or_002 ;
- bvd_eq_010 (L4 au-dessus de L8) avec or_021 ;
- hl_089 et ist_eq_037 (M8 plus bas que M13 aux Invalides) avec or_050. or_050 n'est pas jugé, mais ces deux faits
  parlent des stations parallèles, sans croisement en plan ; or_050 porte sur le croisement de l'esplanade, à
  170 m. Je ne les y ai pas ajoutés.

## 3. Le croisement M14 × RER A au sud de Saint-Lazare (or_055), à charge et à décharge

**Où sont les croisements.** Au sud de Saint-Lazare, M14 et RER A ne se croisent qu'en un seul groupe : 237, 238,
648 et 649, en x = 650 346, y = 6 864 021.
- C'est à 165 m au sud-ouest du nœud de station M14 de Saint-Lazare et à 505 m de Madeleine.
- C'est au même point que le croisement M14 × M9 (85, 86) : M9 et RER A y sont parallèles sous le boulevard
  Haussmann, à 110 m de la station Saint-Augustin.
- Il n'existe aucun second croisement M14 × RER A plus au sud dans les 1 300 m autour de Saint-Lazare.
- La phrase et ce croisement désignent donc le même lieu.

**La phrase (slo_eq_051).**
- Wikipédia FR, page de la ligne 14, révision 241090211, paragraphe sans référence. Texte : « la ligne passe sous
  les lignes 3 et 13 puis se dirige en pente vers le sud, en tréfonds d'immeubles, sous les tunnels de la ligne A
  du RER et de la ligne 9 du métro ».
- Elle donne un ordre, pas de hauteur. Elle dit aussi que la ligne 14 descend vers le sud après la station.

**À charge (pour la phrase).**
- Le `layer` d'OpenStreetMap va dans le même sens : M14 en −6, RER A en −5.
- Dans le même passage, l'ordre M9 au-dessus de M14 est vrai d'après les cotes (M9 vers 23 m, M14 vers 12 m), et
  M3 et M13 au-dessus de M14 aussi.
- Le modèle actuel suit la phrase (13,5 / 7,8), mais seulement parce qu'il applique la garde du `layer`.

**À décharge (contre la phrase).**
- Cotes écrites de la ligne 14 :
  - rail à Saint-Lazare 13,82 ± 2,42 m (ap_006, étude d'impact Eole de 2018, profondeur 19,18 m, repère non écrit) ;
  - Madeleine 8,05 ± 1,42 m (cp_m10m14_055).
  - Entre les deux, une interpolation linéaire donne environ 12,2 m au croisement. Le dossier
    croisement_rer_a_m14.md donne 12,7 ± 2,4 m.
- Cotes écrites du RER A :
  - Auber 2,36 ± 1,12 m ;
  - sous Saint-Augustin, ec_004 (jugé accord) : rail M9 23,00 et RER A 6,40 sur la même coupe (notices RER 1965 et
    1967), soit 16,60 m d'écart ; avec l'appui de la ligne 9, le RER A y est vers 6,8 ± 1,6 m ;
  - le croisement est entre ces deux points : RER A vers 5,75 ± 1,95 m.
- Les cotes placent donc la ligne 14 environ 6,9 ± 3,1 m au-dessus du RER A. La phrase exige l'inverse, avec au
  moins 5,75 m de garde : c'est une contradiction à 4,1 sigmas avec ec_004, à 2,0 sigmas sans.
- Pour que la phrase soit vraie, la ligne 14 devrait être vers 0 m à 165 m de la station, soit une descente de près
  de 14 m. Avec une pente maximale de 40 ‰ comptée depuis le bout du quai, cela dépasse ce qui est possible sur
  cette distance.

**Ce qui reste ouvert.**
- Le repère de la profondeur de 19,18 m n'est pas écrit.
- ec_004 est une coupe du projet du RER (1965–1967).
- Deux lectures sont possibles : l'auteur du paragraphe a pu confondre avec le RER E, que l'étude d'impact place
  sous la ligne 14 près de là (slo_eq_055, ec_008) ; ou bien la cote de Saint-Lazare ne porte pas sur le rail.
- Je n'ai rien tranché. or_055 est un candidat ; il contredit la levée testée par l'essai B (D-027.3). Le
  Vérificateur et le coordinateur décideront entre la phrase (sans référence, d'accord avec le `layer`) et les cotes
  (trois chaînes écrites, dont un écart vérifié).

## 4. Tests durcis (tests/test_written_orders.py)

(a) **`test_batch_only_contradicted_or_layer`**. Il exige maintenant :
- une contradiction ;
- ou un accord dont toutes les sources sont dans {layer_osm, layer_osm_contradictoire, classe_osm, profondeur_type} ;
- ou un ordre non fixé (« indetermine ») dont les sources sont dans cet ensemble plus {indetermine, retire:…}.

Il refuse tout accord qui contient « indetermine », « texte » ou « ancrages », et vérifie la réciproque : un accord
fondé sur un texte n'est pas candidat. Le module applique la même règle (`candidate()`). Aucun des 54 anciens
candidats n'en sort.

(b) **`test_branche_dans_croisements_apres_topologue`** est remplacé par
`test_plugged_in_crossings_behavior`. Ce test appelle `crossings()` sur deux segments qui se croisent et
vérifie le comportement :
- `layer` seul : M12 au-dessus ;
- ordre écrit vérifié : M8 au-dessus, source « texte », `written_order` rempli, garde calculée sur le nouvel ordre ;
- ordre hors du lieu écrit : sans effet ;
- ordre du Topologue contraire (fichier dans tmp) : non écrasé ;
- option `--trial-orders`.

(c) **`test_place_honest_on_real_batch`**. Sur le lot réel :
- aucun croisement des deux lignes entre le rayon et le rayon + 50 m (le rayon ne coupe pas un groupe) ;
- les croisements dans le rayon forment un seul groupe (liaison 150 m), sauf pour un tronçon écrit et motivé
  (`span`).

Ce test a trouvé trois rayons qui coupaient un groupe : or_006 (450 → 300 m), or_008 (250 → 300 m) et or_053
(250 → 300 m). Ils sont corrigés ; aucun n'était jugé. Trois candidats sont marqués comme tronçons, avec motif :
or_016 (boulevard Haussmann), or_023 (ouvrage commun des Grands Boulevards) et or_053 (gare souterraine de Gare de
Lyon). or_062 l'est aussi (boucle de la ligne 13).

Ajouts :
- `test_identifiers_stable` : un candidat déjà écrit garde son identifiant. Les 19 ordres jugés gardent le leur ;
  vérifié.
- `test_inventory_complete` couvre les nouveaux lieux.

## 5. Miromesnil (ec_012), Jussieu, suspension d'un ordre écrit

- **ec_012** (candidat, lot `ecarts_entre_lignes`) : quai M9 25,31 (dla_eq_039) − quai M13 19,35 (dla_eq_036),
  même planche du bulletin RATP de mai-juillet 1973 (PDF p. 10), repère non écrit et non converti. Au rail :
  5,96 m (M9 au-dessus), sigma 0,59 = racine(0,5² + 2 × 0,1² + 0,29²), où 0,29 est le désaccord entre 25,31 et
  « au niveau » de 25,60 dans le texte. Les cotes « rail » (24,48 ; 18,50) ont un objet supposé : elles ne sont
  pas comptées (5,98 m, concordant). Le modèle de production actuel donne 0,96 m, soit −5,00 m (8,4 sigmas).
  Explication : dans ce calcul, les croisements M9 × M13 (26 et 83) sont « indetermine », sans garde, et aucune des
  deux stations n'a d'appui. L'ordre écrit or_041 (M9 au-dessus de M13), une fois appliqué, impose 5,75 m :
  compatible avec ec_012.
- **Jussieu** : « au même niveau » est écrit en mots, sans cote (dla_eq_008, dla_eq_009) : rangé dans les écartés,
  ce n'est pas un écart. Le modèle donne M7 20,59 (level OSM −3 × 4,2 m, `floor_level_converted`) et M10 23,46
  (`heuristic`) : M10 est 2,87 m plus haut que M7, sans appui ni sur l'une ni sur l'autre.
- **Suspension** (`crossing_orders.SUSPENDED_ORDERS`, vide ; option `--suspend-orders`, inactive par
  défaut). Garde-fou recalculé à chaque fois avec les appuis vérifiés et les pseudo-appuis tirés des écarts
  vérifiés. Pour or_055, avec les données du moment : 4,15 sigmas au plus faible des 4 croisements (2,01 sans les
  pseudo-appuis de ec_004). Les croisements reviennent à `layer_osm`, puis `LIFTED_ORDERS` les lève. Constat :
  or_055 a déjà un verdict « accord » (27 ordres retenus).

## 6. Corrections du Vérificateur appliquées après verdict (D-028.4)

Le verdict « accord » porte sur la lecture des phrases. Les corrections ci-dessous viennent du Vérificateur lui-même
(`reports/verification/ancrages_ordres_ecrits_nuit.md`).
- **or_062.** L'ordre est limité aux croisements de la boucle de la ligne 13 (327 et 328, voie osm:way:550499889).
  Le champ `span` reprend les mots de la source : « sous la boucle de la ligne 13 ». Les croisements 225 à 228,
  330 et 450 ne sont plus contraints par cet ordre.
- **or_060.** La citation qui porte l'ordre est la phrase des nouvelles voies (« plongent… puis sous l'ancienne
  Petite Ceinture »). La citation propre au fait mcl_eq_035 est gardée à part (`fact_quote`).
- **Mécanisme nouveau.** Un ordre qui cite des `tracks` ne vaut que pour les croisements de ces voies, dans
  `altitudes.written_orders_verified` comme dans le lot. or_016, or_023 et or_053 citent maintenant leurs voies, sans
  changement de croisements.
- **Tests renforcés.**
  - Tronçon : les croisements contraints doivent être exactement ceux des voies citées.
  - Garde : rendue probante par un réseau métro × RER.
  - La règle est exercée sur le cas « accord + ancrages ».
