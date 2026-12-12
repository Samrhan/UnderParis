# Audit OSM : réseau métro/RER et pilote Châtelet-Les Halles

Produit par `uv run python -m pipeline.adapters.osm` (Cartographe OSM). Source : OpenStreetMap via Overpass, © les contributeurs d'OpenStreetMap, ODbL. Les géométries sont celles d'OSM, sans correction ; coordonnées en Lambert-93 (EPSG:2154), sans altitude.

## 1. Extraction

Bruts dans `data/raw/osm/` (réponse `.json`, empreinte `.json.sha256`, requête `.overpassql`, métadonnées `.meta.json`) :

| fichier | état OSM (osm_base) | Mo | SHA-256 | serveur | essais |
|---|---|---|---|---|---|
| `pilot_objects.json` | 2026-12-11T23:33:36Z | 4.86 | 5665a20c165d492f… | overpass-api.de | 1 |
| `reseau_eau.json` | 2026-12-11T23:32:33Z | 1.97 | 6128c0b54575725c… | overpass-api.de | 2 |
| `reseau_metro_voies.json` | 2026-12-11T23:26:20Z | 1.99 | 78514807c62ba65b… | overpass-api.de | 1 |
| `network_platforms.json` | 2026-12-11T23:31:26Z | 2.20 | c48ced15fc0db762… | overpass-api.de | 2 |
| `reseau_rail_connexe.json` | 2026-12-11T23:28:21Z | 4.02 | cc2f92016e5b5d76… | overpass-api.de | 1 |
| `reseau_relations.json` | 2026-12-11T23:25:21Z | 0.99 | 32255be3a6c435d7… | overpass-api.de | 1 |
| `network_rer_tracks.json` | 2026-12-11T23:28:21Z | 2.88 | 6d486fc5fa0c38fc… | overpass-api.de | 2 |
| `network_stations.json` | 2026-12-11T23:30:23Z | 2.37 | 9c2397a484c8c93c… | overpass-api.de | 2 |
| `network_stations_footprints.json` | 2026-12-11T23:35:35Z | 0.65 | 189a9035c4aa85be… | overpass-api.de | 2 |

Tables dans `data/interim/osm/` :

| table | lignes | géométries |
|---|---|---|
| `network_tracks.parquet` | 3106 | LineString 3106 |
| `network_nodes.parquet` | 1913 | Point 1913 |
| `network_stations.parquet` | 439 | Point 439 |
| `network_stations_footprints.parquet` | 102 | Polygon 102 |
| `network_platforms.parquet` | 727 | Polygon 565, LineString 162 |
| `network_entrances.parquet` | 1766 | Point 1766 |
| `water.parquet` | 101 | Polygon 101 |
| `pilot_objects.parquet` | 4551 | Point 2181, LineString 1648, Polygon 655, sans géométrie 67 |

### Choix d'interprétation

- Découpe : au nœud près, sans créer de sommet ; `node_ids` reste une liste de vrais nœuds OSM, alignée sur les sommets de la géométrie.
- `lines` : relations `route=subway` (M1…M14, M3bis, M7bis) et `route=train` du réseau RER (A…E). Les relations Orlyval (`route=subway`, ref Orlyval) vont dans `other_lines`.
- Propagation : les ways sans relation reliées entre elles forment une composante ; elle reçoit une ligne si toutes ses voisines affectées portent le même jeu de lignes, sinon rien (`neighboring_lines` garde la trace).
- Stations : un nœud `railway=station`/`halt` (ou `station=subway`) par ligne de table et par mode ; les points d'arrêt (`railway=stop`) ne sont pas des stations ; trams, bus, bacs, funiculaires écartés ; les polygones `public_transport=station` de la même station vont dans `network_stations_footprints.parquet` (table ajoutée) et dans `footprint_osm_ids`. Lignes d'une station : points d'arrêt de son stop_area, puis points d'arrêt de même nom à moins de 400 m, puis voie du mode à moins de 60 m.
- Quais : ligne par la relation de ligne, sinon par la voie bordée ; trams, bus et gares sans RER écartés.
- Entrées : toutes les `subway_entrance`, plus les `train_station_entrance` membres d'un stop_area desservi par le métro ou le RER (colonne `railway`).
- Eau : polygones `natural=water` (river, canal, lock) rattachés à un cours par leur nom ou par l'axe `waterway` qui les traverse ; `main` = Seine, Marne, canaux Saint-Martin (Arsenal et voûtes compris), Saint-Denis, Ourcq, bassin de la Villette.
- Pilote : way fermée = surface si elle porte `indoor`, `building`, `room`, `area=yes` ou si c'est un quai ; sinon ligne.

### Échecs réseau

