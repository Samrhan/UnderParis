# Audit OSM : intérieurs des grands pôles

Généré par `uv run python -m pipeline.adapters.osm_hubs` le 2026-12-12. Source : OpenStreetMap via Overpass (ODbL, republiable avec attribution), une requête par pôle, bruts dans `data/raw/osm/poles_<pole>.json` (+ `.sha256`, `.overpassql`, `.meta.json`). Rien n'est corrigé : comptes et incohérences portent sur les tags tels quels.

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

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : gare_de_lyon M1 : level –, z modèle 26.0 m (prof. 8.7 m) ; gare_de_lyon M14 : level –, z modèle 17.6 m (prof. 16.2 m) ; gare_de_lyon RER A : level -3, 1, z modèle 14.8 m (prof. 23.3 m) ; gare_de_lyon RER D : level -3, 1, z modèle 25.6 m (prof. 13.5 m).

Échelle des niveaux : lignes trop proches en cote (< 4 m) pour juger ; `level:ref` 58, `repeat_on` 18, relations level 0.

Lecture de l'agent : intérieur riche (salles et couloirs à level, 58 `level:ref`) mais la gare SNCF de surface (levels 0 à 2, quais « Voies I et J »… level 1) est dans l'emprise : filtrer level >= 0 pour le sous-sol. Aucun quai M14 dans OSM ; M1 a des quais polygonaux sans level (layer -2). RER A et D partagent les quais « Voies 1 et 3 » et « 2 et 4 » (level -3). La cote z_rail du RER D à 120 m (25,6 m) mêle sans doute la rampe d'accès : elle ne contredit pas le partage des quais. Échelle : un seul repère (level -3 du RER) ; probablement commune à la station (quais SNCF level 1 au-dessus du hall 0).

## 2. gare_du_nord

Stations du modèle : gare_du_nord, paris_gare_du_nord, magenta, la_chapelle ; lignes : M2, M4, M5, RER B, RER D, RER E. Emprise (sud, ouest, nord, est) : (48.8784, 2.3537, 48.8858, 2.3625). Requête : telecharge.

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

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : auber RER A : level -5, z modèle 7.5 m (prof. 26.6 m) ; haussmann_saint_lazare RER E : level -7, z modèle -1.3 m (prof. 34.4 m) ; havre_caumartin M3 : level -2, z modèle 28.1 m (prof. 4.5 m) ; havre_caumartin M9 : level –, z modèle 22.4 m (prof. 9.9 m) ; opera M3 : level -2, z modèle 29.8 m (prof. 5.9 m) ; opera M7 : level -3, z modèle 23.9 m (prof. 11.0 m) ; opera M8 : level -5, -2, z modèle 18.0 m (prof. 17.6 m) ; saint_augustin M9 : level –, z modèle 22.1 m (prof. 9.9 m) ; saint_lazare M12 : level -3, -2, z modèle 18.9 m (prof. 13.6 m) ; saint_lazare M13 : level -4, z modèle 21.8 m (prof. 10.1 m) ; saint_lazare M14 : level -5, -4, 1, z modèle 5.9 m (prof. 27.2 m) ; saint_lazare M3 : level -2, z modèle 27.4 m (prof. 4.4 m).

