# Intérieurs des pôles et stations (hors pilote)

Produit par `uv run python -m pipeline.export.hub_interiors` (rejouable ; les altitudes des quais sont relues dans `data/canonical/` à chaque exécution). Source de la géométrie : OpenStreetMap (ODbL), `osm_poles_<pôle>` pour les douze grands pôles extraits un par un, `osm_poles_lot_<nn>` pour les stations extraites par lots. Objets présents dans plusieurs emprises : 5578, gardés une fois (pôle dont l'emprise les contient, puis station la plus proche, distance prise au point de station ou à ses quais du modèle). Objets déjà modélisés par le pilote Châtelet-Les Halles, retirés des pôles (le pilote garde la priorité) : cite 1.

**193 pôles ou stations ont un intérieur exporté** (12 grands pôles, 181 autres) : 32 « complet », 116 « accès et liaisons seulement », 45 « fragments » ; 204 pôles extraits n'ont aucun intérieur (règle d'existence ci-dessous). Objets exportés : 6166 (couloir 3349, escalier 1361, escalier_mecanique 667, salle 544, ascenseur 245), dont 447 supposés.

## Règle d'existence et qualité

- **Existence** : un pôle n'a un intérieur exporté (et une entrée dans `poles.json`) que si OSM y décrit au moins 3 objets voyageurs souterrains (salle, couloir, escalier, escalier mécanique ou ascenseur issus d'un objet OSM, de niveau sous la surface), comptés après les filtres et AVANT toute réparation de correspondance. En deçà, rien n'est exporté : ni intérieur type, ni passage entre quais, ni liaison supposée. Les réparations ne s'appliquent qu'aux pôles retenus.
- **Qualité** : « complet » si au moins 20 objets OSM souterrains, au plus 25% d'objets supposés et toutes les lignes souterraines du pôle ont un quai relié à la surface dans le graphe (une ligne souterraine sans aucun quai dans le modèle empêche « complet ») ; « fragments » si les objets supposés sont majoritaires (plus de 50% en nombre ou en mètres), si aucune composante ne débouche en surface, ou si aucune ligne à quai souterrain n'a de quai relié à la surface ; sinon « accès et liaisons seulement ». Pour une gare de surface (aucune ligne souterraine), « complet » veut dire : passage souterrain décrit et relié à la surface.
- **Garde-fous des liaisons supposées** (tous pôles) : pas de liaison de plus de 300 m en plan ; pas de tracé qui couperait en plan une voie du modèle à moins de 3.1 m sous le rail ou 4.4 m au-dessus (on ne sait pas s'il passe dessus ou dessous) : les 200 paires de nœuds les plus proches des deux composantes sont essayées par distance croissante, la première sans conflit est retenue, sinon la liaison est refusée et listée.
- **Station sans quai dans le modèle** : une composante souterraine sans tag de transport est gardée si elle passe à moins de 30 m en plan des voies de la station (sinon elle serait écartée comme parking ou sous-sol voisin).

## Méthode et étiquettes

- Sous-sol seulement : objets à `level` < 0 ; en surface, seuls les bouts hauts des liaisons qui descendent, les accès et les cheminements de level 0 de moins de 30 m qui les touchent. Level aberrants (> 5 ou < -10) ignorés ; les level fractionnaires sont des mezzanines (planchers interpolés).
- `level` est un indice d'étage. Échelle : points fixes = sol IGN (level 0, 10e centile du relief au droit des nœuds souterrains) et quais du modèle (médiane des quais d'un level) ; points non monotones écartés (sous-ensemble monotone de poids maximal, au moins 1 m par level) ; répartition régulière entre points fixes ; au-delà du plus bas, hauteur d'étage type (`pieton_osm_level_hauteur_grand_pole` 5,0 m, ou `_metro` 4,2 m pour un pôle de métro seul). Échelle par station dès que deux quais d'un même level divergent de plus de 4 m ou que les points fixes du pôle ne sont pas monotones.
- Étiquettes : plancher déduit d'un level = `floor_level_converted`, sigma = demi-hauteur d'étage + sigma du quai d'appui (+ moitié de l'écart entre quais d'un même level) ; sous le dernier quai ou sans quai = `heuristic` ; way sans level placée par son `layer` = `heuristic` (sigma + 1 m) ; surface = MNT IGN étiqueté `interpolated` (aucune valeur `cited` ni `elevation_document` dans cette partie). Un plancher de plain-pied avec un quai prend l'altitude du quai s'il reste entre les niveaux voisins de l'échelle ; sinon il garde l'échelle et l'écart est listé. Aucun quai n'est déplacé.
- Volées : géométrie du pilote (escaliers mécaniques ramenés entre 27 et 35°, escaliers fixes allongés au-delà de 35°, marches de 14 à 18 cm) ; si le tracé OSM fait plus de 45° pour le dénivelé déduit, la volée est `assumed` et son sigma élargi de la moitié du dénivelé. Hauteurs : salles 3,0 m (gabarit), bornées par le relief moins 1 m et par le plancher d'un espace au-dessus (minimum 2,5 m) ; couloirs 2,5 m × 3,0 m sauf `width` OSM.
- Graphe : nœuds aux extrémités et jonctions, arcs couloir / escalier / escalator / ascenseur ; espaces contigus de même level reliés (contiguïté OSM, comme le pilote). Aucune correspondance inventée : seul un raccord de moins de 15 m entre un bout d'escalier ou d'ascenseur libre et le quai de même level est ajouté, `assumed`.

## Synthèse des douze grands pôles

| pôle | qualité | salles | couloirs | escaliers | esc. méca. | ascenseurs | supposés (objets) | supposés (m) | échelle | composantes (≥ 2 nœuds) | lignes reliées entre elles |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gare_de_lyon | complet | 10 | 117 | 44 | 52 | 7 | 42 (18.3%) | 768 (14.7%) | commune (une seule station ; points fixes triés) | 1 | M1, M14, RER A, RER D |
| gare_du_nord | complet | 30 | 362 | 90 | 86 | 29 | 13 (2.2%) | 218 (2.2%) | commune au pôle | 4 | M2, M4, M5, RER B, RER D, RER E |
| saint_lazare_auber_opera | complet | 106 | 393 | 123 | 103 | 19 | 36 (4.8%) | 916 (8.8%) | par station | 8 | M12, M13, M14, M3, M7, M8, M9, RER A, RER E |
| montparnasse_bienvenue | complet | 36 | 79 | 53 | 17 | 8 | 7 (3.6%) | 64 (3.9%) | commune au pôle | 3 | M12, M13, M4, M6 |
| gare_de_l_est | complet | 38 | 95 | 42 | 10 | 4 | 6 (3.2%) | 68 (4.2%) | commune au pôle | 4 | M4, M5, M7 |
| la_defense | complet | 48 | 316 | 74 | 102 | 35 | 21 (3.7%) | 475 (5.5%) | commune (une seule station ; points fixes triés) | 1 | M1, RER A, RER E |
| nation | fragments | 0 | 14 | 3 | 0 | 1 | 5 (27.8%) | 141 (33.2%) | commune au pôle | 10 | M9, RER A |
| republique | complet | 37 | 47 | 21 | 1 | 0 | 5 (4.7%) | 62 (3.8%) | commune au pôle | 2 | M11, M3, M5, M8, M9 |
| charles_de_gaulle_etoile | fragments | 0 | 14 | 6 | 0 | 0 | 12 (60.0%) | 291 (48.0%) | commune au pôle | 4 | M1, M2, M6, RER A |
| saint_michel_notre_dame | complet | 25 | 83 | 50 | 21 | 2 | 10 (5.5%) | 166 (6.2%) | par station | 2 | M10, M4, RER B, RER C |
| bibliotheque_francois_mitterrand | complet | 13 | 281 | 47 | 25 | 7 | 4 (1.1%) | 40 (1.0%) | commune au pôle | 1 | M14, RER C |
| invalides | complet | 14 | 49 | 19 | 16 | 8 | 20 (18.9%) | 389 (18.8%) | commune (une seule station ; points fixes triés) | 1 | M13, M8, RER C |

## gare_de_lyon (Gare de Lyon)

Stations : gare_de_lyon ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 2767 ; objets exportés : 230 (ascenseur 7, couloir 117, escalier 44, escalier_mecanique 52, salle 10) ; nœuds 398, arcs 731.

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
- composante de 398 nœuds : quais M1, M14, RER A, RER D ; 39 accès (entrées du modèle) ; 46 débouchés en surface (nœuds de level 0).

Pièges et écarts : 2 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 9 ascenseurs sans deux arrêts exploitables; 223 cheminements de surface écartés; 37 volées trop raides pour leur tracé, supposées; 1 planchers abaissés pour rester sous le relief; 1 raccords supposés vers un quai (< 15 m); 1 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 44 bouts de liaison sans espace d'arrivée.

## gare_du_nord (Gare du Nord - Magenta - La Chapelle)

Stations : gare_du_nord, paris_gare_du_nord, magenta, la_chapelle ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 4910 ; objets exportés : 597 (ascenseur 29, couloir 362, escalier 90, escalier_mecanique 86, salle 30) ; nœuds 904, arcs 1700.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle gare_du_nord (stations gare_du_nord, la_chapelle, magenta, paris_gare_du_nord) : sol de référence 52.7 m ; points fixes : level -2 = 48.2 m (M4, sigma quai 4.1), level -3 = 42.1 m (M5/RER D, sigma quai 4.0, écart 0.7 m), level -7 = 27.5 m (RER E, sigma quai 2.1, écart 0.2 m).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 49.2 | 3.5 | niveau_converti | 6.6 |
| -1.5 | 48.7 | 4.0 | niveau_converti | 6.6 |
| -2 | 48.2 | 4.6 | niveau_converti | 6.6 |
| -3 | 42.1 | 10.7 | niveau_converti | 6.8 |
| -4 | 38.4 | 14.3 | niveau_converti | 6.8 |
| -5 | 34.8 | 17.9 | niveau_converti | 6.8 |
| -7 | 27.5 | 25.2 | niveau_converti | 4.7 |

Planchers de plain-pied avec un quai : level -3 (gare_du_nord) quai(s) osm:way:588798748 à 41.4 m, échelle 42.1 m, retenu : quai.

Graphe : 4 composantes d'au moins 2 nœuds, plus 1 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 897 nœuds : quais M2, M4, M5, RER B, RER D, RER E ; 15 accès (entrées du modèle) ; 117 débouchés en surface (nœuds de level 0).

Pièges et écarts : 2 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 5 escaliers à level unique non déductibles, écartés; 21 ascenseurs sans deux arrêts exploitables; 145 cheminements de surface écartés; 10 volées trop raides pour leur tracé, supposées; 5 planchers abaissés pour rester sous le relief; 3 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 14 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : niveaux_qui_se_recouvrent 1.

## saint_lazare_auber_opera (Saint-Lazare - Haussmann - Auber - Opéra)

Stations : saint_lazare, haussmann_saint_lazare, auber, opera, havre_caumartin, saint_augustin ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 4405 ; objets exportés : 744 (ascenseur 19, couloir 393, escalier 123, escalier_mecanique 103, salle 106) ; nœuds 1160, arcs 2029.