Toutes les requêtes ont été obtenues (aucune table n'est bâtie sur un brut manquant).

Échecs consignés dans `data/raw/osm/_echecs.jsonl` (requêtes rejouées ensuite avec succès) :

- 2026-12-11T23:24:42Z `reseau_relations` : overpass-api.de → HTTP 504 | overpass-api.de → HTTP 502 | overpass-api.de → HTTP 504 | overpass.kumi.systems → réponse non JSON : <?xml version="1.0" encoding="UTF-8"?> <! | overpass.private.coffee → réponse non JSON : <?xml version="1.0" encoding="UTF-8"?> <!

Essais infructueux avant succès (serveur principal) : HTTP 502 × 5.

## 2. Réseau métro et RER

Emprise (sud, ouest, nord, est) : (48.74, 2.17, 48.96, 2.57). Les ways sont découpées à l'emprise au nœud près (elles débordent d'au plus un segment) : 38 ways découpées, 2 way(s) coupée(s) en plusieurs tronçons (même `osm_id`, colonne `part`).

- Voies : 3106 ways, 1039.4 km (métro 1371 ways / 539.9 km ; RER 1735 ways / 499.5 km).
- Origine de `lines` : metro aucune = 177 ; metro propagation = 492 ; metro relation = 702 ; rer aucune = 24 ; rer propagation = 249 ; rer relation = 1462.
- RER, voies hors relation ajoutées par connexité : 273 ways, 36.1 km (dont 178 en tunnel). Règle : toute voie ferrée souterraine reliée aux voies des relations ; voie de service de surface dans le rectangle de Paris (48.8156, 2.2241, 48.9022, 2.4699) seulement à 2 voies au plus d'une voie de relation (colonne `jumps`).
- `lines` suit la consigne (relation, sinon propagation non ambiguë, sinon nul). Deux aides hors consigne : `neighboring_lines` (lignes touchées quand la propagation est ambiguë) et `line_tag` (ligne lue sur name/ref de la voie).

### 2.1 Par ligne

Longueurs en km de voies (somme des ways portant la ligne ; une way partagée compte pour chaque ligne). « princ. » = ways sans tag `service`. Parts en % de la longueur. « comp. » = composantes connexes du graphe des ways de la ligne raccordées par `node_ids` ; « élargi » = en ajoutant les ways dont `line_tag` ou `neighboring_lines` cite la ligne. « stations att. » : repère de mémoire.

| ligne | km | km princ. | ways | tunnel | bridge | layer | level | aiguillages | heurtoirs | arrêts | stations / att. | quais | comp. | part 1re comp. | comp. élargi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | 38.3 | 34.4 | 92 | 97 % | 1 % | 99 % | 74 % | 22 | 1 | 50 | 25 / 25 | 56 | 1 | 100 % | 1 |
| M2 | 27.1 | 24.6 | 60 | 81 % | 14 % | 93 % | 20 % | 7 | 2 | 49 | 25 / 25 | 20 | 1 | 100 % | 2 |
| M3 | 21.5 | 19.0 | 53 | 96 % | 0 % | 96 % | 2 % | 4 | 0 | 39 | 25 / 25 | 29 | 1 | 100 % | 1 |
| M3bis | 1.9 | 1.9 | 3 | 100 % | 0 % | 100 % | 0 % | 0 | 0 | 5 | 4 / 4 | 3 | 1 | 100 % | 1 |
| M4 | 28.6 | 25.2 | 79 | 98 % | 0 % | 98 % | 85 % | 10 | 0 | 54 | 29 / 29 | 32 | 1 | 100 % | 1 |
| M5 | 31.9 | 23.5 | 170 | 62 % | 5 % | 72 % | 24 % | 68 | 13 | 37 | 22 / 22 | 16 | 1 | 100 % | 1 |
| M6 | 29.8 | 29.3 | 69 | 59 % | 32 % | 95 % | 13 % | 25 | 2 | 55 | 28 / 28 | 36 | 1 | 100 % | 1 |
| M7 | 39.6 | 26.7 | 110 | 76 % | 0 % | 73 % | 30 % | 31 | 8 | 28 | 38 / 38 | 33 | 1 | 100 % | 2 |
| M7bis | 4.4 | 4.4 | 6 | 100 % | 0 % | 100 % | 0 % | 3 | 0 | 9 | 8 / 8 | 6 | 1 | 100 % | 1 |
| M8 | 38.0 | 30.7 | 98 | 62 % | 2 % | 64 % | 1 % | 24 | 8 | 27 | 38 / 38 | 25 | 1 | 100 % | 1 |
| M9 | 25.1 | 22.5 | 58 | 96 % | 0 % | 94 % | 0 % | 19 | 10 | 44 | 37 / 37 | 38 | 1 | 100 % | 1 |
| M10 | 15.9 | 15.9 | 15 | 100 % | 0 % | 100 % | 0 % | 0 | 0 | 27 | 23 / 23 | 20 | 1 | 100 % | 1 |
| M11 | 28.5 | 23.6 | 75 | 90 % | 4 % | 93 % | 0 % | 6 | 0 | 39 | 19 / 19 | 10 | 1 | 100 % | 1 |
| M12 | 23.2 | 20.5 | 62 | 98 % | 0 % | 95 % | 14 % | 5 | 0 | 38 | 31 / 31 | 36 | 1 | 100 % | 1 |
| M13 | 54.2 | 48.0 | 189 | 83 % | 3 % | 88 % | 43 % | 54 | 7 | 65 | 32 / 32 | 30 | 1 | 100 % | 1 |
| M14 | 55.7 | 55.7 | 36 | 100 % | 0 % | 100 % | 34 % | 0 | 0 | 40 | 20 / 21 | 25 | 2 | 51 % | 2 |
| RER A | 118.0 | 110.6 | 397 | 45 % | 9 % | 65 % | 42 % | 96 | 3 | 59 | 25 | 69 | 1 | 100 % | 1 |
| RER B | 96.6 | 94.7 | 337 | 23 % | 3 % | 28 % | 33 % | 125 | 3 | 62 | 29 | 83 | 1 | 100 % | 1 |
| RER C | 129.1 | 120.4 | 470 | 40 % | 6 % | 47 % | 41 % | 157 | 1 | 83 | 35 | 95 | 5 | 86 % | 5 |
| RER D | 59.9 | 58.6 | 219 | 30 % | 2 % | 35 % | 40 % | 100 | 0 | 23 | 10 | 27 | 1 | 100 % | 1 |
| RER E | 97.7 | 87.3 | 305 | 27 % | 3 % | 34 % | 20 % | 139 | 2 | 42 | 19 | 40 | 1 | 100 % | 1 |

