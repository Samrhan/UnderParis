# Apports IDFM (GTFS + référentiel des arrêts) : ce qu'ils apportent aux intérieurs de stations

Groupe `idfm`, 2026-12-13. Lecture seule de `data/raw/apport_utilisateur/`, aucun accès réseau, aucun changement du modèle.
Scripts et extraits : `data/interim/contributions/idfm/` (voir son `LISEZMOI.md`). Ligne par jeu :
`data/interim/source-scout/contributions_idfm.jsonl`.

## En bref

- **Le GTFS ne décrit pas les intérieurs.** Ses 5 088 cheminements sont tous des « couloirs » (mode 1) qui relient un
  accès à un point de quai (métro) ou à un point de zone d'arrêt (RER). Il n'y a ni nœud intermédiaire, ni escalier,
  ni ascenseur, ni niveau, ni cheminement quai-quai. **La longueur vaut 1,2 fois la distance à vol d'oiseau entre les
  deux extrémités** (99,7 % des cas, à 0,1 % près) et **le temps vaut floor(longueur / 0,942 m/s)** (99,7 %). Ce sont donc
  des valeurs calculées par l'exploitant à partir des coordonnées, pas des relevés de couloir.
- **Ce qui sert vraiment, ce sont les accès** (`access` + `relations-acces`) : 1 468 accès nommés et localisés pour les
  413 stations du modèle (de 1 à 13 par station, 3 en médiane). 1 293 sont à moins de 15 m d'un accès OSM du modèle
  (88 %), 175 n'ont pas d'accès OSM à 15 m, dont 65 au-delà de 30 m. Le jeu ne dit pas si un accès est un escalier, un
  escalator ou un ascenseur, et ne donne aucun niveau.
- **La clé de jointure propre est la zone d'arrêt (ZdA)** : `zdaid` = `monomodalStopPlace` du GTFS, parent des
  accès (par `relations-acces`) et des arrêts de référence (par `stops.zdaid`). Les 413 stations du modèle sont
  rattachées à 425 ZdA métro ou RER. Les deux chemins de jointure concordent sur 421 paires.
- **Le référentiel réel ne contredit le substitut que sur les lignes en correspondance** : 17 stations reçoivent du
  substitut une ligne qui, chez IDFM, appartient à une ZdA voisine (Bir-Hakeim + RER C, Auber + M3, Saint-Lazare +
  RER E…). Aucune ligne ne manque, aucun nom ne diverge. 8 positions sont décalées de 150 à 208 m.
- **Accessibilité** : rien pour placer des liaisons verticales. `etat-des-ascenseurs` est vide (en-tête seul) ;
  `accessibilite-en-gare` donne un seul niveau par gare ferroviaire.

## Couverture par jeu

Emprise = boîte des voies métro/RER du modèle, Lambert 93 [639024, 6848881, 668555, 6873609]. Licences telles
qu'elles figurent au journal `apport_utilisateur_journal.yaml`.

