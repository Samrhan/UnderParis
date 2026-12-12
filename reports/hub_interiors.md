# Intérieurs des grands pôles (hors pilote)

Produit par `uv run python -m pipeline.export.hub_interiors` (rejouable ; les altitudes des quais sont relues dans `data/canonical/` à chaque exécution). Source de la géométrie : OpenStreetMap (ODbL), `osm_poles_<pôle>`. Objets présents dans deux emprises : 76, gardés une fois (pôle dont l'emprise les contient, sinon station la plus proche).

## Méthode et étiquettes

- Sous-sol seulement : objets à `level` < 0 ; en surface, seuls les bouts hauts des liaisons qui descendent, les accès et les cheminements de level 0 de moins de 30 m qui les touchent. Level aberrants (> 5 ou < -10) ignorés ; les level fractionnaires sont des mezzanines (planchers interpolés).
- `level` est un indice d'étage. Échelle : points fixes = sol IGN (level 0, 10e centile du relief au droit des nœuds souterrains) et quais du modèle (médiane des quais d'un level) ; points non monotones écartés (sous-ensemble monotone de poids maximal, au moins 1 m par level) ; répartition régulière entre points fixes ; au-delà du plus bas, hauteur d'étage type (`pieton_osm_level_hauteur_grand_pole` 5,0 m, ou `_metro` 4,2 m pour un pôle de métro seul). Échelle par station dès que deux quais d'un même level divergent de plus de 4 m ou que les points fixes du pôle ne sont pas monotones.
- Étiquettes : plancher déduit d'un level = `floor_level_converted`, sigma = demi-hauteur d'étage + sigma du quai d'appui (+ moitié de l'écart entre quais d'un même level) ; sous le dernier quai ou sans quai = `heuristic` ; way sans level placée par son `layer` = `heuristic` (sigma + 1 m) ; surface = MNT IGN étiqueté `interpolated` (aucune valeur `cited` ni `elevation_document` dans cette partie). Un plancher de plain-pied avec un quai prend l'altitude du quai s'il reste entre les niveaux voisins de l'échelle ; sinon il garde l'échelle et l'écart est listé. Aucun quai n'est déplacé.
- Volées : géométrie du pilote (escaliers mécaniques ramenés entre 27 et 35°, escaliers fixes allongés au-delà de 35°, marches de 14 à 18 cm) ; si le tracé OSM fait plus de 45° pour le dénivelé déduit, la volée est `assumed` et son sigma élargi de la moitié du dénivelé. Hauteurs : salles 3,0 m (gabarit), bornées par le relief moins 1 m et par le plancher d'un espace au-dessus (minimum 2,5 m) ; couloirs 2,5 m × 3,0 m sauf `width` OSM.
- Graphe : nœuds aux extrémités et jonctions, arcs couloir / escalier / escalator / ascenseur ; espaces contigus de même level reliés (contiguïté OSM, comme le pilote). Aucune correspondance inventée : seul un raccord de moins de 15 m entre un bout d'escalier ou d'ascenseur libre et le quai de même level est ajouté, `assumed`.

## Synthèse

| pôle | qualité | salles | couloirs | escaliers | esc. méca. | ascenseurs | supposés (objets) | supposés (m) | échelle | composantes (≥ 2 nœuds) | lignes reliées entre elles |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gare_de_lyon | complet | 10 | 117 | 44 | 52 | 7 | 42 (18.3%) | 760 (14.6%) | commune (une seule station ; points fixes triés) | 1 | M1, M14, RER A, RER D |
| gare_du_nord | complet | 31 | 394 | 106 | 87 | 29 | 14 (2.2%) | 251 (2.4%) | commune au pôle | 5 | M2, M4, M5, RER B, RER D, RER E |
| saint_lazare_auber_opera | complet | 112 | 405 | 123 | 103 | 19 | 35 (4.6%) | 929 (8.6%) | par station | 11 | M12, M13, M14, M3, M7, M8, M9, RER A, RER E |
| montparnasse_bienvenue | complet | 38 | 79 | 53 | 17 | 8 | 7 (3.6%) | 64 (3.9%) | commune au pôle | 3 | M12, M13, M4, M6 |
| gare_de_l_est | complet | 38 | 95 | 41 | 10 | 4 | 5 (2.7%) | 57 (3.5%) | commune au pôle | 4 | M4, M5, M7 |
| la_defense | complet | 48 | 316 | 74 | 102 | 35 | 21 (3.7%) | 475 (5.5%) | commune (une seule station ; points fixes triés) | 1 | M1, RER A, RER E |
| nation | accès et liaisons seulement | 0 | 18 | 4 | 0 | 1 | 10 (43.5%) | 241 (46.0%) | commune au pôle | 9 | M1, M2, M6, M9, RER A |
| republique | complet | 37 | 47 | 21 | 1 | 0 | 5 (4.7%) | 62 (3.8%) | commune au pôle | 2 | M11, M3, M5, M8, M9 |
| charles_de_gaulle_etoile | accès et liaisons seulement | 0 | 15 | 3 | 0 | 0 | 10 (55.6%) | 182 (36.6%) | commune au pôle | 3 | M1, M2, M6, RER A |
| saint_michel_notre_dame | accès et liaisons seulement | 25 | 83 | 50 | 21 | 2 | 10 (5.5%) | 166 (6.2%) | par station | 2 | M10, M4, RER B, RER C |
| bibliotheque_francois_mitterrand | complet | 13 | 281 | 47 | 25 | 7 | 4 (1.1%) | 40 (1.0%) | commune au pôle | 1 | M14, RER C |
| invalides | complet | 14 | 49 | 19 | 16 | 8 | 20 (18.9%) | 389 (18.8%) | commune (une seule station ; points fixes triés) | 1 | M13, M8, RER C |

## gare_de_lyon (Gare de Lyon)

Stations : gare_de_lyon ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 2769 ; objets exportés : 230 (ascenseur 7, couloir 117, escalier 44, escalier_mecanique 52, salle 10) ; nœuds 398, arcs 731.

**Échelle des niveaux : commune (une seule station ; points fixes triés).** Raisons : points fixes non monotones à l'échelle du pôle : level -5 (M14, 18.6 m), level -2 (M1, 27.0 m).