Lignes non connexes (graphe strict) :

- M14 : 2 composantes, longueurs en km : 28.3, 27.4 ; élargi : 2. Composantes secondaires : 27.4 km vers (48.839, 2.350) : voie de l'autre sens, jamais raccordée à la première (aucune communication cartographiée sur la ligne).
- RER C : 5 composantes, longueurs en km : 111.0, 5.2, 5.2, 3.8, 3.8 ; élargi : 5. Composantes secondaires : 5.2 km vers (48.747, 2.380) au bord de l'emprise (branche isolée par la découpe) ; 5.2 km vers (48.747, 2.380) au bord de l'emprise (branche isolée par la découpe) ; 3.8 km vers (48.744, 2.312) au bord de l'emprise (branche isolée par la découpe) ; 3.8 km vers (48.744, 2.313) au bord de l'emprise (branche isolée par la découpe).

Attention à la lecture des longueurs : une partie du métro est tracée par une seule way pour les deux voies (`passenger_lines=2` sur 36 ways de métro, 16.5 km), le reste voie par voie. Le nombre d'aiguillages par ligne est donc un minorant de la réalité.

### 2.2 Incohérences et lacunes repérées (réseau)

1. Tunnel sans `layer` : metro 56 ways / 5.2 km ; rer 15 ways / 0.6 km.
2. Tunnel avec `layer` >= 0 : 8 ways (69199792, 271424181, 618573681, 618573694, 618573700, 618573705, 1568673920, 1568673921).
3. Pont (`bridge`) avec `layer` <= 0 : 0 ways (aucune).
4. Pont sans `layer` : metro 0 ways / 0.0 km ; rer 0 ways / 0.0 km.
5. Way à la fois tunnel et pont : 0 (aucune).
6. `layer` non numérique : 0 (aucune).
7. `layer` à valeurs multiples (ex. « -6;-5 ») : 67 ways (29979199, 30097441, 117590704, 165624508, 165624512, 531010502, 585984944, 585984956, 585984958, 585984959, 588798751, 588798754 … (+55)).
8. `level` non numérique : 2 (537165945, 537165948). `level` renseigné sur 916 ways seulement (29 % de la longueur) : c'est `layer` qui porte l'ordre vertical des voies.
9. Métro, voies principales sans `tunnel` ni `bridge` (surface, tranchée, ou tag manquant) : 92 ways / 22.0 km, dont 3 en `cutting`, 2 en `embankment`, 2 `covered`.
10. Ways sans ligne : 220 / 78.5 km, dont 157 ambiguës (raccordements ou faisceaux entre lignes ; voir `neighboring_lines`), 19 d'un autre réseau (Orlyval) et 44 sans aucun voisin affecté.
11. Ambiguïtés par jeu de lignes voisines : M5;M6 = 45 ; RER B;RER D = 22 ; M9;M10 = 16 ; M3bis;M7bis = 16 ; M2;M4;M5 = 12 ; M8;M13 = 9 ; M5;M7 = 3 ; M12;M13 = 3 ; M3;M3bis = 3 ; M1;M6 = 3 ; M3;M5 = 2 ; M8;M9 = 2 ; M7;M7bis = 2 ; RER A;RER B = 2 ; M1;M5 = 2 ; M6;M9 = 2 ; M6;M8 = 1 ; M8;M10 = 1 ; M7;M10 = 1 ; M10;M13 = 1 ; M6;M7 = 1 ; M6;M14 = 1 ; M4;M12 = 1 ; M3;M7 = 1 ; M3;M11 = 1 ; M2;M9 = 1 ; M2;M3 = 1 ; M1;M8 = 1 ; M4;M6 = 1.
12. Sans voisin affecté, `line_tag` = M15 : 3 ways / 31.4 km (service : aucun=3 ; ex. 1479051663, 1479051664, 1479051666).
13. Sans voisin affecté, `line_tag` = M16 : 1 ways / 5.6 km (service : aucun=1 ; ex. 1225401227).
14. Sans voisin affecté, `line_tag` = M2 : 1 ways / 0.8 km (service : siding=1 ; ex. 366385024).
15. Sans voisin affecté, `line_tag` = M7 : 2 ways / 0.7 km (service : aucun=2 ; ex. 576298610, 576298636).
16. Sans voisin affecté, `line_tag` = sans tag de ligne : 37 ways / 5.1 km (service : yard=37 ; ex. 109078681, 109078684, 109078690, 150604291, 150604296, 150604298 … (+31)).
17. Métro, voies principales (sans `service`) absentes des relations de ligne : 80 ways / 50.8 km (dont 54 rattrapées par propagation).
18. Extrémités de voie à moins de 2 m d'une autre voie sans nœud commun (raccord probablement manquant) : 8 (23651282→1053336694, 555994389→196093667, 678369249→432807835, 1053336694→23651282, 154527128→255413320, 255413320→154527128, 1280687680→639745524, 1442948741→1442948742).
19. Croisements en plan sans nœud commun : ordre vertical donné = 687 ; layer manquant sur au moins une voie = 59 ; même layer = 50. Les deux derniers cas ne donnent pas l'ordre vertical exigé par la règle de réalisme (section 11).
20. Exemples de croisements « même layer » entre lignes différentes : 30097441 (M13, -2;-3) × 525012821 (M1, -2) ; 30097441 (M13, -2;-3) × 531017871 (M1, -2) ; 49482893 (M10, -3) × 682702943 (M12, -3) ; 142160901 (M9, -3) × 339366084 (RER C, -3) ; 142160901 (M9, -3) × 724811196 (RER C, -3) ; 206318501 (M9, -2) × 1382742125 (nan, -2) ; 206318501 (M9, -2) × 366385024 (nan, -2) ; 206318501 (M9, -2) × 334709717 (M2, -2).
21. Aiguillages : 930 nœuds `railway=switch` sur le réseau extrait, dont 268 portés par une seule way du réseau (la branche déviée n'est pas dans l'extraction ou n'est pas cartographiée) et 49 sans ligne. `ref` renseigné sur 261.
22. Points d'arrêt : 883, dont 2 hors de toute way extraite (membres d'une relation de ligne mais posés ailleurs) ; 17 sans station rattachée.
23. Lignes de métro où les points d'arrêt sont clairsemés (< 1,5 par station ; un par voie attendu) : M3bis 5 arrêts pour 4 stations, M7 28 arrêts pour 38 stations, M7bis 9 arrêts pour 8 stations, M8 27 arrêts pour 38 stations, M9 44 arrêts pour 37 stations, M10 27 arrêts pour 23 stations, M12 38 arrêts pour 31 stations.
24. Heurtoirs : 71 ; croisements de voies (`railway_crossing`) : 29.
25. Stations : 439 lignes de table (328 métro, 111 RER), dont 3 hors service (fantômes : Ancienne station Arsenal, Haxo, Porte Molitor) et 2 tirées d'un stop_area sans objet station (George V, Les Baconnet).
26. Origine des lignes d'une station : stop_area = 394 ; voie_proche = 41 ; nom_proche+stop_area = 2 ; aucune = 2. « voie_proche » = dernier recours (voie du mode à moins de 60 m), car le stop_area ne contient pas les points d'arrêt.
27. Stations en service sans `ref:FR:STIF` : 43 / 436 (métro 31, RER 12) ; 0 rattrapables par le `ref:FR:STIF` de leur stop_area. Ex. : Noisy-le-Grand - Mont d’Est, Porte Dauphine, Notre-Dame des Champs, Nanterre-Préfecture, Pointe du Lac, Serge Gainsbourg, Romainville - Carnot, Neuilly-Plaisance, Barbara, Porte des Lilas.
28. Stations dont `ref:FR:STIF` porte plusieurs valeurs : 8 (ex. Havre - Caumartin, Pereire, Porte Maillot, Gare du Nord, Chaussée d'Antin - La Fayette).
29. Stations sans `wikidata` : 13 ; sans `ref:FR:RATP` : 48 ; sans stop_area : 0 ; sans stop_area_group : 285.
30. Écarts au nombre de stations attendu par ligne de métro : M14 20/21 (M14 : Aéroport d'Orly est au sud de l'emprise, lat < 48,74).
31. Stations décrites par plusieurs objets OSM de même nom et de même mode (une ligne de table chacun, OSM les sépare par ligne) : Madeleine, Mairie de Saint-Ouen, Montparnasse-Bienvenüe, Stalingrad.
32. Objets écartés du tableau des stations : objets_station_ecartes_tram_bus_bac_arret = 216 ; noeuds_station_doublons_fusionnes = 4 ; stations_doublons_d_une_autre = 6 ; stations_ecartees_sans_metro_ni_rer = 67 ; stop_area_sans_station = 2 ; arrets_sans_station = 17 ; emprises_sans_geometrie = 1.
33. Quais : 727 (Polygon 565, LineString 162) ; sans `level` 212, sans `layer` 321, sans l'un ni l'autre 100 ; sans `ref` 388 ; sans ligne 12 ; sans station 22. Écartés (tram, bus, gares hors RER) : 632.
34. Origine des lignes d'un quai : stop_area+proximite = 321 ; proximite = 193 ; relation = 184 ; stop_area = 17 ; aucune = 12. Hors « relation », la ligne vient de la voie bordée (à moins de 8 m, au `layer` le plus proche) : à vérifier dans les pôles à lignes superposées.
35. Lignes de métro dont les quais sont nettement incomplets (< 1,5 par station) : M2 20 quais pour 25 stations, M3 29 quais pour 25 stations, M3bis 3 quais pour 4 stations, M4 32 quais pour 29 stations, M5 16 quais pour 22 stations, M6 36 quais pour 28 stations, M7 33 quais pour 38 stations, M7bis 6 quais pour 8 stations, M8 25 quais pour 38 stations, M9 38 quais pour 37 stations, M10 20 quais pour 23 stations, M11 10 quais pour 19 stations, M12 36 quais pour 31 stations, M13 30 quais pour 32 stations, M14 25 quais pour 20 stations.
36. Entrées : 1388 `subway_entrance` et 378 `train_station_entrance` de pôles métro/RER ; sans stop_area 1 ; sans `ref` 422 ; sans `name` 172 ; avec `level` 615 ; avec `wheelchair` 1591.
37. Eau, cours visés : Bassin de la Villette 1 polygones / 5 ha ; Canal Saint-Denis 16 polygones / 22 ha dont 1 couverts ; Canal Saint-Martin 21 polygones / 10 ha dont 5 couverts ; Canal de l'Ourcq 25 polygones / 36 ha ; La Marne 7 polygones / 195 ha ; La Seine 14 polygones / 956 ha. Autres bras et canaux gardés avec `main`=faux : 17. Sections couvertes : Voûte du Temple, Canal Saint-Denis, Voûte de la Bastille, Voûte Richard Lenoir, Voute La Fayette, Canal Saint-Martin (polygones OSM ; 0 tampon(s) d'axe).

