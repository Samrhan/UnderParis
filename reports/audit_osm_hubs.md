# Audit OSM : intérieurs des grands pôles et des autres stations

Généré par `uv run python -m pipeline.adapters.osm_hubs` le 2026-12-12. Source : OpenStreetMap via Overpass (ODbL, republiable avec attribution), une requête par grand pôle, bruts dans `data/raw/osm/poles_<pole>.json` (+ `.sha256`, `.overpassql`, `.meta.json`) ; les autres stations du modèle sont extraites par lots (`poles_lot_<nn>.json`, section dédiée en fin de rapport). Rien n'est corrigé : comptes et incohérences portent sur les tags tels quels.

## Méthode

- Emprise : rectangle englobant les points des stations du modèle (`rail_stations.parquet`) élargi de 150 m, converti en WGS84 et arrondi vers l'extérieur (1e-4°). Les points du modèle sont des centres de quais : un quai RER de 225 m dépasse peu l'emprise, mais les accès lointains et les correspondances longues (La Défense, Saint-Lazare vers Haussmann) peuvent en sortir.
- Requête : même contenu que celle du pilote (`railway`, `public_transport`, `indoor`, `level`, `highway` footway/steps/corridor/elevator/pedestrian, `conveying`, `entrance`, `tunnel`) plus `room=*`, `area=yes` nommées et relations `type=level|site`, avec les relations parentes.
- Natures (colonne `nature`, déduite des tags) : `space_polygonal` (way fermée indoor=room/area/corridor ou room=*), `corridor` (highway=corridor, ou footway/pedestrian avec level, indoor, tunnel, covered ou layer<0), `stair` (highway=steps hors surface), `escalator` (conveying), `elevator` (highway=elevator, elevator=yes, indoor=elevator), `platform_polygon`/`platform_line`/`platform_point` (railway ou public_transport=platform, hors bus et tram), `access` (railway=subway_entrance/train_station_entrance), `inner_gate` (nœud entrance=* avec level, indoor ou door, sans adresse ; les entrées d'immeubles et de commerces sont exclues). Les footways et escaliers sans aucun indice de sous-sol sont `walkway_surface` et `stair_surface`, hors comptes d'intérieur.
- `level` exploitable : valeur numérique, liste « a;b » ou plage « a-b ».
- Lignes des quais : attribution de l'agent (2 quais, justifiée), sinon table réseau `network_platforms.parquet`, sinon tags (`lines:train`, `route_ref`, `network` RER ou Métro quand le pôle n'a qu'une ligne de ce mode), sinon station du modèle unique à moins de 40 m.
- Correspondance tracée : les quais des deux lignes sont dans une même composante du graphe piéton (ways piétonnes reliées par nœuds partagés ; quai raccordé par nœud partagé ou extrémité de way à moins de 3 m). Accès relié : nœud d'accès sur une way piétonne.
- Échelle des niveaux : pour chaque paire de lignes du pôle dont les quais portent un `level` et dont les rails modélisés (`data/interim/model/z_rail.parquet`, cote médiane à moins de 120 m du point de station) diffèrent de plus de 4 m, sans quai commun, on regarde si la plus basse a le level le plus bas. Toutes concordantes : échelle commune ; lignes de cotes différentes au même level : levels locaux probables. Paires dans une même station et entre stations du complexe jugées séparément.
- Groupe : « comme le pilote » si couloirs+espaces >= 40, liaisons verticales >= 15, part level >= 50 %, quais polygonaux pour au moins 60 % des lignes, et au moins la moitié des correspondances tracées (le pilote, recalculé par ces règles, y entre : 418 couloirs et espaces, 202 liaisons verticales, 6/8 lignes à quai polygonal, 21/28 correspondances) ; « en partie » si au moins 2 accès et 3 liaisons verticales ; sinon « trop pauvre ». Règle de l'agent, seuils choisis d'après le pilote.

## Synthèse

| pôle | groupe | objets d'intérieur | part à level | correspondances tracées | échelle des niveaux (indice principal) |
|---|---|---|---|---|---|
| gare_de_lyon | modélisable comme le pilote | 884 | 98% | 3/6 | lignes trop proches en cote (< 4 m) pour juger |
| gare_du_nord | modélisable comme le pilote | 1266 | 99% | 15/15 | dans une même station : échelle commune (1/1 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) |
| saint_lazare_auber_opera | modélisable comme le pilote | 1493 | 93% | 28/36 | dans une même station : échelle commune (8/8 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) |
| montparnasse_bienvenue | modélisable comme le pilote | 872 | 98% | 6/6 | lignes trop proches en cote (< 4 m) pour juger |
| gare_de_l_est | modélisable comme le pilote | 539 | 98% | 3/3 | dans une même station : échelle commune (2/2 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) |
| la_defense | modélisable comme le pilote | 1175 | 99% | 3/3 | dans une même station : échelle commune (2/2 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) |
| nation | modélisable en partie (accès et liaisons seulement) | 38 | 39% | 10/10 | dans une même station : échelle commune (3/3 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) |
| republique | modélisable comme le pilote | 249 | 68% | 10/10 | dans une même station : échelle commune (6/6 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) |
| charles_de_gaulle_etoile | modélisable en partie (accès et liaisons seulement) | 39 | 28% | 6/6 | dans une même station : échelle commune (5/5 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) |
| saint_michel_notre_dame | modélisable en partie (accès et liaisons seulement) | 275 | 88% | 3/6 | dans une même station : échelle commune (1/1 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) |
| bibliotheque_francois_mitterrand | modélisable comme le pilote | 539 | 99% | 1/1 | dans une même station : échelle commune (1/1 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) |
| invalides | modélisable comme le pilote | 172 | 95% | 3/3 | dans une même station : mixte (2/3 paires concordantes avec l'ordre des cotes du modèle, 1 au même level, 0 inversées) |

## 1. gare_de_lyon

Stations du modèle : gare_de_lyon ; lignes : M1, M14, RER A, RER D. Emprise (sud, ouest, nord, est) : (48.842, 2.3717, 48.8473, 2.3764). Requête : cache.

**Groupe : modélisable comme le pilote** (couloirs+espaces 542, liaisons verticales 173, part level 98%, lignes à quai polygonal 3/4, correspondances tracées 3/6).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 199 | 199 |
| couloirs (lignes) | 343 | 339 |
| escaliers fixes | 75 | 68 |
| escaliers mécaniques | 77 | 77 |
| trottoirs roulants | 0 | 0 |
| ascenseurs | 21 | 21 |
| quais polygonaux | 22 | 19 |
| quais en ligne | 0 | 0 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 56 | 54 |
| portes intérieures (entrance + level/indoor/door) | 91 | 90 |

Part des objets d'intérieur à `level` exploitable : 867/884 (98%). `indoor=*` : yes 394, column 283, room 164, area 28, no 18, wall 11, corridor 11, level 7, construction 2.

Niveaux présents (valeur : nombre d'objets) : `-6` (2), `-5` (6), `-4` (76), `-3` (191), `-2` (579), `-1.5` (6), `-1` (69), `-0.5` (3), `0` (724), `0.5` (9), `1` (942), `2` (48).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M1 | 3 | 0 | 0 | – | -2 |
| M14 | 0 | 0 | 0 | – | – |
| RER A | 15 | 0 | 0 | -3, 1 | -3 |
| RER D | 5 | 0 | 0 | -3, 1 | -3 |

Ce qui manque : quais sans polygone pour M14 ; correspondances non tracées : M1-M14, M14-RER A, M14-RER D ; quais sans ligne attribuée : 1 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 20, proximite 1.

Lignes dont un quai rejoint un accès par le graphe : M1 oui, M14 quai absent, RER A oui, RER D oui. Accès sur une way piétonne : 56/56 ; 34 composantes piétonnes.

Incohérences de level : 12 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 3595689635, 3679509351, 3595689413, 6757091767, 3682215230, 3958355655).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : gare_de_lyon M1 : level –, z modèle 26.0 m (prof. 8.7 m) ; gare_de_lyon M14 : level –, z modèle 17.6 m (prof. 16.2 m) ; gare_de_lyon RER A : level -3, 1, z modèle 14.8 m (prof. 23.3 m) ; gare_de_lyon RER D : level -3, 1, z modèle 25.5 m (prof. 13.5 m).

Échelle des niveaux : lignes trop proches en cote (< 4 m) pour juger ; `level:ref` 58, `repeat_on` 18, relations level 0.

Lecture de l'agent : intérieur riche (salles et couloirs à level, 58 `level:ref`) mais la gare SNCF de surface (levels 0 à 2, quais « Voies I et J »… level 1) est dans l'emprise : filtrer level >= 0 pour le sous-sol. Aucun quai M14 dans OSM ; M1 a des quais polygonaux sans level (layer -2). RER A et D partagent les quais « Voies 1 et 3 » et « 2 et 4 » (level -3). La cote z_rail du RER D à 120 m (25,6 m) mêle sans doute la rampe d'accès : elle ne contredit pas le partage des quais. Échelle : un seul repère (level -3 du RER) ; probablement commune à la station (quais SNCF level 1 au-dessus du hall 0).

## 2. gare_du_nord

Stations du modèle : gare_du_nord, paris_gare_du_nord, magenta, la_chapelle ; lignes : M2, M4, M5, RER B, RER D, RER E. Emprise (sud, ouest, nord, est) : (48.8784, 2.3537, 48.8858, 2.3625). Requête : cache.

**Groupe : modélisable comme le pilote** (couloirs+espaces 837, liaisons verticales 283, part level 99%, lignes à quai polygonal 6/6, correspondances tracées 15/15).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 273 | 273 |
| couloirs (lignes) | 564 | 564 |
| escaliers fixes | 129 | 126 |
| escaliers mécaniques | 98 | 98 |
| trottoirs roulants | 0 | 0 |
| ascenseurs | 56 | 55 |
| quais polygonaux | 48 | 46 |
| quais en ligne | 0 | 0 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 54 | 51 |
| portes intérieures (entrance + level/indoor/door) | 44 | 44 |

Part des objets d'intérieur à `level` exploitable : 1257/1266 (99%). `indoor=*` : yes 675, column 296, room 222, door 115, area 34, corridor 34, wall 32, level 10, no 9.

Niveaux présents (valeur : nombre d'objets) : `-7` (136), `-6` (32), `-5` (70), `-4` (70), `-3` (630), `-2` (892), `-1.5` (2), `-1` (454), `0` (1662), `0.5` (3), `1` (271), `2` (44).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M2 | 2 | 0 | 0 | – | 1 |
| M4 | 2 | 0 | 0 | -2 | -2 |
| M5 | 2 | 0 | 0 | -3 | -3 |
| RER B | 6 | 0 | 0 | -3, 0 | – |
| RER D | 6 | 0 | 0 | -3, 0 | – |
| RER E | 2 | 0 | 0 | -7 | -7 |

Ce qui manque : tous les quais ont un polygone ; toutes les correspondances sont tracées ; quais sans ligne attribuée : 28 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 19, proximite 1.

Lignes dont un quai rejoint un accès par le graphe : M2 oui, M4 oui, M5 oui, RER B oui, RER D oui, RER E oui. Accès sur une way piétonne : 49/54 ; 59 composantes piétonnes.

Incohérences de level : 29 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6790168074, 6790169424, 6790339870, 6790339871, 6790339872, 3232278480) ; 5/224 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : gare_du_nord M4 : level -2, z modèle 47.3 m (prof. 5.5 m) ; gare_du_nord M5 : level -3, z modèle 40.6 m (prof. 16.3 m) ; la_chapelle M2 : level –, z modèle 56.6 m (prof. -2.9 m) ; magenta RER E : level -7, z modèle 26.7 m (prof. 30.0 m) ; paris_gare_du_nord RER B : level -3, 0, z modèle 41.1 m (prof. 17.1 m) ; paris_gare_du_nord RER D : level -3, 0, z modèle 41.1 m (prof. 17.1 m).

Échelle des niveaux : dans une même station : échelle commune (1/1 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; entre stations du complexe : échelle commune (6/6 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; `level:ref` 6, `repeat_on` 45, relations level 0.

## 3. saint_lazare_auber_opera

Stations du modèle : saint_lazare, haussmann_saint_lazare, auber, opera, havre_caumartin, saint_augustin ; lignes : M3, M7, M8, M9, M12, M13, M14, RER A, RER E. Emprise (sud, ouest, nord, est) : (48.8685, 2.3194, 48.8771, 2.3346). Requête : cache.

**Groupe : modélisable comme le pilote** (couloirs+espaces 1024, liaisons verticales 294, part level 93%, lignes à quai polygonal 8/9, correspondances tracées 28/36).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 505 | 505 |
| couloirs (lignes) | 519 | 470 |
| escaliers fixes | 144 | 139 |
| escaliers mécaniques | 125 | 120 |
| trottoirs roulants | 1 | 1 |
| ascenseurs | 25 | 20 |
| quais polygonaux | 40 | 39 |
| quais en ligne | 2 | 0 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 89 | 51 |
| portes intérieures (entrance + level/indoor/door) | 43 | 43 |

Part des objets d'intérieur à `level` exploitable : 1388/1493 (93%). `indoor=*` : yes 551, room 298, corridor 143, wall 80, area 61, no 26, door 17, level 12, column 2.

Niveaux présents (valeur : nombre d'objets) : `-7` (327), `-6` (105), `-5` (338), `-4` (292), `-3` (254), `-2.5` (13), `-2` (258), `-1.5` (2), `-1` (470), `-0.5` (4), `0` (664), `1` (765), `2` (3), `3` (4), `4` (1), `5` (4), `6` (6), `8` (6), `9` (1).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M3 | 4 | 0 | 0 | -2 | -2 |
| M7 | 2 | 2 | 0 | -3 | -1, -3 |
| M8 | 4 | 0 | 0 | -5, -2 | -2, -5 |
| M9 | 0 | 0 | 0 | – | – |
| M12 | 4 | 0 | 0 | -3, -2 | -2 |
| M13 | 2 | 0 | 0 | -4 | -2 |
| M14 | 14 | 0 | 0 | -5, -4, 1 | -5 |
| RER A | 2 | 0 | 0 | -5 | -5 |
| RER E | 2 | 0 | 0 | -7 | -5 |

Ce qui manque : quais sans polygone pour M9 ; correspondances non tracées : M3-M9, M7-M9, M8-M9, M9-M12, M9-M13, M9-M14, M9-RER A, M9-RER E ; quais sans ligne attribuée : 6 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 36.

Lignes dont un quai rejoint un accès par le graphe : M3 oui, M7 oui, M8 oui, M9 quai absent, M12 oui, M13 oui, M14 oui, RER A oui, RER E oui. Accès sur une way piétonne : 88/89 ; 23 composantes piétonnes.

Incohérences de level : 17 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 3883369587, 6822905330, 6822905331, 6830798905, 6830798906, 2889627334) ; 23/259 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 1 objets piétons `tunnel=*` à `level` > 0 ; `level` non numérique : `-3;-1;` (1) ; 1/25 ascenseurs à `level` unique (niveaux desservis non dits).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : auber RER A : level -5, z modèle 7.2 m (prof. 26.9 m) ; haussmann_saint_lazare RER E : level -7, z modèle -1.3 m (prof. 34.4 m) ; havre_caumartin M3 : level -2, z modèle 27.6 m (prof. 5.0 m) ; havre_caumartin M9 : level –, z modèle 22.3 m (prof. 10.0 m) ; opera M3 : level -2, z modèle 29.8 m (prof. 5.9 m) ; opera M7 : level -3, z modèle 24.0 m (prof. 10.9 m) ; opera M8 : level -5, -2, z modèle 18.1 m (prof. 17.5 m) ; saint_augustin M9 : level –, z modèle 22.0 m (prof. 10.0 m) ; saint_lazare M12 : level -3, -2, z modèle 19.3 m (prof. 13.3 m) ; saint_lazare M13 : level -4, z modèle 21.8 m (prof. 10.1 m) ; saint_lazare M14 : level -5, -4, 1, z modèle 5.9 m (prof. 27.2 m) ; saint_lazare M3 : level -2, z modèle 27.4 m (prof. 4.4 m).

Échelle des niveaux : dans une même station : échelle commune (8/8 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; entre stations du complexe : échelle commune avec écarts (24/27 paires concordantes avec l'ordre des cotes du modèle, 3 au même level, 0 inversées) ; ex. RER A (z 7.2, level -5) / M8 (z 18.1, level -5) ; M12 (z 19.3, level -3) / M7 (z 24.0, level -3) ; M14 (z 5.9, level -5) / M8 (z 18.1, level -5) ; `level:ref` 5, `repeat_on` 27, relations level 0.

## 4. montparnasse_bienvenue

Stations du modèle : montparnasse_bienvenue ; lignes : M4, M6, M12, M13. Emprise (sud, ouest, nord, est) : (48.8405, 2.3178, 48.8453, 2.3275). Requête : cache.

**Groupe : modélisable comme le pilote** (couloirs+espaces 596, liaisons verticales 157, part level 98%, lignes à quai polygonal 4/4, correspondances tracées 6/6).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 283 | 283 |
| couloirs (lignes) | 313 | 309 |
| escaliers fixes | 91 | 83 |
| escaliers mécaniques | 51 | 49 |
| trottoirs roulants | 2 | 2 |
| ascenseurs | 15 | 15 |
| quais polygonaux | 18 | 18 |
| quais en ligne | 0 | 0 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 17 | 11 |
| portes intérieures (entrance + level/indoor/door) | 82 | 82 |

Part des objets d'intérieur à `level` exploitable : 852/872 (98%). `indoor=*` : column 304, room 221, yes 195, door 110, corridor 43, area 20, wall 9, no 5, level 5, steps 2.

Niveaux présents (valeur : nombre d'objets) : `-4` (12), `-3` (148), `-2` (218), `-1.5` (98), `-1` (354), `0` (743), `1` (375), `2` (774), `3` (8), `4` (12), `5` (33), `56` (1).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M4 | 2 | 0 | 0 | -2 | – |
| M6 | 2 | 0 | 0 | -2 | -2 |
| M12 | 4 | 0 | 0 | -3, -2 | – |
| M13 | 2 | 0 | 0 | -3 | – |

Ce qui manque : tous les quais ont un polygone ; toutes les correspondances sont tracées ; quais sans ligne attribuée : 8 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 10.

Lignes dont un quai rejoint un accès par le graphe : M4 oui, M6 oui, M12 oui, M13 oui. Accès sur une way piétonne : 17/17 ; 41 composantes piétonnes.

Incohérences de level : 9 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6858101753, 6609994710, 6858101754, 6609994709, 6631790738, 6638153409) ; 10/132 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 4 objets piétons `tunnel=*` à `level` > 0 ; 8 quais dont `level` et `layer` sont de signes opposés.

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : montparnasse_bienvenue M12 : level -3, -2, z modèle 39.1 m (prof. 9.1 m) ; montparnasse_bienvenue M13 : level -3, z modèle 41.2 m (prof. 7.2 m) ; montparnasse_bienvenue M4 : level -2, z modèle 42.0 m (prof. 7.3 m) ; montparnasse_bienvenue M6 : level -2, z modèle 42.0 m (prof. 10.3 m).

Échelle des niveaux : lignes trop proches en cote (< 4 m) pour juger ; `level:ref` 5, `repeat_on` 10, relations level 0.

Lecture de l'agent : intérieur riche ; échelle non jugeable par les cotes (les quatre lignes à moins de 4 m l'une de l'autre dans le modèle), mais M4 et M6 au level -2, M12/M13 au -3 avec levels -1,5 (salle d'échanges, trottoirs roulants) : échelle commune plausible. La gare SNCF (levels 1 à 5, une valeur 56 isolée) est dans l'emprise. 8 quais à level et layer de signes opposés : quais SNCF de surface.

## 5. gare_de_l_est

Stations du modèle : gare_de_l_est ; lignes : M4, M5, M7. Emprise (sud, ouest, nord, est) : (48.8749, 2.3557, 48.8779, 2.3607). Requête : cache.

**Groupe : modélisable comme le pilote** (couloirs+espaces 341, liaisons verticales 77, part level 98%, lignes à quai polygonal 3/3, correspondances tracées 3/3).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 192 | 192 |
| couloirs (lignes) | 149 | 145 |
| escaliers fixes | 60 | 58 |
| escaliers mécaniques | 10 | 9 |
| trottoirs roulants | 0 | 0 |
| ascenseurs | 7 | 6 |
| quais polygonaux | 18 | 18 |
| quais en ligne | 0 | 0 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 24 | 19 |
| portes intérieures (entrance + level/indoor/door) | 79 | 79 |

Part des objets d'intérieur à `level` exploitable : 526/539 (98%). `indoor=*` : yes 258, room 129, corridor 43, area 18, no 6, column 6, door 5, level 5, stairs 1, wall 1.

Niveaux présents (valeur : nombre d'objets) : `-5` (4), `-4` (26), `-3` (58), `-2.5` (7), `-2` (171), `-1.5` (9), `-1` (253), `0` (838), `1` (8), `2` (1).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M4 | 2 | 0 | 0 | -3 | -3 |
| M5 | 2 | 0 | 0 | -2 | -2 |
| M7 | 5 | 0 | 0 | -2, 0 | -2, -3 |

Ce qui manque : tous les quais ont un polygone ; toutes les correspondances sont tracées ; quais sans ligne attribuée : 9 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 9.

Lignes dont un quai rejoint un accès par le graphe : M4 oui, M5 oui, M7 oui. Accès sur une way piétonne : 24/24 ; 37 composantes piétonnes.

Incohérences de level : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6485923632, 2847425365, 3137314979, 6485923636) ; 6/67 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 1/7 ascenseurs à `level` unique (niveaux desservis non dits).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : gare_de_l_est M4 : level -3, z modèle 32.4 m (prof. 11.6 m) ; gare_de_l_est M5 : level -2, z modèle 39.0 m (prof. 5.5 m) ; gare_de_l_est M7 : level -2, 0, z modèle 38.3 m (prof. 6.8 m).

Échelle des niveaux : dans une même station : échelle commune (2/2 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; `level:ref` 0, `repeat_on` 13, relations level 0.

Lecture de l'agent : intérieur riche, quais des trois lignes polygonaux et reliés ; échelle commune (M4 -3 sous M5/M7 -2). Un quai M7 au level 0 : quai SNCF de surface mal rattaché par la table réseau ou erreur de tag, à écarter.

## 6. la_defense

Stations du modèle : la_defense_grande_arche ; lignes : M1, RER A, RER E. Emprise (sud, ouest, nord, est) : (48.8903, 2.2362, 48.8941, 2.2415). Requête : cache.

**Groupe : modélisable comme le pilote** (couloirs+espaces 776, liaisons verticales 287, part level 99%, lignes à quai polygonal 3/3, correspondances tracées 3/3).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 408 | 405 |
| couloirs (lignes) | 368 | 361 |
| escaliers fixes | 102 | 102 |
| escaliers mécaniques | 124 | 124 |
| trottoirs roulants | 0 | 0 |
| ascenseurs | 61 | 59 |
| quais polygonaux | 9 | 9 |
| quais en ligne | 0 | 0 |
| quais en point | 1 | 0 |
| accès voyageurs (railway=*_entrance) | 30 | 30 |
| portes intérieures (entrance + level/indoor/door) | 72 | 71 |

Part des objets d'intérieur à `level` exploitable : 1161/1175 (99%). `indoor=*` : room 283, area 72, column 69, corridor 68, door 64, wall 42, yes 41, level 9, no 5.

Niveaux présents (valeur : nombre d'objets) : `-7` (149), `-6` (215), `-5` (56), `-4` (88), `-3` (181), `-2` (477), `-1.5` (21), `-1` (468), `0` (329), `1` (103), `2` (128), `2.5` (7), `3` (21), `4` (4), `5` (1), `29` (1).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M1 | 4 | 0 | 1 | -3, -1 | -1, -3 |
| RER A | 4 | 0 | 0 | -4, -1 | -1, -4 |
| RER E | 1 | 0 | 0 | -7 | -5 |

Ce qui manque : tous les quais ont un polygone ; toutes les correspondances sont tracées ; quais sans ligne attribuée : 1 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 8, proximite 1.

Lignes dont un quai rejoint un accès par le graphe : M1 oui, RER A oui, RER E oui. Accès sur une way piétonne : 28/30 ; 51 composantes piétonnes.

Incohérences de level : 16 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 9456077940, 9456077945, 9456078004, 9456078009, 9466715753, 5994920468) ; 18/226 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 11 objets piétons `tunnel=*` à `level` > 0 ; 10/61 ascenseurs à `level` unique (niveaux desservis non dits).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : la_defense_grande_arche M1 : level -3, -1, z modèle 45.8 m (prof. 17.2 m) ; la_defense_grande_arche RER A : level -4, -1, z modèle 34.4 m (prof. 28.8 m) ; la_defense_grande_arche RER E : level -7, z modèle 23.4 m (prof. 35.4 m).

Échelle des niveaux : dans une même station : échelle commune (2/2 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; `level:ref` 11, `repeat_on` 25, relations level 0.

Lecture de l'agent : le pôle le plus détaillé (levels -7 à 5) ; le RER E (level -7) est sous le CNIT, en limite nord de l'emprise ; levels -1 des quais M1 et RER A : quais doublés par des objets de dalle (layer -1), à vérifier ; les levels sont ceux du quartier d'affaires (centre commercial, dalle au level 0), communs à tout le complexe.

## 7. nation

Stations du modèle : nation ; lignes : M1, M2, M6, M9, RER A. Emprise (sud, ouest, nord, est) : (48.8463, 2.3934, 48.8504, 2.3982). Requête : cache.

**Groupe : modélisable en partie (accès et liaisons seulement)** (couloirs+espaces 13, liaisons verticales 6, part level 39%, lignes à quai polygonal 5/5, correspondances tracées 10/10).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 0 | 0 |
| couloirs (lignes) | 13 | 3 |
| escaliers fixes | 2 | 1 |
| escaliers mécaniques | 2 | 0 |
| trottoirs roulants | 0 | 0 |
| ascenseurs | 2 | 2 |
| quais polygonaux | 8 | 7 |
| quais en ligne | 2 | 2 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 9 | 0 |
| portes intérieures (entrance + level/indoor/door) | 0 | 0 |

Part des objets d'intérieur à `level` exploitable : 15/38 (39%). `indoor=*` : no 5, yes 2.

Niveaux présents (valeur : nombre d'objets) : `-7` (10), `-5` (3), `-2` (13), `-1` (7), `0` (10), `6` (1).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M1 | 2 | 0 | 0 | -2 | -2 |
| M2 | 2 | 0 | 0 | -2 | -2 |
| M6 | 1 | 0 | 0 | -2 | -2 |
| M9 | 1 | 0 | 0 | – | – |
| RER A | 2 | 0 | 0 | -7 | -7 |

Ce qui manque : tous les quais ont un polygone ; toutes les correspondances sont tracées ; quais sans ligne attribuée : 2 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 8.

Lignes dont un quai rejoint un accès par le graphe : M1 oui, M2 oui, M6 oui, M9 oui, RER A oui. Accès sur une way piétonne : 9/9 ; 2 composantes piétonnes.

Incohérences de level : 1/1 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 1/2 ascenseurs à `level` unique (niveaux desservis non dits).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : nation M1 : level -2, z modèle 41.5 m (prof. 9.4 m) ; nation M2 : level -2, z modèle 40.8 m (prof. 9.9 m) ; nation M6 : level -2, z modèle 41.1 m (prof. 10.0 m) ; nation M9 : level –, z modèle 38.6 m (prof. 12.1 m) ; nation RER A : level -7, z modèle 24.8 m (prof. 26.4 m).

Échelle des niveaux : dans une même station : échelle commune (3/3 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées).

Lecture de l'agent : quais tracés (polygones, levels -2 pour M1/M2/M6, -7 pour le RER A) mais presque pas de couloirs ni de salles ; les « correspondances tracées » passent par 13 couloirs sans level : liaison topologique seulement.

## 8. republique

Stations du modèle : republique ; lignes : M3, M5, M8, M9, M11. Emprise (sud, ouest, nord, est) : (48.8658, 2.3607, 48.8694, 2.3672). Requête : cache.

**Groupe : modélisable comme le pilote** (couloirs+espaces 201, liaisons verticales 25, part level 68%, lignes à quai polygonal 5/5, correspondances tracées 10/10).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 120 | 116 |
| couloirs (lignes) | 81 | 42 |
| escaliers fixes | 23 | 0 |
| escaliers mécaniques | 2 | 1 |
| trottoirs roulants | 0 | 0 |
| ascenseurs | 0 | 0 |
| quais polygonaux | 10 | 10 |
| quais en ligne | 0 | 0 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 13 | 0 |
| portes intérieures (entrance + level/indoor/door) | 0 | 0 |

Part des objets d'intérieur à `level` exploitable : 169/249 (68%). `indoor=*` : yes 86, room 68, corridor 40, no 3.

Niveaux présents (valeur : nombre d'objets) : `-4` (17), `-3` (52), `-2` (73), `-1.5` (4), `-1` (65), `0` (74), `1` (4).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M3 | 3 | 0 | 0 | -3, -2 | -2, -3 |
| M5 | 2 | 0 | 0 | -2 | -2 |
| M8 | 2 | 0 | 0 | -2 | -2 |
| M9 | 3 | 0 | 0 | -2 | -2 |
| M11 | 2 | 0 | 0 | -4 | -4 |

Ce qui manque : tous les quais ont un polygone ; toutes les correspondances sont tracées ; quais sans ligne attribuée : 0 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 10.

Lignes dont un quai rejoint un accès par le graphe : M3 oui, M5 oui, M8 oui, M9 oui, M11 oui. Accès sur une way piétonne : 13/13 ; 10 composantes piétonnes.

Incohérences de level : `level` non numérique : `-1,-2` (1).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : republique M11 : level -4, z modèle 19.4 m (prof. 15.9 m) ; republique M3 : level -3, -2, z modèle 21.8 m (prof. 14.8 m) ; republique M5 : level -2, z modèle 28.7 m (prof. 8.1 m) ; republique M8 : level -2, z modèle 31.4 m (prof. 5.2 m) ; republique M9 : level -2, z modèle 28.7 m (prof. 8.1 m).

Échelle des niveaux : dans une même station : échelle commune (6/6 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; `level:ref` 0, `repeat_on` 0, relations level 4.

## 9. charles_de_gaulle_etoile

Stations du modèle : charles_de_gaulle_etoile ; lignes : M1, M2, M6, RER A. Emprise (sud, ouest, nord, est) : (48.8729, 2.2928, 48.8762, 2.2979). Requête : cache.

**Groupe : modélisable en partie (accès et liaisons seulement)** (couloirs+espaces 13, liaisons verticales 6, part level 28%, lignes à quai polygonal 4/4, correspondances tracées 6/6).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 2 | 0 |
| couloirs (lignes) | 11 | 0 |
| escaliers fixes | 0 | 0 |
| escaliers mécaniques | 5 | 0 |
| trottoirs roulants | 0 | 0 |
| ascenseurs | 1 | 1 |
| quais polygonaux | 8 | 8 |
| quais en ligne | 1 | 1 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 10 | 0 |
| portes intérieures (entrance + level/indoor/door) | 1 | 1 |

Part des objets d'intérieur à `level` exploitable : 11/39 (28%). `indoor=*` : yes 3, room 1, corridor 1.

Niveaux présents (valeur : nombre d'objets) : `-5` (8), `-3` (5), `-2` (28), `-1` (3), `0` (24), `12` (1).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M1 | 2 | 0 | 0 | -2 | -2 |
| M2 | 2 | 0 | 0 | -3 | -3 |
| M6 | 2 | 0 | 0 | -2 | -1, -2 |
| RER A | 2 | 0 | 0 | -5 | -5 |

Ce qui manque : tous les quais ont un polygone ; toutes les correspondances sont tracées ; quais sans ligne attribuée : 1 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 6, tags 2.

Lignes dont un quai rejoint un accès par le graphe : M1 oui, M2 oui, M6 oui, RER A oui. Accès sur une way piétonne : 10/10 ; 9 composantes piétonnes.

Incohérences de level : aucune relevée.

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : charles_de_gaulle_etoile M1 : level -2, z modèle 46.3 m (prof. 10.5 m) ; charles_de_gaulle_etoile M2 : level -3, z modèle 40.6 m (prof. 15.3 m) ; charles_de_gaulle_etoile M6 : level -2, z modèle 48.1 m (prof. 8.6 m) ; charles_de_gaulle_etoile RER A : level -5, z modèle 29.7 m (prof. 27.4 m).

Échelle des niveaux : dans une même station : échelle commune (5/5 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées).

Lecture de l'agent : quais tracés pour les quatre lignes (RER A au level -5, attribué par le tag network) mais intérieur quasi vide (11 couloirs sans level) ; levels cohérents avec l'ordre des profondeurs (M6 et M1 -2, M2 -3, RER A -5).

## 10. saint_michel_notre_dame

Stations du modèle : saint_michel, saint_michel_notre_dame, cluny_la_sorbonne, odeon ; lignes : M4, M10, RER B, RER C. Emprise (sud, ouest, nord, est) : (48.8497, 2.3372, 48.8548, 2.3478). Requête : cache.

**Groupe : modélisable en partie (accès et liaisons seulement)** (couloirs+espaces 156, liaisons verticales 85, part level 88%, lignes à quai polygonal 2/4, correspondances tracées 3/6).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 60 | 58 |
| couloirs (lignes) | 96 | 80 |
| escaliers fixes | 53 | 49 |
| escaliers mécaniques | 22 | 22 |
| trottoirs roulants | 0 | 0 |
| ascenseurs | 10 | 8 |
| quais polygonaux | 4 | 4 |
| quais en ligne | 2 | 2 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 21 | 14 |
| portes intérieures (entrance + level/indoor/door) | 7 | 6 |

Part des objets d'intérieur à `level` exploitable : 243/275 (88%). `indoor=*` : yes 41, corridor 31, no 18, room 14, area 13, level 5, door 4, wall 2.

Niveaux présents (valeur : nombre d'objets) : `-6` (43), `-5` (18), `-4` (26), `-3` (67), `-2.5` (12), `-2` (146), `-1` (137), `-0.5` (13), `0` (120), `1` (11), `3` (1), `7` (1).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M4 | 0 | 2 | 0 | -3 | -2 |
| M10 | 0 | 0 | 0 | – | – |
| RER B | 2 | 0 | 0 | -6 | – |
| RER C | 2 | 0 | 0 | -2 | -1 |

Ce qui manque : quais sans polygone pour M4, M10 ; correspondances non tracées : M4-M10, M10-RER B, M10-RER C ; quais sans ligne attribuée : 0 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 6.

Lignes dont un quai rejoint un accès par le graphe : M4 oui, M10 quai absent, RER B oui, RER C oui. Accès sur une way piétonne : 21/21 ; 10 composantes piétonnes.

Incohérences de level : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 1079716564) ; 3/71 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : cluny_la_sorbonne M10 : level –, z modèle 22.1 m (prof. 14.2 m) ; odeon M10 : level –, z modèle 21.1 m (prof. 14.1 m) ; odeon M4 : level -3, z modèle 20.7 m (prof. 14.5 m) ; saint_michel M4 : level -3, z modèle 17.4 m (prof. 16.8 m) ; saint_michel_notre_dame RER B : level -6, z modèle 9.3 m (prof. 24.4 m) ; saint_michel_notre_dame RER C : level -2, z modèle 26.9 m (prof. 8.5 m).

Échelle des niveaux : dans une même station : échelle commune (1/1 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; entre stations du complexe : échelle commune (4/4 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; `level:ref` 1, `repeat_on` 1, relations level 0.

Lecture de l'agent : intérieur partiel autour de Saint-Michel Notre-Dame (RER B -6, RER C -2, M4 -3) ; Cluny-La Sorbonne et Odéon n'ont ni quais ni intérieur dans OSM (aucun quai M10). Échelle commune entre Saint-Michel et le RER ; inconnue pour Cluny et Odéon.

## 11. bibliotheque_francois_mitterrand

Stations du modèle : bibliotheque_francois_mitterrand ; lignes : M14, RER C. Emprise (sud, ouest, nord, est) : (48.8275, 2.3746, 48.8313, 2.3799). Requête : cache.

**Groupe : modélisable comme le pilote** (couloirs+espaces 397, liaisons verticales 95, part level 99%, lignes à quai polygonal 2/2, correspondances tracées 1/1).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 102 | 102 |
| couloirs (lignes) | 295 | 293 |
| escaliers fixes | 51 | 51 |
| escaliers mécaniques | 27 | 26 |
| trottoirs roulants | 6 | 6 |
| ascenseurs | 17 | 16 |
| quais polygonaux | 5 | 5 |
| quais en ligne | 0 | 0 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 6 | 6 |
| portes intérieures (entrance + level/indoor/door) | 30 | 30 |

Part des objets d'intérieur à `level` exploitable : 535/539 (99%). `indoor=*` : yes 308, column 169, steps 81, corridor 49, room 35, area 24, wall 6, level 5, no 4, door 2.

Niveaux présents (valeur : nombre d'objets) : `-4` (2), `-3` (70), `-2.5` (132), `-2` (702), `-1.5` (33), `-1` (461), `-0.5` (37), `0` (251), `1` (23), `5` (2).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M14 | 2 | 0 | 0 | -3 | -2 |
| RER C | 3 | 0 | 0 | -1 | -1 |

Ce qui manque : tous les quais ont un polygone ; toutes les correspondances sont tracées ; quais sans ligne attribuée : 0 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 3, agent 2.

Attributions de l'agent (choix consigné) : way/319644590 -> M14 (BFM : level -3, sans tag de ligne, à 5 m du point M14 du modèle ; les quais RER C sont les relations « Quai A/B, C/D, E/F » (level -1) ; reseau_quais le donne RER C) ; way/319644591 -> M14 (BFM : idem, à 3 m du point M14).

Lignes dont un quai rejoint un accès par le graphe : M14 oui, RER C oui. Accès sur une way piétonne : 6/6 ; 20 composantes piétonnes.

Incohérences de level : 8 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 8959554653, 8709173073, 8959554652, 7232750224, 10886170038, 11222224065) ; 1/77 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : bibliotheque_francois_mitterrand M14 : level -3, z modèle 23.5 m (prof. 20.6 m) ; bibliotheque_francois_mitterrand RER C : level -1, z modèle 37.1 m (prof. 7.9 m).

Échelle des niveaux : dans une même station : échelle commune (1/1 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; `level:ref` 4, `repeat_on` 12, relations level 0.

Lecture de l'agent : intérieur riche (levels -3 à 1, beaucoup de -2,5 et -1,5) ; quais M14 = deux ways sans tag de ligne rattachées au RER C par la table réseau, réattribuées par l'agent (voir ci-dessus) ; échelle commune (M14 -3 sous RER C -1).

## 12. invalides

Stations du modèle : invalides ; lignes : M8, M13, RER C. Emprise (sud, ouest, nord, est) : (48.8586, 2.3115, 48.8642, 2.3168). Requête : cache.

**Groupe : modélisable comme le pilote** (couloirs+espaces 104, liaisons verticales 50, part level 95%, lignes à quai polygonal 3/3, correspondances tracées 3/3).

| nature | nombre | dont level exploitable |
|---|---|---|
| espaces polygonaux (salles, couloirs surfaciques) | 49 | 49 |
| couloirs (lignes) | 55 | 46 |
| escaliers fixes | 24 | 24 |
| escaliers mécaniques | 18 | 18 |
| trottoirs roulants | 0 | 0 |
| ascenseurs | 8 | 8 |
| quais polygonaux | 6 | 6 |
| quais en ligne | 0 | 0 |
| quais en point | 0 | 0 |
| accès voyageurs (railway=*_entrance) | 7 | 7 |
| portes intérieures (entrance + level/indoor/door) | 5 | 5 |

Part des objets d'intérieur à `level` exploitable : 163/172 (95%). `indoor=*` : room 35, yes 19, corridor 12, area 3, no 2, level 2, entrance 1, door 1.

Niveaux présents (valeur : nombre d'objets) : `-2` (141), `-1` (135), `0` (15), `1` (1).

| ligne | quais polygonaux | en ligne | en point | level des quais | layer |
|---|---|---|---|---|---|
| M8 | 2 | 0 | 0 | -2 | -1 |
| M13 | 2 | 0 | 0 | -2 | -1 |
| RER C | 2 | 0 | 0 | -1 | – |

Ce qui manque : tous les quais ont un polygone ; toutes les correspondances sont tracées ; quais sans ligne attribuée : 0 (souvent quais SNCF de surface ou doublons node/relation) ; attribution des quais par méthode : reseau_quais 6.

Lignes dont un quai rejoint un accès par le graphe : M8 oui, M13 oui, RER C oui. Accès sur une way piétonne : 7/7 ; 7 composantes piétonnes.

Incohérences de level : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 5988351931, 4217750729, 4217750696, 4217750763) ; 7/42 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu).

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : invalides M13 : level -2, z modèle 21.0 m (prof. 11.1 m) ; invalides M8 : level -2, z modèle 11.5 m (prof. 19.7 m) ; invalides RER C : level -1, z modèle 28.0 m (prof. 6.0 m).

Échelle des niveaux : dans une même station : mixte (2/3 paires concordantes avec l'ordre des cotes du modèle, 1 au même level, 0 inversées) ; ex. M8 (z 11.5, level -2) / M13 (z 21.0, level -2) ; `level:ref` 2, `repeat_on` 6, relations level 0.

Lecture de l'agent : intérieur moyen mais complet (salles et couloirs à level, quais polygonaux reliés) ; M8 et M13 au même level -2 alors que le modèle place M8 10 m plus bas : la cote z_rail de M8 (10,7 m) est suspecte, les deux lignes sont voisines en profondeur ; RER C au level -1, au-dessus. Échelle commune probable.

## Stations restantes (hors pilote et hors 12 pôles)

385 pôles générés depuis `rail_stations.parquet` (un par `station_id`, hors pilote chatelet, chatelet_les_halles, les_halles et hors stations des 12 pôles), téléchargés en 32 lots Overpass de 16 emprises au plus (`data/raw/osm/poles_lot_<nn>.json`, 214.1 Mo au total, serveur principal seulement) ; lots non extraits : aucun. Pôles extraits : 385/385.

### Méthode propre aux stations restantes

- Emprise : comme pour les 12 pôles (rectangle des points du modèle + 150 m, WGS84 arrondi vers l'extérieur).
- Regroupement (règle de l'agent) : deux `station_id` forment un même pôle si leurs points sont à moins de 400 m ET (même relation OSM `stop_area_group`, lue dans `network_stations.parquet`, OU même racine de nom : mots significatifs de l'un inclus dans ceux de l'autre, mots génériques « gare », « paris », « rer », articles et lettres retirés). La distance seule ne suffit pas : Mabillon et Saint-Germain-des-Prés sont à 89 m, Rennes et Saint-Placide à 135 m, sans correspondance. Identifiant du groupe : la station ayant le plus de lignes, puis l'identifiant le plus court. `display_name` : noms des stations joints par « - ».
- Lot : union des instructions de `query_hub` répétées pour chaque emprise (filtres et sorties identiques), précédées d'un commentaire `/* pole=… stations=… */` qui permet au rejeu de relire la composition du lot dans le cache. Lots formés par bissections successives des centres d'emprise (axe le plus long, médiane).
- Répartition locale : nœud ou way attribué à chaque pôle dont l'emprise (WGS84) intersecte sa géométrie ; relation, si la géométrie d'un de ses membres l'intersecte, ou si elle est parente directe d'un objet attribué (équivalent de `relation(bn/bw/br.o)`). Une relation parente peut ainsi porter sa géométrie complète (rendue pour un autre pôle du lot) là où une requête isolée ne l'aurait rendue que sans géométrie.
- Colonnes du tableau : comptes par `nature` (couloirs = lignes, espaces polygonaux = salles et couloirs surfaciques, accès = `railway=subway_entrance|train_station_entrance`) ; « piétons level<0 » = couloirs, escaliers, escaliers mécaniques, trottoirs roulants, ascenseurs, espaces dont un `level` est négatif, quais exclus ; escaliers à level = escaliers fixes et mécaniques à `level` exploitable ; quais à level = quais (polygone, ligne, point) à `level` exploitable ; groupe d'audit = même règle que pour les 12 pôles.

### Groupes de stations (9)

- `avenue_foch` : avenue_foch, porte_dauphine (Avenue Foch - Porte Dauphine) ; lignes M2, RER C ; avenue_foch / porte_dauphine : 280 m, stop_area_group 19909423
- `bir_hakeim` : bir_hakeim, champ_de_mars_tour_eiffel (Bir-Hakeim - Champ de Mars - Tour Eiffel) ; lignes M6, RER C ; bir_hakeim / champ_de_mars_tour_eiffel : 238 m, stop_area_group 19868006
- `gare_d_austerlitz` : gare_d_austerlitz, paris_austerlitz_rer (Gare d'Austerlitz - Paris Austerlitz RER) ; lignes M5, M10, RER C ; gare_d_austerlitz / paris_austerlitz_rer : 247 m, stop_area_group 7733221 et même racine de nom
- `javel` : javel, javel_andre_citroen (Javel - Javel - André Citroën) ; lignes M10, RER C ; javel / javel_andre_citroen : 93 m, stop_area_group 17190870 et même racine de nom
- `la_muette` : boulainvilliers, la_muette (Boulainvilliers - La Muette) ; lignes M9, RER C ; boulainvilliers / la_muette : 176 m, stop_area_group 19868007
- `pereire` : pereire, pereire_levallois (Pereire - Pereire - Levallois) ; lignes M3, RER C ; pereire / pereire_levallois : 129 m, stop_area_group 19868008 et même racine de nom
- `porte_maillot` : neuilly_porte_maillot, porte_maillot (Neuilly - Porte Maillot - Porte Maillot) ; lignes M1, RER C, RER E ; neuilly_porte_maillot / porte_maillot : 268 m, stop_area_group 7731379 et même racine de nom
- `thiais_orly` : pont_de_rungis_aeroport_d_orly, thiais_orly (Pont de Rungis Aéroport d'Orly - Thiais - Orly) ; lignes M14, RER C ; pont_de_rungis_aeroport_d_orly / thiais_orly : 110 m, stop_area_group 19858899
- `val_de_fontenay_rer_a` : val_de_fontenay, val_de_fontenay_rer_a (Val de Fontenay - Val-de-Fontenay (RER A)) ; lignes RER A, RER E ; val_de_fontenay / val_de_fontenay_rer_a : 29 m, stop_area_group 8080060 et même racine de nom

Stations hors complexe Châtelet-Les Halles mais dont le point est dans l'emprise du pilote : etienne_marcel, louvre_rivoli, pont_neuf ; elles ont leur propre pôle ici (leurs objets figurent aussi dans `pilot_objects`).

### Lots

| lot | pôles | Mo | téléchargé (UTC) | état |
|---|---|---|---|---|
| poles_lot_01 | 12 | 4.7 | 2026-12-12T21:35 | extrait |
| poles_lot_02 | 12 | 2.9 | 2026-12-12T21:37 | extrait |
| poles_lot_03 | 12 | 11.4 | 2026-12-12T21:38 | extrait |
| poles_lot_04 | 12 | 2.3 | 2026-12-12T21:40 | extrait |
| poles_lot_05 | 12 | 7.9 | 2026-12-12T21:41 | extrait |
| poles_lot_06 | 12 | 7.7 | 2026-12-12T21:43 | extrait |
| poles_lot_07 | 12 | 2.5 | 2026-12-12T21:45 | extrait |
| poles_lot_08 | 12 | 4.1 | 2026-12-12T21:48 | extrait |
| poles_lot_09 | 12 | 8.2 | 2026-12-12T21:51 | extrait |
| poles_lot_10 | 12 | 6.3 | 2026-12-12T21:52 | extrait |
| poles_lot_11 | 12 | 3.5 | 2026-12-12T21:56 | extrait |
| poles_lot_12 | 12 | 3.8 | 2026-12-12T21:57 | extrait |
| poles_lot_13 | 12 | 4.8 | 2026-12-12T22:00 | extrait |
| poles_lot_14 | 12 | 4.9 | 2026-12-12T22:02 | extrait |
| poles_lot_16 | 12 | 5.5 | 2026-12-12T22:07 | extrait |
| poles_lot_17 | 12 | 19.5 | 2026-12-12T22:11 | extrait |
| poles_lot_18 | 12 | 3.4 | 2026-12-12T22:12 | extrait |
| poles_lot_19 | 12 | 8.0 | 2026-12-12T22:14 | extrait |
| poles_lot_20 | 12 | 12.4 | 2026-12-12T22:16 | extrait |
| poles_lot_21 | 12 | 16.6 | 2026-12-12T22:17 | extrait |
| poles_lot_22 | 12 | 2.5 | 2026-12-12T22:18 | extrait |
| poles_lot_23 | 12 | 3.9 | 2026-12-12T22:20 | extrait |
| poles_lot_24 | 12 | 5.5 | 2026-12-12T22:22 | extrait |
| poles_lot_25 | 12 | 5.2 | 2026-12-12T22:23 | extrait |
| poles_lot_26 | 12 | 3.6 | 2026-12-12T22:25 | extrait |
| poles_lot_27 | 12 | 7.4 | 2026-12-12T22:29 | extrait |
| poles_lot_28 | 12 | 9.4 | 2026-12-12T22:30 | extrait |
| poles_lot_29 | 12 | 5.5 | 2026-12-12T22:32 | extrait |
| poles_lot_30 | 12 | 6.8 | 2026-12-12T22:34 | extrait |
| poles_lot_31 | 12 | 11.9 | 2026-12-12T22:35 | extrait |
| poles_lot_32 | 13 | 7.2 | 2026-12-12T22:39 | extrait |
| poles_lot_33 | 12 | 4.5 | 2026-12-12T22:41 | extrait |

Échecs consignés de lots sans brut (`_echecs.jsonl`) ; leurs pôles ont été replanifiés dans un lot suivant au rejeu `--network` : poles_lot_15 2026-12-12T22:04 (HTTP 502, HTTP 502).

### Synthèse par pôle

| pôle | nom | lignes | couloirs | escaliers | esc. méca. | ascenseurs | espaces polyg. | accès | piétons level<0 | escaliers à level | quais à level | groupe d'audit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abbesses | Abbesses | M12 | 5 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| aime_cesaire | Aimé Césaire | M12 | 3 | 1 | 1 | 1 | 0 | 3 | 4 | 1/2 | – | modélisable en partie (accès et liaisons seulement) |
| alesia | Alésia | M4 | 4 | 0 | 1 | 0 | 0 | 6 | 0 | 0/1 | 0/1 | trop pauvre |
| alexandre_dumas | Alexandre Dumas | M2 | 1 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| alma_marceau | Alma-Marceau | M9 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | – | 2/2 | trop pauvre |
| anatole_france | Anatole France | M3 | 2 | 1 | 1 | 0 | 0 | 4 | 3 | 1/2 | – | trop pauvre |
| antony | Antony | RER B | 1 | 0 | 2 | 0 | 0 | 7 | 0 | 0/2 | 6/6 | trop pauvre |
| anvers | Anvers | M2 | 11 | 0 | 0 | 0 | 1 | 1 | 2 | – | – | trop pauvre |
| arcueil_cachan | Arcueil - Cachan | RER B | 11 | 4 | 1 | 2 | 0 | 5 | 0 | 0/5 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| argentine | Argentine | M1 | 1 | 0 | 0 | 0 | 0 | 2 | 0 | – | 4/4 | trop pauvre |
| arts_et_metiers | Arts et Métiers | M3, M11 | 11 | 0 | 0 | 0 | 2 | 5 | 1 | – | – | trop pauvre |
| assemblee_nationale | Assemblée Nationale | M12 | 7 | 2 | 0 | 0 | 2 | 3 | 0 | 0/2 | 0/2 | trop pauvre |
| aubervilliers_pantin_quatre_chemins | Aubervilliers - Pantin - Quatre Chemins | M7 | 3 | 0 | 2 | 0 | 0 | 5 | 3 | 0/2 | – | trop pauvre |
| aulnay_sous_bois | Aulnay-sous-Bois | RER B | 9 | 18 | 5 | 8 | 20 | 6 | 47 | 23/23 | 3/4 | modélisable en partie (accès et liaisons seulement) |
| avenue_du_president_kennedy_maison_de_radio_france | Avenue du Président Kennedy - Maison de Radio-France | RER C | 22 | 4 | 2 | 4 | 7 | 3 | 0 | 6/6 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| avenue_emile_zola | Avenue Émile Zola | M10 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| avenue_foch | Avenue Foch - Porte Dauphine | M2, RER C | 11 | 4 | 1 | 2 | 9 | 8 | 17 | 5/5 | 1/5 | modélisable en partie (accès et liaisons seulement) |
| avenue_henri_martin | Avenue Henri Martin | RER C | 17 | 2 | 2 | 4 | 10 | 3 | 18 | 4/4 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| avron | Avron | M2 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| bagneux | Bagneux | RER B | 0 | 0 | 0 | 2 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| bagneux_lucie_aubrac | Bagneux-Lucie Aubrac | M4 | 5 | 2 | 0 | 2 | 3 | 6 | 2 | 0/2 | – | modélisable en partie (accès et liaisons seulement) |
| balard | Balard | M8 | 7 | 3 | 2 | 1 | 0 | 6 | 0 | 0/5 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| barbara | Barbara | M4 | 0 | 9 | 4 | 7 | 11 | 2 | 28 | 13/13 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| barbes_rochechouart | Barbès - Rochechouart | M2, M4 | 3 | 0 | 0 | 0 | 0 | 6 | 2 | – | 0/2 | trop pauvre |
| basilique_de_saint_denis | Basilique de Saint-Denis | M13 | 17 | 12 | 4 | 2 | 0 | 2 | 13 | 15/16 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| bastille | Bastille | M1, M5, M8 | 16 | 0 | 1 | 0 | 0 | 9 | 7 | 0/1 | 2/3 | trop pauvre |
| bel_air | Bel-Air | M6 | 5 | 5 | 0 | 0 | 0 | 3 | 4 | 5/5 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| belleville | Belleville | M2, M11 | 15 | 4 | 2 | 0 | 2 | 9 | 11 | 2/6 | – | modélisable en partie (accès et liaisons seulement) |
| berault | Bérault | M1 | 1 | 3 | 1 | 0 | 7 | 4 | 12 | 4/4 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| bercy | Bercy | M6, M14 | 16 | 2 | 6 | 5 | 15 | 7 | 2 | 2/8 | 1/1 | modélisable en partie (accès et liaisons seulement) |
| billancourt | Billancourt | M9 | 13 | 4 | 0 | 0 | 0 | 6 | 15 | 4/4 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| bir_hakeim | Bir-Hakeim - Champ de Mars - Tour Eiffel | M6, RER C | 17 | 10 | 0 | 5 | 9 | 11 | 36 | 10/10 | 4/5 | modélisable en partie (accès et liaisons seulement) |
| blanche | Blanche | M2 | 10 | 1 | 0 | 0 | 0 | 1 | 2 | 1/1 | – | trop pauvre |
| bobigny_pablo_picasso | Bobigny - Pablo Picasso | M5 | 20 | 6 | 2 | 0 | 0 | 7 | 9 | 7/8 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| bobigny_pantin_raymond_queneau | Bobigny - Pantin - Raymond Queneau | M5 | 3 | 0 | 0 | 0 | 0 | 2 | 2 | – | – | trop pauvre |
| boissiere | Boissière | M6 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| boissy_saint_leger | Boissy-Saint-Léger | RER A | 4 | 0 | 0 | 2 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| bolivar | Bolivar | M7bis | 2 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| bondy | Bondy | RER E | 17 | 11 | 0 | 4 | 11 | 6 | 29 | 11/11 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| bonne_nouvelle | Bonne Nouvelle | M8, M9 | 8 | 0 | 1 | 0 | 0 | 7 | 6 | 0/1 | – | trop pauvre |
| botzaris | Botzaris | M7bis | 3 | 3 | 0 | 0 | 0 | 1 | 0 | 0/3 | 0/2 | trop pauvre |
| boucicaut | Boucicaut | M8 | 0 | 0 | 1 | 0 | 0 | 5 | 0 | 0/1 | – | trop pauvre |
| boulogne_jean_jaures | Boulogne - Jean Jaurès | M10 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | – | 1/1 | trop pauvre |
| boulogne_pont_de_saint_cloud | Boulogne - Pont de Saint-Cloud | M10 | 12 | 3 | 0 | 0 | 0 | 6 | 0 | 0/3 | 1/1 | modélisable en partie (accès et liaisons seulement) |
| bourg_la_reine | Bourg-la-Reine | RER B | 10 | 0 | 0 | 1 | 0 | 3 | 0 | – | 0/10 | trop pauvre |
| bourse | Bourse | M3 | 18 | 12 | 1 | 0 | 4 | 2 | 33 | 13/13 | 8/8 | modélisable en partie (accès et liaisons seulement) |
| breguet_sabin | Bréguet-Sabin | M5 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| brochant | Brochant | M13 | 2 | 3 | 0 | 0 | 33 | 2 | 2 | 3/3 | – | modélisable en partie (accès et liaisons seulement) |
| bry_sur_marne | Bry-sur-Marne | RER A | 4 | 2 | 0 | 0 | 0 | 1 | 0 | 0/2 | 2/2 | trop pauvre |
| buttes_chaumont | Buttes Chaumont | M7bis | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| buzenval | Buzenval | M9 | 3 | 2 | 1 | 0 | 0 | 2 | 0 | 0/3 | – | modélisable en partie (accès et liaisons seulement) |
| cadet | Cadet | M7 | 5 | 0 | 0 | 0 | 0 | 1 | 0 | – | 0/2 | trop pauvre |
| cambronne | Cambronne | M6 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| campo_formio | Campo-Formio | M5 | 0 | 0 | 0 | 0 | 5 | 1 | 0 | – | 0/2 | trop pauvre |
| cardinal_lemoine | Cardinal Lemoine | M10 | 4 | 1 | 0 | 0 | 0 | 2 | 0 | 0/1 | – | trop pauvre |
| carrefour_pleyel | Carrefour Pleyel | M13 | 13 | 8 | 1 | 0 | 0 | 4 | 21 | 9/9 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| censier_daubenton | Censier - Daubenton | M7 | 1 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| champs_elysees_clemenceau | Champs-Élysées - Clemenceau | M1, M13 | 5 | 0 | 0 | 1 | 40 | 2 | 1 | – | 0/4 | trop pauvre |
| chardon_lagache | Chardon-Lagache | M10 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | 1/1 | trop pauvre |
| charenton_ecoles | Charenton - Écoles | M8 | 9 | 12 | 1 | 1 | 39 | 6 | 24 | 13/13 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| charles_michels | Charles Michels | M10 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| charonne | Charonne | M9 | 4 | 0 | 1 | 0 | 0 | 6 | 4 | 0/1 | – | trop pauvre |
| chateau_d_eau | Château d'Eau | M4 | 9 | 0 | 1 | 0 | 0 | 3 | 0 | 0/1 | 0/2 | trop pauvre |
| chateau_de_vincennes | Château de Vincennes | M1 | 8 | 0 | 1 | 0 | 0 | 7 | 0 | 0/1 | 0/2 | trop pauvre |
| chateau_landon | Château Landon | M7 | 51 | 14 | 1 | 0 | 2 | 2 | 33 | 15/15 | 16/16 | modélisable en partie (accès et liaisons seulement) |
| chateau_rouge | Château Rouge | M4 | 14 | 5 | 1 | 0 | 0 | 3 | 19 | 6/6 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| chatillon_montrouge | Châtillon-Montrouge | M13 | 6 | 0 | 0 | 0 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| chaussee_d_antin_la_fayette | Chaussée d'Antin - La Fayette | M7, M9 | 12 | 0 | 1 | 0 | 0 | 9 | 0 | 0/1 | 0/2 | trop pauvre |
| chaville_velizy | Chaville-Vélizy | RER C | 22 | 6 | 0 | 8 | 8 | 3 | 0 | 6/6 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| chemin_d_antony | Chemin d'Antony | RER C | 2 | 3 | 0 | 0 | 5 | 5 | 4 | 2/3 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| chemin_vert | Chemin Vert | M8 | 5 | 0 | 0 | 0 | 0 | 2 | 2 | – | – | trop pauvre |
| chevaleret | Chevaleret | M6 | 3 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| chevilly_larue | Chevilly-Larue | M14 | 0 | 0 | 0 | 1 | 0 | 3 | 0 | – | – | trop pauvre |
| choisy_le_roi | Choisy-le-Roi | RER C | 36 | 14 | 3 | 8 | 16 | 6 | 18 | 17/17 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| cite | Cité | M4 | 37 | 18 | 4 | 4 | 17 | 4 | 57 | 18/22 | 5/5 | modélisable en partie (accès et liaisons seulement) |
| cite_universitaire | Cité Universitaire | RER B | 10 | 2 | 1 | 2 | 0 | 2 | 13 | 3/3 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| colonel_fabien | Colonel Fabien | M2 | 3 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| commerce | Commerce | M8 | 0 | 2 | 2 | 0 | 12 | 2 | 14 | 4/4 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| concorde | Concorde | M1, M8, M12 | 8 | 3 | 0 | 0 | 0 | 8 | 3 | 0/3 | 0/4 | modélisable en partie (accès et liaisons seulement) |
| convention | Convention | M12 | 1 | 0 | 1 | 0 | 9 | 3 | 9 | 0/1 | 2/2 | trop pauvre |
| corentin_cariou | Corentin Cariou | M7 | 3 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| corentin_celton | Corentin Celton | M12 | 9 | 0 | 1 | 1 | 0 | 2 | 0 | 0/1 | – | trop pauvre |
| corvisart | Corvisart | M6 | 3 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| coteaux_beauclair | Coteaux Beauclair | M11 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| cour_saint_emilion | Cour Saint-Émilion | M14 | 12 | 2 | 1 | 3 | 0 | 3 | 9 | 2/3 | – | modélisable en partie (accès et liaisons seulement) |
| courcelles | Courcelles | M2 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| couronnes | Couronnes | M2 | 3 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| creteil_l_echat | Créteil-L'Échat | M8 | 16 | 4 | 0 | 1 | 0 | 2 | 0 | 4/4 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| creteil_pompadour | Créteil Pompadour | RER D | 35 | 10 | 3 | 7 | 7 | 2 | 0 | 13/13 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| creteil_prefecture | Créteil-Préfecture | M8 | 3 | 0 | 0 | 0 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| creteil_universite | Créteil Université | M8 | 4 | 0 | 0 | 0 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| crimee | Crimée | M7 | 8 | 1 | 0 | 0 | 0 | 4 | 3 | 0/1 | – | trop pauvre |
| croix_de_chavaux | Croix de Chavaux | M9 | 11 | 1 | 3 | 0 | 0 | 5 | 5 | 0/4 | – | modélisable en partie (accès et liaisons seulement) |
| danube | Danube | M7bis | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | 0/2 | trop pauvre |
| daumesnil | Daumesnil | M6, M8 | 5 | 0 | 0 | 0 | 0 | 4 | 0 | – | – | trop pauvre |
| denfert_rochereau | Denfert-Rochereau | M4, M6, RER B | 9 | 1 | 0 | 2 | 0 | 9 | 3 | 1/1 | 0/5 | modélisable en partie (accès et liaisons seulement) |
| drancy | Drancy | RER B | 18 | 13 | 2 | 4 | 7 | 5 | 5 | 15/15 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| dugommier | Dugommier | M6 | 0 | 3 | 0 | 0 | 4 | 1 | 7 | 3/3 | 2/2 | trop pauvre |
| dupleix | Dupleix | M6 | 0 | 0 | 2 | 0 | 0 | 2 | 0 | 0/2 | 0/2 | trop pauvre |
| duroc | Duroc | M10, M13 | 12 | 7 | 1 | 0 | 13 | 4 | 21 | 8/8 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| ecole_militaire | École Militaire | M8 | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 0/1 | – | trop pauvre |
| ecole_veterinaire_de_maisons_alfort | École Vétérinaire de Maisons-Alfort | M8 | 3 | 0 | 1 | 0 | 0 | 4 | 1 | 0/1 | – | trop pauvre |
| edgar_quinet | Edgar Quinet | M6 | 1 | 0 | 0 | 1 | 0 | 1 | 0 | – | – | trop pauvre |
| eglise_d_auteuil | Église d'Auteuil | M10 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | – | 1/1 | trop pauvre |
| eglise_de_pantin | Église de Pantin | M5 | 6 | 0 | 1 | 0 | 0 | 3 | 6 | 1/1 | 0/2 | trop pauvre |
| epinay_sur_seine | Épinay-sur-Seine | RER C | 32 | 12 | 0 | 8 | 10 | 4 | 35 | 12/12 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| esplanade_de_la_defense | Esplanade de La Défense | M1 | 50 | 14 | 7 | 7 | 47 | 4 | 92 | 21/21 | 1/1 | modélisable en partie (accès et liaisons seulement) |
| etienne_marcel | Étienne Marcel | M4 | 15 | 6 | 0 | 0 | 5 | 1 | 7 | 6/6 | 2/2 | trop pauvre |
| europe | Europe | M3 | 24 | 8 | 2 | 0 | 4 | 2 | 0 | 10/10 | 17/19 | modélisable en partie (accès et liaisons seulement) |
| exelmans | Exelmans | M9 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | – | 4/4 | trop pauvre |
| faidherbe_chaligny | Faidherbe — Chaligny | M8 | 6 | 0 | 0 | 0 | 0 | 4 | 3 | – | – | trop pauvre |
| falguiere | Falguière | M12 | 1 | 1 | 0 | 0 | 7 | 1 | 6 | 1/1 | 2/2 | trop pauvre |
| felix_faure | Félix Faure | M8 | 4 | 2 | 0 | 0 | 0 | 3 | 0 | 0/2 | 0/2 | trop pauvre |
| filles_du_calvaire | Filles du Calvaire | M8 | 5 | 0 | 0 | 0 | 0 | 3 | 2 | – | – | trop pauvre |
| fontaine_michalon | Fontaine-Michalon | RER B | 1 | 0 | 0 | 0 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| fontenay_aux_roses | Fontenay-aux-Roses | RER B | 1 | 2 | 0 | 2 | 0 | 4 | 0 | 2/2 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| fontenay_sous_bois | Fontenay-sous-Bois | RER A | 12 | 2 | 0 | 2 | 0 | 4 | 4 | 2/2 | 2/4 | modélisable en partie (accès et liaisons seulement) |
| fort_d_aubervilliers | Fort d'Aubervilliers | M7 | 5 | 0 | 0 | 0 | 0 | 6 | 0 | – | – | trop pauvre |
| franklin_d_roosevelt | Franklin D. Roosevelt | M1, M9 | 15 | 4 | 2 | 3 | 12 | 7 | 1 | 2/6 | 2/4 | modélisable en partie (accès et liaisons seulement) |
| front_populaire | Front Populaire | M12 | 4 | 0 | 0 | 1 | 0 | 3 | 4 | – | – | trop pauvre |
| gabriel_peri | Gabriel Péri | M13 | 0 | 8 | 1 | 0 | 8 | 5 | 15 | 9/9 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| gagny | Gagny | RER E | 6 | 2 | 1 | 2 | 5 | 4 | 0 | 3/3 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| gaite | Gaîté | M13 | 17 | 7 | 0 | 2 | 8 | 5 | 6 | 5/7 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| gallieni | Gallieni | M3 | 8 | 0 | 3 | 0 | 67 | 3 | 1 | 1/3 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| gambetta | Gambetta | M3, M3bis | 21 | 7 | 1 | 0 | 0 | 6 | 28 | 8/8 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| gare_d_austerlitz | Gare d'Austerlitz - Paris Austerlitz RER | M5, M10, RER C | 88 | 11 | 10 | 6 | 58 | 10 | 83 | 19/21 | 12/14 | modélisable comme le pilote |
| garibaldi | Garibaldi | M13 | 3 | 0 | 1 | 0 | 0 | 4 | 3 | 0/1 | – | trop pauvre |
| gennevilliers | Gennevilliers | RER C | 12 | 2 | 2 | 4 | 9 | 3 | 0 | 4/4 | 2/3 | modélisable en partie (accès et liaisons seulement) |
| gentilly | Gentilly | RER B | 0 | 0 | 0 | 2 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| george_v | George V | M1 | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 0/1 | 0/2 | trop pauvre |
| glaciere | Glacière | M6 | 12 | 5 | 2 | 0 | 0 | 1 | 0 | 6/7 | 2/2 | trop pauvre |
| goncourt | Goncourt | M11 | 6 | 1 | 0 | 0 | 0 | 6 | 6 | 1/1 | – | trop pauvre |
| grands_boulevards | Grands Boulevards | M8, M9 | 15 | 1 | 4 | 0 | 0 | 7 | 8 | 2/5 | – | modélisable en partie (accès et liaisons seulement) |
| guy_moquet | Guy Môquet | M13 | 4 | 0 | 0 | 0 | 0 | 5 | 4 | – | – | trop pauvre |
| hoche | Hoche | M5 | 4 | 0 | 1 | 0 | 0 | 3 | 3 | 1/1 | – | trop pauvre |
| hopital_bicetre | Hôpital Bicêtre | M14 | 11 | 7 | 8 | 2 | 0 | 3 | 24 | 13/15 | – | modélisable en partie (accès et liaisons seulement) |
| hotel_de_ville | Hôtel de Ville | M1, M11 | 10 | 0 | 2 | 1 | 0 | 9 | 0 | 0/2 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| houilles_carrieres_sur_seine | Houilles Carrières-sur-Seine | RER A | 15 | 16 | 1 | 9 | 19 | 13 | 33 | 17/17 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| iena | Iéna | M9 | 2 | 0 | 0 | 0 | 0 | 3 | 0 | – | 2/2 | trop pauvre |
| issy | Issy | RER C | 4 | 4 | 3 | 0 | 1 | 3 | 0 | 4/7 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| issy_val_de_seine | Issy Val de Seine | RER C | 35 | 8 | 2 | 8 | 12 | 6 | 0 | 10/10 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| ivry_sur_seine | Ivry-sur-Seine | RER C | 19 | 8 | 0 | 6 | 8 | 9 | 6 | 8/8 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| jacques_bonsergent | Jacques Bonsergent | M5 | 5 | 0 | 0 | 0 | 0 | 2 | 5 | – | – | trop pauvre |
| jasmin | Jasmin | M9 | 1 | 0 | 0 | 0 | 0 | 2 | 0 | – | 2/2 | trop pauvre |
| jaures | Jaurès | M2, M5, M7bis | 3 | 0 | 0 | 2 | 1 | 8 | 0 | – | 0/2 | trop pauvre |
| javel | Javel - Javel - André Citroën | M10, RER C | 38 | 7 | 2 | 14 | 7 | 7 | 18 | 5/9 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| joinville_le_pont | Joinville-le-Pont | RER A | 17 | 4 | 0 | 3 | 0 | 3 | 2 | 0/4 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| jourdain | Jourdain | M11 | 1 | 0 | 0 | 0 | 0 | 3 | 0 | – | – | trop pauvre |
| jules_joffrin | Jules Joffrin | M12 | 8 | 5 | 1 | 0 | 3 | 2 | 17 | 6/6 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| jussieu | Jussieu | M7, M10 | 93 | 16 | 2 | 0 | 5 | 3 | 48 | 16/18 | 8/8 | modélisable en partie (accès et liaisons seulement) |
| kleber | Kléber | M6 | 0 | 2 | 0 | 0 | 6 | 2 | 8 | 2/2 | 2/2 | trop pauvre |
| l_hay_les_roses | L'Haÿ-les-Roses | M14 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| la_courneuve_8_mai_1945 | La Courneuve - 8 mai 1945 | M7 | 12 | 0 | 4 | 0 | 0 | 10 | 9 | 0/4 | – | modélisable en partie (accès et liaisons seulement) |
| la_courneuve_aubervilliers | La Courneuve - Aubervilliers | RER B | 7 | 11 | 0 | 4 | 9 | 9 | 0 | 11/11 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| la_croix_de_berny | La Croix de Berny | RER B | 4 | 0 | 1 | 0 | 0 | 2 | 0 | 1/1 | 0/2 | trop pauvre |
| la_dhuys | La Dhuys | M11 | 5 | 0 | 0 | 1 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| la_fourche | La Fourche | M13 | 2 | 0 | 0 | 0 | 0 | 2 | 1 | – | – | trop pauvre |
| la_motte_picquet_grenelle | La Motte-Picquet - Grenelle | M6, M8, M10 | 0 | 0 | 1 | 2 | 0 | 7 | 0 | 0/1 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| la_muette | Boulainvilliers - La Muette | M9, RER C | 20 | 5 | 3 | 4 | 11 | 7 | 22 | 8/8 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| la_plaine_stade_de_france | La Plaine - Stade de France | RER B | 31 | 2 | 2 | 4 | 15 | 6 | 0 | 4/4 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| la_tour_maubourg | La Tour Maubourg | M8 | 0 | 0 | 1 | 0 | 1 | 2 | 0 | 0/1 | – | trop pauvre |
| la_varenne_chennevieres | La Varenne - Chennevières | RER A | 6 | 0 | 0 | 1 | 0 | 3 | 0 | – | 0/2 | trop pauvre |
| lamarck_caulaincourt | Lamarck - Caulaincourt | M12 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| laplace | Laplace | RER B | 7 | 4 | 0 | 2 | 1 | 3 | 0 | 4/4 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| laumiere | Laumière | M5 | 3 | 0 | 1 | 0 | 0 | 3 | 2 | 0/1 | – | trop pauvre |
| le_blanc_mesnil | Le Blanc-Mesnil | RER B | 13 | 3 | 2 | 2 | 5 | 1 | 10 | 5/5 | 2/2 | trop pauvre |
| le_bourget | Le Bourget | RER B | 33 | 18 | 3 | 4 | 14 | 9 | 34 | 21/21 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| le_chenay_gagny | Le Chénay Gagny | RER E | 19 | 9 | 2 | 6 | 5 | 3 | 0 | 11/11 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| le_kremlin_bicetre | Le Kremlin-Bicêtre | M7 | 3 | 1 | 2 | 0 | 0 | 5 | 3 | 1/3 | – | modélisable en partie (accès et liaisons seulement) |
| le_parc_de_saint_maur | Le Parc de Saint-Maur | RER A | 16 | 2 | 0 | 4 | 1 | 2 | 8 | 0/2 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| le_peletier | Le Peletier | M7 | 0 | 0 | 1 | 0 | 0 | 3 | 0 | 0/1 | 0/2 | trop pauvre |
| le_raincy_villemomble_montfermeil | Le Raincy Villemomble Montfermeil | RER E | 8 | 6 | 1 | 0 | 14 | 4 | 0 | 7/7 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| le_vert_de_maisons | Le Vert de Maisons | RER D | 12 | 4 | 1 | 2 | 5 | 2 | 2 | 5/5 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| ledru_rollin | Ledru-Rollin | M8 | 17 | 0 | 0 | 0 | 0 | 7 | 9 | – | – | trop pauvre |
| les_agnettes | Les Agnettes | M13 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| les_ardoines | Les Ardoines | RER C | 6 | 5 | 6 | 0 | 6 | 3 | 10 | 9/11 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| les_baconnet | Les Baconnet | RER B | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | 0/4 | trop pauvre |
| les_boullereaux_champigny | Les Boullereaux - Champigny | RER E | 9 | 4 | 2 | 4 | 8 | 2 | 0 | 6/6 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| les_courtilles | Les Courtilles | M13 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| les_gobelins | Les Gobelins | M7 | 0 | 0 | 1 | 0 | 0 | 5 | 0 | 0/1 | 0/1 | trop pauvre |
| les_gresillons | Les Grésillons | RER C | 10 | 2 | 1 | 2 | 10 | 2 | 0 | 3/3 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| les_sablons | Les Sablons | M1 | 1 | 0 | 1 | 0 | 0 | 4 | 1 | 0/1 | 0/2 | trop pauvre |
| les_saules | Les Saules | RER C | 9 | 3 | 0 | 4 | 4 | 3 | 0 | 3/3 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| liberte | Liberté | M8 | 6 | 0 | 1 | 0 | 0 | 5 | 0 | 0/1 | – | trop pauvre |
| liege | Liège | M13 | 4 | 0 | 0 | 0 | 1 | 1 | 0 | – | 2/2 | trop pauvre |
| louis_blanc | Louis Blanc | M7, M7bis | 2 | 0 | 0 | 0 | 0 | 1 | 2 | – | – | trop pauvre |
| louise_michel | Louise Michel | M3 | 8 | 1 | 1 | 0 | 1 | 2 | 5 | 1/2 | – | trop pauvre |
| lourmel | Lourmel | M8 | 1 | 0 | 1 | 0 | 0 | 2 | 0 | 0/1 | 0/2 | trop pauvre |
| louvre_rivoli | Louvre - Rivoli | M1 | 6 | 2 | 0 | 10 | 115 | 1 | 16 | 2/2 | 0/2 | trop pauvre |
| luxembourg | Luxembourg | RER B | 25 | 10 | 6 | 1 | 2 | 4 | 43 | 16/16 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| mabillon | Mabillon | M10 | 20 | 0 | 0 | 0 | 1 | 4 | 0 | – | – | trop pauvre |
| madeleine | Madeleine | M8, M12, M14 | 14 | 0 | 1 | 2 | 0 | 6 | 1 | 0/1 | 6/6 | modélisable en partie (accès et liaisons seulement) |
| mairie_d_aubervilliers | Mairie d'Aubervilliers | M12 | 4 | 0 | 0 | 1 | 0 | 3 | 4 | – | – | trop pauvre |
| mairie_d_issy | Mairie d'Issy | M12 | 4 | 1 | 1 | 1 | 0 | 2 | 0 | 0/2 | – | modélisable en partie (accès et liaisons seulement) |
| mairie_d_ivry | Mairie d'Ivry | M7 | 23 | 4 | 0 | 0 | 0 | 4 | 4 | 3/4 | – | modélisable en partie (accès et liaisons seulement) |
| mairie_de_clichy | Mairie de Clichy | M13 | 11 | 8 | 2 | 0 | 13 | 6 | 17 | 8/10 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| mairie_de_montreuil | Mairie de Montreuil | M9 | 0 | 0 | 0 | 1 | 0 | 5 | 0 | – | – | trop pauvre |
| mairie_de_montrouge | Mairie de Montrouge | M4 | 24 | 23 | 1 | 1 | 26 | 6 | 42 | 23/24 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| mairie_de_saint_ouen | Mairie de Saint-Ouen | M13, M14 | 15 | 7 | 2 | 0 | 0 | 6 | 22 | 9/9 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| mairie_des_lilas | Mairie des Lilas | M11 | 6 | 3 | 0 | 0 | 0 | 5 | 7 | 1/3 | – | modélisable en partie (accès et liaisons seulement) |
| maison_blanche | Maison Blanche | M7, M14 | 10 | 6 | 4 | 2 | 0 | 8 | 14 | 6/10 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| maisons_alfort_alfortville | Maisons-Alfort - Alfortville | RER D | 22 | 15 | 1 | 6 | 22 | 12 | 1 | 16/16 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| maisons_alfort_les_juilliottes | Maisons-Alfort — Les Juilliottes | M8 | 5 | 1 | 0 | 0 | 0 | 4 | 0 | 0/1 | – | trop pauvre |
| maisons_alfort_stade | Maisons-Alfort — Stade | M8 | 3 | 0 | 1 | 0 | 0 | 3 | 2 | 0/1 | – | trop pauvre |
| malakoff_plateau_de_vanves | Malakoff - Plateau de Vanves | M13 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| malakoff_rue_etienne_dolet | Malakoff - Rue Étienne Dolet | M13 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| malesherbes | Malesherbes | M3 | 0 | 0 | 1 | 0 | 0 | 2 | 0 | 0/1 | – | trop pauvre |
| maraichers | Maraîchers | M9 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | – | – | trop pauvre |
| marcadet_poissonniers | Marcadet - Poissonniers | M4, M12 | 4 | 0 | 1 | 0 | 0 | 5 | 4 | 0/1 | – | trop pauvre |
| marcel_sembat | Marcel Sembat | M9 | 3 | 0 | 1 | 0 | 0 | 6 | 1 | 0/1 | 2/2 | trop pauvre |
| marx_dormoy | Marx Dormoy | M12 | 4 | 0 | 1 | 1 | 17 | 2 | 4 | 0/1 | – | trop pauvre |
| maubert_mutualite | Maubert - Mutualité | M10 | 0 | 0 | 1 | 1 | 9 | 4 | 9 | 0/1 | 1/1 | trop pauvre |
| menilmontant | Ménilmontant | M2 | 2 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| meudon_val_fleury | Meudon Val Fleury | RER C | 13 | 2 | 2 | 4 | 5 | 2 | 10 | 4/4 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| michel_ange_auteuil | Michel-Ange - Auteuil | M9, M10 | 0 | 0 | 1 | 0 | 1 | 2 | 0 | 0/1 | 3/3 | trop pauvre |
| michel_ange_molitor | Michel-Ange - Molitor | M9, M10 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | 3/3 | trop pauvre |
| michel_bizot | Michel Bizot | M8 | 0 | 0 | 1 | 0 | 0 | 4 | 0 | 0/1 | – | trop pauvre |
| mirabeau | Mirabeau | M10 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | – | 2/2 | trop pauvre |
| miromesnil | Miromesnil | M9, M13 | 0 | 0 | 0 | 0 | 1 | 5 | 1 | – | 2/2 | trop pauvre |
| monceau | Monceau | M2 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| montgallet | Montgallet | M8 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| montreuil_hopital | Montreuil - Hôpital | M11 | 9 | 2 | 1 | 1 | 0 | 4 | 13 | 3/3 | – | modélisable en partie (accès et liaisons seulement) |
| mouton_duvernet | Mouton-Duvernet | M4 | 3 | 0 | 1 | 0 | 0 | 3 | 2 | 0/1 | – | trop pauvre |
| musee_d_orsay | Musée d'Orsay | RER C | 35 | 8 | 6 | 6 | 18 | 7 | 66 | 13/14 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| nanterre_la_folie | Nanterre La Folie | RER E | 37 | 4 | 8 | 8 | 7 | 2 | 24 | 12/12 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| nanterre_prefecture | Nanterre-Préfecture | RER A | 2 | 0 | 1 | 2 | 1 | 6 | 0 | 0/1 | – | modélisable en partie (accès et liaisons seulement) |
| nanterre_universite | Nanterre - Université | RER A | 90 | 16 | 13 | 10 | 14 | 9 | 100 | 27/29 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| nanterre_ville | Nanterre-Ville | RER A | 25 | 3 | 0 | 2 | 11 | 4 | 0 | 0/3 | 0/4 | modélisable en partie (accès et liaisons seulement) |
| nationale | Nationale | M6 | 0 | 0 | 2 | 0 | 0 | 1 | 0 | 0/2 | 2/2 | trop pauvre |
| neuilly_plaisance | Neuilly-Plaisance | RER A | 12 | 0 | 2 | 2 | 0 | 4 | 0 | 0/2 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| nogent_le_perreux | Nogent - Le Perreux | RER E | 8 | 3 | 1 | 4 | 16 | 2 | 0 | 4/4 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| nogent_sur_marne | Nogent-sur-Marne | RER A | 10 | 4 | 2 | 1 | 0 | 4 | 11 | 4/6 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| noisy_le_grand_mont_dest | Noisy-le-Grand - Mont d’Est | RER A | 71 | 2 | 8 | 2 | 0 | 3 | 7 | 4/10 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| noisy_le_sec | Noisy-le-Sec | RER E | 20 | 9 | 0 | 11 | 9 | 3 | 25 | 9/9 | 4/5 | modélisable en partie (accès et liaisons seulement) |
| notre_dame_de_lorette | Notre-Dame de Lorette | M12 | 0 | 1 | 1 | 0 | 0 | 3 | 0 | 0/2 | – | trop pauvre |
| notre_dame_des_champs | Notre-Dame des Champs | M12 | 0 | 0 | 1 | 0 | 0 | 2 | 0 | 0/1 | – | trop pauvre |
| oberkampf | Oberkampf | M5, M9 | 1 | 0 | 0 | 0 | 0 | 3 | 0 | – | – | trop pauvre |
| olympiades | Olympiades | M14 | 3 | 0 | 7 | 2 | 0 | 4 | 0 | 0/7 | – | modélisable en partie (accès et liaisons seulement) |
| orly_ville | Orly Ville | RER C | 9 | 4 | 0 | 0 | 13 | 2 | 13 | 4/4 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| ourcq | Ourcq | M5 | 9 | 2 | 1 | 0 | 0 | 3 | 11 | 3/3 | – | modélisable en partie (accès et liaisons seulement) |
| palais_royal_musee_du_louvre | Palais Royal - Musée du Louvre | M1, M7 | 55 | 14 | 9 | 15 | 383 | 10 | 83 | 15/23 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| pantin | Pantin | RER E | 17 | 3 | 2 | 7 | 9 | 2 | 12 | 5/5 | 3/4 | modélisable en partie (accès et liaisons seulement) |
| parc_de_sceaux | Parc de Sceaux | RER B | 1 | 0 | 0 | 0 | 0 | 1 | 0 | – | 0/2 | trop pauvre |
| parmentier | Parmentier | M3 | 4 | 0 | 1 | 0 | 0 | 1 | 4 | 1/1 | – | trop pauvre |
| passy | Passy | M6 | 1 | 2 | 1 | 0 | 0 | 2 | 0 | 0/3 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| pasteur | Pasteur | M6, M12 | 1 | 2 | 0 | 0 | 16 | 2 | 18 | 2/2 | 4/4 | trop pauvre |
| pelleport | Pelleport | M3bis | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| pere_lachaise | Père Lachaise | M2, M3 | 5 | 1 | 1 | 0 | 1 | 3 | 0 | 0/2 | 0/2 | trop pauvre |
| pereire | Pereire - Pereire - Levallois | M3, RER C | 17 | 9 | 1 | 4 | 13 | 7 | 20 | 10/10 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| pernety | Pernety | M13 | 0 | 2 | 1 | 0 | 0 | 3 | 2 | 2/3 | – | modélisable en partie (accès et liaisons seulement) |
| philippe_auguste | Philippe Auguste | M2 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| picpus | Picpus | M6 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| pierre_et_marie_curie | Pierre et Marie Curie | M7 | 4 | 0 | 0 | 0 | 0 | 2 | 2 | – | – | trop pauvre |
| pierrefitte_stains | Pierrefitte - Stains | RER D | 35 | 5 | 2 | 4 | 4 | 1 | 12 | 7/7 | 2/2 | trop pauvre |
| pigalle | Pigalle | M2, M12 | 34 | 21 | 2 | 0 | 24 | 3 | 76 | 23/23 | 8/8 | modélisable comme le pilote |
| place_d_italie | Place d'Italie | M5, M6, M7 | 0 | 0 | 1 | 5 | 38 | 5 | 8 | 1/1 | 0/5 | modélisable en partie (accès et liaisons seulement) |
| place_de_clichy | Place de Clichy | M2, M13 | 15 | 1 | 1 | 0 | 0 | 3 | 4 | 0/2 | – | trop pauvre |
| place_des_fetes | Place des Fêtes | M7bis, M11 | 18 | 8 | 4 | 0 | 21 | 3 | 1 | 0/12 | 0/3 | modélisable en partie (accès et liaisons seulement) |
| place_monge | Place Monge | M7 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| plaisance | Plaisance | M13 | 5 | 0 | 1 | 0 | 0 | 5 | 3 | 0/1 | – | trop pauvre |
| pointe_du_lac | Pointe du Lac | M8 | 4 | 0 | 0 | 1 | 0 | 3 | 0 | – | 0/4 | trop pauvre |
| poissonniere | Poissonnière | M7 | 7 | 3 | 1 | 0 | 0 | 3 | 7 | 0/4 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| pont_cardinet | Pont Cardinet | M14 | 35 | 9 | 13 | 6 | 1 | 2 | 55 | 20/22 | 5/5 | modélisable en partie (accès et liaisons seulement) |
| pont_de_l_alma | Pont de l'Alma | RER C | 19 | 5 | 0 | 4 | 10 | 4 | 23 | 5/5 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| pont_de_levallois_becon | Pont de Levallois - Bécon | M3 | 9 | 1 | 0 | 0 | 0 | 6 | 0 | 0/1 | – | trop pauvre |
| pont_de_neuilly | Pont de Neuilly | M1 | 3 | 0 | 2 | 0 | 0 | 5 | 3 | 0/2 | 2/3 | trop pauvre |
| pont_de_sevres | Pont de Sèvres | M9 | 3 | 1 | 0 | 0 | 0 | 5 | 3 | 0/1 | 2/3 | trop pauvre |
| pont_du_garigliano | Pont du Garigliano | RER C | 39 | 7 | 2 | 7 | 12 | 4 | 0 | 8/9 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| pont_marie | Pont Marie | M7 | 2 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| pont_neuf | Pont Neuf | M7 | 4 | 2 | 0 | 1 | 0 | 3 | 6 | 2/2 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| port_royal | Port Royal | RER B | 2 | 0 | 1 | 3 | 0 | 3 | 1 | 0/1 | 0/4 | modélisable en partie (accès et liaisons seulement) |
| porte_d_auteuil | Porte d'Auteuil | M10 | 3 | 1 | 0 | 0 | 1 | 3 | 2 | 0/1 | 2/2 | trop pauvre |
| porte_d_italie | Porte d'Italie | M7 | 3 | 0 | 1 | 0 | 0 | 5 | 0 | 0/1 | – | trop pauvre |
| porte_d_ivry | Porte d'Ivry | M7 | 3 | 0 | 1 | 0 | 0 | 4 | 0 | 0/1 | 0/2 | trop pauvre |
| porte_d_orleans | Porte d'Orléans | M4 | 7 | 0 | 0 | 2 | 0 | 6 | 0 | – | – | trop pauvre |
| porte_de_bagnolet | Porte de Bagnolet | M3 | 14 | 6 | 1 | 0 | 0 | 5 | 0 | 0/7 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| porte_de_champerret | Porte de Champerret | M3 | 3 | 2 | 1 | 0 | 0 | 4 | 0 | 0/3 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| porte_de_charenton | Porte de Charenton | M8 | 3 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| porte_de_choisy | Porte de Choisy | M7 | 7 | 1 | 2 | 0 | 0 | 6 | 0 | 0/3 | – | modélisable en partie (accès et liaisons seulement) |
| porte_de_clichy | Porte de Clichy | M13, M14, RER C | 63 | 22 | 20 | 9 | 18 | 10 | 118 | 42/42 | 4/4 | modélisable comme le pilote |
| porte_de_clignancourt | Porte de Clignancourt | M4 | 5 | 0 | 0 | 0 | 0 | 5 | 3 | – | – | trop pauvre |
| porte_de_la_chapelle | Porte de la Chapelle | M12 | 3 | 0 | 1 | 1 | 0 | 4 | 3 | 0/1 | – | trop pauvre |
| porte_de_la_villette | Porte de la Villette | M7 | 11 | 0 | 2 | 1 | 1 | 9 | 5 | 0/2 | – | modélisable en partie (accès et liaisons seulement) |
| porte_de_montreuil | Porte de Montreuil | M9 | 4 | 0 | 0 | 0 | 0 | 4 | 3 | – | – | trop pauvre |
| porte_de_pantin | Porte de Pantin | M5 | 9 | 0 | 1 | 1 | 0 | 5 | 4 | 0/1 | – | trop pauvre |
| porte_de_saint_cloud | Porte de Saint-Cloud | M9 | 1 | 0 | 1 | 0 | 0 | 10 | 0 | 0/1 | 2/4 | trop pauvre |
| porte_de_saint_ouen | Porte de Saint-Ouen | M13 | 6 | 0 | 1 | 0 | 0 | 5 | 4 | 0/1 | – | trop pauvre |
| porte_de_vanves | Porte de Vanves | M13 | 11 | 6 | 0 | 0 | 0 | 4 | 0 | 0/6 | – | modélisable en partie (accès et liaisons seulement) |
| porte_de_versailles | Porte de Versailles | M12 | 0 | 0 | 1 | 1 | 0 | 5 | 0 | 0/1 | – | trop pauvre |
| porte_de_vincennes | Porte de Vincennes | M1 | 6 | 0 | 0 | 0 | 0 | 6 | 0 | – | 0/2 | trop pauvre |
| porte_des_lilas | Porte des Lilas | M3bis, M11 | 1 | 0 | 0 | 0 | 0 | 7 | 0 | – | 0/6 | trop pauvre |
| porte_doree | Porte Dorée | M8 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | – | – | trop pauvre |
| porte_maillot | Neuilly - Porte Maillot - Porte Maillot | M1, RER C, RER E | 65 | 37 | 30 | 18 | 109 | 23 | 206 | 65/67 | 7/7 | modélisable comme le pilote |
| pre_saint_gervais | Pré Saint-Gervais | M7bis | 1 | 0 | 0 | 0 | 0 | 1 | 0 | – | 0/2 | trop pauvre |
| pyramides | Pyramides | M7, M14 | 3 | 0 | 0 | 0 | 0 | 4 | 0 | – | 0/2 | trop pauvre |
| pyrenees | Pyrénées | M11 | 2 | 0 | 1 | 0 | 0 | 6 | 0 | 0/1 | – | trop pauvre |
| quai_de_la_gare | Quai de la Gare | M6 | 3 | 0 | 0 | 0 | 0 | 2 | 0 | – | 1/1 | trop pauvre |
| quai_de_la_rapee | Quai de la Rapée | M5 | 17 | 4 | 0 | 0 | 0 | 1 | 4 | 2/4 | 0/2 | trop pauvre |
| quatre_septembre | Quatre Septembre | M3 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| rambuteau | Rambuteau | M11 | 57 | 3 | 6 | 4 | 15 | 4 | 4 | 6/9 | – | modélisable en partie (accès et liaisons seulement) |
| ranelagh | Ranelagh | M9 | 5 | 0 | 0 | 0 | 0 | 2 | 0 | – | 2/2 | trop pauvre |
| raspail | Raspail | M4, M6 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| reaumur_sebastopol | Réaumur - Sébastopol | M3, M4 | 15 | 11 | 0 | 1 | 19 | 5 | 29 | 11/11 | 2/4 | modélisable en partie (accès et liaisons seulement) |
| rennes | Rennes | M12 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | – | – | trop pauvre |
| reuilly_diderot | Reuilly — Diderot | M1, M8 | 1 | 0 | 0 | 0 | 0 | 4 | 0 | – | 0/2 | trop pauvre |
| richard_lenoir | Richard Lenoir | M5 | 3 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| richelieu_drouot | Richelieu - Drouot | M8, M9 | 31 | 13 | 2 | 0 | 27 | 8 | 0 | 0/15 | 0/4 | modélisable en partie (accès et liaisons seulement) |
| riquet | Riquet | M7 | 3 | 0 | 1 | 0 | 0 | 2 | 2 | 0/1 | – | trop pauvre |
| robespierre | Robespierre | M9 | 0 | 0 | 1 | 0 | 0 | 2 | 0 | 0/1 | – | trop pauvre |
| robinson | Robinson | RER B | 13 | 5 | 0 | 2 | 8 | 4 | 0 | 4/5 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| romainville_carnot | Romainville - Carnot | M11 | 5 | 1 | 0 | 0 | 0 | 5 | 4 | 1/1 | – | trop pauvre |
| rome | Rome | M2 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| rosa_parks | Rosa Parks | RER E | 64 | 2 | 2 | 4 | 15 | 5 | 0 | 4/4 | 1/1 | modélisable en partie (accès et liaisons seulement) |
| rosny_bois_perrier | Rosny - Bois-Perrier | M11, RER E | 6 | 7 | 1 | 0 | 3 | 5 | 0 | 6/8 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| rosny_sous_bois | Rosny-sous-Bois | RER E | 10 | 5 | 0 | 0 | 8 | 6 | 1 | 5/5 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| rue_de_la_pompe | Rue de la Pompe | M9 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | – | 2/2 | trop pauvre |
| rue_des_boulets | Rue des Boulets | M9 | 3 | 0 | 1 | 0 | 0 | 3 | 0 | 0/1 | – | trop pauvre |
| rue_du_bac | Rue du Bac | M12 | 8 | 3 | 2 | 0 | 0 | 2 | 2 | 2/5 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| rue_saint_maur | Rue Saint-Maur | M3 | 4 | 2 | 1 | 0 | 0 | 4 | 1 | 0/3 | 0/2 | modélisable en partie (accès et liaisons seulement) |
| rueil_malmaison | Rueil-Malmaison | RER A | 19 | 2 | 8 | 2 | 0 | 2 | 1 | 1/10 | 0/1 | modélisable en partie (accès et liaisons seulement) |
| rungis_la_fraternelle | Rungis - La Fraternelle | RER C | 1 | 0 | 0 | 0 | 1 | 2 | 0 | – | 0/2 | trop pauvre |
| saint_ambroise | Saint-Ambroise | M9 | 10 | 0 | 0 | 0 | 0 | 5 | 6 | – | – | trop pauvre |
| saint_denis_l_ile_saint_denis | Saint-Denis - L'Île-Saint-Denis | RER D | 123 | 20 | 3 | 8 | 21 | 11 | 1 | 23/23 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| saint_denis_pleyel | Saint-Denis - Pleyel | M14 | 18 | 2 | 4 | 0 | 0 | 4 | 2 | 6/6 | – | modélisable en partie (accès et liaisons seulement) |
| saint_denis_porte_de_paris | Saint-Denis - Porte de Paris | M13 | 20 | 9 | 1 | 3 | 0 | 5 | 31 | 10/10 | 2/3 | modélisable en partie (accès et liaisons seulement) |
| saint_denis_universite | Saint-Denis - Université | M13 | 2 | 0 | 0 | 0 | 3 | 3 | 0 | – | 2/3 | trop pauvre |
| saint_fargeau | Saint-Fargeau | M3bis | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| saint_francois_xavier | Saint-François-Xavier | M13 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| saint_georges | Saint-Georges | M12 | 11 | 7 | 0 | 0 | 3 | 2 | 20 | 7/7 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| saint_germain_des_pres | Saint-Germain-des-Prés | M4 | 13 | 0 | 0 | 0 | 0 | 4 | 0 | – | – | trop pauvre |
| saint_jacques | Saint-Jacques | M6 | 5 | 3 | 0 | 0 | 0 | 2 | 0 | 0/3 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| saint_mande | Saint-Mandé | M1 | 5 | 8 | 1 | 0 | 0 | 4 | 12 | 9/9 | 2/5 | modélisable en partie (accès et liaisons seulement) |
| saint_marcel | Saint-Marcel | M5 | 5 | 0 | 0 | 0 | 10 | 2 | 2 | – | 0/1 | trop pauvre |
| saint_maur_champigny | Saint-Maur – Champigny | RER A | 7 | 0 | 1 | 1 | 2 | 4 | 0 | 0/1 | 0/2 | trop pauvre |
| saint_maur_creteil | Saint-Maur Créteil | RER A | 3 | 0 | 0 | 2 | 0 | 1 | 0 | – | 0/2 | trop pauvre |
| saint_ouen | Saint-Ouen | M14, RER C | 41 | 13 | 17 | 16 | 38 | 12 | 107 | 29/30 | 3/3 | modélisable comme le pilote |
| saint_paul | Saint-Paul | M1 | 8 | 0 | 1 | 0 | 0 | 2 | 0 | 0/1 | 0/2 | trop pauvre |
| saint_philippe_du_roule | Saint-Philippe du Roule | M9 | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 0/1 | – | trop pauvre |
| saint_placide | Saint-Placide | M4 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | – | – | trop pauvre |
| saint_sebastien_froissart | Saint-Sébastien - Froissart | M8 | 6 | 0 | 0 | 0 | 0 | 2 | 3 | – | – | trop pauvre |
| saint_sulpice | Saint-Sulpice | M4 | 0 | 0 | 1 | 0 | 1 | 3 | 0 | 0/1 | – | trop pauvre |
| sceaux | Sceaux | RER B | 0 | 0 | 0 | 2 | 0 | 3 | 0 | – | 0/2 | trop pauvre |
| segur | Ségur | M10 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| sentier | Sentier | M3 | 12 | 7 | 0 | 0 | 8 | 2 | 14 | 6/7 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| serge_gainsbourg | Serge Gainsbourg | M11 | 6 | 2 | 1 | 1 | 0 | 4 | 9 | 2/3 | – | modélisable en partie (accès et liaisons seulement) |
| sevran_beaudottes | Sevran - Beaudottes | RER B | 14 | 7 | 3 | 4 | 18 | 3 | 11 | 10/10 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| sevran_livry | Sevran Livry | RER B | 25 | 12 | 1 | 6 | 11 | 7 | 34 | 13/13 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| sevres_babylone | Sèvres-Babylone | M10, M12 | 0 | 0 | 1 | 0 | 0 | 4 | 0 | 0/1 | 4/4 | trop pauvre |
| sevres_lecourbe | Sèvres-Lecourbe | M6 | 4 | 3 | 0 | 0 | 0 | 1 | 0 | 0/3 | 0/2 | trop pauvre |
| simplon | Simplon | M4 | 2 | 0 | 0 | 0 | 0 | 2 | 1 | – | – | trop pauvre |
| solferino | Solférino | M12 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | – | – | trop pauvre |
| stade_de_france_saint_denis | Stade de France - Saint-Denis | RER D | 33 | 3 | 2 | 4 | 8 | 4 | 19 | 5/5 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| stalingrad | Stalingrad | M2, M5, M7 | 6 | 1 | 1 | 0 | 1 | 8 | 5 | 1/2 | 0/2 | trop pauvre |
| strasbourg_saint_denis | Strasbourg - Saint-Denis | M4, M8, M9 | 16 | 0 | 0 | 0 | 0 | 8 | 0 | – | 0/2 | trop pauvre |
| sucy_bonneuil | Sucy - Bonneuil | RER A | 5 | 0 | 0 | 5 | 0 | 4 | 0 | – | 0/9 | modélisable en partie (accès et liaisons seulement) |
| sully_morland | Sully - Morland | M7 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | – | – | trop pauvre |
| telegraphe | Télégraphe | M11 | 1 | 0 | 0 | 0 | 0 | 4 | 0 | – | – | trop pauvre |
| temple | Temple | M3 | 7 | 0 | 0 | 0 | 16 | 1 | 20 | – | 4/4 | trop pauvre |
| ternes | Ternes | M2 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | – | – | trop pauvre |
| thiais_orly | Pont de Rungis Aéroport d'Orly - Thiais - Orly | M14, RER C | 19 | 2 | 2 | 0 | 7 | 9 | 12 | 4/4 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| tolbiac | Tolbiac | M7 | 11 | 8 | 1 | 0 | 6 | 7 | 24 | 9/9 | 2/3 | modélisable en partie (accès et liaisons seulement) |
| trinite_d_estienne_d_orves | Trinité d'Estienne d'Orves | M12 | 14 | 0 | 1 | 0 | 0 | 3 | 0 | 0/1 | – | trop pauvre |
| trocadero | Trocadéro | M6, M9 | 9 | 0 | 1 | 0 | 0 | 6 | 0 | 0/1 | 2/4 | trop pauvre |
| tuileries | Tuileries | M1 | 1 | 0 | 0 | 0 | 0 | 2 | 0 | – | 0/2 | trop pauvre |
| val_de_fontenay_rer_a | Val de Fontenay - Val-de-Fontenay (RER A) | RER A, RER E | 24 | 11 | 9 | 8 | 32 | 9 | 56 | 20/20 | 4/4 | modélisable en partie (accès et liaisons seulement) |
| vaneau | Vaneau | M10 | 2 | 0 | 0 | 0 | 0 | 1 | 0 | – | – | trop pauvre |
| varenne | Varenne | M13 | 0 | 1 | 0 | 1 | 28 | 1 | 0 | 1/1 | – | trop pauvre |
| vaugirard | Vaugirard | M12 | 2 | 4 | 1 | 1 | 8 | 3 | 5 | 5/5 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| vavin | Vavin | M4 | 9 | 1 | 1 | 0 | 0 | 4 | 5 | 1/2 | – | trop pauvre |
| vert_galant | Vert Galant | RER B | 8 | 8 | 0 | 5 | 14 | 5 | 17 | 8/8 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| victor_hugo | Victor Hugo | M2 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | – | – | trop pauvre |
| villejuif_gustave_roussy | Villejuif - Gustave Roussy | M14 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | – | – | trop pauvre |
| villejuif_leo_lagrange | Villejuif - Léo Lagrange | M7 | 5 | 1 | 1 | 0 | 0 | 5 | 4 | 0/2 | – | trop pauvre |
| villejuif_louis_aragon | Villejuif - Louis Aragon | M7 | 17 | 0 | 3 | 3 | 0 | 8 | 12 | 0/3 | – | modélisable en partie (accès et liaisons seulement) |
| villejuif_paul_vaillant_couturier | Villejuif - Paul Vaillant-Couturier | M7 | 3 | 0 | 1 | 0 | 0 | 3 | 3 | 0/1 | – | trop pauvre |
| villeneuve_le_roi | Villeneuve-le-Roi | RER C | 6 | 5 | 0 | 0 | 5 | 5 | 7 | 5/5 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| villeneuve_triage | Villeneuve Triage | RER D | 3 | 0 | 0 | 0 | 1 | 3 | 0 | – | 0/2 | trop pauvre |
| villiers | Villiers | M2, M3 | 3 | 1 | 2 | 0 | 0 | 4 | 2 | 1/3 | – | modélisable en partie (accès et liaisons seulement) |
| villiers_sur_marne_le_plessis_trevise | Villiers-sur-Marne - Le Plessis-Trévise | RER E | 23 | 10 | 3 | 4 | 14 | 4 | 0 | 13/13 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| vincennes | Vincennes | RER A | 9 | 0 | 2 | 2 | 0 | 4 | 2 | 0/2 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| viroflay_rive_gauche | Viroflay Rive Gauche | RER C | 48 | 6 | 9 | 7 | 9 | 2 | 47 | 15/15 | 3/3 | modélisable en partie (accès et liaisons seulement) |
| vitry_sur_seine | Vitry-sur-Seine | RER C | 26 | 6 | 1 | 4 | 18 | 8 | 0 | 7/7 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| volontaires | Volontaires | M12 | 8 | 5 | 0 | 0 | 11 | 2 | 19 | 5/5 | 2/2 | modélisable en partie (accès et liaisons seulement) |
| voltaire | Voltaire | M9 | 7 | 0 | 1 | 0 | 0 | 6 | 5 | 0/1 | – | trop pauvre |
| wagram | Wagram | M3 | 0 | 0 | 1 | 0 | 0 | 2 | 0 | 0/1 | – | trop pauvre |

### Bilan

Groupes d'audit : trop pauvre 223, modélisable en partie (accès et liaisons seulement) 157, modélisable comme le pilote 5.

Pôles ayant au moins un objet piéton à `level` < 0 hors quais : 189/385. Les mieux décrits (objets piétons à level < 0) : porte_maillot (206), porte_de_clichy (118), saint_ouen (107), nanterre_universite (100), esplanade_de_la_defense (92), gare_d_austerlitz (83), palais_royal_musee_du_louvre (83), pigalle (76), musee_d_orsay (66), cite (57).

Objets présents dans plusieurs pôles (emprises qui se chevauchent) : 3674 sur 87620 objets distincts ; dédoublonner par (osm_type, osm_id).

### Incohérences de tags (consignées, non corrigées)

Types d'incohérence (nombre de pôles concernés) : nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (56); escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) (53); objets piétons `tunnel=*` à `level` > 0 (14); ascenseurs à `level` unique (niveaux desservis non dits) (7); quais dont `level` et `layer` sont de signes opposés (4); `level` non numérique (4).

- `aime_cesaire` : 1/1 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `anatole_france` : 1/1 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `aulnay_sous_bois` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4176337631, 4176337616, 4176337602)
- `avenue_du_president_kennedy_maison_de_radio_france` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4224000130, 4224000097) ; 2 objets piétons `tunnel=*` à `level` > 0
- `avenue_foch` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6080257545) ; 1/5 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `avenue_henri_martin` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4310658532, 6080831047)
- `basilique_de_saint_denis` : 2/15 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `bastille` : 1 quais dont `level` et `layer` sont de signes opposés
- `belleville` : 1/2 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `billancourt` : 4/4 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `bir_hakeim` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6046637283, 11051007768) ; 1/10 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `blanche` : 1/1 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `bobigny_pablo_picasso` : 2/7 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `bondy` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 1177398550)
- `brochant` : 3/3 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `carrefour_pleyel` : 5/9 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `charenton_ecoles` : 3/13 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `chaville_velizy` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4229096802)
- `choisy_le_roi` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6081666409, 4183184540)
- `cited` : 3/18 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 1/4 ascenseurs à `level` unique (niveaux desservis non dits)
- `corentin_celton` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 8722175705) ; 1/1 ascenseurs à `level` unique (niveaux desservis non dits)
- `creteil_l_echat` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 10815258412, 343386567)
- `creteil_pompadour` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 9191240548, 2671637547, 11329735116)
- `drancy` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 2874290132) ; 1/15 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `epinay_sur_seine` : 5 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 5288124765, 5288124761, 6096108929, 6096108930, 1666169645) ; 2 objets piétons `tunnel=*` à `level` > 0
- `esplanade_de_la_defense` : 1 objets piétons `tunnel=*` à `level` > 0
- `etienne_marcel` : 1/6 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `europe` : 3 objets piétons `tunnel=*` à `level` > 0 ; 3 quais dont `level` et `layer` sont de signes opposés
- `franklin_d_roosevelt` : 2/2 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `gaite` : 1/5 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 3 objets piétons `tunnel=*` à `level` > 0 ; 2 quais dont `level` et `layer` sont de signes opposés
- `gambetta` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6282142334, 6282142333, 6282142326) ; 5/8 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `gare_d_austerlitz` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6657112836, 4066880452, 11349202819) ; 1/19 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `gennevilliers` : 1 objets piétons `tunnel=*` à `level` > 0
- `glaciere` : 1/6 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `goncourt` : 1/1 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `houilles_carrieres_sur_seine` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4138888636) ; 1/17 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `issy` : 1/4 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `issy_val_de_seine` : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 1096679909, 2386457707, 3231342077, 2386457712) ; 1 objets piétons `tunnel=*` à `level` > 0
- `ivry_sur_seine` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6669408957, 6669408983, 6669408979) ; 1/8 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `javel` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 11051317845, 11051317842) ; 1/5 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 1 objets piétons `tunnel=*` à `level` > 0
- `jussieu` : 3/16 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `la_courneuve_aubervilliers` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4210640694, 4210640714)
- `la_muette` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4223579609, 4223579641)
- `laplace` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 5152494379)
- `le_blanc_mesnil` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 2874507025)
- `le_bourget` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6929925607) ; 5/21 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `le_chenay_gagny` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 2810870403, 9409664830, 9409664831)
- `le_kremlin_bicetre` : 1/1 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `le_raincy_villemomble_montfermeil` : 2/7 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `le_vert_de_maisons` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 9148160410)
- `les_boullereaux_champigny` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4223613308, 4223613332) ; 2/6 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `les_saules` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 11187960449, 11187960450)
- `mairie_de_clichy` : 4/8 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; `level` non numérique : `-1,0` (2), `-1,-2` (1), `-4;-3-2;-1` (1), `-4;-3-2;-1;0` (1)
- `mairie_de_montrouge` : 9/23 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `mairie_de_saint_ouen` : 3/9 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `maisons_alfort_alfortville` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 9193357253, 9193357264) ; 4/16 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `meudon_val_fleury` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 12144670336, 12144670346)
- `montreuil_hopital` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 13287627036)
- `musee_d_orsay` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6007514686, 6014886962, 6014886957)
- `nanterre_la_folie` : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6027700580, 6027700582, 6027700581, 6027700579)
- `nanterre_universite` : 7 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6911946587, 3922313185, 6911946589, 3922313146, 6911946590, 3922313002)
- `nationale` : 2 objets piétons `tunnel=*` à `level` > 0 ; `level` non numérique : `p` (1)
- `nogent_le_perreux` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4215056891)
- `noisy_le_grand_mont_dest` : 4/4 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 1 objets piétons `tunnel=*` à `level` > 0
- `noisy_le_sec` : 5 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 3587559461, 9221012197, 3587559455, 3587559459, 3696872248)
- `orly_ville` : 1/4 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `ourcq` : 3/3 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `pantin` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 5991150892, 5991150896) ; 1/5 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 2/7 ascenseurs à `level` unique (niveaux desservis non dits)
- `pereire` : 2/4 ascenseurs à `level` unique (niveaux desservis non dits)
- `pernety` : 1/2 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `pierrefitte_stains` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 5223488118, 9238490928)
- `place_de_clichy` : `level` non numérique : `0,-1` (1)
- `pont_cardinet` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 8238115767, 8238115763) ; 2 objets piétons `tunnel=*` à `level` > 0
- `pont_de_l_alma` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 9714531784, 9714561032) ; 1/5 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `pont_du_garigliano` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 2386426354, 2386426340, 3655665324) ; 1/8 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 2 objets piétons `tunnel=*` à `level` > 0 ; 2 quais dont `level` et `layer` sont de signes opposés
- `pont_neuf` : 1/2 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `porte_de_clichy` : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4129934846, 4129936104, 8330829302, 8330855445)
- `porte_de_vincennes` : 3 objets piétons `tunnel=*` à `level` > 0
- `porte_maillot` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 2389536709, 12202193168, 12202193173) ; 4/65 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 4/18 ascenseurs à `level` unique (niveaux desservis non dits)
- `rambuteau` : 10 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 3697377433, 3697377432, 3697377430, 3697377431, 3697377429, 3697377428)
- `robinson` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 12076132308) ; 1/4 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `rosa_parks` : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 3887726613, 3958367751, 9450248844, 9450248845)
- `rosny_sous_bois` : 1/5 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `rueil_malmaison` : 1/1 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `saint_denis_l_ile_saint_denis` : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 11025769116, 11025769117, 11025769125, 11025769126) ; 8 objets piétons `tunnel=*` à `level` > 0
- `saint_georges` : 1/7 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `saint_mande` : 1/9 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `saint_ouen` : 3 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6106422846, 8237530594, 9712513491)
- `sevran_beaudottes` : 4/10 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `sevran_livry` : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 10976926505, 2783190639, 10976926518, 10976926532) ; 3/13 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `stade_de_france_saint_denis` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 2809950622)
- `ternes` : `level` non numérique : `0,-1` (1)
- `val_de_fontenay_rer_a` : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 3870537615, 3870541276, 3870551515, 9585982482) ; 2/20 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `vaugirard` : 1/5 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu) ; 1/1 ascenseurs à `level` unique (niveaux desservis non dits)
- `vert_galant` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 9394195684) ; 1/5 ascenseurs à `level` unique (niveaux desservis non dits)
- `villiers_sur_marne_le_plessis_trevise` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4155928179, 4155928205) ; 6/13 escaliers (fixes ou mécaniques) à `level` unique (niveau de départ ou d'arrivée ? ambigu)
- `vincennes` : 1 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 12306648510)
- `viroflay_rive_gauche` : 4 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 6046078242, 4133637685, 4133640009, 4133640035)
- `vitry_sur_seine` : 2 nœuds où deux couloirs plats de `level` différents se raccordent sans escalier ni rampe (ex. nœuds 4223318301, 4223317981)