| Jeu (source_id) | Licence (journal) | Objets | Dans l'emprise / liés au modèle | Champs utiles | Millésime | Utile aux intérieurs |
|---|---|---|---|---|---|---|
| apport_idfm_gtfs : pathways | Licence Mobilité | 5 088 | 3 789 liés aux 413 stations | from/to, length, traversal_time, is_bidirectional | offre 2026-12-10 → 2027-01-11 | faible : extrémités seules, longueur calculée |
| apport_idfm_gtfs : stops | idem | 53 560 | 2 383 nœuds liés | lon/lat, parent_station, wheelchair_boarding | idem | points d'accès oui ; quais approximatifs |
| apport_idfm_gtfs : transfers | idem | 192 109 | 2 293 entre arrêts du modèle | min_transfer_time | idem | faible : temps forfaitaire |
| apport_idfm_acces | Licence Ouverte v2.0 | 2 553 | 1 582 dans l'emprise, 1 468 liés | nom, x/y, entrée/sortie, description (44 %) | modifié jusqu'au 2026-12-11 | **oui** |
| apport_idfm_relations-acces | Licence Ouverte v2.0 | 2 606 | (table) | zdaid ↔ accid | 2026-12 | **oui (clé)** |
| apport_idfm_zones-d-arrets | Licence Ouverte v2.0 | 17 971 | 6 096 ; 425 ZdA retenues | zdaid, nom, type, zdcid, x/y | 2026-12-11 | **oui (clé)** |
| apport_idfm_zones-de-correspondance | Licence Ouverte v2.0 | 15 553 | 4 721 | zdcid, nom, type | 2026-12-11 | regroupement des pôles |
| apport_idfm_arrets | Licence Ouverte v2.0 | 37 837 | 14 259 ; 808 ArR liés | arrid, zdaid, type | 2026-12-11 | clé ArR → ZdA |
| apport_idfm_arrets-lignes | ODbL | 75 021 | 22 959 | stop_id, mode, ligne | 2026-12 | jointure par ligne |
| apport_idfm_arrets-transporteur | Licence Ouverte v2.0 | 49 992 | 20 444 ; 810 liés | artid, arrid | 2026-12-11 | non |
| apport_idfm_relations | Licence Ouverte v2.0 | 50 014 | 20 440 ; 810 liés | zdc/zda/arr/art | 2026-12 | non (redondant) |
| apport_idfm_accessibilite-en-gare | Licence Ouverte v2.0 | 459 | 141 ; 122 stations | niveau par ZdA ferroviaire | 2026-07-06 | non |
| apport_idfm_etat-des-ascenseurs | Licence Mobilité | 0 (CSV en-tête seul) | 0 | — | 2026-12-13 | non (vide) |
| apport_idfm_emplacement-des-gares-idf | Licence Ouverte v2.0 | 1 287 | 826 | id_ref_zda/zdc, mode, ligne | 2026-12 | contrôle de jointure |
| apport_idfm_emplacement-des-gares-idf-data-generalisee | Licence Ouverte v2.0 | 1 002 | 626 | idem | 2026-12 | non |
| apport_idfm_schema_gares-gf | Licence Ouverte v2.0 | 1 216 | — (coordonnées de schéma) | — | 2026-12 | non |
| apport_idfm_referentiel-des-lignes | ODbL | 2 134 | (table) | id_line, nom | 2026-12 | dictionnaire |
| apport_idfm_referentiel-arret-tc-idf | Licence Ouverte v2.0 | 3 liens | 0 | liens vers REF_ArR/ZdA/ZdC.zip | — | non (liens seuls) |
| apport_idfm_traces-du-reseau-ferre-idf | Licence Ouverte v2.0 | 1 676 | 937 | tracés généralisés | 2026-12 | non |
| apport_idfm_traces-des-lignes-de-transport-en-commun-idfm | ODbL | 2 032 | 470 | tracés commerciaux | 2026-12 | non |
| apport_idfm_ecarts-arrets-referentiel-et-openstreetmap | ODbL | 43 957 | 17 155 ; 1 lié | id_arr, distance_m | 2026-12 | non (arrêts de bus) |
| apport_idfm_accessibilite_en_gare_datagouv (page) | inconnue (page affiche Licence Ouverte 2.0) | notice | — | description du jeu | 2026-07-06 | non |
| apport_datagouv_accessibilite_etoile (API) | métadonnées (jeu en lov2) | notice | — | license lov2, frequency unknown | 2026-07-06 | non |
| apport_region_equipements_accessibilite_datagouv (page) | inconnue (page affiche ODbL) | notice | — | jeu SNCF Gares & Connexions | 2026-11-30 | relève du groupe sncf |

## 1. Cheminements du GTFS (`pathways.txt`)

- **5 088 cheminements, tous `pathway_mode = 1` (couloir).** Aucun escalier (2), trottoir roulant (3), escalier
  mécanique (4), ascenseur (5) ni portillon (6, 7).
- **Champs remplis** : `length` et `traversal_time` 100 % ; `is_bidirectional` 100 % (4 708 à double sens, 380 à
  sens unique) ; `stair_count`, `max_slope`, `min_width`, `signposted_as`, `reversed_signposted_as` 0 %.
- **Comment sont faites les valeurs (constat, pas hypothèse)** : rapport longueur / distance à vol d'oiseau, médiane
  1,2000, 1 % à 99 % entre 1,1996 et 1,2004 ; `traversal_time = floor(length / 0,942)` exact pour 99,7 % des lignes.
  Une longueur GTFS n'apporte donc rien de plus que les deux coordonnées. Elle ne mesure pas un couloir.
