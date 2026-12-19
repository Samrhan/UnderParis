# Quais types supposés (D-029) et code de sortie des contrôles

Lot du Modélisateur, 2026-12-14. Code et tests seulement. Les sorties du dépôt n'ont pas été régénérées :
`pipeline.export.network` a tourné vers un dossier temporaire hors dépôt, `canonical` n'a pas tourné.

## 1. Rattachements corrigés (avant les quais supposés, D-029.4)

Trois règles générales s'ajoutent à `attachment_final` (`pipeline/export/network.py`). Les tests sont dans
`tests/test_platforms_attachment.py`. Chaque changement est listé avec son motif dans `CHANGES`.

| Règle | Condition | Cas |
|---|---|---|
| 0 « geometrie » | Aucune voie à 40 m du point du quai ; une voie de sa ligne à 40 m de sa géométrie ; pas de `level` ≥ 0 | Boissy-Saint-Léger RER A, 2 quais larges (jusqu'ici non dessinés) |
| 6 « hors_station » | Ligne tirée de la seule proximité ; voie hors de toute station ; aucune station de cette ligne à 40 m ; station d'une autre ligne à 40 m | Concorde : 2 quais de la zone « Concorde (8) », étiquetés M1, passent en M8 (26,39 → 17,88 m). République : 1 quai de la zone « (8, 9) », étiqueté M3, passe en M9 (layer -2 concordant) |
| 5 « etiquette » | Ligne tirée de la seule proximité ; quai posé sur la voie d'une autre ligne, en station ; aucune station de la ligne étiquetée à 40 m | Stade de France : 2 quais RER D (« 1;M », « 2;M ») étiquetés M14 ; altitude inchangée |

Les grands quais de surface des gares (Saint-Lazare, Gare de Lyon, Gare de l'Est) restent écartés : la règle 0 exclut
`level` ≥ 0.

Cas laissés tels quels, parce que corrects : Miromesnil (quai M9), Stalingrad M5 (quais M2), Havre-Caumartin et
Pereire (RER), Maison Blanche, Concorde M1, Denfert, Palais-Royal, Hôtel de Ville, Strasbourg-Saint-Denis, Barbès,
Gare de Lyon M14, Val de Fontenay, Chaussée d'Antin, Pyramides (M7 au-dessus de la M14), Reuilly, Rosny, Thiais,
Porte de Clichy M13 (les quais « 14 » sont M14).

Les « quais de la ligne rattachés ailleurs » de Michel-Ange-Molitor, Michel-Ange-Auteuil, Sèvres-Babylone et
Créteil-Préfecture portent un identifiant de station variant (`_10`, `_9`…). La règle D-029 les reconnaît par la
géométrie (quai OSM de la ligne à moins de 60 m des nœuds de la station) : pas de doublon.

## 2. Quais supposés

Code : `platform_type`, `assumed_platforms`, `WRITTEN_LAYOUTS` dans `pipeline/export/network.py`, appelés dans
`build` après les quais OSM.

### Dimensions types (data/interim/estimator/gauges.yaml)

| Ligne | Longueur | Gabarit | Hauteur au-dessus du rail | Largeur |
|---|---|---|---|---|
| M1, M4 | 90 m | `metro_quai_longueur_m1`, `_m4` (source) | 0,85 m `metro_quai_hauteur_au_dessus_rail` (source) | 4 m `metro_quai_largeur` |
| M2, M3, M3bis, M5, M6, M7, M7bis, M8, M9, M10, M11, M12, M13 | 75 m | `metro_quai_longueur_<ligne>` (source ou approximatif selon la ligne) | 0,85 m | 4 m |
| M14 | 120 m | `metro_quai_longueur_m14` (source) | 0,85 m | 6 m `metro_station_l14_largeur_quai` (approximatif) |
| RER A, B | 225 m | `rer_quai_longueur` | 1,10 m `rer_quai_hauteur_a_b` | 8 m `rer_quai_largeur` (approximatif) |
| autres RER | 225 m | `rer_quai_longueur` | 0,92 m `rer_quai_hauteur_sncf` | 8 m |

Position en plan, métro : axe de la voie → nez de quai = (5,33 − 2,90) / 2 = 1,215 m (`metro_station_entre_nez_de_quais`,
`metro_entraxe_voies`). RER : demi-gabarit 1,60 m (`rer_gabarit_normal_largeur`). L'entraxe RER n'est pas sourcé : il est
pris égal à 3,2 m plus le jeu du métro (0,5 m). Aucune station RER n'en a besoin aujourd'hui.

### Disposition

| Cas | Disposition | Nombre de quais |
|---|---|---|
| Une seule way OSM sans sens unique (axe de deux voies) | deux quais latéraux de part et d'autre de l'axe | 212 |
| Deux voies dessinées | un quai à l'extérieur de chacune | 182 |
| Une voie à sens unique seule | un quai, côté supposé (droite du sens de circulation) | 3 |
| Une voie de service longe la voie | un quai, du côté opposé | 2 |
| Liège M13 (`v4_m13_f007` : quais décalés en plan) | deux quais décalés d'une longueur de quai (décalage non écrit, supposé) | 2 |

Chaque quai supposé est un polygone horizontal centré sur la station. Il a `type` quai, `assumed` vrai, `method`
heuristique et `source_id` `rule:quai_type_suppose` (même forme que `rule:communication_supposee`, republiable).
Son altitude est le rail du modèle (nœud de la station le plus proche) plus la hauteur type. Son sigma est
`hypot(sigma du rail, 0,15)`, comme les quais OSM. Le nom est « quai supposé (quai type, position et disposition
supposées) ». La règle d'altitude commence par cette étiquette, cite les gabarits et la méthode du rail.

Aucun quai supposé :
- là où un quai OSM de la ligne est à moins de 60 m de la station ;
- sur un quai OSM, ni sous une voie d'une autre ligne, à moins de 3 m d'altitude ;
- en station aérienne ou de surface (D-029.5).

### Volumes attendus (export en dossier temporaire, modèle actuel)

401 quais supposés pour 204 stations × lignes, sur 187 stations.

| Ligne | Quais | Stations |
|---|---|---|
| M7 | 48 | 24 |
| M8 | 46 | 23 |
| M9 | 36 | 18 |
| M2 | 32 | 16 |
| M12 | 32 | 16 |
| M13 | 31 | 16 |
| M4 | 28 | 14 |
| M3 | 27 | 14 |
| M5 | 25 | 13 |
| M11 | 25 | 13 |
| M14 | 24 | 12 |
| M10 | 18 | 10 |
| M6 | 14 | 7 |
| M7bis | 7 | 4 |
| M1 | 4 | 2 |
| M3bis | 4 | 2 |

Exclusions motivées (station × ligne souterraine restée sans quai) :
- La Motte-Picquet M8 : quais superposés écrits (`v4_f021`), non représentables sur une seule voie dessinée.
- La Fourche M13, Louis Blanc M7 et Nanterre-Préfecture RER A : plus de deux voies dans la station (bifurcation ou
  niveaux superposés), la disposition type ne s'applique pas.
- Miromesnil M13 : les deux quais supposés tombent sur le quai M9 au même niveau. Le modèle met la M13 0,96 m sous la
  M9, le texte (ec_012) dit 5,96 m. À revoir après le recalcul des altitudes.
- Marcadet-Poissonniers M4 : la voie M12 traverse la station M4 à 5 cm du rail dans le modèle.

Quais isolés retirés : La Motte-Picquet M10 n° 0 (traversé par la voie M8) et Louis Blanc M7bis n° 0 (voie M7).

## 3. Contrôles

- `pipeline.checks` sur l'export temporaire : `slopes`, `horizontal_platforms`, `dimensions` et `nothing_above_terrain`
  donnent 0. Toutes les altitudes des quais supposés ont une méthode du schéma, un sigma positif et une règle.
- Aucun contrôle « quai au niveau de ses voies » n'existe dans `pipeline/checks`. Le test
  `test_real_labels_altitude_and_duplicates` vérifie l'équivalent : écart à la hauteur type de ± 0,25 m par rapport
  au nœud de station le plus proche.
- `python -m pipeline.checks` rend désormais 1 dès qu'il y a une violation (fonction `main`). Le test d'acceptation
  `tests/acceptance/test_v0.py` appelle `run_all()`, pas la commande ; rien dans le dépôt ne dépend du code 0. La
  commande `checks && tuiles` citée par `pipeline/export/report.py` s'arrêtera désormais sur une violation, comme voulu.

## 4. Carte

`pipeline/export/tiles.py` passe déjà `sup` et `display_name`. Dans la vue 3D, l'objet est pâle (alpha 0,6). L'infobulle montre
« quai supposé (quai type, position et disposition supposées) » en sous-titre, puis « tracé supposé · altitude estimée
(valeur type), pas une mesure ». Aucune clé à ajouter.

Reste hors de ce lot : le schéma de pôle (`viewer/src/schema.ts`) dessine les quais sans distinguer `sup`. Il faut une
classe pâle et « supposé » dans le titre, comme pour les voies supposées.

## 5. Doutes et choix

- Une way sans sens unique est traitée comme l'axe d'une station à deux voies. C'est le cas courant du métro dans OSM
  (voie unique rare hors boucles), mais ce n'est pas écrit.
- Le côté du quai unique d'une voie à sens unique est supposé.
- Le décalage de Liège vient d'un fait non republiable (`v4_m13_f007`) : le texte est cité comme fait, aucun tracé
  n'est copié.
- D-029.3 (un espace placé par rapport à un quai supposé doit le dire) relève de `pipeline/export/hub_interiors.py`,
  hors de mon périmètre. Ce module lit les quais du modèle canonique sans filtrer `assumed`.