**Échelle des niveaux : par station.** Raisons : level -5 : quais de M14, M8, RER A (auber, opera, saint_lazare) à 12.0 m d'écart ; level -3 : quais de M12, M7 (opera, saint_lazare) à 4.7 m d'écart ; points fixes non monotones à l'échelle du pôle : level -4 (M13, 22.7 m).

Échelle de la station auber (stations auber) : sol de référence 33.7 m ; points fixes : level -5 = 8.3 m (RER A, sigma quai 3.6).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 28.7 | 5.1 | niveau_converti | 6.1 |
| -2 | 23.6 | 10.2 | niveau_converti | 6.1 |
| -2.5 | 21.0 | 12.7 | niveau_converti | 6.1 |
| -3 | 18.5 | 15.2 | niveau_converti | 6.1 |
| -4 | 13.4 | 20.3 | niveau_converti | 6.1 |
| -5 | 8.3 | 25.4 | niveau_converti | 6.1 |
| -6 | 3.3 | 30.4 | heuristique | 8.1 |
| -7 | -1.7 | 35.4 | heuristique | 8.9 |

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

Échelle de la station opera (stations opera) : sol de référence 35.5 m ; points fixes : level -2 = 30.6 m (M3, sigma quai 0.5), level -3 = 24.9 m (M7, sigma quai 1.2), level -5 = 19.0 m (M8, sigma quai 0.5).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 32.0 | 3.5 | niveau_converti | 3.0 |
| -2 | 30.6 | 4.8 | niveau_converti | 3.0 |
| -2.5 | 27.7 | 7.7 | niveau_converti | 3.7 |
| -3 | 24.9 | 10.6 | niveau_converti | 3.7 |
| -4 | 21.9 | 13.5 | niveau_converti | 3.7 |
| -5 | 19.0 | 16.5 | niveau_converti | 3.0 |
| -6 | 14.0 | 21.5 | heuristique | 5.0 |
| -7 | 9.0 | 26.5 | heuristique | 5.9 |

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

Graphe : 8 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 1127 nœuds : quais M12, M13, M14, M3, M7, M8, M9, RER A, RER E ; 25 accès (entrées du modèle) ; 69 débouchés en surface (nœuds de level 0).

Pièges et écarts : 1 escaliers à level unique ou absent complétés par les cheminements raccordés; 3 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 20 escaliers à level unique non déductibles, écartés; 1 ascenseurs complétés par les cheminements raccordés; 2 ascenseurs sans deux arrêts exploitables; 1 objets à level aberrant (valeurs ignorées); 87 cheminements de surface écartés; 26 volées trop raides pour leur tracé, supposées; 6 planchers abaissés pour rester sous le relief; 11 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 26 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : espace_traverse_le_plancher_du_dessus 10.

## montparnasse_bienvenue (Montparnasse-Bienvenüe)

Stations : montparnasse_bienvenue ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 2508 ; objets exportés : 193 (ascenseur 8, couloir 79, escalier 53, escalier_mecanique 17, salle 36) ; nœuds 311, arcs 455.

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

Graphe : 3 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 295 nœuds : quais M12, M13, M4, M6 ; 2 accès (entrées du modèle) ; 35 débouchés en surface (nœuds de level 0).

Pièges et écarts : 4 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 10 escaliers à level unique non déductibles, écartés; 5 ascenseurs sans deux arrêts exploitables; 1 objets à level aberrant (valeurs ignorées); 229 cheminements de surface écartés; 3 volées trop raides pour leur tracé, supposées; 1 planchers abaissés pour rester sous le relief; 2 raccords supposés vers un quai (< 15 m); 7 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 13 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : espace_traverse_le_plancher_du_dessus 6.

## gare_de_l_est (Gare de l'Est)

Stations : gare_de_l_est ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 1667 ; objets exportés : 189 (ascenseur 4, couloir 95, escalier 42, escalier_mecanique 10, salle 38) ; nœuds 289, arcs 453.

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
- composante de 239 nœuds : quais M4, M5, M7 ; 5 accès (entrées du modèle) ; 24 débouchés en surface (nœuds de level 0).

Pièges et écarts : 2 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 6 escaliers à level unique non déductibles, écartés; 2 ascenseurs sans deux arrêts exploitables; 47 cheminements de surface écartés; 3 volées trop raides pour leur tracé, supposées; 4 planchers abaissés pour rester sous le relief; 1 raccords supposés vers un quai (< 15 m); 7 salles dont la hauteur bornée tombait sous 2,5 m (ramenée à 2,5 m : niveaux trop serrés); 21 bouts de liaison sans espace d'arrivée.

Contrôles internes (règles du pilote, par station) : espace_traverse_le_plancher_du_dessus 5; marche_hors_14_18_cm 6.

## la_defense (La Défense)

Stations : la_defense_grande_arche ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 2000 ; objets exportés : 575 (ascenseur 35, couloir 316, escalier 74, escalier_mecanique 102, salle 48) ; nœuds 833, arcs 1599.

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

Stations : nation ; groupe de l'audit : modélisable en partie (accès et liaisons seulement). Objets OSM du pôle : 407 ; objets exportés : 18 (ascenseur 1, couloir 14, escalier 3) ; nœuds 34, arcs 22.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle nation (stations nation) : sol de référence 50.2 m ; points fixes : level -2 = 42.3 m (M1/M2/M6, sigma quai 2.9, écart 1.3 m), level -7 = 25.9 m (RER A, sigma quai 2.1).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 46.2 | 4.0 | niveau_converti | 6.0 |
| -2 | 42.3 | 8.0 | niveau_converti | 6.0 |
| -7 | 25.9 | 24.4 | niveau_converti | 4.6 |

Planchers de plain-pied avec un quai : level -2 (nation) quai(s) osm:way:804580153 à 41.1 m, échelle 42.3 m, retenu : quai.

Graphe : 10 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 5 nœuds : quais M9, RER A ; 0 accès (entrées du modèle) ; 0 débouchés en surface (nœuds de level 0).
- composante de 2 nœuds : quais M1, M2 ; 0 accès (entrées du modèle) ; 0 débouchés en surface (nœuds de level 0).
- lignes sans quai relié au graphe : M6 (quai sans polygone OSM à level, ou sans liaison qui l'atteigne).
- correspondances non tracées dans OSM entre composantes : laissées non connexes (aucune liaison inventée).

Pièges et écarts : 1 escaliers d'accès sans level (un bout sur un couloir souterrain, l'autre sur la voirie ou une entrée) placés entre ce level et la surface; 1 escaliers à level unique non déductibles, écartés; 1 ascenseurs sans deux arrêts exploitables; 1 cheminements de surface écartés; 1 planchers abaissés pour rester sous le relief; 17 bouts de liaison sans espace d'arrivée.

## republique (République)

Stations : republique ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 840 ; objets exportés : 106 (couloir 47, escalier 21, escalier_mecanique 1, salle 37) ; nœuds 183, arcs 252.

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

Stations : charles_de_gaulle_etoile ; groupe de l'audit : modélisable en partie (accès et liaisons seulement). Objets OSM du pôle : 439 ; objets exportés : 20 (couloir 14, escalier 6) ; nœuds 25, arcs 21.

**Échelle des niveaux : commune au pôle.** Quais d'un même level concordants et points fixes monotones.

Échelle commune au pôle charles_de_gaulle_etoile (stations charles_de_gaulle_etoile) : sol de référence 55.6 m ; points fixes : level -2 = 48.1 m (M1/M6, sigma quai 2.3, écart 1.8 m), level -3 = 41.4 m (M2, sigma quai 0.9), level -5 = 30.8 m (RER A, sigma quai 6.2).

| level | altitude (m) | profondeur sous le sol de réf. (m) | méthode | sigma (m) |
|---|---|---|---|---|
| -1 | 51.8 | 3.7 | niveau_converti | 5.7 |
| -2 | 48.1 | 7.5 | niveau_converti | 5.7 |
| -3 | 41.4 | 14.1 | niveau_converti | 3.4 |
| -5 | 30.8 | 24.8 | niveau_converti | 8.7 |

Planchers de plain-pied avec un quai : level -2 (charles_de_gaulle_etoile) quai(s) osm:way:680326906 à 47.2 m, échelle 48.1 m, retenu : quai; level -2 (charles_de_gaulle_etoile) quai(s) osm:way:680326910 à 47.2 m, échelle 48.1 m, retenu : quai; level -2 (charles_de_gaulle_etoile) quai(s) osm:way:680326914 à 49.0 m, échelle 48.1 m, retenu : quai; level -2 (charles_de_gaulle_etoile) quai(s) osm:way:680326919 à 49.0 m, échelle 48.1 m, retenu : quai.

Graphe : 4 composantes d'au moins 2 nœuds, plus 0 espaces isolés (volume exporté, aucun passage tracé vers eux).
- composante de 11 nœuds : quais M1, M2, M6, RER A ; 0 accès (entrées du modèle) ; 0 débouchés en surface (nœuds de level 0).
- composante de 3 nœuds : quais M1, M6 ; 0 accès (entrées du modèle) ; 0 débouchés en surface (nœuds de level 0).
- correspondances non tracées dans OSM entre composantes : laissées non connexes (aucune liaison inventée).

Pièges et écarts : 1 ascenseurs sans deux arrêts exploitables; 1 objets à level aberrant (valeurs ignorées); 1 planchers abaissés pour rester sous le relief; 8 bouts de liaison sans espace d'arrivée.

## saint_michel_notre_dame (Saint-Michel - Notre-Dame)

Stations : saint_michel, saint_michel_notre_dame, cluny_la_sorbonne, odeon ; groupe de l'audit : modélisable en partie (accès et liaisons seulement). Objets OSM du pôle : 1945 ; objets exportés : 181 (ascenseur 2, couloir 83, escalier 50, escalier_mecanique 21, salle 25) ; nœuds 263, arcs 454.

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

Stations : invalides ; groupe de l'audit : modélisable comme le pilote. Objets OSM du pôle : 493 ; objets exportés : 106 (ascenseur 8, couloir 49, escalier 19, escalier_mecanique 16, salle 14) ; nœuds 167, arcs 278.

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

## Autres stations : synthèse