Échelle des niveaux : dans une même station : échelle commune (8/8 paires concordantes avec l'ordre des cotes du modèle, 0 au même level, 0 inversées) ; entre stations du complexe : échelle commune avec écarts (25/28 paires concordantes avec l'ordre des cotes du modèle, 3 au même level, 0 inversées) ; ex. RER A (z 7.5, level -5) / M8 (z 18.0, level -5) ; M12 (z 18.9, level -3) / M7 (z 23.9, level -3) ; M14 (z 5.9, level -5) / M8 (z 18.0, level -5) ; `level:ref` 5, `repeat_on` 27, relations level 0.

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

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : montparnasse_bienvenue M12 : level -3, -2, z modèle 38.1 m (prof. 10.1 m) ; montparnasse_bienvenue M13 : level -3, z modèle 38.5 m (prof. 9.9 m) ; montparnasse_bienvenue M4 : level -2, z modèle 41.1 m (prof. 8.2 m) ; montparnasse_bienvenue M6 : level -2, z modèle 39.0 m (prof. 13.4 m).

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

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : la_defense_grande_arche M1 : level -3, -1, z modèle 45.8 m (prof. 17.2 m) ; la_defense_grande_arche RER A : level -4, -1, z modèle 34.4 m (prof. 28.7 m) ; la_defense_grande_arche RER E : level -7, z modèle 23.4 m (prof. 35.4 m).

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

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : nation M1 : level -2, z modèle 41.5 m (prof. 9.5 m) ; nation M2 : level -2, z modèle 40.3 m (prof. 10.3 m) ; nation M6 : level -2, z modèle 41.0 m (prof. 10.0 m) ; nation M9 : level –, z modèle 38.5 m (prof. 12.3 m) ; nation RER A : level -7, z modèle 21.1 m (prof. 30.1 m).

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

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : republique M11 : level -4, z modèle 19.1 m (prof. 16.5 m) ; republique M3 : level -3, -2, z modèle 21.6 m (prof. 15.0 m) ; republique M5 : level -2, z modèle 28.5 m (prof. 8.3 m) ; republique M8 : level -2, z modèle 31.4 m (prof. 5.2 m) ; republique M9 : level -2, z modèle 28.5 m (prof. 8.3 m).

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

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : charles_de_gaulle_etoile M1 : level -2, z modèle 46.1 m (prof. 10.7 m) ; charles_de_gaulle_etoile M2 : level -3, z modèle 40.4 m (prof. 15.6 m) ; charles_de_gaulle_etoile M6 : level -2, z modèle 48.0 m (prof. 8.7 m) ; charles_de_gaulle_etoile RER A : level -5, z modèle 29.7 m (prof. 27.3 m).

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

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : cluny_la_sorbonne M10 : level –, z modèle 21.9 m (prof. 14.4 m) ; odeon M10 : level –, z modèle 20.8 m (prof. 14.4 m) ; odeon M4 : level -3, z modèle 20.5 m (prof. 14.7 m) ; saint_michel M4 : level -3, z modèle 17.3 m (prof. 16.9 m) ; saint_michel_notre_dame RER B : level -6, z modèle 9.1 m (prof. 24.7 m) ; saint_michel_notre_dame RER C : level -2, z modèle 26.9 m (prof. 8.4 m).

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

Levels des quais et cote modélisée du rail (z_rail, valeur du modèle, pas une mesure) par station et ligne : invalides M13 : level -2, z modèle 20.3 m (prof. 11.7 m) ; invalides M8 : level -2, z modèle 10.7 m (prof. 20.4 m) ; invalides RER C : level -1, z modèle 28.0 m (prof. 6.0 m).

Échelle des niveaux : dans une même station : mixte (2/3 paires concordantes avec l'ordre des cotes du modèle, 1 au même level, 0 inversées) ; ex. M8 (z 10.7, level -2) / M13 (z 20.3, level -2) ; `level:ref` 2, `repeat_on` 6, relations level 0.

Lecture de l'agent : intérieur moyen mais complet (salles et couloirs à level, quais polygonaux reliés) ; M8 et M13 au même level -2 alors que le modèle place M8 10 m plus bas : la cote z_rail de M8 (10,7 m) est suspecte, les deux lignes sont voisines en profondeur ; RER C au level -1, au-dessus. Échelle commune probable.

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
- Trois pôles non extraits (Overpass a répondu HTTP 502 deux fois) : gare_du_nord, saint_lazare_auber_opera, republique ; `uv run python -m pipeline.adapters.osm_hubs --network` retentera seulement ceux-là (les bruts présents ne sont jamais refaits).