- **Extrémités dans `stops.txt`** : accès → arrêt de référence (ArR, `location_type 0`, un par ligne et par sens pour le
  métro) 3 340 ; accès → zone d'arrêt (`monomodalStopPlace`, RER et trains) 1 396 ; ArR → accès 334 ; ZdA → accès 18.
  Aucune extrémité n'est un nœud générique (`location_type 3`) ni un quai au sens GTFS (`platform_code` vide).
  Coordonnées présentes pour 100 % des arrêts ; `level_id` vide pour 100 % ; aucun champ d'altitude.
- **Sens uniques** : les 380 cheminements à sens unique correspondent aux accès marqués sortie seule
  (`accisentry = false`, 139 accès) : aucun cheminement ne part d'un tel accès.
- **Couverture** : les **413 stations du modèle** (311 métro, 102 RER) ont au moins un cheminement : de 1 à 133,
  médiane 6 en métro et 4 en RER. Compté par deux chemins, même résultat : 413 depuis les extrémités des cheminements,
  413 depuis les nœuds d'accès ayant un cheminement. Les grands pôles en ont le plus : Châtelet, République,
  Saint-Lazare, Charles de Gaulle-Étoile, Gare de Lyon, Bastille, Nation, Gare du Nord.
- **Sans aucun cheminement** : aucune des 413. Sur les 22 identifiants à quai hors jointure, 3 n'ont rien : `haxo`
  et `porte_des_lilas_3bis` (voie des Fêtes et navette 3bis/7bis : pas de ZdA IDFM, logique pour des stations sans
  voyageurs), `gare_saint_lazare` (étiqueté M14 dans les quais du modèle : aucune ZdA métro de ce nom à moins de 450 m).
  Une seule liaison pour 8 stations : `danube`, `pre_saint_gervais`, `chardon_lagache`, `les_gresillons`,
  `saint_maur_creteil`, `les_boullereaux_champigny`, `stade_de_france_saint_denis`, `pereire_levallois`.

## 2. Ce qu'un cheminement permet de dire

- **Il relie un accès à un point de quai (métro) ou au point d'une zone d'arrêt (RER)**, jamais un quai à un quai.
  Il ne donne **aucune géométrie**, seulement deux extrémités, et pour le RER l'extrémité n'est pas un quai.
- **Les points d'arrêt ne sont pas des quais** : pour le métro, un ArR est à 29 m (médiane) du nœud de quai le plus
  proche du modèle, 54 m au 3e quartile, 135 m au maximum (459 ArR comparés). À Tolbiac, les deux ArR M7 sont à 61 et
  64 m des quais du modèle.