## 3. Pilote Châtelet-Les Halles

Emprise (sud, ouest, nord, est) : (48.858, 2.34, 48.866, 2.352). 4496 objets retenus (way 2273, node 2181, relation 42) et 55 relations concernées sans tag visé (lignes, voies ferrées, multipolygones). Les relations de rues, de bus, de randonnée et les limites administratives sont laissées de côté.

### 3.1 Comptes

| objet | nombre | détail |
|---|---|---|
| Aiguillages (`railway=switch`) | 17 | RER D 5 ; RER B;RER D 4 ; RER B 3 ; sans ligne 3 ; RER A 2 |
| Voies (`railway=rail`/`subway`, ways) | 65 | rail 35, subway 30 ; 13.1 km dans l'emprise |
| Quais ferrés (`railway=platform` ou `public_transport=platform`, hors bus) | 20 | way 16, relation 4 ; quais de bus à part : 33 |
| Objets à `level` | 2218 | node 1438, way 765, relation 15 |
| Objets `indoor=*` | 879 | yes 397, area 145, no 108, room 103, corridor 85, wall 19, door 17, pillar 2, highway 2, level 1 |
| Objets à `layer` | 141 |  |
| Points d'arrêt (`stop_position`) ferrés | 22 |  |
| Entrées `railway=subway_entrance` | 30 | avec `ref` 29, avec `level` 23 |
| Nœuds `entrance=*` | 722 |  |
| `highway=footway` | 1186 | avec `level` 60, `indoor` 11, `tunnel` 13 |
| `highway=steps` | 222 | avec `level` 165, `indoor` 134, `tunnel` 3 |
| `highway=corridor` | 5 | avec `level` 5, `indoor` 5, `tunnel` 3 |
| `highway=elevator` | 19 | avec `level` 14, `indoor` 6, `tunnel` 0 |
| `highway=pedestrian` | 332 | avec `level` 32, `indoor` 6, `tunnel` 1 |
| Escaliers : détail | 222 | `conveying` 91 (mécaniques), `inclined` 209, `step_count` 66 |
| `conveying=*` (tous objets) | 109 | steps 91, ? 16, footway 2 |
| Ascenseurs (`highway=elevator`, `elevator=yes`) | 31 | avec `level` 26 |

