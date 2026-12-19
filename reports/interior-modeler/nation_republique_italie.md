# Modeleur d'intérieurs : Nation, République, Place d'Italie (2026-12-14)

Méthode : tests écrits avant le code et vus en échec, puis tables (`data/interim/hubs/*.yaml`) et code
(`pipeline/export/hub_interiors.py`). Aucun test existant modifié. Rien vu à l'écran.

## Nation

- Avant : 19 objets (14 couloirs, 4 escaliers, 1 ascenseur), qualité « fragments », 6 supposés.
- Après : 31 objets (20 couloirs, 8 escaliers, 2 salles, 1 ascenseur), « fragments », 18 supposés
  (16 ajoutés d'après des textes, 2 génériques), 631 m dont 348 m supposés, 10 composantes.
- Salles ajoutées : salle d'entrée RER (level -3) et salle de sortie RER (level -4), 43 x 36 m écrits
  (nat_eq_002, nat_eq_003, nat_eq_010). Position et niveau supposés (échelle des niveaux du pôle).
- Liaisons tracées : 4 salle - quai RER A, entrée -> M9, sortie -> M9.
- Refusées par les gardes : nation_m9_m1_m2_m6, nat_entree_metro_m1_m2_m6, nat_sortie_metro_m1_m2_m6
  (couperaient à niveau la voie M2 osm:way:366385024:1, de -0,7 à +0,8 m).
- Annotation : ascenseur Bel-Air (osm:node:2535336387, nat_eq_048).
- Désaccords gardés : salle carrée contre 36 x 43 m ; postes 26/25 et 36/37.
- Non résolu : deux quais M2 du modèle (44,71 et 41,75) ; lequel est central n'est pas écrit.
  Escaliers du quai central M2 non placés.

## République

- Avant : 106 objets, « complet », 5 supposés. Après : 114 objets (51 couloirs, 38 salles, 22 escaliers,
  3 escaliers mécaniques), « complet », 13 supposés (8 ajoutés d'après des textes), 1703 m dont 138 m supposés.
- Salle de correspondance de 1968 : plancher 24,30 = quai M5 osm:way:313420199 (29,42) - 5,12 m écrit.
- Escalier mécanique vers le quai L5 Pantin : 5,12 m écrits (rep_eq_033, rep_eq_034), tracé à 5,12 m.
- Escalier mécanique vers le quai L9 Pont de Sèvres : 4,16 m écrits (rep_eq_032), tracé à 4,16 m
  (plus une volée fixe supposée de 0,82 m).
- Couloir L11 de 80 m écrit : mécanisme de longueur imposée ajouté, mais tracé refusé par les gardes
  (voie M11 osm:way:756780027:3, raccordement M3/M5 osm:way:313420330:0, M11 osm:way:1449404789:0).
- Escalier L11 de 1935 (7,68 m, rep_eq_014) : cité, non tracé (emplacement non écrit).
- Écart rapporté, non corrigé : relation OSM 6705357, dénivelée quai M5 - plancher 7,22 m au modèle contre
  5,12 m écrits (+2,10 m).
- Écart rapporté : le modèle met les quais M8/M9 au-dessus ou au niveau de M5 ; les textes écrivent L5
  au-dessus. Origine : altitudes des voies (pipeline/inference, hors périmètre).
- Ajustement de test signalé : dans `tests/test_documented_republique.py` (fichier créé ici), le test
  « couloir L11 à la longueur écrite » est devenu « tracé à 80 m ou refusé par les gardes », plus un test
  unitaire du mécanisme, avant que je déclare le pôle fini.

## Place d'Italie (D-026, complément du 2026-12-14)

- Avant : pas d'intérieur exporté (2 objets OSM souterrains). Après : 14 objets (6 couloirs, 5 escaliers,
  2 salles, 1 escalier mécanique d'OSM), qualité « reconstitué d'après des textes, positions supposées »,
  12 supposés (10 ajoutés d'après des textes, 2 génériques), 175 m dont 159 m supposés, 4 composantes.
- Règle `reconstitution_texts` : une salle à niveau écrit (NGF, ou relatif à un quai) et une liaison
  écrite existante vers un quai. Une salle seule ne suffit pas.
- Salle des billets SA 220 : +56,77 NGF (pit_eq_001). Couloir CR 218 : +47,85 NGF (pit_eq_002).
  Méthode `elevation_document` (« cote lue sur un document »), le fait en ancrage. Position et emprise supposées.
- Liaisons tracées : CR 218 -> quai M6 direction Étoile et -> quai M6 direction Nation ; SA 220 -> accès 1
  Blanqui. Les escaliers mécaniques de 5 m (pit_eq_009 à 012) sont un projet 2021-2023 : tracés comme
  volées fixes supposées, pas comme escaliers mécaniques existants.
- Contrôle rapporté, non corrigé : 47,85 + 5 = 52,85 NGF contre quai M6 du modèle 54,48 (+1,63 m au tracé).
- Refusée par les gardes : SA 220 -> CR 218 (escalier mécanique de 8,92 m) ; couperait à niveau des voies
  M5 et M7 (de -0,7 à +3,5 m). Pas forcée.
- Annotation : escalier de sortie OSM osm:way:1327071343 ; 3,43 m écrits contre 3,89 m au modèle (+0,46 m).
- Désaccords gardés : 9 m (légende) contre 8,92 m ; 4 m contre 3,43 m ; mise en service 2023 contre 2024.
- Non tracé : liaison CR 218 - quais M7 (niveau et tracé non écrits) ; salle de 1906 (existence actuelle
  inconnue ; ses dimensions servent seulement d'ordre de grandeur supposé pour SA 220).
- Écart vu, hors périmètre : quai M5 du modèle à 48,31 sous ses voies à 53,26.
- `build` : l'assertion qui interdisait `elevation_document` est remplacée par « cote_document seulement
  avec un ancrage et un objet documenté ». `pipeline.checks` acceptait déjà la valeur (règle
  `cote_document_sans_ancrage`) ; aucun contrôle ni test d'acceptation ne lit `quality`.

## Fiche de pôle : « Source des tracés »

- La fiche sépare désormais « objets ajoutés d'après des textes (position et tracé supposés) » et
  « objets d'OpenStreetMap annotés par des textes ». Champ nouveau `texts_annotations`.
- Montparnasse et La Défense : `texts` vide, textes cités seulement comme annotations.

## Fichiers

- Modifiés : `pipeline/export/hub_interiors.py`, `pipeline/export/tiles.py` (une clé exportée),
  `viewer/src/panel.ts` (qualité nouvelle, ligne « Source des tracés »), `viewer/src/data.ts`
  (constante de qualité, repère, champ), `data/interim/hubs/documented_halls.yaml`,
  `documented_connections.yaml`, `documented_annotations.yaml`.
- Créés : `tests/test_documented_nation.py`, `tests/test_documented_republique.py`,
  `tests/test_place_d_italie_documented.py`, `tests/test_card_source_of_traces.py`.
- Régénérés : `data/interim/parts/*_hubs.parquet`, `data/interim/hubs/hubs.json`,
  `reports/hub_interiors.md`, `data/canonical/` (via `pipeline.export.canonical`).

## Résultats finaux

- `uv run python -m pipeline.export.hub_interiors` : « 194 pôles exportés, 203 sans intérieur ».
- `uv run python -m pipeline.checks` : « 0 violations ».
- `uv run pytest tests -q` : « 271 passed, 16 warnings ». Un passage intermédiaire a donné un échec
  passager dans `tests/test_saint_michel_anchors.py` (fichiers du Modélisateur modifiés au même moment) ;
  il passe seul puis dans la suite entière.
- Non vérifié : rien vu à l'écran (ni carte ni fiche) ; `npx tsc --noEmit` passe ; citations non relues.