Échelle commune au pôle gare_de_lyon (stations gare_de_lyon) : sol de référence 34.8 m ; points fixes : level -3 = 26.5 m (RER D, sigma quai 2.9), level -4 = 15.8 m (RER A, sigma quai 9.2) ; écartés (non monotones) : level -5 (M14, 18.6 m), level -2 (M1, 27.0 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -0.5 | 31.8 | 3.0 | niveau_converti | 5.4 |
| -1 | 31.3 | 3.5 | niveau_converti | 5.4 |
| -1.5 | 30.7 | 4.2 | niveau_converti | 5.4 |
| -2 | 29.3 | 5.6 | niveau_converti | 5.4 |
| -3 | 26.5 | 8.4 | niveau_converti | 5.4 |
| -4 | 15.8 | 19.0 | niveau_converti | 11.7 |
| -5 | 10.8 | 24.0 | heuristique | 13.7 |

Planchers de plain-pied avec un quai : level -3 (gare_de_lyon) quai(s) osm:way:406470899 à 15.9 m, échelle 26.5 m, retenu : echelle (quai hors des niveaux voisins).

Graphe : 1 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 398 nœuds : quais M1, M14, RER A, RER D ; 39 accès (entrées du modèle) ; 45 débouchés en surface (nœuds de level 0).

Pièges et écarts : 2 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 9 ascenseurs sans deux arrêts exploitables; 223 cheminements de surface écartés; 37 volées trop raides pour leur tracé, supposées; 1 planchers abaissés pour rester sous le relief; 1 raccords supposés vers un quai (< 15 m); 1 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 44 bouts de liaison sans espace d'arrivée.

## gare_du_nord (Gare du Nord - Magenta - La Chapelle)

Stations : gare_du_nord, paris_gare_du_nord, magenta, la_chapelle ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 5157 ; objets exportés : 647 (ascenseur 29, couloir 394, escalier 106, escalier_mecanique 87, salle 31) ; nœuds 971, arcs 1801.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle gare_du_nord (stations gare_du_nord, la_chapelle, magenta, paris_gare_du_nord) : sol de référence 52.5 m ; points fixes : level -2 = 48.2 m (M4, sigma quai 4.1), level -3 = 42.1 m (M5/RER D, sigma quai 4.0, écart 0.7 m), level -7 = 27.5 m (RER E, sigma quai 2.1, écart 0.2 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 49.0 | 3.5 | niveau_converti | 6.6 |
| -1.5 | 48.5 | 4.0 | niveau_converti | 6.6 |
| -2 | 48.2 | 4.4 | niveau_converti | 6.6 |
| -3 | 42.1 | 10.5 | niveau_converti | 6.8 |
| -4 | 38.4 | 14.1 | niveau_converti | 6.8 |
| -5 | 34.8 | 17.7 | niveau_converti | 6.8 |
| -7 | 27.5 | 25.0 | niveau_converti | 4.7 |

Planchers de plain-pied avec un quai : level -3 (gare_du_nord) quai(s) osm:way:588798748 à 41.4 m, échelle 42.1 m, retenu : quai.

Graphe : 5 composantes d'au moins 2 nœuds, plus 1 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 898 nœuds : quais M2, M4, M5, RER B, RER D, RER E ; 15 accès (entrées du modèle) ; 118 débouchés en surface (nœuds de level 0).

Pièges et écarts : 2 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 5 escaliers à level unique non déductibles, écartés; 21 ascenseurs sans deux arrêts exploitables; 158 cheminements de surface écartés; 10 volées trop raides pour leur tracé, supposées; 6 planchers abaissés pour rester sous le relief; 3 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 14 bouts de liaison sans espace d'arrivée.

## saint_lazare_auber_opera (Saint-Lazare - Haussmann - Auber - Opéra)

Stations : saint_lazare, haussmann_saint_lazare, auber, opera, havre_caumartin, saint_augustin ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 5091 ; objets exportés : 762 (ascenseur 19, couloir 405, escalier 123, escalier_mecanique 103, salle 112) ; nœuds 1187, arcs 2047.

**Échelle des niveaux : par station.** Raisons : level -5 : quais de M14, M8, RER A (auber, opera, saint_lazare) à 12.0 m d'écart ; level -3 : quais de M12, M7 (opera, saint_lazare) à 4.7 m d'écart ; points fixes non monotones à l'échelle du pôle : level -4 (M13, 22.7 m).

Échelle de la station auber (stations auber) : sol de référence 34.0 m ; points fixes : level -5 = 8.3 m (RER A, sigma quai 3.6).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 28.8 | 5.1 | niveau_converti | 6.1 |
| -2 | 23.7 | 10.3 | niveau_converti | 6.1 |
| -2.5 | 21.2 | 12.8 | niveau_converti | 6.1 |
| -3 | 18.6 | 15.4 | niveau_converti | 6.1 |
| -4 | 13.5 | 20.5 | niveau_converti | 6.1 |
| -5 | 8.3 | 25.6 | niveau_converti | 6.1 |
| -6 | 3.3 | 30.6 | heuristique | 8.1 |
| -7 | -1.7 | 35.6 | heuristique | 8.9 |

Échelle de la station haussmann_saint_lazare (stations haussmann_saint_lazare) : sol de référence 32.6 m ; points fixes : level -7 = -0.4 m (RER E, sigma quai 2.0).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 27.9 | 4.7 | niveau_converti | 4.5 |
| -2 | 23.2 | 9.4 | niveau_converti | 4.5 |
| -2.5 | 20.8 | 11.8 | niveau_converti | 4.5 |
| -3 | 18.5 | 14.1 | niveau_converti | 4.5 |
| -4 | 13.8 | 18.8 | niveau_converti | 4.5 |
| -5 | 9.1 | 23.5 | niveau_converti | 4.5 |
| -6 | 4.3 | 28.3 | niveau_converti | 4.5 |
| -7 | -0.4 | 33.0 | niveau_converti | 4.5 |

Échelle commune au pôle saint_lazare_auber_opera (stations havre_caumartin, saint_augustin) : sol de référence 32.2 m ; points fixes : level -2 = 29.4 m (M3, sigma quai 0.7, écart 2.4 m), level -3 = 22.5 m (M12/M7, sigma quai 3.6, écart 4.7 m), level -5 = 7.6 m (M14/M8/RER A, sigma quai 6.6, écart 12.0 m), level -7 = -0.4 m (RER E, sigma quai 2.0) ; écartés (non monotones) : level -4 (M13, 22.7 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 29.7 | 2.5 | niveau_converti | 4.4 |
| -2 | 29.4 | 2.8 | niveau_converti | 4.4 |
| -2.5 | 26.0 | 6.2 | niveau_converti | 8.4 |
| -3 | 22.5 | 9.7 | niveau_converti | 8.4 |
| -4 | 15.1 | 17.1 | niveau_converti | 15.1 |
| -5 | 7.6 | 24.6 | niveau_converti | 15.1 |
| -6 | 3.6 | 28.6 | niveau_converti | 15.1 |
| -7 | -0.4 | 32.6 | niveau_converti | 4.5 |

Échelle de la station opera (stations opera) : sol de référence 35.3 m ; points fixes : level -2 = 30.6 m (M3, sigma quai 0.5), level -3 = 24.9 m (M7, sigma quai 1.2), level -5 = 19.0 m (M8, sigma quai 0.5).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 31.8 | 3.5 | niveau_converti | 3.0 |
| -2 | 30.6 | 4.6 | niveau_converti | 3.0 |
| -2.5 | 27.7 | 7.5 | niveau_converti | 3.7 |
| -3 | 24.9 | 10.4 | niveau_converti | 3.7 |
| -4 | 21.9 | 13.3 | niveau_converti | 3.7 |
| -5 | 19.0 | 16.3 | niveau_converti | 3.0 |
| -6 | 14.0 | 21.3 | heuristique | 5.0 |
| -7 | 9.0 | 26.3 | heuristique | 5.9 |

Échelle de la station saint_lazare (stations saint_lazare) : sol de référence 32.0 m ; points fixes : level -2 = 28.2 m (M3, sigma quai 0.7), level -3 = 20.1 m (M12, sigma quai 3.6), level -5 = 6.9 m (M14, sigma quai 6.6) ; écartés (non monotones) : level -4 (M13, 22.7 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 28.5 | 3.5 | niveau_converti | 3.2 |
| -2 | 28.2 | 3.8 | niveau_converti | 3.2 |
| -2.5 | 24.2 | 7.8 | niveau_converti | 6.1 |
| -3 | 20.1 | 11.9 | niveau_converti | 6.1 |
| -4 | 13.5 | 18.5 | niveau_converti | 9.1 |
| -5 | 6.9 | 25.1 | niveau_converti | 9.1 |
| -6 | 1.9 | 30.1 | heuristique | 11.1 |
| -7 | -3.1 | 35.1 | heuristique | 11.9 |

Planchers de plain-pied avec un quai : level -2 (saint_lazare) quai(s) osm:way:350327540 à 28.2 m, échelle 28.2 m, retenu : echelle (quai hors des niveaux voisins); level -2 (saint_lazare) quai(s) osm:way:350327546 à 28.2 m, échelle 28.2 m, retenu : echelle (quai hors des niveaux voisins); level -4 (saint_lazare) quai(s) osm:way:348035135, osm:way:680572855 à 14.7 m, échelle 13.5 m, retenu : quai; level -4 (saint_lazare) quai(s) osm:way:680572853 à 6.8 m, échelle 13.5 m, retenu : echelle (quai hors des niveaux voisins); level -4 (saint_lazare) quai(s) osm:way:348035136 à 22.7 m, échelle 13.5 m, retenu : echelle (quai hors des niveaux voisins).

Graphe : 11 composantes d'au moins 2 nœuds, plus 6 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 1126 nœuds : quais M12, M13, M14, M3, M7, M8, M9, RER A, RER E ; 25 accès (entrées du modèle) ; 69 débouchés en surface (nœuds de level 0).

Pièges et écarts : 1 escaliers à level unique ou absent complétés par les cheminements raccordés; 4 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 20 escaliers à level unique non déductibles, écartés; 1 ascenseurs complétés par les cheminements raccordés; 4 ascenseurs sans deux arrêts exploitables; 1 objets à level aberrant (valeurs ignorées); 87 cheminements de surface écartés; 26 volées trop raides pour leur tracé, supposées; 10 planchers abaissés pour rester sous le relief; 11 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 44 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : espace_traverse_le_plancher_du_dessus 10.

## montparnasse_bienvenue (Montparnasse-Bienvenüe)

Stations : montparnasse_bienvenue ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 2763 ; objets exportés : 195 (ascenseur 8, couloir 79, escalier 53, escalier_mecanique 17, salle 38) ; nœuds 313, arcs 455.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle montparnasse_bienvenue (stations montparnasse_bienvenue) : sol de référence 48.5 m ; points fixes : level -2 = 42.9 m (M4/M6, sigma quai 2.8), level -3 = 41.0 m (M12/M13, sigma quai 3.1, écart 2.0 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 45.0 | 3.5 | niveau_converti | 5.3 |
| -1.5 | 44.3 | 4.2 | niveau_converti | 5.3 |
| -2 | 42.9 | 5.6 | niveau_converti | 5.3 |
| -3 | 41.0 | 7.5 | niveau_converti | 6.7 |
| -4 | 36.0 | 12.5 | heuristique | 8.7 |

Planchers de plain-pied avec un quai : level -3 (montparnasse_bienvenue) quai(s) osm:way:679436663 à 42.0 m, échelle 41.0 m, retenu : quai; level -3 (montparnasse_bienvenue) quai(s) osm:way:679493907 à 40.0 m, échelle 41.0 m, retenu : quai.

Graphe : 3 composantes d'au moins 2 nœuds, plus 2 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 295 nœuds : quais M12, M13, M4, M6 ; 2 accès (entrées du modèle) ; 35 débouchés en surface (nœuds de level 0).

Pièges et écarts : 4 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 10 escaliers à level unique non déductibles, écartés; 5 ascenseurs sans deux arrêts exploitables; 1 objets à level aberrant (valeurs ignorées); 229 cheminements de surface écartés; 3 volées trop raides pour leur tracé, supposées; 3 planchers abaissés pour rester sous le relief; 2 raccords supposés vers un quai (< 15 m); 9 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 14 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : espace_traverse_le_plancher_du_dessus 6.

## gare_de_l_est (Gare de l'Est)

Stations : gare_de_l_est ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 1636 ; objets exportés : 188 (ascenseur 4, couloir 95, escalier 41, escalier_mecanique 10, salle 38) ; nœuds 288, arcs 452.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle gare_de_l_est (stations gare_de_l_est) : sol de référence 44.1 m ; points fixes : level -2 = 39.5 m (M5/M7, sigma quai 4.3, écart 0.6 m), level -3 = 33.3 m (M4, sigma quai 6.0).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 40.6 | 3.5 | niveau_converti | 7.1 |
| -1.5 | 40.1 | 4.0 | niveau_converti | 7.1 |
| -2 | 39.5 | 4.6 | niveau_converti | 7.1 |
| -2.5 | 36.4 | 7.7 | niveau_converti | 8.5 |
| -3 | 33.3 | 10.9 | niveau_converti | 8.5 |
| -4 | 28.3 | 15.9 | heuristique | 10.5 |

Graphe : 4 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 238 nœuds : quais M4, M5, M7 ; 5 accès (entrées du modèle) ; 24 débouchés en surface (nœuds de level 0).

Pièges et écarts : 2 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 6 escaliers à level unique non déductibles, écartés; 2 ascenseurs sans deux arrêts exploitables; 41 cheminements de surface écartés; 3 volées trop raides pour leur tracé, supposées; 4 planchers abaissés pour rester sous le relief; 1 raccords supposés vers un quai (< 15 m); 7 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 21 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : espace_traverse_le_plancher_du_dessus 5; marche_hors_14_18_cm 6.

## la_defense (La Défense)

Stations : la_defense_grande_arche ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 2002 ; objets exportés : 575 (ascenseur 35, couloir 316, escalier 74, escalier_mecanique 102, salle 48) ; nœuds 833, arcs 1599.

**Échelle des niveaux : commune (une seule station ; points fixes triés).** Raisons : points fixes non monotones à l'échelle du pôle : level -1 (M1/RER A, 24.8 m).

Échelle commune au pôle la_defense (stations la_defense_grande_arche) : sol de référence 52.6 m ; points fixes : level -3 = 46.6 m (M1, sigma quai 6.3), level -4 = 35.5 m (RER A, sigma quai 8.2), level -7 = 24.3 m (RER E, sigma quai 0.5) ; écartés (non monotones) : level -1 (M1/RER A, 24.8 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 49.1 | 3.5 | niveau_converti | 8.8 |
| -1.5 | 48.6 | 4.0 | niveau_converti | 8.8 |
| -2 | 48.1 | 4.5 | niveau_converti | 8.8 |
| -3 | 46.6 | 6.0 | niveau_converti | 8.8 |
| -4 | 35.5 | 17.1 | niveau_converti | 10.7 |
| -5 | 31.8 | 20.8 | niveau_converti | 10.7 |
| -6 | 28.0 | 24.6 | niveau_converti | 10.7 |
| -7 | 24.3 | 28.3 | niveau_converti | 3.0 |

Planchers de plain-pied avec un quai : level -1 (la_defense_grande_arche) quai(s) osm:relation:13729137 à 24.8 m, échelle 49.1 m, retenu : echelle (quai hors des niveaux voisins); level -1 (la_defense_grande_arche) quai(s) osm:relation:13729138 à 25.4 m, échelle 49.1 m, retenu : echelle (quai hors des niveaux voisins); level -1 (la_defense_grande_arche) quai(s) osm:relation:13729139 à 24.4 m, échelle 49.1 m, retenu : echelle (quai hors des niveaux voisins).

Graphe : 1 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 833 nœuds : quais M1, RER A, RER E ; 28 accès (entrées du modèle) ; 45 débouchés en surface (nœuds de level 0).

Pièges et écarts : 1 escaliers à level unique ou absent complétés par les cheminements raccordés; 17 escaliers à level unique non déductibles, écartés; 13 ascenseurs sans deux arrêts exploitables; 1 objets à level aberrant (valeurs ignorées); 40 cheminements de surface écartés; 21 volées trop raides pour leur tracé, supposées; 1 planchers abaissés pour rester sous le relief; 10 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 18 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : espace_traverse_le_plancher_du_dessus 11.

## nation (Nation)

Stations : nation ; groupe de l'audit : modélisable en partie (accès et liaisons seulement). Objets OSM du pôle : 415 ; objets exportés : 23 (ascenseur 1, couloir 18, escalier 4) ; nœuds 35, arcs 27.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle nation (stations nation) : sol de référence 50.2 m ; points fixes : level -2 = 42.3 m (M1/M2/M6, sigma quai 2.9, écart 1.3 m), level -7 = 25.9 m (RER A, sigma quai 2.1).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 46.2 | 4.0 | niveau_converti | 6.0 |
| -2 | 42.3 | 8.0 | niveau_converti | 6.0 |
| -7 | 25.9 | 24.4 | niveau_converti | 4.6 |

Planchers de plain-pied avec un quai : level -2 (nation) quai(s) osm:way:804580153 à 41.1 m, échelle 42.3 m, retenu : quai.

Graphe : 9 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 11 nœuds : quais M1, M2, M6, M9, RER A ; 0 accès (entrées du modèle) ; 0 débouchés en surface (nœuds de level 0).

Pièges et écarts : 1 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 1 escaliers à level unique non déductibles, écartés; 1 ascenseurs sans deux arrêts exploitables; 1 cheminements de surface écartés; 1 planchers abaissés pour rester sous le relief; 17 bouts de liaison sans espace d'arrivée.

## republique (République)

Stations : republique ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 948 ; objets exportés : 106 (couloir 47, escalier 21, escalier_mecanique 1, salle 37) ; nœuds 183, arcs 252.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle republique (stations republique) : sol de référence 35.6 m ; points fixes : level -2 = 29.5 m (M5/M9, sigma quai 5.1, écart 2.8 m), level -3 = 22.5 m (M3, sigma quai 0.8), level -4 = 20.3 m (M11, sigma quai 1.9, écart 0.8 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 32.1 | 3.5 | niveau_converti | 9.0 |
| -1.5 | 31.0 | 4.5 | niveau_converti | 9.0 |
| -2 | 29.5 | 6.0 | niveau_converti | 9.0 |
| -3 | 22.5 | 13.1 | niveau_converti | 3.3 |
| -4 | 20.3 | 15.2 | niveau_converti | 4.8 |

Planchers de plain-pied avec un quai : level -2 (republique) quai(s) osm:way:313420195 à 32.3 m, échelle 29.5 m, retenu : echelle (quai hors des niveaux voisins); level -2 (republique) quai(s) osm:way:313420200 à 32.3 m, échelle 29.5 m, retenu : echelle (quai hors des niveaux voisins).

Graphe : 2 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 180 nœuds : quais M11, M3, M5, M8, M9 ; 9 accès (entrées du modèle) ; 3 débouchés en surface (nœuds de level 0).

Pièges et écarts : 4 escaliers à level unique ou absent complétés par les cheminements raccordés; 3 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 17 cheminements de surface écartés; 2 volées trop raides pour leur tracé, supposées; 1 planchers abaissés pour rester sous le relief; 4 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 18 bouts de liaison sans espace d'arrivée.

## charles_de_gaulle_etoile (Charles de Gaulle - Étoile)

Stations : charles_de_gaulle_etoile ; groupe de l'audit : modélisable en partie (accès et liaisons seulement). Objets OSM du pôle : 451 ; objets exportés : 18 (couloir 15, escalier 3) ; nœuds 22, arcs 19.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle charles_de_gaulle_etoile (stations charles_de_gaulle_etoile) : sol de référence 55.6 m ; points fixes : level -2 = 48.1 m (M1/M6, sigma quai 2.3, écart 1.8 m), level -3 = 41.4 m (M2, sigma quai 0.9), level -5 = 30.8 m (RER A, sigma quai 6.2).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 51.8 | 3.7 | niveau_converti | 5.7 |
| -2 | 48.1 | 7.5 | niveau_converti | 5.7 |
| -3 | 41.4 | 14.1 | niveau_converti | 3.4 |
| -5 | 30.8 | 24.8 | niveau_converti | 8.7 |

Planchers de plain-pied avec un quai : level -2 (charles_de_gaulle_etoile) quai(s) osm:way:680326906 à 47.2 m, échelle 48.1 m, retenu : quai; level -2 (charles_de_gaulle_etoile) quai(s) osm:way:680326910 à 47.2 m, échelle 48.1 m, retenu : quai; level -2 (charles_de_gaulle_etoile) quai(s) osm:way:680326914 à 49.0 m, échelle 48.1 m, retenu : quai; level -2 (charles_de_gaulle_etoile) quai(s) osm:way:680326919 à 49.0 m, échelle 48.1 m, retenu : quai.

Graphe : 3 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 11 nœuds : quais M1, M2, M6, RER A ; 0 accès (entrées du modèle) ; 0 débouchés en surface (nœuds de level 0).

Pièges et écarts : 1 ascenseurs sans deux arrêts exploitables; 1 objets à level aberrant (valeurs ignorées); 1 planchers abaissés pour rester sous le relief; 8 bouts de liaison sans espace d'arrivée.

## saint_michel_notre_dame (Saint-Michel - Notre-Dame)

Stations : saint_michel, saint_michel_notre_dame, cluny_la_sorbonne, odeon ; groupe de l'audit : modélisable en partie (accès et liaisons seulement). Objets OSM du pôle : 2114 ; objets exportés : 181 (ascenseur 2, couloir 83, escalier 50, escalier_mecanique 21, salle 25) ; nœuds 263, arcs 454.

**Échelle des niveaux : par station.** Raisons : level -2 : quais de M4, RER C (odeon, saint_michel, saint_michel_notre_dame) à 9.4 m d'écart.

Échelle commune au pôle saint_michel_notre_dame (stations cluny_la_sorbonne) : sol de référence 33.0 m ; points fixes : level -2 = 21.7 m (M4/RER C, sigma quai 4.5, écart 9.4 m), level -3 = 18.2 m (M4, sigma quai 1.4), level -6 = 10.4 m (RER B, sigma quai 9.5).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -0.5 | 30.0 | 3.0 | niveau_converti | 11.7 |
| -1 | 27.4 | 5.7 | niveau_converti | 11.7 |
| -2 | 21.7 | 11.3 | niveau_converti | 11.7 |
| -2.5 | 19.9 | 13.1 | niveau_converti | 11.7 |
| -3 | 18.2 | 14.8 | niveau_converti | 3.9 |
| -4 | 15.6 | 17.4 | niveau_converti | 12.0 |
| -6 | 10.4 | 22.7 | niveau_converti | 12.0 |

Échelle de la station odeon (stations odeon) : sol de référence 35.1 m ; points fixes : level -2 = 21.7 m (M4, sigma quai 2.8).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -0.5 | 31.7 | 3.3 | niveau_converti | 5.3 |
| -1 | 28.4 | 6.7 | niveau_converti | 5.3 |
| -2 | 21.7 | 13.4 | niveau_converti | 5.3 |
| -2.5 | 19.2 | 15.9 | heuristique | 6.7 |
| -3 | 16.7 | 18.4 | heuristique | 7.3 |
| -4 | 11.7 | 23.4 | heuristique | 8.1 |
| -6 | 1.7 | 33.4 | heuristique | 9.3 |

Échelle de la station saint_michel (stations saint_michel) : sol de référence 33.4 m ; points fixes : level -3 = 18.2 m (M4, sigma quai 1.4) ; écartés (non monotones) : level -2 (M4, 18.4 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -0.5 | 30.4 | 3.0 | niveau_converti | 3.9 |
| -1 | 28.3 | 5.1 | niveau_converti | 3.9 |
| -2 | 23.3 | 10.1 | niveau_converti | 3.9 |
| -2.5 | 20.7 | 12.6 | niveau_converti | 3.9 |
| -3 | 18.2 | 15.2 | niveau_converti | 3.9 |
| -4 | 13.2 | 20.2 | heuristique | 5.9 |
| -6 | 3.2 | 30.2 | heuristique | 7.4 |

Échelle de la station saint_michel_notre_dame (stations saint_michel_notre_dame) : sol de référence 32.7 m ; points fixes : level -2 = 27.8 m (RER C, sigma quai 4.5), level -6 = 10.4 m (RER B, sigma quai 9.5).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -0.5 | 29.7 | 3.0 | niveau_converti | 7.0 |
| -1 | 29.2 | 3.5 | niveau_converti | 7.0 |
| -2 | 27.8 | 4.9 | niveau_converti | 7.0 |
| -2.5 | 25.6 | 7.1 | niveau_converti | 12.0 |
| -3 | 23.4 | 9.3 | niveau_converti | 12.0 |
| -4 | 19.1 | 13.6 | niveau_converti | 12.0 |
| -6 | 10.4 | 22.3 | niveau_converti | 12.0 |

Graphe : 2 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 238 nœuds : quais M10, M4, RER B, RER C ; 11 accès (entrées du modèle) ; 15 débouchés en surface (nœuds de level 0).

Pièges et écarts : 1 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 3 escaliers à level unique non déductibles, écartés; 8 ascenseurs sans deux arrêts exploitables; 1 cheminements de surface écartés; 6 volées trop raides pour leur tracé, supposées; 3 planchers abaissés pour rester sous le relief; 2 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 10 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : espace_traverse_le_plancher_du_dessus 2; marche_hors_14_18_cm 4.

## bibliotheque_francois_mitterrand (Bibliothèque François-Mitterrand)

Stations : bibliotheque_francois_mitterrand ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 1991 ; objets exportés : 373 (ascenseur 7, couloir 281, escalier 47, escalier_mecanique 25, salle 13) ; nœuds 443, arcs 876.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle bibliotheque_francois_mitterrand (stations bibliotheque_francois_mitterrand) : sol de référence 44.0 m ; points fixes : level -1 = 38.0 m (RER C, sigma quai 0.9), level -3 = 24.5 m (M14, sigma quai 7.0).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -0.5 | 41.0 | 3.0 | niveau_converti | 3.4 |
| -1 | 38.0 | 5.9 | niveau_converti | 3.4 |
| -1.5 | 34.7 | 9.3 | niveau_converti | 9.5 |
| -2 | 31.3 | 12.7 | niveau_converti | 9.5 |
| -2.5 | 27.9 | 16.1 | niveau_converti | 9.5 |
| -3 | 24.5 | 19.5 | niveau_converti | 9.5 |

Graphe : 1 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 443 nœuds : quais M14, RER C ; 5 accès (entrées du modèle) ; 35 débouchés en surface (nœuds de level 0).

Pièges et écarts : 5 ascenseurs sans deux arrêts exploitables; 15 cheminements de surface écartés; 3 volées trop raides pour leur tracé, supposées; 1 planchers abaissés pour rester sous le relief; 2 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 2 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : niveaux_qui_se_recouvrent 1.

## invalides (Invalides)

Stations : invalides ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 498 ; objets exportés : 106 (ascenseur 8, couloir 49, escalier 19, escalier_mecanique 16, salle 14) ; nœuds 167, arcs 278.

**Échelle des niveaux : commune (une seule station ; points fixes triés).** Raisons : level -2 : quais de M13, M8 (invalides) à 9.6 m d'écart.

Échelle commune au pôle invalides (stations invalides) : sol de référence 31.2 m ; points fixes : level -1 = 28.9 m (RER C, sigma quai 1.8), level -2 = 17.1 m (M13/M8, sigma quai 6.0, écart 9.6 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 28.9 | 2.3 | niveau_converti | 4.3 |
| -2 | 17.1 | 14.2 | niveau_converti | 13.3 |

Planchers de plain-pied avec un quai : level -2 (invalides) quai(s) osm:way:661689885 à 21.8 m, échelle 17.1 m, retenu : quai; level -2 (invalides) quai(s) osm:way:135681358 à 12.3 m, échelle 17.1 m, retenu : echelle (quai hors des niveaux voisins); level -2 (invalides) quai(s) osm:way:661689888 à 12.3 m, échelle 17.1 m, retenu : echelle (quai hors des niveaux voisins); level -2 (invalides) quai(s) osm:way:661689887 à 21.8 m, échelle 17.1 m, retenu : quai.

Graphe : 1 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 167 nœuds : quais M13, M8, RER C ; 7 accès (entrées du modèle) ; 8 débouchés en surface (nœuds de level 0).

Pièges et écarts : 5 escaliers à level unique non déductibles, écartés; 1 ascenseurs complétés par les cheminements raccordés; 20 volées trop raides pour leur tracé, supposées; 3 planchers abaissés pour rester sous le relief; 7 bouts de liaison sans espace d'arrivée.

## Étages dédoublés (sous-niveaux)

Dans une station, les quais d'un même `level` sont regroupés par ligne (ligne effective pour un quai partagé : celle dont les quais à ligne unique de la station ont l'altitude de modèle la plus proche). Des groupes distants de plus de 4 m dédoublent le level : le groupe haut garde le level, chaque groupe plus bas devient le sous-niveau L - 0,25 k, avec ses quais pour point fixe ; le level OSM d'origine reste dans la colonne `level_osm`. Les planchers se rattachent au sous-niveau du quai relié à plat, sinon au quai le plus proche en plan ; à égale distance, sous-niveau haut, `heuristic`, sigma élargi de la demi-différence. Un groupe dont la ligne est placée par OSM à un autre level (quai ou voie) n'est pas dédoublé : le quai est écarté des points fixes de ce level (ligne mal attribuée par le modèle). Une ligne sans quai à level négatif s'appuie sur les voies du modèle de même level (rail + 1,0 m).

Ordres connus (garde-fou, jamais une cote) : gare_de_lyon : RER A sous RER D (constat de l'utilisateur, 2026-12-12 : la A est un étage au-dessous, environ 10 m).

- gare_de_lyon : level -3 (gare_de_lyon) : RER D (26.5 m, sigma 2.9) et RER A (15.9 m, sigma 9.1) ; les quais osm:way:406470899 sont calés par le modèle sur la RER A, qu'OSM place à un autre level (voies ou quais) : écartés des points fixes de ce level (attribution de ligne du modèle douteuse)
- gare_de_lyon : ordre connu RER A sous RER D (constat de l'utilisateur, 2026-12-12 : la A est un étage au-dessous, environ 10 m) : respecté par les points fixes (RER A 15.8-15.8 m, RER D 26.5-26.5 m)
- saint_lazare_auber_opera : level -4 (saint_lazare) : M13 (22.7 m, sigma 4.8) et M14 (6.8 m, sigma 7.2) ; les quais osm:way:680572853, osm:way:680572855 sont calés par le modèle sur la M14, qu'OSM place à un autre level (voies ou quais) : écartés des points fixes de ce level (attribution de ligne du modèle douteuse)
- invalides : level -2 (invalides) : M13 (21.8 m, sigma 4.2) et M8 (12.3 m, sigma 6.0) ; écart 9.6 m inférieur à la somme des sigmas (10.3 m) : groupes non séparés, un seul niveau à la médiane

## Plafonnement au sol, sigmas des planchers, composantes isolées

Aucun sommet d'objet n'est au-dessus du sol IGN à son aplomb (relief interpolé au point ; assertion sur les douze pôles). Une tête d'escalier qui débouche est ramenée au sol ; une salle est plafonnée d'un bloc au plus bas sol de son contour.

| pôle | sommets plafonnés (objets) | dépassement max avant (m) | sigma max des planchers (m) | limite = (sol - quai le plus bas) / 2 (m) | planchers au-delà |
|---|---|---|---|---|---|
| gare_de_lyon | 10 | 0.70 | 11.7 | 9.5 | 2 |
| gare_du_nord | 31 | 3.75 | 14.1 | 12.5 | 18 |
| saint_lazare_auber_opera | 8 | 0.01 | 11.1 | 16.5 | 0 |
| montparnasse_bienvenue | 11 | 0.43 | 8.7 | 3.7 | 90 |
| gare_de_l_est | 6 | 0.01 | 10.5 | 5.4 | 101 |
| la_defense | 18 | 0.95 | 10.7 | 14.2 | 0 |
| nation | 1 | 0.00 | 7.3 | 12.2 | 0 |
| republique | 1 | 0.00 | 10.1 | 7.6 | 46 |
| charles_de_gaulle_etoile | 0 | 0.00 | 8.2 | 12.4 | 0 |
| saint_michel_notre_dame | 6 | 0.03 | 13.7 | 11.4 | 43 |
| bibliotheque_francois_mitterrand | 8 | 0.03 | 11.5 | 9.7 | 1 |
| invalides | 1 | 0.02 | 13.3 | 7.1 | 34 |

- gare_de_lyon : 2 planchers au-delà de la limite, niveaux -4 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.
- gare_du_nord : 18 planchers au-delà de la limite, niveaux -1 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.
- montparnasse_bienvenue : 90 planchers au-delà de la limite, niveaux -4, -3, -2, -1.5, -1 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.
- gare_de_l_est : 101 planchers au-delà de la limite, niveaux -4, -3, -2.5, -2, -1.5, -1 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.
- republique : 46 planchers au-delà de la limite, niveaux -2, -1.5, -1 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.
- saint_michel_notre_dame : 43 planchers au-delà de la limite, niveaux -6, -4, -3, -1 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.
- bibliotheque_francois_mitterrand : 1 planchers au-delà de la limite, niveaux -3 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.
- invalides : 34 planchers au-delà de la limite, niveaux -2 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.

Composantes sans quai : écartées si aucun de leurs objets ne porte de tag de transport public (`railway`, `public_transport`, `station`, `subway`, `train`, `network`…), gardées sinon. Règle générale, aucun identifiant.

- gare_de_lyon : écartée (sans quai, aucun tag de transport) ; 13 nœuds, 17 objets OSM, centre (654226, 6860726) (L93) ; noms : aucun ; levels -1, -1;0, -2, -2;-1, -6;-5;-4;-3;-2;-1;0, 0 ; tags de transport : aucun ; autres : highway=elevator, highway=footway, highway=steps, indoor=corridor, indoor=yes
- gare_de_lyon : écartée (sans quai, aucun tag de transport) ; 8 nœuds, 9 objets OSM, centre (654233, 6860699) (L93) ; noms : Parking dépose-minute ; levels -1, -1;0 ; tags de transport : aucun ; autres : amenity=parking, highway=elevator, highway=footway, highway=steps, indoor=area, indoor=room, indoor=yes
- gare_de_lyon : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (654021, 6860579) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 43 nœuds, 55 objets OSM, centre (652629, 6864711) (L93) ; noms : aucun ; levels -1, -1;-2, -1;0, -2, -2;-1, 0, 0;-1;-2 ; tags de transport : aucun ; autres : highway=elevator, highway=footway, highway=steps, indoor=corridor, indoor=door, indoor=room, indoor=yes, layer=-1
- gare_du_nord : gardée (sans quai mais tag de transport) ; 66 nœuds, 114 objets OSM, centre (653150, 6864565) (L93) ; noms : Gare de l'Est - Château-Landon, Souterrain sortie Château-Landon ; levels -1, -1;0, 0, 0;-1 ; tags de transport : railway=subway_entrance, railway=train_station_entrance ; autres : highway=footway, highway=steps, indoor=corridor, indoor=yes, layer=-1, layer=-2, tunnel=yes
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652632, 6864717) (L93) ; noms : aucun ; levels -2;0 ; tags de transport : aucun ; autres : highway=steps, indoor=yes
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652703, 6864639) (L93) ; noms : aucun ; levels -2;-1 ; tags de transport : aucun ; autres : highway=steps, indoor=yes, tunnel=yes
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652703, 6864637) (L93) ; noms : aucun ; levels -2;-1 ; tags de transport : aucun ; autres : highway=steps, indoor=yes, tunnel=yes
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652703, 6864635) (L93) ; noms : aucun ; levels -2;-1 ; tags de transport : aucun ; autres : highway=steps, indoor=yes, tunnel=yes
- saint_lazare_auber_opera : gardée (sans quai mais tag de transport) ; 9 nœuds, 15 objets OSM, centre (650829, 6863835) (L93) ; noms : Rue des Mathurins ; levels -1, 0 ; tags de transport : railway=subway_entrance ; autres : highway=elevator, highway=footway, layer=-1, tunnel=building_passage, tunnel=yes
- saint_lazare_auber_opera : gardée (sans quai mais tag de transport) ; 8 nœuds, 14 objets OSM, centre (651090, 6863874) (L93) ; noms : Boulevard Haussmann, Grands Magasins (Galeries Lafayette), Rue Halévy, Rue La Fayette, Rue de la Chaussée d'Antin ; levels aucun ; tags de transport : railway=subway_entrance ; autres : highway=footway, indoor=yes, layer=-1, tunnel=yes
- saint_lazare_auber_opera : gardée (sans quai mais tag de transport) ; 8 nœuds, 12 objets OSM, centre (650515, 6863630) (L93) ; noms : Place de la Madeleine, Rue Tronchet, Rue de Sèze ; levels aucun ; tags de transport : railway=subway_entrance ; autres : highway=elevator, highway=footway, indoor=yes, layer=-1, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (650781, 6863610) (L93) ; noms : Passage Caumartin ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (650719, 6863628) (L93) ; noms : Passage Caumartin ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- saint_lazare_auber_opera : gardée (sans quai mais tag de transport) ; 6 nœuds, 9 objets OSM, centre (650515, 6863482) (L93) ; noms : Rue Duphot, Église ; levels -1 ; tags de transport : railway=subway_entrance ; autres : highway=footway, highway=steps, indoor=yes, layer=-1, tunnel=yes
- saint_lazare_auber_opera : gardée (sans quai mais tag de transport) ; 14 nœuds, 20 objets OSM, centre (650651, 6864130) (L93) ; noms : Passage du Havre ; levels -1, -1;0, 0, 0;-1 ; tags de transport : railway=subway_entrance ; autres : highway=footway, highway=steps, indoor=corridor, indoor=yes, layer=-1, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (651006, 6863582) (L93) ; noms : aucun ; levels -2;-3 ; tags de transport : aucun ; autres : highway=steps, indoor=yes, layer=-2, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 3 nœuds, 4 objets OSM, centre (650421, 6864139) (L93) ; noms : aucun ; levels -0.5, -0.5;-1 ; tags de transport : aucun ; autres : highway=steps, indoor=area, indoor=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (650742, 6863703) (L93) ; noms : Rue Bruno Coquatrix ; levels aucun ; tags de transport : aucun ; autres : highway=pedestrian, layer=-1, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (650434, 6863651) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (650524, 6864256) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : indoor=corridor
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (650463, 6864129) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : indoor=corridor, layer=-1
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (650465, 6864120) (L93) ; noms : aucun ; levels -2 ; tags de transport : aucun ; autres : indoor=corridor
- montparnasse_bienvenue : écartée (sans quai, aucun tag de transport) ; 11 nœuds, 13 objets OSM, centre (650151, 6860282) (L93) ; noms : Parking Océane ; levels -1, -1;0;1;2, -1;2 ; tags de transport : aucun ; autres : amenity=parking, highway=elevator, highway=footway, indoor=area, indoor=door, indoor=room, layer=-1, parking=underground
- montparnasse_bienvenue : écartée (sans quai, aucun tag de transport) ; 6 nœuds, 9 objets OSM, centre (650016, 6860350) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : highway=footway, indoor=corridor
- montparnasse_bienvenue : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (649932, 6860715) (L93) ; noms : aucun ; levels -1;0 ; tags de transport : aucun ; autres : highway=steps, indoor=yes
- montparnasse_bienvenue : écartée (sans quai, aucun tag de transport) ; 3 nœuds, 4 objets OSM, centre (650035, 6860373) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : highway=footway, indoor=corridor
- montparnasse_bienvenue : gardée (sans quai mais tag de transport) ; 14 nœuds, 23 objets OSM, centre (650421, 6860590) (L93) ; noms : Boulevard Montparnasse, Boulevard du Montparnasse, Rue d'Odessa, Rue du Départ (Centre Commercial) ; levels -1 ; tags de transport : railway=subway_entrance ; autres : highway=footway, highway=steps, indoor=yes, layer=-1, tunnel=yes
- montparnasse_bienvenue : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (650368, 6860569) (L93) ; noms : aucun ; levels 0;-1 ; tags de transport : aucun ; autres : highway=steps, indoor=yes
- montparnasse_bienvenue : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (650184, 6860410) (L93) ; noms : aucun ; levels -1;0, 0 ; tags de transport : aucun ; autres : highway=steps
- gare_de_l_est : écartée (sans quai, aucun tag de transport) ; 18 nœuds, 21 objets OSM, centre (653018, 6864324) (L93) ; noms : aucun ; levels -1, -1;0, -2, -2;0, -3;-2;-1, -3;-2;-1;0, 0 ; tags de transport : aucun ; autres : highway=elevator, highway=footway, highway=steps, indoor=area, indoor=corridor, indoor=yes
- gare_de_l_est : gardée (sans quai mais tag de transport) ; 43 nœuds, 46 objets OSM, centre (653030, 6864223) (L93) ; noms : Place du 11 novembre 1918 ; levels -1, -1;0, -2, -2;-1, -3;-2, -4;-3;-2;-1;0, 0 ; tags de transport : railway=subway_entrance ; autres : amenity=parking, highway=elevator, highway=footway, highway=steps, indoor=area, indoor=corridor, indoor=room, indoor=yes
- gare_de_l_est : écartée (sans quai, aucun tag de transport) ; 3 nœuds, 5 objets OSM, centre (653024, 6864320) (L93) ; noms : aucun ; levels -1;0, 0 ; tags de transport : aucun ; autres : highway=footway, highway=steps, indoor=yes
- gare_de_l_est : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (653017, 6864229) (L93) ; noms : aucun ; levels -4;-3 ; tags de transport : aucun ; autres : highway=steps, indoor=yes
- gare_de_l_est : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (653063, 6864205) (L93) ; noms : aucun ; levels -4;-3 ; tags de transport : aucun ; autres : highway=steps, indoor=yes
- gare_de_l_est : gardée (sans quai mais tag de transport) ; 5 nœuds, 9 objets OSM, centre (652934, 6864270) (L93) ; noms : Rue d'Alsace ; levels -2;0, 0 ; tags de transport : railway=subway_entrance ; autres : highway=footway, highway=steps, indoor=yes
- gare_de_l_est : écartée (sans quai, aucun tag de transport) ; 6 nœuds, 10 objets OSM, centre (652884, 6864213) (L93) ; noms : aucun ; levels -3, -4;-3 ; tags de transport : aucun ; autres : highway=footway, highway=steps, indoor=yes, layer=-3, layer=-4, tunnel=yes
- gare_de_l_est : écartée (sans quai, aucun tag de transport) ; 3 nœuds, 4 objets OSM, centre (652914, 6864269) (L93) ; noms : aucun ; levels -2.5 ; tags de transport : aucun ; autres : highway=footway, indoor=corridor, indoor=yes, layer=-3, tunnel=yes
- la_defense : écartée (sans quai, aucun tag de transport) ; 22 nœuds, 23 objets OSM, centre (644221, 6866094) (L93) ; noms : aucun ; levels -1, -1;0, 0 ; tags de transport : aucun ; autres : highway=pedestrian, highway=steps, indoor=area, indoor=corridor
- la_defense : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (644128, 6865900) (L93) ; noms : aucun ; levels -1;0 ; tags de transport : aucun ; autres : highway=steps
- la_defense : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (644126, 6865900) (L93) ; noms : aucun ; levels -1;0 ; tags de transport : aucun ; autres : highway=steps
- la_defense : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (644214, 6866208) (L93) ; noms : aucun ; levels -1, -1;0, 0 ; tags de transport : aucun ; autres : highway=steps
- la_defense : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (644202, 6866203) (L93) ; noms : aucun ; levels -1, -1;0, 0 ; tags de transport : aucun ; autres : highway=steps
- la_defense : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (644183, 6866190) (L93) ; noms : aucun ; levels -1, -1;0, 0 ; tags de transport : aucun ; autres : highway=steps
- la_defense : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (644291, 6866017) (L93) ; noms : aucun ; levels -1, -1;0 ; tags de transport : aucun ; autres : highway=steps
- la_defense : écartée (sans quai, aucun tag de transport) ; 19 nœuds, 21 objets OSM, centre (644336, 6866263) (L93) ; noms : Place Carpeaux ; levels -1, -1.5;-1, -2, -2;-1 ; tags de transport : aucun ; autres : highway=elevator, highway=pedestrian, highway=steps
- la_defense : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (644380, 6866234) (L93) ; noms : aucun ; levels -1.5;-1 ; tags de transport : aucun ; autres : highway=steps
- la_defense : écartée (sans quai, aucun tag de transport) ; 9 nœuds, 10 objets OSM, centre (644338, 6865952) (L93) ; noms : Centre - Grande Arche ; levels -1, -1;0, -2;-1;0 ; tags de transport : aucun ; autres : highway=elevator, highway=steps, indoor=area
- la_defense : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (644137, 6866102) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : indoor=area
- la_defense : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (644298, 6866025) (L93) ; noms : aucun ; levels -2 ; tags de transport : aucun ; autres : indoor=corridor
- la_defense : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (644388, 6866248) (L93) ; noms : aucun ; levels -2 ; tags de transport : aucun ; autres : highway=pedestrian
- nation : gardée (sans quai mais tag de transport) ; 5 nœuds, 8 objets OSM, centre (655723, 6861113) (L93) ; noms : Avenue de Taillebourg ; levels -1 ; tags de transport : railway=subway_entrance ; autres : highway=footway, highway=steps, layer=-1, tunnel=yes
- nation : gardée (sans quai mais tag de transport) ; 5 nœuds, 7 objets OSM, centre (655700, 6861028) (L93) ; noms : Avenue du Bel-Air (RER) ; levels -1, 0;-1 ; tags de transport : railway=subway_entrance ; autres : highway=elevator, highway=footway, layer=-1, tunnel=yes
- republique : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (653220, 6863297) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, indoor=yes, layer=-1, tunnel=yes
- republique : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (653213, 6863285) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, indoor=yes, layer=-1, tunnel=yes
- republique : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (653200, 6863283) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, indoor=yes, layer=-1, tunnel=yes
- republique : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (653361, 6863263) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, indoor=yes, layer=-1, tunnel=yes
- republique : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (653327, 6863225) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, indoor=yes, layer=-1, tunnel=yes
- republique : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (653311, 6863238) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, indoor=yes, layer=-1, tunnel=yes
- republique : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (653390, 6863267) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : highway=footway, indoor=yes, layer=-2, tunnel=yes
- republique : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (653409, 6863170) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : indoor=corridor, layer=-1
- republique : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (653420, 6863231) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : indoor=corridor, layer=-1
- republique : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (653324, 6863221) (L93) ; noms : aucun ; levels -2 ; tags de transport : aucun ; autres : indoor=corridor, layer=-2
- charles_de_gaulle_etoile : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (648423, 6863981) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- charles_de_gaulle_etoile : gardée (sans quai mais tag de transport) ; 9 nœuds, 16 objets OSM, centre (648267, 6864009) (L93) ; noms : Passage du Souvenir, Rue de Presbourg ; levels aucun ; tags de transport : railway=subway_entrance ; autres : highway=footway, layer=-1, tunnel=yes
- saint_michel_notre_dame : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652075, 6861657) (L93) ; noms : Promenade René Capitant ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- saint_michel_notre_dame : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652141, 6861709) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- saint_michel_notre_dame : gardée (sans quai mais tag de transport) ; 25 nœuds, 36 objets OSM, centre (651790, 6861649) (L93) ; noms : Place Saint-André-des-Arts ; levels -1, -1;0, -2, -2.5, -2.5;-2, -2;-1, -3;-2.5 ; tags de transport : railway=subway_entrance ; autres : highway=steps, indoor=area, indoor=corridor, tunnel=yes
- bibliotheque_francois_mitterrand : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (654343, 6859024) (L93) ; noms : aucun ; levels -0.5 ; tags de transport : aucun ; autres : indoor=corridor, layer=-2
- invalides : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (649713, 6862657) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- invalides : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (649685, 6862641) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- invalides : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (649733, 6862647) (L93) ; noms : aucun ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes

## Correspondances réparées

Preuve d'existence exigée avant tout tracé : (a) même station du modèle desservant les deux lignes (`rule:correspondance_supposee`) ; (b) référentiel Apur (`apur_station_transport`) : une station qui dessert elle-même une des lignes y est annoncée avec l'autre ; (c) phrase d'un article Wikipédia en cache (`wikipedia_fr`, mot-clé relu à chaque exécution). Aucun fait, aucune topologie cartometro n'existe pour ces pôles (seul `clh.json` dans `data/interim/topologist/`). Les composantes sont reliées au plus court (nœuds les plus proches en plan), en commençant par la paire attestée la plus proche ; couloir plat supposé puis escalier supposé de pente gabarit (30°, marche 0,16 m), coude perpendiculaire si le plan est trop court. Ids `poles:<pôle>:supp:` ; `assumed` vrai, `heuristic`, sigma = plus grand sigma des deux bouts + 2 m. Une ligne absente du graphe OSM s'appuie sur le quai du modèle de la station la plus proche, sinon sur sa voie (rail + 1,0 m). Le croisement en plan d'une voie est signalé (passage dessus ou dessous supposé), pas évité.

| pôle | lignes par composante avant | après | liaisons ajoutées | longueur en plan (m) |
|---|---|---|---|---|
| gare_de_lyon | RER A/RER D ; M1 ; M14 | M1/M14/RER A/RER D | 2 | 54 |
| gare_du_nord | M4/M5/RER D/RER E ; M2 ; RER B | M2/M4/M5/RER B/RER D/RER E | 2 | 93 |
| saint_lazare_auber_opera | M12/M13/M14/M3/RER E ; RER A ; M3/M7/M8 ; M3 ; RER A ; M9 | M12/M13/M14/M3/M7/M8/M9/RER A/RER E | 5 | 552 |
| montparnasse_bienvenue | M12/M13/M6 ; M4 | M12/M13/M4/M6 | 1 | 24 |
| gare_de_l_est | M4/M5/M7 ; M4 | M4/M5/M7 | 1 | 11 |
| la_defense | M1/RER A/RER E | M1/RER A/RER E | 0 | 0 |
| nation | RER A ; RER A ; M6 ; M1 ; M1 ; M2 ; M2 ; M9 | M1/M2/M6/M9/RER A | 7 | 233 |
| republique | M11/M3/M5/M9 ; M3 ; M8 | M11/M3/M5/M8/M9 | 2 | 35 |
| charles_de_gaulle_etoile | M2 ; M2 ; RER A ; RER A ; M1 ; M1 ; M6 ; M6 | M1/M2/M6/RER A | 7 | 175 |
| saint_michel_notre_dame | RER B/RER C ; M10 ; M4 | M10/M4/RER B/RER C | 2 | 87 |
| bibliotheque_francois_mitterrand | RER C ; M14 | M14/RER C | 1 | 3 |
| invalides | M13/M8/RER C | M13/M8/RER C | 0 | 0 |

- gare_de_lyon : RER A/RER D - M14 : 14 m en plan entre composantes, dénivelé 7.8 m ; preuve : même station gare_de_lyon desservie par RER A et M14 (modèle canonique)
- gare_de_lyon : M14/RER A/RER D - M1 : 21 m en plan entre composantes, dénivelé 5.0 m ; preuve : même station gare_de_lyon desservie par M14 et M1 (modèle canonique)
- gare_de_lyon : ligne M1 absente du graphe OSM, appui sur le quai du modèle osm:way:756383638 (gare_de_lyon, 29.5 m)
- gare_de_lyon : ligne M14 absente du graphe OSM, appui sur le voie du modèle osm:way:1229873150:2 (gare_de_lyon, 18.6 m)
- gare_du_nord : M4/M5/RER D/RER E - RER B : 2 m en plan entre composantes, dénivelé 16.0 m ; preuve : référentiel Apur : station « Gare du Nord » (gare_du_nord, M4) annoncée en correspondance avec RER B
- gare_du_nord : M2 - M4/M5/RER B/RER D/RER E : 38 m en plan entre composantes, dénivelé 3.6 m ; preuve : Wikipédia (fr), article « La Chapelle (métro de Paris) » : correspondance écrite (mot-clé « couloir de correspondance » relu dans le cache)
- gare_du_nord : ligne M2 absente du graphe OSM, appui sur le quai du modèle osm:way:334709729 (la_chapelle, 57.5 m)
- gare_du_nord : ligne RER B absente du graphe OSM, appui sur le quai du modèle osm:way:111413901 (paris_gare_du_nord, 42.2 m)
- saint_lazare_auber_opera : M3 - M3/M7/M8 : 2 m en plan entre composantes, dénivelé 21.6 m ; preuve : deux quais de la M3 dans la même station opera : passage entre quais supposé
- saint_lazare_auber_opera : RER A - RER A : 15 m en plan entre composantes, dénivelé 0.0 m ; preuve : deux quais de la RER A dans la même station auber : passage entre quais supposé
- saint_lazare_auber_opera : M9 - M12/M13/M14/M3/RER E : 126 m en plan entre composantes, dénivelé 14.3 m ; preuve : Wikipédia (fr), article « Havre - Caumartin (métro de Paris) » : correspondance écrite (mot-clé « Auber » relu dans le cache)
- saint_lazare_auber_opera : M3/M7/M8 - RER A : 135 m en plan entre composantes, dénivelé 0.6 m ; preuve : référentiel Apur : station « Auber » (auber, RER A) annoncée en correspondance avec M3
- saint_lazare_auber_opera : M12/M13/M14/M3/M9/RER E - M3/M7/M8/RER A : 201 m en plan entre composantes, dénivelé 15.0 m ; preuve : Wikipédia (fr), article « Opéra (métro de Paris) » : correspondance écrite (mot-clé « Auber » relu dans le cache)
- saint_lazare_auber_opera : ligne M9 absente du graphe OSM, appui sur le voie du modèle osm:way:142160901:62 (havre_caumartin, 23.3 m)
- montparnasse_bienvenue : M4 - M12/M13/M6 : 24 m en plan entre composantes, dénivelé 2.9 m ; preuve : même station montparnasse_bienvenue desservie par M12 et M4 (modèle canonique)
- gare_de_l_est : M4/M5/M7 - M4 : 11 m en plan entre composantes, dénivelé 0.0 m ; preuve : deux quais de la M4 dans la même station gare_de_l_est : passage entre quais supposé
- nation : M1 - M1 : 11 m en plan entre composantes, dénivelé 0.0 m ; preuve : deux quais de la M1 dans la même station nation : passage entre quais supposé
- nation : M1 - M2 : 12 m en plan entre composantes, dénivelé 0.1 m ; preuve : même station nation desservie par M1 et M2 (modèle canonique)
- nation : M1/M2 - M2 : 13 m en plan entre composantes, dénivelé 1.1 m ; preuve : même station nation desservie par M1 et M2 (modèle canonique)
- nation : M1/M2 - RER A : 17 m en plan entre composantes, dénivelé 15.2 m ; preuve : même station nation desservie par RER A et M1 (modèle canonique)
- nation : RER A - M1/M2/RER A : 17 m en plan entre composantes, dénivelé 0.0 m ; preuve : même station nation desservie par RER A et M1 (modèle canonique)
- nation : M1/M2/RER A - M6 : 42 m en plan entre composantes, dénivelé 0.4 m ; preuve : même station nation desservie par M1 et M6 (modèle canonique)
- nation : M9 - M1/M2/M6/RER A : 81 m en plan entre composantes, dénivelé 13.6 m ; preuve : même station nation desservie par M1 et M9 (modèle canonique)
- nation : ligne M9 absente du graphe OSM, appui sur le quai du modèle osm:way:1467716319 (nation, 39.4 m)
- republique : M11/M3/M5/M9 - M3 : 5 m en plan entre composantes, dénivelé 7.0 m ; preuve : même station republique desservie par M11 et M3 (modèle canonique)
- republique : M8 - M11/M3/M5/M9 : 10 m en plan entre composantes, dénivelé 0.1 m ; preuve : même station republique desservie par M11 et M8 (modèle canonique)
- republique : ligne M8 absente du graphe OSM, appui sur le voie du modèle osm:way:756780046:3 (republique, 32.4 m)
- charles_de_gaulle_etoile : M1 - M1 : 9 m en plan entre composantes, dénivelé 0.0 m ; preuve : deux quais de la M1 dans la même station charles_de_gaulle_etoile : passage entre quais supposé
- charles_de_gaulle_etoile : M2 - M2 : 10 m en plan entre composantes, dénivelé 0.0 m ; preuve : deux quais de la M2 dans la même station charles_de_gaulle_etoile : passage entre quais supposé
- charles_de_gaulle_etoile : M6 - M1 : 10 m en plan entre composantes, dénivelé 1.8 m ; preuve : même station charles_de_gaulle_etoile desservie par M1 et M6 (modèle canonique)
- charles_de_gaulle_etoile : M1/M6 - M6 : 15 m en plan entre composantes, dénivelé 0.0 m ; preuve : même station charles_de_gaulle_etoile desservie par M1 et M6 (modèle canonique)
- charles_de_gaulle_etoile : RER A - RER A : 15 m en plan entre composantes, dénivelé 0.0 m ; preuve : deux quais de la RER A dans la même station charles_de_gaulle_etoile : passage entre quais supposé
- charles_de_gaulle_etoile : M1/M6 - RER A : 26 m en plan entre composantes, dénivelé 18.2 m ; preuve : même station charles_de_gaulle_etoile desservie par RER A et M1 (modèle canonique)
- charles_de_gaulle_etoile : M1/M6/RER A - M2 : 44 m en plan entre composantes, dénivelé 5.8 m ; preuve : même station charles_de_gaulle_etoile desservie par M2 et M1 (modèle canonique)
- saint_michel_notre_dame : RER B/RER C - M4 : 2 m en plan entre composantes, dénivelé 16.2 m ; preuve : référentiel Apur : station « Saint-Michel Notre-Dame » (saint_michel_notre_dame, RER B) annoncée en correspondance avec M4
- saint_michel_notre_dame : M4/RER B/RER C - M10 : 31 m en plan entre composantes, dénivelé 4.3 m ; preuve : Wikipédia (fr), article « Cluny - La Sorbonne (métro de Paris) » : correspondance écrite (mot-clé « Saint-Michel » relu dans le cache)
- saint_michel_notre_dame : ligne M10 absente du graphe OSM, appui sur le voie du modèle osm:way:49482893:33 (cluny_la_sorbonne, 23.1 m)
- saint_michel_notre_dame : ligne M4 absente du graphe OSM, appui sur le quai du modèle osm:way:330978946 (saint_michel, 18.2 m)
- bibliotheque_francois_mitterrand : RER C - M14 : 3 m en plan entre composantes, dénivelé 0.0 m ; preuve : même station bibliotheque_francois_mitterrand desservie par RER C et M14 (modèle canonique)
- bibliotheque_francois_mitterrand : ligne M14 absente du graphe OSM, appui sur le voie du modèle osm:way:1229873153:0 (bibliotheque_francois_mitterrand, 24.5 m)

## Limites

- Les altitudes des planchers sont des conversions de `level` appuyées sur les quais du modèle, eux-mêmes souvent `heuristic` ou `floor_level_converted` avec des sigmas de plusieurs mètres : la forme (qui est au-dessus de qui, où sont les couloirs) est fiable, la cote ne l'est pas.
- Là où le modèle place des quais d'un même level à des altitudes très différentes, le level est dédoublé (voir plus haut) ; les volées entre sous-niveaux éloignés deviennent souvent trop raides pour leur tracé OSM et sont alors marquées supposées.
- Hauteurs de salles et largeurs : gabarits, jamais mesurées. Les espaces `indoor=room` (commerces, locaux) ne sont pas exportés.
- Correspondances absentes d'OSM : tracées seulement si attestées (voir plus haut), tracé supposé au plus court ; aucun temps de correspondance publié n'a servi de contrôle (aucun n'est disponible et vérifié).
- Rien n'est tiré des axonométries ni de cartometro. Aucune source inaccessible : tout vient des bruts déjà sur disque.