Une ligne par pôle (une station, ou quelques stations en correspondance regroupées par l'extraction). Colonnes : objets OSM souterrains comptés pour la règle d'existence ; objets exportés par type (salles / couloirs / escaliers / escaliers mécaniques / ascenseurs) ; part supposée en objets et en mètres (objets linéaires) ; composantes du graphe d'au moins 2 nœuds ; lignes à quai relié à la surface sur lignes souterraines du pôle ; liaisons supposées tracées / refusées.

| pôle | nom | qualité | objets OSM sout. | sal/cou/esc/méca/asc | supposés (objets) | supposés (m) | composantes | quais reliés à la surface | liaisons tracées / refusées |
|---|---|---|---|---|---|---|---|---|---|
| porte_maillot | Neuilly - Porte Maillot - Porte Maillot | complet | 138 | 31/60/29/29/8 | 9 (6%) | 54 (2%) | 2 | M1, RER C, RER E / M1, RER C, RER E | 3 / 0 |
| porte_de_clichy | Porte de Clichy | complet | 102 | 3/65/22/20/5 | 9 (8%) | 183 (12%) | 2 | M13, M14, RER C / M13, M14, RER C | 2 / 0 |
| nanterre_universite | Nanterre - Université | complet | 97 | 1/75/19/11/7 | 0 (0%) | 0 (0%) | 1 | RER A / RER A | 0 / 0 |
| saint_ouen | Saint-Ouen | complet | 83 | 13/34/12/17/12 | 2 (2%) | 44 (4%) | 1 | M14, RER C / M14, RER C | 0 / 0 |
| gare_d_austerlitz | Gare d'Austerlitz - Paris Austerlitz RER | complet | 58 | 3/44/8/6/6 | 4 (6%) | 250 (17%) | 2 | M10, M5, RER C / M10, RER C | 2 / 0 |
| musee_d_orsay | Musée d'Orsay | complet | 56 | 7/32/7/6/6 | 0 (0%) | 0 (0%) | 1 | RER C / RER C | 0 / 0 |
| jussieu | Jussieu | complet | 44 | 0/30/13/1/0 | 4 (9%) | 37 (7%) | 2 | M10, M7 / M10, M7 | 0 / 0 |
| val_de_fontenay_rer_a | Val de Fontenay - Val-de-Fontenay (RER A) | complet | 44 | 3/23/11/9/3 | 3 (6%) | 14 (2%) | 2 | RER A, RER E / RER A | 1 / 0 |
| luxembourg | Luxembourg | complet | 43 | 2/25/10/6/0 | 6 (14%) | 88 (24%) | 1 | RER B / RER B | 0 / 0 |
| aulnay_sous_bois | Aulnay-sous-Bois | complet | 38 | 7/10/17/5/4 | 0 (0%) | 0 (0%) | 2 | – / aucune (surface) | 0 / 0 |
| esplanade_de_la_defense | Esplanade de La Défense | complet | 35 | 17/0/10/6/2 | 0 (0%) | 0 (0%) | 1 | M1 / M1 | 0 / 0 |
| le_bourget | Le Bourget | complet | 32 | 3/20/12/1/4 | 0 (0%) | 0 (0%) | 2 | – / aucune (surface) | 0 / 0 |
| saint_denis_porte_de_paris | Saint-Denis - Porte de Paris | complet | 32 | 1/19/9/1/3 | 0 (0%) | 0 (0%) | 1 | M13 / M13 | 0 / 0 |
| bir_hakeim | Bir-Hakeim - Champ de Mars - Tour Eiffel | complet | 30 | 4/19/8/0/3 | 3 (9%) | 106 (11%) | 1 | M6, RER C / RER C | 1 / 0 |
| bondy | Bondy | complet | 28 | 2/16/11/0/4 | 0 (0%) | 0 (0%) | 2 | – / aucune (surface) | 0 / 0 |
| sevran_livry | Sevran Livry | complet | 28 | 5/15/9/0/3 | 1 (3%) | 9 (3%) | 3 | – / aucune (surface) | 0 / 0 |
| epinay_sur_seine | Épinay-sur-Seine | complet | 24 | 1/19/6/0/3 | 4 (14%) | 51 (16%) | 1 | RER C / aucune (surface) | 1 / 0 |
| tolbiac | Tolbiac | complet | 24 | 6/10/8/1/0 | 2 (8%) | 28 (11%) | 1 | M7 / M7 | 0 / 0 |
| cite | Cité | complet | 23 | 3/12/8/0/0 | 2 (9%) | 32 (13%) | 1 | M4 / M4 | 0 / 0 |
| houilles_carrieres_sur_seine | Houilles Carrières-sur-Seine | complet | 21 | 5/7/9/1/4 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| nanterre_la_folie | Nanterre La Folie | complet | 20 | 0/23/4/8/4 | 3 (8%) | 44 (19%) | 1 | RER E / aucune (surface) | 3 / 0 |
| pereire | Pereire - Pereire - Levallois | complet | 20 | 1/15/10/1/2 | 5 (17%) | 128 (30%) | 3 | M3, RER C / M3, RER C | 1 / 0 |
| pigalle | Pigalle | accès et liaisons seulement | 60 | 10/36/20/2/0 | 23 (34%) | 193 (39%) | 1 | M12, M2 / M12, M2 | 0 / 0 |
| bourse | Bourse | accès et liaisons seulement | 30 | 0/22/12/1/0 | 11 (31%) | 47 (24%) | 1 | M3 / M3 | 0 / 0 |
| chateau_landon | Château Landon | accès et liaisons seulement | 27 | 1/26/11/1/0 | 0 (0%) | 0 (0%) | 1 | – / M7 | 0 / 0 |
| hopital_bicetre | Hôpital Bicêtre | accès et liaisons seulement | 22 | 0/9/7/6/0 | 0 (0%) | 0 (0%) | 3 | – / M14 | 0 / 0 |
| chateau_rouge | Château Rouge | accès et liaisons seulement | 20 | 0/15/6/1/0 | 9 (41%) | 103 (44%) | 2 | M4 / M4 | 0 / 0 |
| la_courneuve_8_mai_1945 | La Courneuve - 8 mai 1945 | accès et liaisons seulement | 19 | 0/9/6/4/0 | 0 (0%) | 0 (0%) | 1 | – / M7 | 0 / 0 |
| noisy_le_sec | Noisy-le-Sec | accès et liaisons seulement | 19 | 1/14/5/0/5 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| pont_de_l_alma | Pont de l'Alma | accès et liaisons seulement | 19 | 0/18/6/0/4 | 4 (14%) | 21 (4%) | 1 | RER C / RER C | 1 / 0 |
| la_muette | Boulainvilliers - La Muette | accès et liaisons seulement | 18 | 0/17/5/3/2 | 3 (11%) | 73 (16%) | 1 | RER C / M9, RER C | 0 / 0 |
| bobigny_pablo_picasso | Bobigny - Pablo Picasso | accès et liaisons seulement | 17 | 2/5/8/2/0 | 0 (0%) | 0 (0%) | 2 | M5 / M5 | 0 / 0 |
| reaumur_sebastopol | Réaumur - Sébastopol | accès et liaisons seulement | 17 | 6/1/12/0/0 | 3 (16%) | 50 (36%) | 1 | M3, M4 / M3, M4 | 1 / 0 |
| stade_de_france_saint_denis | Stade de France - Saint-Denis | accès et liaisons seulement | 17 | 0/24/3/2/4 | 3 (9%) | 32 (5%) | 1 | M14, RER D / aucune (surface) | 2 / 0 |
| villejuif_louis_aragon | Villejuif - Louis Aragon | accès et liaisons seulement | 17 | 0/11/3/3/2 | 1 (5%) | 8 (4%) | 1 | – / M7 | 0 / 0 |
| choisy_le_roi | Choisy-le-Roi | accès et liaisons seulement | 16 | 1/9/8/1/0 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| ledru_rollin | Ledru-Rollin | accès et liaisons seulement | 16 | 0/9/7/0/0 | 0 (0%) | 0 (0%) | 2 | – / M8 | 0 / 0 |
| bastille | Bastille | accès et liaisons seulement | 15 | 1/9/8/1/0 | 4 (21%) | 210 (32%) | 5 | – / M5, M8 | 2 / 0 |
| belleville | Belleville | accès et liaisons seulement | 15 | 1/8/7/1/0 | 7 (41%) | 82 (26%) | 3 | – / M11, M2 | 1 / 0 |
| montreuil_hopital | Montreuil - Hôpital | accès et liaisons seulement | 15 | 0/8/5/1/1 | 1 (7%) | 16 (9%) | 4 | – / M11 | 0 / 0 |
| sentier | Sentier | accès et liaisons seulement | 15 | 2/7/6/0/0 | 1 (7%) | 9 (5%) | 2 | M3 / M3 | 0 / 0 |
| grands_boulevards | Grands Boulevards | accès et liaisons seulement | 14 | 0/8/4/3/0 | 3 (20%) | 26 (9%) | 3 | – / M8, M9 | 1 / 0 |
| jules_joffrin | Jules Joffrin | accès et liaisons seulement | 14 | 0/10/5/1/0 | 7 (44%) | 68 (39%) | 1 | M12 / M12 | 0 / 0 |
| porte_de_la_villette | Porte de la Villette | accès et liaisons seulement | 14 | 0/8/4/2/0 | 0 (0%) | 0 (0%) | 2 | – / M7 | 0 / 0 |
| saint_georges | Saint-Georges | accès et liaisons seulement | 14 | 0/11/5/0/0 | 3 (19%) | 37 (22%) | 1 | M12 / M12 | 0 / 0 |
| volontaires | Volontaires | accès et liaisons seulement | 14 | 4/5/5/0/0 | 4 (29%) | 21 (41%) | 1 | M12 / M12 | 0 / 0 |
| javel | Javel - Javel - André Citroën | accès et liaisons seulement | 13 | 0/15/5/1/4 | 3 (12%) | 96 (14%) | 2 | M10, RER C / M10, RER C | 1 / 0 |
| serge_gainsbourg | Serge Gainsbourg | accès et liaisons seulement | 13 | 0/6/5/1/1 | 2 (15%) | 30 (12%) | 2 | – / M11 | 0 / 0 |
| avenue_henri_martin | Avenue Henri Martin | accès et liaisons seulement | 12 | 0/13/2/2/2 | 0 (0%) | 0 (0%) | 1 | RER C / RER C | 0 / 0 |
| barbara | Barbara | accès et liaisons seulement | 12 | 2/0/4/4/2 | 0 (0%) | 0 (0%) | 1 | M4 / M4 | 0 / 0 |
| bonne_nouvelle | Bonne Nouvelle | accès et liaisons seulement | 12 | 0/7/6/0/0 | 1 (8%) | 0 (0%) | 3 | – / M8, M9 | 1 / 0 |
| duroc | Duroc | accès et liaisons seulement | 12 | 2/0/9/1/0 | 2 (17%) | 14 (16%) | 1 | M10, M13 / M10, M13 | 0 / 0 |
| viroflay_rive_gauche | Viroflay Rive Gauche | accès et liaisons seulement | 12 | 0/14/4/3/3 | 3 (12%) | 16 (11%) | 1 | RER C / RER C | 2 / 0 |
| basilique_de_saint_denis | Basilique de Saint-Denis | accès et liaisons seulement | 11 | 1/3/5/2/0 | 0 (0%) | 0 (0%) | 1 | M13 / M13 | 0 / 0 |
| charenton_ecoles | Charenton - Écoles | accès et liaisons seulement | 11 | 4/1/6/1/0 | 1 (8%) | 8 (14%) | 2 | M8 / M8 | 1 / 0 |
| mairie_de_clichy | Mairie de Clichy | accès et liaisons seulement | 11 | 4/1/6/0/0 | 0 (0%) | 0 (0%) | 4 | M13 / M13 | 0 / 0 |
| ourcq | Ourcq | accès et liaisons seulement | 11 | 0/8/3/0/0 | 1 (9%) | 7 (6%) | 5 | – / M5 | 0 / 0 |
| porte_de_vanves | Porte de Vanves | accès et liaisons seulement | 11 | 0/11/0/0/0 | 0 (0%) | 0 (0%) | 9 | – / M13 | 0 / 0 |
| saint_ambroise | Saint-Ambroise | accès et liaisons seulement | 11 | 0/6/5/0/0 | 0 (0%) | 0 (0%) | 4 | – / M9 | 0 / 0 |
| thiais_orly | Pont de Rungis Aéroport d'Orly - Thiais - Orly | accès et liaisons seulement | 11 | 1/16/3/2/0 | 6 (27%) | 208 (26%) | 1 | M14, RER C / M14, RER C | 1 / 0 |
| croix_de_chavaux | Croix de Chavaux | accès et liaisons seulement | 10 | 0/7/4/0/0 | 0 (0%) | 0 (0%) | 1 | – / M9 | 0 / 0 |
| gabriel_peri | Gabriel Péri | accès et liaisons seulement | 10 | 1/0/8/1/0 | 1 (10%) | 7 (12%) | 1 | M13 / M13 | 0 / 0 |
| goncourt | Goncourt | accès et liaisons seulement | 10 | 0/5/5/0/0 | 0 (0%) | 0 (0%) | 1 | – / M11 | 0 / 0 |
| voltaire | Voltaire | accès et liaisons seulement | 10 | 0/5/5/0/0 | 0 (0%) | 0 (0%) | 2 | – / M9 | 0 / 0 |
| avenue_foch | Avenue Foch - Porte Dauphine | accès et liaisons seulement | 9 | 0/10/2/1/1 | 1 (7%) | 12 (4%) | 1 | RER C / M2, RER C | 0 / 0 |
| charonne | Charonne | accès et liaisons seulement | 9 | 0/4/5/0/0 | 0 (0%) | 0 (0%) | 2 | – / M9 | 0 / 0 |
| gaite | Gaîté | accès et liaisons seulement | 9 | 0/5/4/0/0 | 0 (0%) | 0 (0%) | 1 | – / M13 | 0 / 0 |
| mairie_d_ivry | Mairie d'Ivry | accès et liaisons seulement | 9 | 0/5/4/0/0 | 2 (22%) | 18 (7%) | 3 | – / M7 | 0 / 0 |
| porte_de_pantin | Porte de Pantin | accès et liaisons seulement | 9 | 0/4/4/1/0 | 0 (0%) | 0 (0%) | 5 | – / M5 | 0 / 0 |
| stalingrad | Stalingrad | accès et liaisons seulement | 9 | 0/4/4/1/0 | 1 (11%) | 9 (6%) | 3 | – / M5, M7 | 0 / 3 |
| vavin | Vavin | accès et liaisons seulement | 9 | 0/4/4/1/0 | 0 (0%) | 0 (0%) | 1 | – / M4 | 0 / 0 |
| berault | Bérault | accès et liaisons seulement | 8 | 3/2/4/1/0 | 3 (30%) | 40 (41%) | 2 | M1 / M1 | 1 / 0 |
| cite_universitaire | Cité Universitaire | accès et liaisons seulement | 8 | 0/6/1/1/1 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| cour_saint_emilion | Cour Saint-Émilion | accès et liaisons seulement | 8 | 0/4/2/1/1 | 0 (0%) | 0 (0%) | 1 | – / M14 | 0 / 0 |
| meudon_val_fleury | Meudon Val Fleury | accès et liaisons seulement | 8 | 0/8/2/2/2 | 0 (0%) | 0 (0%) | 1 | RER C / aucune (surface) | 0 / 0 |
| pantin | Pantin | accès et liaisons seulement | 8 | 0/10/3/2/2 | 3 (18%) | 30 (25%) | 1 | RER E / aucune (surface) | 2 / 0 |
| porte_de_saint_ouen | Porte de Saint-Ouen | accès et liaisons seulement | 8 | 0/4/4/0/0 | 0 (0%) | 0 (0%) | 1 | – / M13 | 0 / 0 |
| sevran_beaudottes | Sevran - Beaudottes | accès et liaisons seulement | 8 | 0/3/3/3/2 | 1 (9%) | 18 (20%) | 1 | RER B / RER B | 1 / 0 |
| villejuif_leo_lagrange | Villejuif - Léo Lagrange | accès et liaisons seulement | 8 | 0/4/4/0/0 | 0 (0%) | 0 (0%) | 1 | – / M7 | 0 / 0 |
| aubervilliers_pantin_quatre_chemins | Aubervilliers - Pantin - Quatre Chemins | accès et liaisons seulement | 7 | 0/3/3/1/0 | 0 (0%) | 0 (0%) | 1 | – / M7 | 0 / 0 |
| crimee | Crimée | accès et liaisons seulement | 7 | 0/3/4/0/0 | 1 (14%) | 6 (5%) | 3 | – / M7 | 0 / 0 |
| daumesnil | Daumesnil | accès et liaisons seulement | 7 | 0/4/5/0/0 | 4 (44%) | 103 (30%) | 3 | – / M6, M8 | 1 / 0 |
| eglise_de_pantin | Église de Pantin | accès et liaisons seulement | 7 | 0/4/2/1/0 | 0 (0%) | 0 (0%) | 2 | – / M5 | 0 / 0 |
| faidherbe_chaligny | Faidherbe — Chaligny | accès et liaisons seulement | 7 | 0/3/4/0/0 | 3 (43%) | 26 (27%) | 2 | – / M8 | 0 / 0 |
| front_populaire | Front Populaire | accès et liaisons seulement | 7 | 0/4/3/0/0 | 0 (0%) | 0 (0%) | 2 | – / M12 | 0 / 0 |
| guy_moquet | Guy Môquet | accès et liaisons seulement | 7 | 0/3/4/0/0 | 1 (14%) | 7 (8%) | 3 | – / M13 | 0 / 0 |
| jacques_bonsergent | Jacques Bonsergent | accès et liaisons seulement | 7 | 0/5/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M5 | 0 / 0 |
| le_kremlin_bicetre | Le Kremlin-Bicêtre | accès et liaisons seulement | 7 | 0/3/3/1/0 | 0 (0%) | 0 (0%) | 2 | – / M7 | 0 / 0 |
| mairie_d_aubervilliers | Mairie d'Aubervilliers | accès et liaisons seulement | 7 | 0/4/3/0/0 | 0 (0%) | 0 (0%) | 2 | – / M12 | 0 / 0 |
| mairie_des_lilas | Mairie des Lilas | accès et liaisons seulement | 7 | 0/4/3/0/0 | 0 (0%) | 0 (0%) | 1 | – / M11 | 0 / 0 |
| orly_ville | Orly Ville | accès et liaisons seulement | 7 | 1/6/3/0/0 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| plaisance | Plaisance | accès et liaisons seulement | 7 | 0/3/4/0/0 | 0 (0%) | 0 (0%) | 1 | – / M13 | 0 / 0 |
| porte_d_orleans | Porte d'Orléans | accès et liaisons seulement | 7 | 0/7/0/0/0 | 0 (0%) | 0 (0%) | 4 | – / M4 | 0 / 0 |
| porte_de_clignancourt | Porte de Clignancourt | accès et liaisons seulement | 7 | 0/3/4/0/0 | 0 (0%) | 0 (0%) | 1 | – / M4 | 0 / 0 |
| porte_de_la_chapelle | Porte de la Chapelle | accès et liaisons seulement | 7 | 0/3/3/1/0 | 0 (0%) | 0 (0%) | 3 | – / M12 | 0 / 0 |
| porte_de_montreuil | Porte de Montreuil | accès et liaisons seulement | 7 | 0/3/4/0/0 | 0 (0%) | 0 (0%) | 1 | – / M9 | 0 / 0 |
| garibaldi | Garibaldi | accès et liaisons seulement | 6 | 0/3/3/0/0 | 0 (0%) | 0 (0%) | 1 | – / M13 | 0 / 0 |
| le_blanc_mesnil | Le Blanc-Mesnil | accès et liaisons seulement | 6 | 0/7/2/2/1 | 0 (0%) | 0 (0%) | 1 | RER B / aucune (surface) | 0 / 0 |
| romainville_carnot | Romainville - Carnot | accès et liaisons seulement | 6 | 0/3/3/0/0 | 0 (0%) | 0 (0%) | 1 | – / M11 | 0 / 0 |
| villejuif_paul_vaillant_couturier | Villejuif - Paul Vaillant-Couturier | accès et liaisons seulement | 6 | 0/3/3/0/0 | 0 (0%) | 0 (0%) | 1 | – / M7 | 0 / 0 |
| villeneuve_le_roi | Villeneuve-le-Roi | accès et liaisons seulement | 6 | 0/3/5/0/0 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| aime_cesaire | Aimé Césaire | accès et liaisons seulement | 5 | 0/3/1/1/0 | 0 (0%) | 0 (0%) | 1 | – / M12 | 0 / 0 |
| fort_d_aubervilliers | Fort d'Aubervilliers | accès et liaisons seulement | 5 | 0/5/0/0/0 | 0 (0%) | 0 (0%) | 2 | – / M7 | 0 / 0 |
| hoche | Hoche | accès et liaisons seulement | 5 | 0/2/2/1/0 | 0 (0%) | 0 (0%) | 2 | – / M5 | 0 / 0 |
| ivry_sur_seine | Ivry-sur-Seine | accès et liaisons seulement | 5 | 0/3/3/0/0 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| le_parc_de_saint_maur | Le Parc de Saint-Maur | accès et liaisons seulement | 5 | 0/5/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| liberte | Liberté | accès et liaisons seulement | 5 | 0/5/0/0/0 | 0 (0%) | 0 (0%) | 2 | – / M8 | 0 / 0 |
| louise_michel | Louise Michel | accès et liaisons seulement | 5 | 0/3/1/1/0 | 0 (0%) | 0 (0%) | 1 | – / M3 | 0 / 0 |
| marx_dormoy | Marx Dormoy | accès et liaisons seulement | 5 | 0/3/1/1/0 | 0 (0%) | 0 (0%) | 1 | – / M12 | 0 / 0 |
| parmentier | Parmentier | accès et liaisons seulement | 5 | 0/3/1/1/0 | 0 (0%) | 0 (0%) | 1 | – / M3 | 0 / 0 |
| alesia | Alésia | accès et liaisons seulement | 4 | 0/4/0/0/0 | 0 (0%) | 0 (0%) | 1 | – / M4 | 0 / 0 |
| bercy | Bercy | accès et liaisons seulement | 4 | 0/0/3/1/0 | 0 (0%) | 0 (0%) | 4 | – / M14, M6 | 0 / 1 |
| bobigny_pantin_raymond_queneau | Bobigny - Pantin - Raymond Queneau | accès et liaisons seulement | 4 | 0/2/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M5 | 0 / 0 |
| brochant | Brochant | accès et liaisons seulement | 4 | 0/2/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M13 | 0 / 0 |
| chemin_vert | Chemin Vert | accès et liaisons seulement | 4 | 0/2/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M8 | 0 / 0 |
| dugommier | Dugommier | accès et liaisons seulement | 4 | 1/0/3/0/0 | 1 (25%) | 6 (30%) | 1 | M6 / M6 | 0 / 0 |
| filles_du_calvaire | Filles du Calvaire | accès et liaisons seulement | 4 | 0/2/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M8 | 0 / 0 |
| fontenay_sous_bois | Fontenay-sous-Bois | accès et liaisons seulement | 4 | 0/3/3/0/0 | 2 (33%) | 21 (40%) | 1 | RER A / RER A | 1 / 0 |
| laumiere | Laumière | accès et liaisons seulement | 4 | 0/2/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M5 | 0 / 0 |
| maisons_alfort_stade | Maisons-Alfort — Stade | accès et liaisons seulement | 4 | 0/2/2/0/0 | 1 (25%) | 7 (10%) | 1 | – / M8 | 0 / 0 |
| mouton_duvernet | Mouton-Duvernet | accès et liaisons seulement | 4 | 0/2/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M4 | 0 / 0 |
| pierre_et_marie_curie | Pierre et Marie Curie | accès et liaisons seulement | 4 | 0/2/2/0/0 | 1 (25%) | 9 (9%) | 1 | – / M7 | 0 / 0 |
| porte_de_choisy | Porte de Choisy | accès et liaisons seulement | 4 | 0/4/0/0/0 | 0 (0%) | 0 (0%) | 1 | – / M7 | 0 / 0 |
| saint_sebastien_froissart | Saint-Sébastien - Froissart | accès et liaisons seulement | 4 | 0/2/2/0/0 | 0 (0%) | 0 (0%) | 2 | – / M8 | 0 / 0 |
| villiers | Villiers | accès et liaisons seulement | 4 | 0/3/0/1/0 | 0 (0%) | 0 (0%) | 1 | – / M2, M3 | 0 / 1 |
| arts_et_metiers | Arts et Métiers | accès et liaisons seulement | 3 | 0/2/3/0/0 | 2 (40%) | 36 (45%) | 2 | – / M11, M3 | 1 / 0 |
| boissy_saint_leger | Boissy-Saint-Léger | accès et liaisons seulement | 3 | 0/3/0/0/0 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| chemin_d_antony | Chemin d'Antony | accès et liaisons seulement | 3 | 0/2/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / aucune (surface) | 0 / 0 |
| corentin_celton | Corentin Celton | accès et liaisons seulement | 3 | 0/3/0/0/0 | 0 (0%) | 0 (0%) | 1 | – / M12 | 0 / 0 |
| ecole_veterinaire_de_maisons_alfort | École Vétérinaire de Maisons-Alfort | accès et liaisons seulement | 3 | 0/1/2/0/0 | 0 (0%) | 0 (0%) | 2 | – / M8 | 0 / 0 |
| louis_blanc | Louis Blanc | accès et liaisons seulement | 3 | 0/2/1/0/0 | 1 (33%) | 9 (21%) | 1 | – / M7, M7bis | 0 / 1 |
| maisons_alfort_les_juilliottes | Maisons-Alfort — Les Juilliottes | accès et liaisons seulement | 3 | 0/3/0/0/0 | 0 (0%) | 0 (0%) | 2 | – / M8 | 0 / 0 |
| pont_de_levallois_becon | Pont de Levallois - Bécon | accès et liaisons seulement | 3 | 0/3/0/0/0 | 0 (0%) | 0 (0%) | 2 | – / M3 | 0 / 0 |
| porte_d_ivry | Porte d'Ivry | accès et liaisons seulement | 3 | 0/3/0/0/0 | 0 (0%) | 0 (0%) | 1 | – / M7 | 0 / 0 |
| rambuteau | Rambuteau | accès et liaisons seulement | 3 | 0/2/1/0/0 | 0 (0%) | 0 (0%) | 1 | – / M11 | 0 / 0 |
| riquet | Riquet | accès et liaisons seulement | 3 | 0/2/1/0/0 | 0 (0%) | 0 (0%) | 1 | – / M7 | 0 / 0 |
| saint_maur_champigny | Saint-Maur – Champigny | accès et liaisons seulement | 3 | 0/3/0/0/0 | 0 (0%) | 0 (0%) | 2 | – / aucune (surface) | 0 / 0 |
| simplon | Simplon | accès et liaisons seulement | 3 | 0/1/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M4 | 0 / 0 |
| pont_cardinet | Pont Cardinet | fragments | 48 | 3/29/7/11/2 | 4 (8%) | 38 (6%) | 2 | – / M14 | 0 / 0 |
| gambetta | Gambetta | fragments | 21 | 0/16/5/1/0 | 5 (23%) | 184 (44%) | 6 | – / M3, M3bis | 1 / 0 |
| mairie_de_saint_ouen | Mairie de Saint-Ouen | fragments | 18 | 0/13/9/2/0 | 5 (21%) | 149 (54%) | 6 | M13, M14 / M13, M14 | 3 / 1 |
| billancourt | Billancourt | fragments | 17 | 0/11/6/0/0 | 5 (29%) | 44 (16%) | 2 | – / M9 | 0 / 0 |
| carrefour_pleyel | Carrefour Pleyel | fragments | 16 | 1/9/5/1/0 | 0 (0%) | 0 (0%) | 4 | – / M13 | 0 / 0 |
| mairie_de_montrouge | Mairie de Montrouge | fragments | 16 | 0/10/6/0/0 | 2 (12%) | 25 (16%) | 6 | – / M4 | 0 / 0 |
| maison_blanche | Maison Blanche | fragments | 14 | 0/9/7/0/0 | 2 (12%) | 129 (35%) | 3 | – / M14, M7 | 1 / 0 |
| palais_royal_musee_du_louvre | Palais Royal - Musée du Louvre | fragments | 13 | 0/9/5/1/0 | 2 (13%) | 62 (19%) | 4 | – / M1, M7 | 1 / 0 |
| richelieu_drouot | Richelieu - Drouot | fragments | 12 | 0/13/1/0/0 | 2 (14%) | 51 (22%) | 5 | – / M8, M9 | 1 / 0 |
| poissonniere | Poissonnière | fragments | 11 | 0/7/3/1/0 | 0 (0%) | 0 (0%) | 1 | – / M7 | 0 / 0 |
| saint_mande | Saint-Mandé | fragments | 11 | 0/4/6/1/0 | 4 (36%) | 38 (25%) | 3 | – / M1 | 0 / 0 |
| hotel_de_ville | Hôtel de Ville | fragments | 10 | 0/8/1/1/0 | 0 (0%) | 0 (0%) | 4 | – / M1, M11 | 0 / 1 |
| porte_de_bagnolet | Porte de Bagnolet | fragments | 10 | 0/10/0/0/0 | 0 (0%) | 0 (0%) | 2 | – / M3 | 0 / 0 |
| pont_neuf | Pont Neuf | fragments | 9 | 0/4/5/0/0 | 3 (33%) | 25 (38%) | 1 | – / M7 | 0 / 0 |
| gallieni | Gallieni | fragments | 8 | 0/8/0/0/0 | 0 (0%) | 0 (0%) | 1 | – / M3 | 0 / 0 |
| marcadet_poissonniers | Marcadet - Poissonniers | fragments | 8 | 0/5/4/0/0 | 3 (33%) | 87 (51%) | 3 | – / M12, M4 | 1 / 0 |
| place_de_clichy | Place de Clichy | fragments | 8 | 0/5/4/1/0 | 3 (30%) | 104 (61%) | 4 | – / M13, M2 | 1 / 0 |
| concorde | Concorde | fragments | 7 | 0/3/4/0/0 | 0 (0%) | 0 (0%) | 2 | – / M1, M12, M8 | 0 / 3 |
| madeleine | Madeleine | fragments | 7 | 0/9/4/0/0 | 7 (54%) | 288 (60%) | 3 | – / M12, M14, M8 | 3 / 8 |
| pont_de_neuilly | Pont de Neuilly | fragments | 7 | 0/3/2/2/0 | 0 (0%) | 0 (0%) | 4 | – / M1 | 0 / 0 |
| assemblee_nationale | Assemblée Nationale | fragments | 6 | 0/6/0/0/0 | 0 (0%) | 0 (0%) | 2 | – / M12 | 0 / 0 |
| chaussee_d_antin_la_fayette | Chaussée d'Antin - La Fayette | fragments | 6 | 0/6/0/0/0 | 0 (0%) | 0 (0%) | 1 | – / M7, M9 | 0 / 1 |
| commerce | Commerce | fragments | 6 | 3/0/2/1/0 | 3 (50%) | 36 (100%) | 2 | – / M8 | 0 / 1 |
| franklin_d_roosevelt | Franklin D. Roosevelt | fragments | 6 | 0/7/1/0/0 | 2 (25%) | 193 (66%) | 4 | – / M1, M9 | 1 / 0 |
| pont_de_sevres | Pont de Sèvres | fragments | 6 | 0/3/3/0/0 | 0 (0%) | 0 (0%) | 1 | – / M9 | 0 / 0 |
| trocadero | Trocadéro | fragments | 6 | 0/6/2/0/0 | 3 (38%) | 117 (24%) | 2 | – / M6, M9 | 1 / 0 |
| denfert_rochereau | Denfert-Rochereau | fragments | 5 | 0/6/1/0/0 | 2 (29%) | 80 (18%) | 3 | – / M4, M6, RER B | 1 / 2 |
| pasteur | Pasteur | fragments | 5 | 4/2/3/0/0 | 4 (44%) | 50 (85%) | 2 | – / M12, M6 | 2 / 3 |
| strasbourg_saint_denis | Strasbourg - Saint-Denis | fragments | 5 | 0/7/1/0/0 | 3 (38%) | 34 (11%) | 2 | – / M4, M8, M9 | 2 / 0 |
| vaugirard | Vaugirard | fragments | 5 | 1/0/3/1/0 | 1 (20%) | 9 (26%) | 2 | – / M12 | 0 / 1 |
| barbes_rochechouart | Barbès - Rochechouart | fragments | 4 | 0/3/3/0/0 | 2 (33%) | 77 (63%) | 2 | – / M4 | 1 / 0 |
| boulogne_pont_de_saint_cloud | Boulogne - Pont de Saint-Cloud | fragments | 4 | 0/4/0/0/0 | 0 (0%) | 0 (0%) | 2 | – / M10 | 0 / 0 |
| etienne_marcel | Étienne Marcel | fragments | 4 | 1/0/3/0/0 | 2 (50%) | 14 (67%) | 1 | M4 / M4 | 0 / 0 |
| felix_faure | Félix Faure | fragments | 4 | 0/4/0/0/0 | 0 (0%) | 0 (0%) | 1 | – / M8 | 0 / 0 |
| nogent_sur_marne | Nogent-sur-Marne | fragments | 4 | 0/3/0/1/0 | 0 (0%) | 0 (0%) | 1 | – / RER A | 0 / 0 |
| rue_saint_maur | Rue Saint-Maur | fragments | 4 | 0/2/2/0/0 | 2 (50%) | 24 (36%) | 2 | – / M3 | 0 / 0 |
| saint_marcel | Saint-Marcel | fragments | 4 | 0/2/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M5 | 0 / 0 |
| antony | Antony | fragments | 3 | 3/1/0/0/0 | 1 (25%) | 11 (100%) | 1 | – / RER B | 1 / 0 |
| chateau_de_vincennes | Château de Vincennes | fragments | 3 | 0/3/0/0/0 | 0 (0%) | 0 (0%) | 3 | – / M1 | 0 / 0 |
| convention | Convention | fragments | 3 | 3/0/0/0/0 | 0 (0%) | 0 (0%) | 2 | – / M12 | 0 / 1 |
| kleber | Kléber | fragments | 3 | 1/0/2/0/0 | 0 (0%) | 0 (0%) | 1 | – / M6 | 0 / 1 |
| porte_d_auteuil | Porte d'Auteuil | fragments | 3 | 0/1/2/0/0 | 2 (67%) | 23 (14%) | 1 | – / M10 | 0 / 0 |
| porte_de_champerret | Porte de Champerret | fragments | 3 | 0/3/0/0/0 | 0 (0%) | 0 (0%) | 1 | – / M3 | 0 / 0 |

Liaisons supposées tracées hors grands pôles : 56, 2676 m en plan ; preuves : regle:correspondance_supposee 50, apur_station_transport 6 ; les plus longues : franklin_d_roosevelt M1 - M9 193 m; gare_d_austerlitz M10/M5 - RER C 170 m; gambetta M3bis - M3 129 m; bastille M1 - M5/M8 126 m; maison_blanche M7 - M14 126 m; trocadero M6 - M9 103 m.

Liaisons attestées refusées hors grands pôles : 29 (27 couperaient une voie à niveau, 2 trop longues) : bercy M6 - M14; chaussee_d_antin_la_fayette M7 - M9; commerce M8 - M8; concorde M12 - M8; concorde M1 - M12; concorde M1 - M8; convention M12 - M12; denfert_rochereau M4 - M6; denfert_rochereau M4 - M6/RER B; hotel_de_ville M1 - M11; kleber M6 - M6; louis_blanc M7 - M7bis; madeleine M12 - M12; madeleine M8 - M8; madeleine M14 - M14; madeleine M14/M8 - M8; madeleine M14/M8 - M14; madeleine M12/M14/M8 - M12; madeleine M12/M14/M8 - M8; madeleine M12 - M8; mairie_de_saint_ouen M14 - M14; pasteur M12 - M12; pasteur M6 - M6; pasteur M12/M6 - M12; stalingrad M2 - M5; stalingrad M2 - M7; stalingrad M7 - M5; vaugirard M12 - M12; villiers M2 - M3.

Contrôles internes (règles du pilote, par station ; signalés, non bloquants) hors grands pôles : bastille : niveaux_qui_se_recouvrent 1; bir_hakeim : plafond_au_dessus_du_relief 1; bobigny_pablo_picasso : marche_hors_14_18_cm 1; charenton_ecoles : marche_hors_14_18_cm 1; saint_ouen : espace_traverse_le_plancher_du_dessus 2; stade_de_france_saint_denis : niveaux_qui_se_recouvrent 1.

## Pôles extraits sans intérieur exporté

204 pôles : OSM n'y décrit pas au moins 3 objets voyageurs souterrains exploitables (souvent : entrées et quais seulement, gare de surface ou aérienne, ou quelques objets à level négatif sans liaison). Entre parenthèses, les objets souterrains retenus quand il y en a.

abbesses, alexandre_dumas, alma_marceau, anatole_france (2), anvers, arcueil_cachan, argentine (1), avenue_du_president_kennedy_maison_de_radio_france, avenue_emile_zola, avron, bagneux (1), bagneux_lucie_aubrac, balard (1), bel_air (2), blanche, boissiere (1), bolivar, botzaris (1), boucicaut, boulogne_jean_jaures, bourg_la_reine (1), breguet_sabin, bry_sur_marne, buttes_chaumont, buzenval, cadet, cambronne, campo_formio, cardinal_lemoine, censier_daubenton, champs_elysees_clemenceau (2), chardon_lagache, charles_michels, chateau_d_eau, chatillon_montrouge (1), chaville_velizy, chevaleret, chevilly_larue, colonel_fabien, corentin_cariou (1), corvisart, coteaux_beauclair, courcelles, couronnes, creteil_l_echat, creteil_pompadour, creteil_prefecture, creteil_universite (1), danube, drancy, dupleix, ecole_militaire (1), edgar_quinet, eglise_d_auteuil, europe, exelmans, falguiere (2), fontaine_michalon (1), fontenay_aux_roses, gagny, gennevilliers, gentilly, george_v, glaciere, iena (2), issy, issy_val_de_seine, jasmin, jaures, joinville_le_pont, jourdain, l_hay_les_roses, la_courneuve_aubervilliers, la_croix_de_berny, la_dhuys, la_fourche (2), la_motte_picquet_grenelle, la_plaine_stade_de_france, la_tour_maubourg, la_varenne_chennevieres (1), lamarck_caulaincourt (1), laplace, le_chenay_gagny, le_peletier, le_raincy_villemomble_montfermeil, le_vert_de_maisons, les_agnettes, les_ardoines, les_baconnet, les_boullereaux_champigny, les_courtilles, les_gobelins, les_gresillons, les_sablons, les_saules, liege, lourmel, louvre_rivoli (2), mabillon, mairie_d_issy (2), mairie_de_montreuil, maisons_alfort_alfortville (1), malakoff_plateau_de_vanves (1), malakoff_rue_etienne_dolet, malesherbes, maraichers, marcel_sembat (2), maubert_mutualite, menilmontant, michel_ange_auteuil, michel_ange_molitor, michel_bizot, mirabeau, miromesnil (1), monceau (1), montgallet (1), nanterre_prefecture, nanterre_ville (2), nationale, neuilly_plaisance, nogent_le_perreux, noisy_le_grand_mont_dest, notre_dame_de_lorette, notre_dame_des_champs, oberkampf, olympiades, parc_de_sceaux, passy, pelleport, pere_lachaise (2), pernety (1), philippe_auguste, picpus, pierrefitte_stains, place_d_italie (2), place_des_fetes, place_monge, pointe_du_lac, pont_du_garigliano, pont_marie (2), port_royal, porte_d_italie, porte_de_charenton, porte_de_saint_cloud, porte_de_versailles, porte_de_vincennes, porte_des_lilas, porte_doree, pre_saint_gervais, pyramides, pyrenees, quai_de_la_gare, quai_de_la_rapee, quatre_septembre, ranelagh, raspail, rennes, reuilly_diderot, richard_lenoir, robespierre, robinson, rome, rosa_parks (1), rosny_bois_perrier, rosny_sous_bois, rue_de_la_pompe, rue_des_boulets, rue_du_bac, rueil_malmaison, rungis_la_fraternelle, saint_denis_l_ile_saint_denis, saint_denis_pleyel (1), saint_denis_universite, saint_fargeau, saint_francois_xavier, saint_germain_des_pres, saint_jacques, saint_maur_creteil, saint_paul (2), saint_philippe_du_roule, saint_placide, saint_sulpice, sceaux, segur, sevres_babylone, sevres_lecourbe, solferino, sucy_bonneuil, sully_morland, telegraphe, temple, ternes, trinite_d_estienne_d_orves, tuileries, vaneau, varenne, vert_galant, victor_hugo, villejuif_gustave_roussy, villeneuve_triage, villiers_sur_marne_le_plessis_trevise, vincennes (1), vitry_sur_seine, wagram.

## Étages dédoublés (sous-niveaux)

Dans une station, les quais d'un même `level` sont regroupés par ligne (ligne effective pour un quai partagé : celle dont les quais à ligne unique de la station ont l'altitude de modèle la plus proche). Des groupes distants de plus de 4 m dédoublent le level : le groupe haut garde le level, chaque groupe plus bas devient le sous-niveau L - 0,25 k, avec ses quais pour point fixe ; le level OSM d'origine reste dans la colonne `level_osm`. Les planchers se rattachent au sous-niveau du quai relié à plat, sinon au quai le plus proche en plan ; à égale distance, sous-niveau haut, `heuristic`, sigma élargi de la demi-différence. Un groupe dont la ligne est placée par OSM à un autre level (quai ou voie) n'est pas dédoublé : le quai est écarté des points fixes de ce level (ligne mal attribuée par le modèle). Une ligne sans quai à level négatif s'appuie sur les voies du modèle de même level (rail + 1,0 m).