- **`transfers.txt`** : 2 293 temps minimaux entre arrêts de stations du modèle (1 411 entre lignes différentes, 882
  entre les deux sens d'une même ligne). 332 stations de la jointure en ont. Les extrémités sont des ArR (métro) ou
  des ZdA (RER). 37 % valent exactement `floor(1,2 × distance à vol d'oiseau / 0,942) + 120 s`, les autres ajoutent
  d'autres marges forfaitaires. C'est un temps de calcul d'itinéraire, pas une longueur de couloir.
- **Les 15 couloirs documentés, valeur contre valeur** (temps GTFS = `min_transfer_time` entre les arrêts des lignes
  citées ; distance = entre points GTFS, calculée par nous) :

| Couloir | Longueur écrite (texte) | Temps GTFS min / méd. / max (s) | Distance entre points GTFS (m, déduite) |
|---|---|---|---|
| auber_opera | équipement 77 (trottoirs) | 360 / 390 / 420 | 298 |
| auber_havre_caumartin | — | 448 / 454 / 459 | 203 |
| auber_mathurins_havre_m9 | 40 (galerie oblique) | 439 / 440 / 440 | 210 |
| auber_opera_m3 | — | 360 / 360 / 360 | 143 |
| auber_haussmann_direct | — | 420 / 420 / 420 | 304 |
| etoile_m1_m6 | — | 140 / 262 / 354 | 170 |
| etoile_rer_m1_m6 | — | 316 / 349 / 557 | 88 |
| etoile_m2_m1_m6 | — | 172 / 197 / 308 | 82 |
| nation_m9_m1_m2_m6 | 100 | 242 / 296 / 320 | 118 |
| gare_de_lyon_rer_m1 | équipement 75 | 339 / 353 / 367 | 336 |
| gare_du_nord_la_chapelle | 155 | 480 / 480 / 480 | 358 |
| montparnasse_nord_sud | 197,5 (équipement 185) | 355 / 490 / 588 | 293 |
| invalides_rer_c_metro | 185 (équipement 168) | 360 / 360 / 360 | 313 |
| chatelet_les_halles_rer_m1 | 165 (équipement 154) | 420 / 420 / 420 | 356 |
| chatelet_m1_m4_m7_m11 | équipement 131 | 330 / 389 / 520 | 225 |

  Le GTFS n'a **aucun cheminement quai-quai** pour ces 15 couloirs : seulement des temps de correspondance. Les
  distances entre points GTFS ne se comparent pas aux longueurs écrites, car les points RER sont des centres de zone
  d'arrêt. Exemple : Invalides, 313 m entre points contre 185 m de couloir écrit. **Les longueurs écrites restent la
  meilleure valeur.** Je ne propose aucune longueur déduite d'un temps.

## 3. Accès (`access`, `relations-acces`)

- **Par station** : de 1 à 13 accès IDFM, médiane 3, moyenne 3,55. Toutes les stations du modèle en ont au moins un.
  Contrôle par un second chemin (accès GTFS dont la zone de correspondance parente est celle de la station) : 413
  stations aussi, 1 470 accès ; écarts de -5 à +4 accès par station dans les pôles où la ZdC regroupe plusieurs
  stations (Saint-Lazare, Montparnasse, Châtelet).
- **Attributs** : nom de rue 100 % (`Entrée / Sortie` générique pour 252 accès sur 2 553), nom court 58 %, code 96 %,
  x/y Lambert 93 100 % (au mètre), entrée/sortie 100 % (139 sorties seules), description 44 %, presque toujours
  « Source IDFM ». Une quinzaine seulement disent escalier, escalators ou ascenseur. **Pas d'attribut structuré
  escalier/ascenseur, pas d'accessibilité** (`wheelchair_boarding = 0`, inconnu, pour les 1 467 entrées GTFS), **pas de
  niveau.** Fournisseur RATP 1 261, SNCF 207. Coordonnées identiques à celles des `StopPlaceEntrance` du GTFS (écart
  0,00 m).
- **Comparaison avec les 1 766 accès OSM du modèle** (tous au niveau 0) :
  - accès IDFM à ≤ 5 m d'un accès OSM : 360 ; ≤ 10 m : 1 036 ; **≤ 15 m : 1 293 (88 %)** ; ≤ 30 m : 1 403 ; ≤ 50 m : 1 433 ;
  - **accès IDFM sans accès OSM à 15 m : 175** (110 entre 15 et 30 m, sans doute la même trémie décalée ; 30 à 50 m : 30 ;
    au-delà de 50 m : 35). Les plus nets sont surtout des gares de surface : Villeneuve-le-Roi (4 accès à plus de 900 m :
    le modèle n'y a aucun accès OSM proche), Les Baconnets (2 à 780 m), Nanterre-Université, Créteil-Pompadour. Côté
    souterrain : Gare du Nord « r. de Maubeuge » (225 m) et « Cour des Taxis » (86 m), Gare de Lyon « pl. H. Frenay »
    (156 m), Bagneux-Lucie Aubrac (2 accès à 136-149 m, modifiés le 2026-12-04), La Motte-Picquet-Grenelle
    « bd de Grenelle » (89 m), Saint-Lazare « Galerie des Marchands » (62 m) ;
  - **accès OSM sans accès IDFM à 15 m : 339** (195 entre 15 et 30 m). OSM détaille davantage : plusieurs nœuds par
    trémie, accès d'immeubles et de galeries. Gare de Lyon 25 (41 accès OSM contre 12 accès IDFM), La Défense 21,
    Neuilly-Porte Maillot 16, Gare du Nord métro 9, Châtelet-Les Halles 8, Haussmann-Saint-Lazare 8.
  - Extraits : `access.parquet` (statut par accès IDFM) et `acces_osm_sans_idfm.parquet`.

## 4. Zones de correspondance, référentiel des arrêts, clé de jointure

- **Le fichier `referentiel-arret-tc-idf.geojson` ne contient que trois liens** (REF_ArR.zip, REF_ZdA.zip, REF_ZdC.zip),
  pas les données. Le contenu équivalent est dans `zones-d-arrets`, `zones-de-correspondance` et `stops`, qui suffisent.
- **Clés vérifiées** : `StopPlaceEntrance:N` (GTFS) = `accid` (99,6 % ; 98,6 % des accès sont dans le GTFS) ;
  `monomodalStopPlace:N` = `zdaid` (100 %) ; `stop_id` numérique de `location_type 0` = `arrid` (99,99 %) ;
  `parent_station` = `zdcid` (100 %) ; `relations-acces` : 100 % des `zdaid` et `accid` résolus.
- **Clé recommandée : `zdaid`** (zone d'arrêt métro ou RER). La ZdC regroupe parfois deux stations distinctes du
  modèle. La jointure passe par le nom, la distance et la ligne, comme `station_join` passait par Wikidata et le
  nom faute de référentiel. Chemin B (retenu) : ZdA métro/RER à ≤ 450 m qui dessert une ligne de la station
  (`arrets-lignes`), nom proche ou ≤ 120 m, une ZdA par (station, ligne), ZdA disputée → station la mieux nommée.
  Chemin A (contrôle) : `emplacement-des-gares-idf` (ZdA par ligne). Résultat : 425 ZdA pour les 413 stations
  (401 stations à une ZdA, 12 à deux : Gare de Lyon, Gare du Nord, Nation, Charles de Gaulle-Étoile, Invalides,
  Denfert-Rochereau…). A et B concordent sur 421 paires. Les 21 paires propres à A sont des stations voisines
  confondues (Porte de Choisy / Porte d'Ivry, Église d'Auteuil / Michel-Ange, Auber / Opéra) et sont rejetées.
  Les 23 paires propres à B sont des stations absentes d'`emplacement-des-gares` : M14 nord et sud, M11 est,
  Nanterre-La Folie, 3bis/7bis. Distance médiane station → ZdA : 38 m.
- **Le réel contre le substitut** (`substitut_vs_referentiel.parquet`) :
  - **noms** : aucune divergence ; **lignes manquantes au substitut** : 0 ;
  - **lignes en trop au substitut : 17 stations**. Il attribue à une station la ligne de la station voisine en
    correspondance : bir_hakeim + RER C ; champ_de_mars_tour_eiffel + M6 ; auber + M3 ; saint_lazare + RER E ;
    haussmann_saint_lazare + M3/M12/M13/M14 ; saint_michel + RER B/C ; saint_michel_notre_dame + M4 ; pereire +
    RER C ; pereire_levallois + M3 ; porte_maillot + RER C/E ; neuilly_porte_maillot + M1 ; javel + M10 ;
    javel_andre_citroen + RER C ; thiais_orly + RER C ; pont_de_rungis_aeroport_d_orly + M14 ; saint_denis_pleyel +
    RER D ; stade_de_france_saint_denis + M14. Pour 5 paires, IDFM confirme une seule ZdC : Javel, Neuilly-Porte
    Maillot, Péreire-Levallois, Saint-Michel Notre-Dame, Thiais-Orly. Pour les autres (Bir-Hakeim / Champ de Mars,
    Auber / Opéra, Saint-Lazare / Haussmann, Saint-Denis Pleyel / Stade de France), IDFM les tient pour des zones
    distinctes ;
  - **positions décalées de plus de 150 m** entre le point du substitut et la ZdA : 8 stations, Franklin D. Roosevelt
    201 m, Avenue Henri Martin 205 m, Le Bourget 202 m, Nanterre-La Folie 208 m, Porte de Charenton 179 m, Nogent-Le
    Perreux 170 m, Invalides 155 m, Le Blanc-Mesnil 150 m. Médiane 33 m, 90e centile 94 m ;
  - **ZdA métro/RER de l'emprise sans station du modèle : 47.** Ce sont surtout des gares Transilien (Asnières,
    Bécon, Clichy-Levallois, Pont Cardinet, Meudon…), les grandes gares SNCF de surface (Gare de l'Est 470519, Gare
    Saint-Lazare 58566, Gare Montparnasse 43238, Paris-Bercy), le funiculaire de Montmartre (2), Antony (473874,
    `metroStation`, sans doute Orlyval), et **11 ZdA `metroStation` 4979xx** de la ligne 15 Sud : Pont de Sèvres, Issy,
    Clamart, Arcueil-Cachan, Les Ardoines, Mairie de Vitry-sur-Seine, Le Vert de Maisons, Créteil-L'Échat,
    Saint-Maur-Créteil, Champigny Centre, Villiers-Champigny-Bry.
    Ces stations existent dans le référentiel IDFM et manquent au modèle ; je n'ai pas vérifié leur mise en service ;
  - station du substitut dans l'emprise sans station du modèle : Les Saules (RER C), déjà connue.

## 5. Accessibilité

- `etat-des-ascenseurs` : **vide** (CSV de 147 octets, en-tête seul). Les colonnes prévues (`liftid`, `liftsituation`,
  `liftdirection`, `zdcid`) auraient pu situer les ascenseurs.
- `accessibilite-en-gare` : 459 ZdA ferroviaires, un niveau chacune (non accessible 213, sur réservation 174, sur
  demande 58, en autonomie 14), 17 commentaires par ligne. 122 stations du modèle concernées, aucune du métro seul.
  Aucun équipement localisé.
- GTFS : `wheelchair_boarding` sur les ArR métro du modèle : 2 (non) 747, 1 (oui) 53, 0 8 ; ZdA RER : 1 (oui) 92,
  0 16 ; entrées : 0 (inconnu) partout.
- La notice « Équipements d'accessibilité en gare » est un jeu SNCF (Gares & Connexions, ODbL), traité par le groupe
  sncf.
- **Conclusion** : rien dans ces jeux IDFM ne permet de placer une liaison verticale (escalier, escalator, ascenseur)
  ni son niveau. Les 256 ascenseurs, 1 477 escaliers et 760 escaliers mécaniques du modèle restent ceux d'OSM.

## 6. Recommandation

Par ordre d'intérêt :

1. **Clé `zdaid` dans le modèle** (table `jointure_zda.parquet`, 425 paires, méthode notée), étiquette « donnée
   ouverte de l'exploitant, déclarée ; jointure déduite par nous (nom, distance, ligne) ». Elle rend tout le
   reste joignable et remplace le substitut pour les lignes desservies. À corriger dans le substitut : les 17 lignes de
   correspondance attribuées à la mauvaise station.
2. **Accès IDFM** (`access.parquet`), étiquette « déclarée » (position et nom donnés par l'exploitant). Usage :
   (a) confirmer les accès OSM appariés à 15 m (1 293 accès, ajouter `source_id` IDFM comme seconde source) ;
   (b) proposer comme accès candidats les 65 accès IDFM à plus de 30 m de tout accès OSM, après contrôle station par
   station (plusieurs sont des gares de surface hors sujet, ou des accès récents) ; (c) donner un nom de rue aux
   accès OSM sans nom. Les 110 écarts de 15 à 30 m sont à traiter comme le même accès : garder la position OSM, plus
   fine. La position d'un accès IDFM n'est pas un relevé de trémie.
3. **Sens d'usage** : les 139 accès sortie seule (`accisentry = false`) et les 380 cheminements à sens unique peuvent
   annoter les accès du graphe piéton (déclaré).
4. **Temps de correspondance** (`connections.parquet`) : à garder comme attribut informatif seulement
   (« temps forfaitaire de calcul d'itinéraire, déclaré »). Ne pas en tirer de longueur.

**Ne vaut pas la peine** : les longueurs et temps de `pathways.txt` (fonctions de la distance à vol d'oiseau : les
utiliser reviendrait à déduire de nos propres coordonnées), les points ArR comme position de quai (29 m d'écart
médian ; les quais du modèle sont meilleurs), `transfers.txt` comme longueur, `accessibilite-en-gare`,
`etat-des-ascenseurs` (vide), `schema_gares-gf` (coordonnées de schéma), les tracés, les écarts OSM (arrêts de bus),
`arrets-transporteur`, `relations`, `referentiel-arret-tc-idf` (liens seulement).

**Reste « supposé » même avec ces données** : le tracé de tous les couloirs, entre accès et quai comme entre quais ;
le nombre, la position et le type des escaliers, escaliers mécaniques et ascenseurs ; les niveaux et altitudes des
salles, couloirs et accès sous la surface ; l'emplacement des salles d'échanges ; les longueurs des correspondances
(hors les 15 textes documentés). Le GTFS IDFM ne décrit pas l'intérieur des stations : il donne des points d'entrée
et des temps forfaitaires.

## Contrôles faits

- **Deux chemins** : stations couvertes comptées depuis les cheminements (413) et depuis les nœuds d'accès ayant un
  cheminement (413) ; accès par station depuis `relations-acces` et depuis la ZdC parente du GTFS (413 stations dans
  les deux cas, écarts locaux expliqués par les ZdC multi-stations) ; jointure station → ZdA par deux méthodes
  (421 paires communes, écarts examinés un à un ci-dessus).
- **Trois stations à la main** :
  - *Tolbiac (simple, M7)* : 7 accès IDFM, 7 accès OSM, tous appariés de 2,3 à 10 m. 14 cheminements, chacun d'un
    accès vers un des deux ArR M7 (un par sens), longueurs 17,8 à 90,9 m, soit 1,2 fois la distance à vol d'oiseau.
    « av. d'Italie » est en sortie seule : seulement deux cheminements ArR → accès, `is_bidirectional = 0`.
  - *Gare de Lyon (grand pôle)* : 12 accès IDFM, 41 accès OSM ; 10 appariés à 15 m ; « r. Van Gogh » à 16 m ;
    « pl. H. Frenay » à 156 m de tout accès OSM. 59 cheminements vers 4 ArR (2 M1, 2 M14) et 1 ZdA RER
    (470195 : RER A, RER D, R, TER), tous de type couloir, jusqu'à 374 m calculés. Aucun quai-quai, aucun niveau.
    Les ArR M1 sont à 1 et 10 m des quais du modèle, les ArR M14 à 21 m.
  - *Haxo (sans cheminement)* : aucune ZdA IDFM à moins de 450 m qui desserve 3bis/7bis, donc aucun accès et aucun
    cheminement. Attendu pour une station sans voyageurs. Parmi les stations de la jointure, le minimum est Danube
    (M7b) : 1 accès IDFM (« pl. Rhin-et-Danube », à 9,3 m de l'accès OSM), 1 cheminement de 14,4 m.
- **Aucun chemin absolu** dans les fichiers écrits (recherche faite sur tout `data/interim/contributions/idfm/`, le JSONL et
  ce rapport).

## Doutes, choix, non vérifié

- **Liste des stations du modèle** : les 413 `station_id` de `station_join.parquet`. Les 22 identifiants à quai
  hors jointure (sous-stations OSM) sont joints aussi mais comptés à part. Les accès OSM portant une étiquette de
  sous-station sont rattachés par préfixe (328) ou par proximité ≤ 400 m (25).
- **Châtelet** : pour les couloirs documentés sur `chatelet_les_halles`, j'ai pris aussi la station métro `chatelet`
  de la jointure (le pilote les réunit).
- **Seuils** : 450 m, similarité de nom 0,6, 120 m et 15 m sont des choix (15 m imposé par la mission). Les comptes à
  5, 10, 30 et 50 m sont donnés pour juger.
- **Non vérifié** : la date de mise en service des ZdA de la ligne 15 Sud ; la réalité sur le terrain des accès
  IDFM sans équivalent OSM ; `object_codes_extension.txt` (116 Mo, non extrait : codes de correspondance entre
  systèmes, inutiles ici) ; `stop_times`, `trips`, `shapes` (non lus) ; la formule exacte des 63 % de temps de
  correspondance qui ne suivent pas « +120 s ».
- **Fichiers** : `etat-des-ascenseurs.csv` est vide. `referentiel-arret-tc-idf.geojson` ne contient que des liens.
  Aucun texte des fichiers déposés ne s'adresse à l'agent.
- **Poids** : `data/interim/contributions/idfm/gtfs_brut/` (11 Mo de texte extrait du zip) n'est pas couvert par
  `.gitignore` ; à exclure du dépôt si besoin. Je n'ai pas modifié `.gitignore`.