## Pièges pour le Modeleur d'intérieurs

- `level` OSM est un indice d'étage relatif, pas une cote : il ne donne ni profondeur ni hauteur ; les levels fractionnaires (-0.5, -1.5) sont des mezzanines ou paliers.
- Un escalier ou un escalier mécanique porte souvent un seul `level` (départ ou arrivée) ; la plage « a;b » n'est pas systématique : les extrémités se déduisent des ways raccordées.
- Les ascenseurs sont souvent des nœuds à `level` unique ou absent : les niveaux desservis sont à déduire des couloirs raccordés.
- Les objets peuvent apparaître dans deux pôles si les emprises se chevauchent (colonne `hub`) ; dédoublonner par (osm_type, osm_id).
- Les quais en ligne ou en point n'ont pas de largeur : volume à poser par valeur type étiquetée « heuristique ».
- Les gares SNCF de surface (Gare de Lyon, Montparnasse, Gare de l'Est) et la dalle de La Défense apportent des milliers d'objets à level >= 0 (halls, commerces, quais de surface) : filtrer sur level < 0 ou tunnel/indoor pour le sous-sol, et regarder les objets level 0 qui portent des escaliers vers le bas (accès).
- Valeurs aberrantes isolées (level 56 à Montparnasse, 29 à La Défense, 12 à l'Étoile, 7 à Saint-Michel) : tags d'immeubles, à ignorer.
- « Correspondance tracée » signifie seulement qu'un chemin piéton OSM relie les quais (nœuds partagés ou extrémité à moins de 3 m) ; à Nation et à l'Étoile il passe par des couloirs sans level : la topologie est là, pas la géométrie verticale.
- Des couloirs plats de levels différents se raccordent sans escalier (4 à 16 nœuds par pôle, listés) : rampe non taguée ou erreur ; ne pas en déduire un saut d'étage.
- Quais sans ligne : quais SNCF, doublons relation/way, quais de bus non tagués ; la ligne de chaque quai est dans la table réseau, pas dans poles_objets (colonne `nature` seulement).
- `uv run python -m pipeline.adapters.osm_hubs --network` ne retente que les pôles et lots sans brut en cache (les bruts présents ne sont jamais refaits) ; sans `--network`, rejeu sur le cache seul.
- Stations restantes : un pôle par `station_id` (ou par complexe regroupé, liste dans la section dédiée) ; propriété `display_name` des emprises = noms du modèle joints par « - ». En zone dense (Paris intra-muros, stations à 100-400 m), l'emprise d'une station contient souvent des couloirs, escaliers et accès de la station voisine (Mabillon / Saint-Germain-des-Prés, Rennes / Saint-Placide) : rattacher un objet à sa station par le graphe piéton et les quais, pas par la seule colonne `hub`.
- Stations restantes sans aucun objet piéton à level < 0 : OSM n'y décrit pas l'intérieur (ou le décrit sans `level`) ; les accès (`railway=subway_entrance`) et quais restent utilisables.
