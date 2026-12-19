# Graphe ferroviaire

Produit par `uv run python -m pipeline.inference.rail_graph`.

Nœuds : 60285 (dont 36496 sommets ajoutés par densification à 20 m). Segments : 60595. Ways : 2991.

## Choix

- Ways OSM en entrée : 3106. Écartées : 60 (autre réseau 19, sans ligne du périmètre 41 : Orlyval, lignes 15 à 18, faisceaux sans voisin).
- M2 : composante de 0.8 km reliée par une communication SUPPOSÉE de 3.0 m (nœuds 12802018096 – 3703619719) ; OSM ne cartographie aucun raccord.
- M7 : composante de 0.7 km reliée par une communication SUPPOSÉE de 4.8 m (nœuds 5527702561 – 635039724) ; OSM ne cartographie aucun raccord.
- M14 : composante de 27.4 km reliée par une communication SUPPOSÉE de 2.0 m (nœuds 11405147430 – 7309402516) ; OSM ne cartographie aucun raccord.
- RER C : composante de 5.2 km écartée de la ligne (à 558 m du reste ; isolée par la découpe de l'emprise ou tronçon sans raccord).
- RER C : composante de 5.2 km écartée de la ligne (à 573 m du reste ; isolée par la découpe de l'emprise ou tronçon sans raccord).
- RER C : composante de 3.8 km écartée de la ligne (à 5785 m du reste ; isolée par la découpe de l'emprise ou tronçon sans raccord).
- RER C : composante de 3.8 km écartée de la ligne (à 5784 m du reste ; isolée par la découpe de l'emprise ou tronçon sans raccord).
- Nœuds OSM partagés par deux lignes qui les traversent (croisement ou superposition dessinés avec des nœuds communs, pas une jonction) : 34, dédoublés : 264475311 (M8 / M9 -> -36463), 1481147746 (M12 / M4 -> -36464), 6898067273 (M1 / M9 -> -36465), 6898067274 (M1 / M9 -> -36466), 8515111471 (M8 / M9 -> -36467), 8515111484 (M8 / M9 -> -36468), 8515111490 (M8 / M9 -> -36469), 10271553600 (M13 / M6 -> -36470), 10271553601 (M13 / M6 -> -36471), 11563663279 (M8 / M9 -> -36472), 11563663283 (M8 / M9 -> -36473), 11563663284 (M8 / M9 -> -36474), 11563663285 (M8 / M9 -> -36475), 11563663286 (M8 / M9 -> -36476), 11563663287 (M8 / M9 -> -36477), 11563663288 (M8 / M9 -> -36478), 11563663289 (M8 / M9 -> -36479), 11563663290 (M8 / M9 -> -36480), 11563663295 (M8 / M9 -> -36481), 11563663296 (M8 / M9 -> -36482), 11563663297 (M8 / M9 -> -36483), 11563663298 (M8 / M9 -> -36484), 11563663299 (M8 / M9 -> -36485), 11563663300 (M8 / M9 -> -36486), 11563663301 (M8 / M9 -> -36487), 11563663302 (M8 / M9 -> -36488), 11563663303 (M8 / M9 -> -36489), 11563663304 (M8 / M9 -> -36490), 11563663305 (M8 / M9 -> -36491), 11563663306 (M8 / M9 -> -36492), 11563663311 (M8 / M9 -> -36493), 11563663316 (M8 / M9 -> -36494), 11563663317 (M8 / M9 -> -36495), 11563663318 (M8 / M9 -> -36496).
- Pôle chatelet_les_halles : 7 voies à quai nommées (1A, 1B, 2A, 2B, 3, 4, Z), 109 nœuds, un seul niveau de quais.
- Stations x ligne : 522 ; sans voie rattachée : 5 (Orly Ville RER C, Rungis - La Fraternelle RER C, Chemin d'Antony RER C, Pont de Rungis Aéroport d'Orly RER C, Pierrefitte - Stains RER D).
- Origine de la zone de quai : {'points_d_arret+quais': 282, 'points_d_arret': 195, 'noeud_station': 36, 'voie_a_moins_de_150_m': 5, 'noeud_station+quais': 4}.

## Par ligne

| ligne | km de voies | composantes | souterrain | aérien | liens supposés | stations |
|---|---|---|---|---|---|---|
| M1 | 39.8 | 1 | 97 % | 1 % | 0 | 25 |
| M2 | 30.6 | 1 | 83 % | 13 % | 1 | 25 |
| M3 | 23.2 | 1 | 96 % | 0 % | 0 | 25 |
| M4 | 31.2 | 1 | 98 % | 0 % | 0 | 29 |
| M5 | 37.8 | 1 | 69 % | 4 % | 0 | 22 |
| M6 | 33.5 | 1 | 62 % | 28 % | 0 | 28 |
| M7 | 42.1 | 1 | 74 % | 0 % | 1 | 38 |
| M8 | 41.0 | 1 | 65 % | 2 % | 0 | 38 |
| M9 | 32.8 | 1 | 97 % | 0 % | 0 | 37 |
| M10 | 23.0 | 1 | 100 % | 0 % | 0 | 23 |
| M11 | 28.9 | 1 | 90 % | 4 % | 0 | 19 |
| M12 | 23.9 | 1 | 95 % | 0 % | 0 | 31 |
| M13 | 57.2 | 1 | 82 % | 3 % | 0 | 32 |
| M14 | 55.9 | 1 | 100 % | 0 % | 1 | 20 |
| M3bis | 6.2 | 1 | 100 % | 0 % | 0 | 4 |
| M7bis | 9.0 | 1 | 100 % | 0 % | 0 | 8 |
| RER A | 118.2 | 1 | 51 % | 9 % | 0 | 25 |
| RER B | 99.0 | 1 | 25 % | 3 % | 0 | 29 |
| RER C | 111.0 | 1 | 44 % | 6 % | 0 | 35 |
| RER D | 62.2 | 1 | 34 % | 2 % | 0 | 10 |
| RER E | 97.7 | 1 | 27 % | 3 % | 0 | 19 |