Ordres connus (garde-fou, jamais une cote) : gare_de_lyon : RER A sous RER D (constat de l'utilisateur, 2026-12-12 : la A est un étage au-dessous, environ 10 m).

- gare_de_lyon : level -3 (gare_de_lyon) : RER D (26.5 m, sigma 2.9) et RER A (15.9 m, sigma 9.1) ; les quais osm:way:406470899 sont calés par le modèle sur la RER A, qu'OSM place à un autre level (voies ou quais) : écartés des points fixes de ce level (attribution de ligne du modèle douteuse)
- gare_de_lyon : ordre connu RER A sous RER D (constat de l'utilisateur, 2026-12-12 : la A est un étage au-dessous, environ 10 m) : respecté par les points fixes (RER A 15.8-15.8 m, RER D 26.5-26.5 m)
- saint_lazare_auber_opera : level -4 (saint_lazare) : M13 (22.7 m, sigma 4.8) et M14 (6.8 m, sigma 7.2) ; les quais osm:way:680572853, osm:way:680572855 sont calés par le modèle sur la M14, qu'OSM place à un autre level (voies ou quais) : écartés des points fixes de ce level (attribution de ligne du modèle douteuse)
- invalides : level -2 (invalides) : M13 (21.8 m, sigma 4.2) et M8 (12.3 m, sigma 6.0) ; écart 9.6 m inférieur à la somme des sigmas (10.3 m) : groupes non séparés, un seul niveau à la médiane

## Plafonnement au sol, sigmas des planchers, composantes isolées

Aucun sommet d'objet n'est au-dessus du sol IGN à son aplomb (relief interpolé au point ; assertion sur tous les pôles exportés). Une tête d'escalier qui débouche est ramenée au sol ; une salle est plafonnée d'un bloc au plus bas sol de son contour.

| pôle | sommets plafonnés (objets) | dépassement max avant (m) | sigma max des planchers (m) | limite = (sol - quai le plus bas) / 2 (m) | planchers au-delà |
|---|---|---|---|---|---|
| gare_de_lyon | 12 | 0.70 | 11.7 | 9.5 | 2 |
| gare_du_nord | 29 | 3.75 | 10.3 | 12.6 | 0 |
| saint_lazare_auber_opera | 8 | 0.01 | 11.1 | 16.5 | 0 |
| montparnasse_bienvenue | 11 | 0.43 | 8.7 | 3.8 | 88 |
| gare_de_l_est | 6 | 0.01 | 10.5 | 5.4 | 101 |
| la_defense | 18 | 0.95 | 10.7 | 14.2 | 0 |
| nation | 1 | 0.00 | 7.3 | 12.2 | 0 |
| republique | 1 | 0.00 | 10.1 | 7.6 | 46 |
| charles_de_gaulle_etoile | 0 | 0.00 | 10.2 | 12.4 | 0 |
| saint_michel_notre_dame | 6 | 0.03 | 13.7 | 11.4 | 43 |
| bibliotheque_francois_mitterrand | 8 | 0.03 | 11.5 | 9.7 | 1 |
| invalides | 1 | 0.02 | 13.3 | 7.1 | 34 |

- gare_de_lyon : 2 planchers au-delà de la limite, niveaux -4 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.
- montparnasse_bienvenue : 88 planchers au-delà de la limite, niveaux -4, -3, -2, -1.5, -1 ; sigma d'un plancher = demi-hauteur d'étage (2,5 m, place du plancher par rapport au quai) + sigma du quai point fixe + demi-écart des quais du level (+ élargissements de plain-pied, d'interpolation ou d'heuristique sous le dernier point fixe). Aucun mélange de lignes à l'origine ; à un pôle peu profond, cette somme dépasse la demi-profondeur : la limite n'est pas tenable sans cote mesurée des quais.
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
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 13 nœuds, 23 objets OSM, centre (653088, 6864587) (L93) ; noms : aucun ; levels -1, 0, 0;-1 ; tags de transport : aucun ; autres : highway=footway, highway=steps, indoor=yes, layer=-1
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652632, 6864717) (L93) ; noms : aucun ; levels -2;0 ; tags de transport : aucun ; autres : highway=steps, indoor=yes
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652703, 6864639) (L93) ; noms : aucun ; levels -2;-1 ; tags de transport : aucun ; autres : highway=steps, indoor=yes, tunnel=yes
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652703, 6864637) (L93) ; noms : aucun ; levels -2;-1 ; tags de transport : aucun ; autres : highway=steps, indoor=yes, tunnel=yes
- gare_du_nord : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (652703, 6864635) (L93) ; noms : aucun ; levels -2;-1 ; tags de transport : aucun ; autres : highway=steps, indoor=yes, tunnel=yes
- saint_lazare_auber_opera : gardée (sans quai mais tag de transport) ; 9 nœuds, 15 objets OSM, centre (650829, 6863835) (L93) ; noms : Rue des Mathurins ; levels -1, 0 ; tags de transport : railway=subway_entrance ; autres : highway=elevator, highway=footway, layer=-1, tunnel=building_passage, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (650781, 6863610) (L93) ; noms : Passage Caumartin ; levels aucun ; tags de transport : aucun ; autres : highway=footway, layer=-1, tunnel=yes
- saint_lazare_auber_opera : gardée (sans quai mais tag de transport) ; 14 nœuds, 20 objets OSM, centre (650651, 6864130) (L93) ; noms : Passage du Havre ; levels -1, -1;0, 0, 0;-1 ; tags de transport : railway=subway_entrance ; autres : highway=footway, highway=steps, indoor=corridor, indoor=yes, layer=-1, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (651006, 6863582) (L93) ; noms : aucun ; levels -2;-3 ; tags de transport : aucun ; autres : highway=steps, indoor=yes, layer=-2, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 3 nœuds, 4 objets OSM, centre (650421, 6864139) (L93) ; noms : aucun ; levels -0.5, -0.5;-1 ; tags de transport : aucun ; autres : highway=steps, indoor=area, indoor=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 2 nœuds, 3 objets OSM, centre (650742, 6863703) (L93) ; noms : Rue Bruno Coquatrix ; levels aucun ; tags de transport : aucun ; autres : highway=pedestrian, layer=-1, tunnel=yes
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (650524, 6864256) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : indoor=corridor
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (650463, 6864129) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : indoor=corridor, layer=-1
- saint_lazare_auber_opera : écartée (sans quai, aucun tag de transport) ; 1 nœuds, 1 objets OSM, centre (650465, 6864120) (L93) ; noms : aucun ; levels -2 ; tags de transport : aucun ; autres : indoor=corridor
- montparnasse_bienvenue : écartée (sans quai, aucun tag de transport) ; 11 nœuds, 13 objets OSM, centre (650151, 6860282) (L93) ; noms : Parking Océane ; levels -1, -1;0;1;2, -1;2 ; tags de transport : aucun ; autres : amenity=parking, highway=elevator, highway=footway, indoor=area, indoor=door, indoor=room, layer=-1, parking=underground
- montparnasse_bienvenue : écartée (sans quai, aucun tag de transport) ; 6 nœuds, 9 objets OSM, centre (650016, 6860350) (L93) ; noms : aucun ; levels -1 ; tags de transport : aucun ; autres : highway=footway, indoor=corridor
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
| gare_de_lyon | RER A/RER D ; M1 ; M14 | M1/M14/RER A/RER D | 2 | 58 |
| gare_du_nord | M4/M5/RER D/RER E ; M2 ; RER B | M2/M4/M5/RER B/RER D/RER E | 2 | 63 |
| saint_lazare_auber_opera | M12/M13/M14/M3/RER E ; RER A ; M3/M7/M8 ; M3 ; RER A ; M9 | M12/M13/M14/M3/M7/M8/M9/RER A/RER E | 5 | 538 |
| montparnasse_bienvenue | M12/M13/M6 ; M4 | M12/M13/M4/M6 | 1 | 24 |
| gare_de_l_est | M4/M5/M7 ; M4 | M4/M5/M7 | 1 | 20 |
| la_defense | M1/RER A/RER E | M1/RER A/RER E | 0 | 0 |
| nation | RER A ; RER A ; M6 ; M1 ; M1 ; M2 ; M2 ; M9 | M9/RER A ; M6 ; M1 ; M1/M2 ; M2 | 3 | 134 |
| republique | M11/M3/M5/M9 ; M3 ; M8 | M11/M3/M5/M8/M9 | 2 | 35 |
| charles_de_gaulle_etoile | M2 ; M2 ; RER A ; RER A ; M1 ; M1 ; M6 ; M6 | M1/M2/M6/RER A ; M1/M6 | 6 | 277 |
| saint_michel_notre_dame | RER B/RER C ; M10 ; M4 | M10/M4/RER B/RER C | 2 | 87 |
| bibliotheque_francois_mitterrand | RER C ; M14 | M14/RER C | 1 | 3 |
| invalides | M13/M8/RER C | M13/M8/RER C | 0 | 0 |