### 3.2 Valeurs de `level` rencontrées

Valeurs unitaires (une valeur multiple « -5;-4 » compte pour chacune) : `-6` (3), `-5` (153), `-4` (270), `-3.5` (46), `-3` (251), `-2.5` (18), `-2.2` (9), `-2` (210), `-1` (207), `-0.8` (5), `-0.75` (25), `-0.5` (18), `0` (1342), `1` (31), `2` (5), `3` (4), `4` (7), `5` (9), `6` (7), `-0.5-0.5` (1).

69 valeurs brutes distinctes ; les plus fréquentes : `0` (1203), `-3` (140), `-4` (127), `-2` (108), `-1` (103), `-5;-4` (93), `-5` (54), `-1;0` (50), `-3;-2` (36), `-4;-3` (32), `-3.5` (30), `-2;-1` (27), `0;0` (17), `-0.75` (17), `1` (17). Niveaux fractionnaires présents (-0.5, -0.75, -2.5, -3.5…) : mezzanines et paliers, à convertir avec prudence.

Niveaux des objets ferroviaires : platform : level ['-5', '-3.5', '-2'] / layer ['-5', '-3', '-2', '-1'] ; rail : level ['-6', '-5', '-4;-5', '-6;-5'] / layer ['-6', '-5', '-4', '-6;-5'] ; subway : level ['-5', '-3.5', '-3', '-2'] / layer ['-7', '-6', '-4', '-3', '-2'].

