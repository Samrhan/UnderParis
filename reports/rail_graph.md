# Graphe ferroviaire

Produit par `uv run python -m pipeline.inference.rail_graph`.

Nœuds : 60251 (dont 36462 sommets ajoutés par densification à 20 m). Segments : 60595. Ways : 2991.

## Choix

- Ways OSM en entrée : 3106. Écartées : 60 (autre réseau 19, sans ligne du périmètre 41 : Orlyval, lignes 15 à 18, faisceaux sans voisin).
- M2 : composante de 0.8 km reliée par une communication SUPPOSÉE de 3.0 m (nœuds 12802018096 – 3703619719) ; OSM ne cartographie aucun raccord.
- M7 : composante de 0.7 km reliée par une communication SUPPOSÉE de 4.8 m (nœuds 5527702561 – 635039724) ; OSM ne cartographie aucun raccord.
- M14 : composante de 27.4 km reliée par une communication SUPPOSÉE de 2.0 m (nœuds 11405147430 – 7309402516) ; OSM ne cartographie aucun raccord.
- RER C : composante de 5.2 km écartée de la ligne (à 558 m du reste ; isolée par la découpe de l'emprise ou tronçon sans raccord).
- RER C : composante de 5.2 km écartée de la ligne (à 573 m du reste ; isolée par la découpe de l'emprise ou tronçon sans raccord).
- RER C : composante de 3.8 km écartée de la ligne (à 5785 m du reste ; isolée par la découpe de l'emprise ou tronçon sans raccord).
- RER C : composante de 3.8 km écartée de la ligne (à 5784 m du reste ; isolée par la découpe de l'emprise ou tronçon sans raccord).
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