- gare_de_lyon : RER A/RER D - M14 : 38 m en plan entre composantes, dénivelé 18.7 m ; preuve : même station gare_de_lyon desservie par RER A et M14 (modèle canonique)
- gare_de_lyon : M14/RER A/RER D - M1 : 21 m en plan entre composantes, dénivelé 5.0 m ; preuve : même station gare_de_lyon desservie par M14 et M1 (modèle canonique)
- gare_de_lyon : ligne M1 absente du graphe OSM, appui sur le quai du modèle osm:way:756383638 (gare_de_lyon, 29.5 m)
- gare_de_lyon : ligne M14 absente du graphe OSM, appui sur le voie du modèle osm:way:1229873150:2 (gare_de_lyon, 18.6 m)
- gare_du_nord : RER B - M4/M5/RER D/RER E : 2 m en plan entre composantes, dénivelé 0.2 m ; preuve : référentiel Apur : station « Gare du Nord » (gare_du_nord, M4) annoncée en correspondance avec RER B
- gare_du_nord : M2 - M4/M5/RER B/RER D/RER E : 61 m en plan entre composantes, dénivelé 11.0 m ; preuve : Wikipédia (fr), article « La Chapelle (métro de Paris) » : correspondance écrite (mot-clé « couloir de correspondance » relu dans le cache)
- gare_du_nord : ligne M2 absente du graphe OSM, appui sur le quai du modèle osm:way:334709729 (la_chapelle, 57.5 m)
- gare_du_nord : ligne RER B absente du graphe OSM, appui sur le quai du modèle osm:way:111413901 (paris_gare_du_nord, 42.2 m)
- saint_lazare_auber_opera : M3 - M3/M7/M8 : 2 m en plan entre composantes, dénivelé 16.6 m ; preuve : deux quais de la M3 dans la même station opera : passage entre quais supposé
- saint_lazare_auber_opera : M9 - M12/M13/M14/M3/RER E : 126 m en plan entre composantes, dénivelé 14.3 m ; preuve : Wikipédia (fr), article « Havre - Caumartin (métro de Paris) » : correspondance écrite (mot-clé « Auber » relu dans le cache)
- saint_lazare_auber_opera : M3/M7/M8 - RER A : 135 m en plan entre composantes, dénivelé 5.6 m ; preuve : référentiel Apur : station « Auber » (auber, RER A) annoncée en correspondance avec M3
- saint_lazare_auber_opera : M3/M7/M8/RER A - RER A : 17 m en plan entre composantes, dénivelé 5.6 m ; preuve : référentiel Apur : station « Auber » (auber, RER A) annoncée en correspondance avec M3
- saint_lazare_auber_opera : M12/M13/M14/M3/M9/RER E - M3/M7/M8/RER A : 201 m en plan entre composantes, dénivelé 15.0 m ; preuve : Wikipédia (fr), article « Opéra (métro de Paris) » : correspondance écrite (mot-clé « Auber » relu dans le cache)
- saint_lazare_auber_opera : liaison attestée NON tracée RER A - RER A : couperait à niveau la voie osm:way:1153299771:1 (RER A, +1.1 m par rapport au rail), osm:way:680119414:2 (RER A, +1.1 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- saint_lazare_auber_opera : ligne M9 absente du graphe OSM, appui sur le voie du modèle osm:way:142160901:62 (havre_caumartin, 23.3 m)
- montparnasse_bienvenue : M4 - M12/M13/M6 : 24 m en plan entre composantes, dénivelé 2.9 m ; preuve : même station montparnasse_bienvenue desservie par M12 et M4 (modèle canonique)
- gare_de_l_est : M4/M5/M7 - M4 : 20 m en plan entre composantes, dénivelé 5.9 m ; preuve : deux quais de la M4 dans la même station gare_de_l_est : passage entre quais supposé
- nation : M1 - M2 : 12 m en plan entre composantes, dénivelé 0.1 m ; preuve : même station nation desservie par M1 et M2 (modèle canonique)
- nation : M9 - RER A : 81 m en plan entre composantes, dénivelé 13.6 m ; preuve : même station nation desservie par RER A et M9 (modèle canonique)
- nation : M9/RER A - RER A : 40 m en plan entre composantes, dénivelé 13.6 m ; preuve : même station nation desservie par M9 et RER A (modèle canonique)
- nation : liaison attestée NON tracée M1 - M1 : couperait à niveau la voie osm:way:209249680:1 (M1, +0.8 m par rapport au rail), osm:way:1020660165:12 (M1, +0.8 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- nation : liaison attestée NON tracée M1 - M1/M2 : couperait à niveau la voie osm:way:209249680:1 (M1, +0.8 m par rapport au rail), osm:way:1020660165:12 (M1, +0.8 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 2 paires de nœuds les plus proches ne passe
- nation : liaison attestée NON tracée M1/M2 - M2 : couperait à niveau la voie osm:way:432809563:2 (M2, +0.9 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 2 paires de nœuds les plus proches ne passe
- nation : liaison attestée NON tracée M2 - RER A : couperait à niveau la voie osm:way:366385024:1 (M2, +0.9 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- nation : liaison attestée NON tracée RER A - RER A : couperait à niveau la voie osm:way:616349846:1 (RER A, +1.1 m par rapport au rail), osm:way:616555547:1 (RER A, +1.1 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- nation : liaison attestée NON tracée M1/M2 - RER A : couperait à niveau la voie osm:way:432809563:2 (M2, +0.9 m par rapport au rail), osm:way:366385024:1 (M2, +0.2 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 2 paires de nœuds les plus proches ne passe
- nation : liaison attestée NON tracée M1 - M2 : couperait à niveau la voie osm:way:209249680:1 (M1, +0.8 m par rapport au rail), osm:way:1020660165:12 (M1, +0.8 m par rapport au rail), osm:way:432809563:2 (M2, +1.0 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- nation : liaison attestée NON tracée M1 - M6 : couperait à niveau la voie osm:way:834252719:6 (M6, +0.9 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- nation : liaison attestée NON tracée M1/M2 - M6 : couperait à niveau la voie osm:way:834252719:6 (M6, +0.9 m par rapport au rail), osm:way:209249680:1 (M1, +0.6 m par rapport au rail), osm:way:1020660165:12 (M1, +0.6 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 2 paires de nœuds les plus proches ne passe
- nation : liaison attestée NON tracée M6 - M2 : couperait à niveau la voie osm:way:834252719:6 (M6, +0.8 m par rapport au rail), osm:way:209249680:1 (M1, +0.4 m par rapport au rail), osm:way:1020660165:12 (M1, +0.4 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- nation : liaison attestée NON tracée M1 - RER A : couperait à niveau la voie osm:way:209249680:1 (M1, +0.8 m par rapport au rail), osm:way:1020660165:12 (M1, +0.8 m par rapport au rail), osm:way:695892764:0 (M2, -0.0 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- nation : liaison attestée NON tracée M6 - RER A : couperait à niveau la voie osm:way:834252719:6 (M6, +0.8 m par rapport au rail), osm:way:209249680:1 (M1, +0.4 m par rapport au rail), osm:way:1020660165:12 (M1, +0.4 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- nation : liaison attestée NON tracée M2 - M9/RER A : couperait à niveau la voie osm:way:366385024:1 (M2, +0.9 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 5 paires de nœuds les plus proches ne passe
- nation : liaison attestée NON tracée M1/M2 - M9/RER A : couperait à niveau la voie osm:way:432809563:2 (M2, +0.9 m par rapport au rail), osm:way:366385024:1 (M2, +0.2 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 10 paires de nœuds les plus proches ne passe
- nation : liaison attestée NON tracée M1 - M9/RER A : couperait à niveau la voie osm:way:209249680:1 (M1, +0.8 m par rapport au rail), osm:way:1020660165:12 (M1, +0.8 m par rapport au rail), osm:way:695892764:0 (M2, -0.0 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 5 paires de nœuds les plus proches ne passe
- nation : liaison attestée NON tracée M6 - M9/RER A : couperait à niveau la voie osm:way:834252719:6 (M6, +0.8 m par rapport au rail), osm:way:209249680:1 (M1, +0.4 m par rapport au rail), osm:way:1020660165:12 (M1, +0.4 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 5 paires de nœuds les plus proches ne passe
- nation : lignes restées dans des composantes distinctes faute de preuve écrite : M9/RER A ; M6 ; M1 ; M1/M2 ; M2
- nation : ligne M9 absente du graphe OSM, appui sur le quai du modèle osm:way:1467716319 (nation, 39.4 m)
- republique : M11/M3/M5/M9 - M3 : 5 m en plan entre composantes, dénivelé 7.0 m ; preuve : même station republique desservie par M11 et M3 (modèle canonique)
- republique : M8 - M11/M3/M5/M9 : 10 m en plan entre composantes, dénivelé 0.1 m ; preuve : même station republique desservie par M11 et M8 (modèle canonique)
- republique : ligne M8 absente du graphe OSM, appui sur le voie du modèle osm:way:756780046:3 (republique, 32.4 m)
- charles_de_gaulle_etoile : M6 - M1 : 10 m en plan entre composantes, dénivelé 1.8 m ; preuve : même station charles_de_gaulle_etoile desservie par M1 et M6 (modèle canonique)
- charles_de_gaulle_etoile : M6 - RER A : 32 m en plan entre composantes, dénivelé 18.2 m ; preuve : même station charles_de_gaulle_etoile desservie par RER A et M6 (modèle canonique)
- charles_de_gaulle_etoile : M1 - M2 : 44 m en plan entre composantes, dénivelé 5.8 m ; preuve : même station charles_de_gaulle_etoile desservie par M2 et M1 (modèle canonique)
- charles_de_gaulle_etoile : M1/M2 - M2 : 14 m en plan entre composantes, dénivelé 5.8 m ; preuve : même station charles_de_gaulle_etoile desservie par M2 et M1 (modèle canonique)
- charles_de_gaulle_etoile : M1/M2 - M6/RER A : 94 m en plan entre composantes, dénivelé 10.7 m ; preuve : même station charles_de_gaulle_etoile desservie par M1 et M6 (modèle canonique)
- charles_de_gaulle_etoile : M1/M2/M6/RER A - RER A : 8 m en plan entre composantes, dénivelé 10.7 m ; preuve : même station charles_de_gaulle_etoile desservie par M1 et RER A (modèle canonique)
- charles_de_gaulle_etoile : liaison attestée NON tracée M1 - M1 : couperait à niveau la voie osm:way:531016424:1 (M1, +0.9 m par rapport au rail), osm:way:525012821:32 (M1, +0.9 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- charles_de_gaulle_etoile : liaison attestée NON tracée M2 - M2 : couperait à niveau la voie osm:way:1432363828:0 (M2, +0.9 m par rapport au rail), osm:way:366385022:9 (M2, +0.9 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- charles_de_gaulle_etoile : liaison attestée NON tracée M1/M6 - M1 : couperait à niveau la voie osm:way:531016424:1 (M1, +0.9 m par rapport au rail), osm:way:525012821:32 (M1, +0.9 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 3 paires de nœuds les plus proches ne passe
- charles_de_gaulle_etoile : liaison attestée NON tracée M1/M6 - M6 : couperait à niveau la voie osm:way:680326926:1 (M6, +0.8 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 3 paires de nœuds les plus proches ne passe
- charles_de_gaulle_etoile : liaison attestée NON tracée RER A - RER A : couperait à niveau la voie osm:way:1153299774:1 (RER A, +1.1 m par rapport au rail), osm:way:1153299773:1 (RER A, +1.1 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- charles_de_gaulle_etoile : liaison attestée NON tracée M6 - M1 : couperait à niveau la voie osm:way:680326926:1 (M6, +0.8 m par rapport au rail), osm:way:531016424:1 (M1, +2.6 m par rapport au rail), osm:way:525012821:32 (M1, +2.6 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- charles_de_gaulle_etoile : liaison attestée NON tracée M6 - RER A : couperait à niveau la voie osm:way:680335008:2 (M2, +3.0 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus)
- charles_de_gaulle_etoile : liaison attestée NON tracée M6/RER A - M1/M6 : couperait à niveau la voie osm:way:680326926:1 (M6, +0.8 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 9 paires de nœuds les plus proches ne passe
- charles_de_gaulle_etoile : liaison attestée NON tracée RER A - M6/RER A : couperait à niveau la voie osm:way:1153299774:1 (RER A, +1.1 m par rapport au rail), osm:way:1153299773:1 (RER A, +1.1 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 3 paires de nœuds les plus proches ne passe
- charles_de_gaulle_etoile : liaison attestée NON tracée M6/RER A - M1 : couperait à niveau la voie osm:way:680326926:1 (M6, +0.8 m par rapport au rail), osm:way:531016424:1 (M1, +2.6 m par rapport au rail), osm:way:525012821:32 (M1, +2.6 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 3 paires de nœuds les plus proches ne passe
- charles_de_gaulle_etoile : liaison attestée NON tracée M1/M6 - RER A : couperait à niveau la voie osm:way:680335008:2 (M2, +4.3 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 3 paires de nœuds les plus proches ne passe
- charles_de_gaulle_etoile : liaison attestée NON tracée M1/M2 - M1/M6 : couperait à niveau la voie osm:way:531016424:1 (M1, +0.9 m par rapport au rail), osm:way:525012821:32 (M1, +0.9 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 9 paires de nœuds les plus proches ne passe
- charles_de_gaulle_etoile : liaison attestée NON tracée M1/M2/M6/RER A - M1/M6 : couperait à niveau la voie osm:way:531016424:1 (M1, +0.9 m par rapport au rail), osm:way:525012821:32 (M1, +0.9 m par rapport au rail) : passage dessus ou dessous inconnu, non tracée (garde : 3.1 m sous le rail, 4.4 m au-dessus) ; aucune des 33 paires de nœuds les plus proches ne passe
- charles_de_gaulle_etoile : lignes restées dans des composantes distinctes faute de preuve écrite : M1/M2/M6/RER A ; M1/M6
- saint_michel_notre_dame : RER B/RER C - M4 : 2 m en plan entre composantes, dénivelé 16.2 m ; preuve : référentiel Apur : station « Saint-Michel Notre-Dame » (saint_michel_notre_dame, RER B) annoncée en correspondance avec M4
- saint_michel_notre_dame : M4/RER B/RER C - M10 : 31 m en plan entre composantes, dénivelé 4.3 m ; preuve : Wikipédia (fr), article « Cluny - La Sorbonne (métro de Paris) » : correspondance écrite (mot-clé « Saint-Michel » relu dans le cache)
- saint_michel_notre_dame : ligne M10 absente du graphe OSM, appui sur le voie du modèle osm:way:49482893:33 (cluny_la_sorbonne, 23.1 m)
- saint_michel_notre_dame : ligne M4 absente du graphe OSM, appui sur le quai du modèle osm:way:330978946 (saint_michel, 18.2 m)
- bibliotheque_francois_mitterrand : RER C - M14 : 3 m en plan entre composantes, dénivelé 0.0 m ; preuve : même station bibliotheque_francois_mitterrand desservie par RER C et M14 (modèle canonique)
- bibliotheque_francois_mitterrand : ligne M14 absente du graphe OSM, appui sur le voie du modèle osm:way:1229873153:0 (bibliotheque_francois_mitterrand, 24.5 m)

## Effet du dédoublonnage sur les douze grands pôles

Objets voyageurs (couloirs, escaliers, ascenseurs, espaces) listés dans l'emprise d'un grand pôle mais rattachés à une station voisine désormais extraite, plus proche (point de station ou quai) : gare_du_nord -> chateau_landon : 47; saint_lazare_auber_opera -> madeleine : 16; saint_lazare_auber_opera -> chaussee_d_antin_la_fayette : 13; saint_lazare_auber_opera -> trinite_d_estienne_d_orves : 8; montparnasse_bienvenue -> falguiere : 4; montparnasse_bienvenue -> vavin : 4; montparnasse_bienvenue -> gaite : 1. Ces objets sont modélisés dans le pôle de la station voisine s'il passe la règle d'existence, sinon nulle part.

## Limites

- Les altitudes des planchers sont des conversions de `level` appuyées sur les quais du modèle, eux-mêmes souvent `heuristic` ou `floor_level_converted` avec des sigmas de plusieurs mètres : la forme (qui est au-dessus de qui, où sont les couloirs) est fiable, la cote ne l'est pas.
- Là où le modèle place des quais d'un même level à des altitudes très différentes, le level est dédoublé (voir plus haut) ; les volées entre sous-niveaux éloignés deviennent souvent trop raides pour leur tracé OSM et sont alors marquées supposées.
- Hauteurs de salles et largeurs : gabarits, jamais mesurées. Les espaces `indoor=room` (commerces, locaux) ne sont pas exportés.
- Correspondances absentes d'OSM : tracées seulement si attestées (voir plus haut), tracé supposé au plus court ; aucun temps de correspondance publié n'a servi de contrôle (aucun n'est disponible et vérifié).
- Rattachement d'un objet présent dans plusieurs emprises : au plus proche (point de station ou quai du modèle), objet par objet ; un réseau OSM continu peut ainsi être partagé entre deux pôles voisins. Cas douteux : le souterrain « sortie Château-Landon » (sous les voies de la gare de l'Est) va désormais au pôle chateau_landon (station la plus proche) et non plus à gare_du_nord.
- Rien n'est tiré des axonométries ni de cartometro. Aucune source inaccessible : tout vient des bruts déjà sur disque.