### 3.3 Les 7 voies RER : ce qui existe

35 ways `railway=rail`, toutes en tunnel, `layer` ['-6', '-5', '-4', '-6;-5'], `level` ['-6', '-5', '-4;-5', '-6;-5'].

| way | lignes (relation) | lignes voisines | railway:track_ref | service | level | layer | m dans l'emprise | name |
|---|---|---|---|---|---|---|---|---|
| 135681294 | RER A |  |  |  | -5 | -5 | 459 | RER A |
| 256833481 | RER A |  |  |  | -5 | -4 | 542 | RER A |
| 432805256 | RER A |  | 2 |  | -6;-5 | -6;-5 | 73 | RER A |
| 539777641 | RER A |  |  |  | -5 | -5 | 313 | RER A |
| 585488099 | RER A |  |  |  | -6 | -6 | 199 | RER A |
| 1153299767 | RER A |  |  |  | -5 | -5 | 295 | RER A - Ligne de Saint-Germain en Laye à Marne la Vallée-Chessy |
| 256833480 | RER B |  |  |  | -5 | -5 | 134 | RER B |
| 330993924 | RER B |  |  |  | -6 | -6 | 154 | RER B |
| 432812204 | RER B |  |  |  | -5 | -5 | 403 | RER B |
| 432812205 | RER B |  |  |  | -5 | -5 | 172 | RER B |
| 540442122 | RER B |  |  |  | -5 | -5 | 150 | RER B - Ligne de Sceaux |
| 540442123 | RER B |  |  |  | -5 | -5 | 24 | RER B |
| 667743424 | RER B |  |  |  | -5 | -5 | 379 | RER B |
| 256833478 | RER B;RER D |  | V1B |  | -5 | -5 | 205 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 330993923 | RER B;RER D |  | 2B |  | -5 | -5 | 227 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 539777639 | RER B;RER D |  | V1B |  | -4;-5 | -4 | 0 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 585488093 | RER B;RER D |  | 2B |  | -4;-5 | -4 | 0 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 256833479 | RER D |  | 2S |  | -4;-5 | -4 | 83 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 330993925 | RER D |  | 1S |  | -5 | -5 | 196 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 541635239 | RER D |  | 2S |  | -5 | -5 | 128 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 585900401 | RER D |  | 2S |  | -5 | -5 | 376 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 585900402 | RER D |  | 1S |  | -4;-5 | -5 | 129 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 667743423 | RER D |  | 1S |  | -5 | -5 | 306 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 1465286298 | RER D |  | 1S |  | -5 | -5 | 94 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 1465287084 | RER D |  | 2S |  | -5 | -5 | 116 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |
| 330993926 | – | RER B;RER D |  | siding | -5 | -5 | 124 | RER D - Ligne de Gare du Nord à Gare de Lyon |
| 330993929 | – | RER B;RER D |  | crossover | -5 | -5 | 67 | RER D - Ligne de Gare du Nord à Gare de Lyon |
| 330993930 | – | RER B;RER D |  | siding | -5 | -5 | 165 | RER D - Ligne de Gare du Nord à Gare de Lyon |
| 330993931 | – | RER A;RER B |  | crossover | -5 | -5 | 74 |  |
| 330993932 | – | RER B;RER D |  | crossover | -5 | -5 | 49 |  |
| 330993933 | – | RER B;RER D |  | crossover | -5 | -5 | 67 |  |
| 330993934 | – | RER B;RER D |  | crossover | -5 | -5 | 74 |  |
| 330993935 | – | RER A;RER B |  | crossover | -5 | -5 | 99 |  |
| 539777638 | – | RER B;RER D |  | crossover | -5 | -5 | 108 | RER D - Ligne de Gare du Nord à Gare de Lyon |
| 540442121 | – | RER B;RER D | Z | crossover | -5 | -5 | 572 | Ligne de Paris-Nord à Paris-Gare-de-Lyon |

Graphe des 35 ways raccordées par leurs nœuds : 1 composante(s). Voies propres au RER B et voies propres au RER D dans la même composante : oui ; RER A et RER B : oui. Les liaisons passent par les ways de service sans ligne du tableau (communications).

Points d'arrêt RER (`stop_position`, `train=yes`) :

| nœud | ref | local_ref | level | ref:FR:STIF | name |
|---|---|---|---|---|---|
| 3190767995 | 2A | 2A | -5 |  | Châtelet - Les Halles |
| 3190767996 | 2B | 2B | -5 |  | Châtelet - Les Halles |
| 3190767997 | 4 | 4 | -5 |  | Châtelet - Les Halles |
| 3190767998 | 3 | 3 | -5 |  | Châtelet - Les Halles |
| 3190767999 | 1B | 1B | -5 |  | Châtelet - Les Halles |
| 3190768000 | 1A | 1A | -5 |  | Châtelet - Les Halles |
| 3380425728 | 3Z | 3Z | -5 |  | Châtelet - Les Halles |
| 5895999713 | 4Z | 4Z | -5 |  | Châtelet - Les Halles |
| 11576177957 |  |  |  |  | Châtelet - Les Halles |

Voies attendues (`pipeline/schema.py`) retrouvées dans les refs des points d'arrêt : 1A : oui ; 1B : oui ; 3 : oui ; Z : oui, sous la forme 3Z et 4Z ; 4 : oui ; 2B : oui ; 2A : oui.

Refs de voie sur les ways (`railway:track_ref`) : 1S, 2, 2B, 2S, V1B, Z — renseignées sur 14 ways sur 35 ; elles suivent la nomenclature SNCF de la ligne Paris-Nord – Gare de Lyon (1S, 2S, V1B, 2B, Z), pas la numérotation des quais ; les ways des RER A et B n'en portent presque pas.

Quais RER (relations multipolygones) :

| relation | name | ref | level | layer | surface m² | lignes déduites |
|---|---|---|---|---|---|---|
| 13878510 | Quai 1 | 1 | -5 | -5 | 3980 | RER A;RER B |
| 13878507 | Quai 2 | 2 | -5 | -5 | 3623 | RER A;RER B |
| 13878509 | Quai 3 | 3 | -5 | -5 | 1997 | RER D |
| 13878508 | Quai 4 | 4 | -5 | -5 | 2305 | RER D |

Nœud 3190768000 : présent. Tags : `level=-5`, `local_ref=1A`, `name=Châtelet - Les Halles`, `network=RER parisien;RATP`, `operator=RATP`, `public_transport=stop_position`, `railway=stop`, `ref=1A`, `source=Île-de-France Mobilités - 03/2022`, `train=yes`. Il porte bien `level=-5` et la voie 1A, mais plus de `ref:FR:STIF` (la consigne annonçait 473993) : aucun point d'arrêt RER du pilote n'en porte, seul le nœud station en a un.

Nœuds station du pilote : Châtelet (27371862, ref:FR:STIF=21959) ; Châtelet - Les Halles (3190883103, ref:FR:STIF=412815) ; Pont Neuf (5527702547, ref:FR:STIF=22379) ; Les Halles (5527816419, ref:FR:STIF=22146) ; Étienne Marcel (5527829165, ref:FR:STIF=22147) ; Louvre - Rivoli (11898915481, ref:FR:STIF=22081).

### 3.4 Métro dans le pilote

| ligne | ways | km dans l'emprise | layer des voies | level des voies | aiguillages | quais | level des quais | layer des quais |
|---|---|---|---|---|---|---|---|---|
| M1 | 3 | 1.6 | ['-2'] | ['-2'] | 0 | 6 | ['-2'] | ['-2', '-1'] |
| M4 | 17 | 2.2 | ['-4', '-3', '-2'] | ['-3.5', '-3', '-2'] | 0 | 6 | ['-3.5', '-2'] | ['-2'] |
| M7 | 5 | 1.0 | ['-3'] | [] | 0 | 2 | [] | ['-3'] |
| M11 | 3 | 0.2 | ['-7', '-3', '-2'] | [] | 0 | 0 | [] | [] |
| M14 | 2 | 1.6 | ['-6'] | ['-5'] | 0 | 2 | ['-5'] | [] |

Ways de métro sans ligne dans le pilote : 576298610 (`line_tag`=M7, 123 m), 576298636 (`line_tag`=M7, 224 m) — tronçons isolés, sans relation ni nœud commun avec le reste de la ligne.

### 3.5 Espaces voyageurs

- relation 13878511 « Salle d'échange RER » : indoor=area, level=-4, layer=-4, surface 7307 m² (rectangle englobant 97 × 159 m, axes est-ouest × nord-sud).
- `indoor=room` : 103 objets, niveaux 0 (28), -4 (28), -1;0 (10), -3 (9), -1 (4), -5;-4 (4), -4;-3;-2;-1;0 (4), -2;0 (3).
- `indoor=area` : 145 objets, niveaux -3;-2 (16), -1 (14), -3 (12), -3.5 (8), -2 (8), -5;-4 (8), -4 (7), -1;0 (7).
- `indoor=corridor` : 85 objets, niveaux -5;-4 (34), -2 (14), -3 (13), -1 (9), -4 (4), -4;-3 (2), -1;0 (1), 6 (1).
- Entrées numérotées (`ref`) : 1 Rue de l'Amiral-de-Coligny, 1 Porte Marguerite de Navarre, 1 Rue de la Monnaie, 1 Rue de Turbigo, 2 Porte Berger, 2 Quai du Louvre, 3 Porte Lescot, 3 Pont Neuf - Monnaie de Paris, 4 Porte Rambuteau, 5 Porte Saint-Eustache, 6 Porte du Pont Neuf, 7 Porte du Jour, 8 Porte du Louvre, 9 Rue Montorgueil, 10 Place Sainte-Opportune, 11 Rue de Rivoli, 12 Rue Bertin Poirée, 13 Rue des Lavandières, 14 Rue Saint-Denis.

Graphe piéton à niveaux (ways `footway`/`steps`/`corridor`/`pedestrian`/`elevator`, espaces `indoor` et quais, portant `level`, `indoor` ou `tunnel` ; raccord par nœuds communs) : 598 ways sur 2052, 87 composantes. La plus grande compte 2641 nœuds et 385 ways, couvre les niveaux -5, -4, -3.5, -3, -2.5, -2.2, -2, -1, -0.8, -0.75, -0.5, 0, 1, et contient 23 des 30 entrées `subway_entrance` (refs 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14). Ses ways croisent en plan : Quai 1 (34 ways), Quai 2 (42 ways), Quai 3 (12 ways), Quai 4 (25 ways), Salle d'échange RER (56 ways) ; et 12 des 16 quais de métro. Les polygones des quais RER et de la salle d'échanges ne partagent en revanche aucun nœud avec ces cheminements : le rattachement quai ↔ couloir se fait par géométrie et par `level`, pas par topologie.

### 3.6 Ce qui manque visiblement

1. Voie Z : tracée (way 540442121, `railway:track_ref=Z`) mais taguée `service=crossover` et absente de toute relation de ligne ; sa ligne est donc nulle dans `network_tracks` (voisines : RER B;RER D).
2. 10 ways RER du pilote sans ligne (communications et voies d'évitement entre A, B et D : la propagation est ambiguë par construction). Ce sont elles qui relient les voies B et D (voir 3.3) : à ne pas écarter au motif qu'elles n'ont pas de ligne.
3. Voies à quai : pas de `railway:track_ref` 1A, 1B, 3, 4, 2A sur les ways ; la correspondance voie ↔ way doit se faire par les points d'arrêt (qui portent `ref`/`local_ref`) posés sur les ways. La voie Z a deux points d'arrêt (3Z, 4Z).
4. Aiguillages : 17 nœuds, 0 avec `ref`, aucun `level` ; 3 sans ligne (posés entre voies ambiguës). Aucun aiguillage de métro dans l'emprise (RER D 5, RER B;RER D 4, RER B 3, sans ligne 3, RER A 2).
5. Quais de métro : 16 ways, dont 6 sans `level` et 0 sans `level` ni `layer` ; 6 ne sont que des bords de quai (lignes), sans surface. Voir le tableau 3.4 pour les lignes sans quai.
6. Couloirs : 5 `highway=corridor`, 85 `indoor=corridor` et 74 `footway` à niveau sur 1186 (le reste est de la voirie de surface). 86 petites composantes restent détachées de la composante principale (contours de trémies, locaux, étages du Forum) : voir 3.5.
7. Escaliers : 222, dont 57 sans `level` et 156 sans `step_count` (dénivelé non mesurable pour ceux-là).
8. Ascenseurs : 31 objets, 5 sans `level`.
9. Aucune altitude : 0 objet avec `ele`. `height` existe sur 243 objets (mobilier et bâti de surface pour l'essentiel), dont 2 sous le niveau 0 (relation 13878507 « Quai 2 » height=1.15, relation 13878510 « Quai 1 » height=1.15). Les niveaux ne sont donc connus que par `level` et `layer` (un ordre, pas des mètres).

