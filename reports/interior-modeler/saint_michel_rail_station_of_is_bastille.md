# Modeleur d'intérieurs : Saint-Michel - Notre-Dame, Gare de l'Est, Bastille, puis Gare d'Austerlitz (2026-12-14)

Méthode : tests écrits avant le code et vus en échec, puis tables (`data/interim/hubs/*.yaml`) et code
(`pipeline/export/hub_interiors.py`). Aucun test existant modifié. Aucun accès réseau, aucun commit.
**Rien n'a été vu à l'écran.**

## Mécanismes ajoutés

1. **Contrôle NGF** (`checks_ngf` dans `documented_annotations.yaml`, fonction `check_ngf`). Il compare
   l'altitude du modèle à une cote écrite. L'objet comparé peut être un plancher OSM, le haut d'une volée, un quai précis
   (`platform_id`) ou le sol de référence de l'échelle (`ground`). L'écart vaut modèle - écrit. Il est rapporté, jamais corrigé.
   Il apparaît dans `poles.json` et dans une colonne du rapport des pôles.
2. **Level calé sur une dénivelée écrite** (nouvelle table `data/interim/hubs/written_floor_levels.yaml`, fonctions
   `written_points`, `written_floor_level_admissible`). Un level OSM reçoit un point fixe « quai du modèle + dz écrit ». La méthode
   est `floor_level_converted`, avec une règle affichée « écart écrit ajouté au quai du modèle ».
   - Jamais sur un level déjà tenu par un quai du modèle.
   - Un point non monotone est écarté par l'échelle, et c'est dit.
   - La couverture type (plancher 3 m sous le relief) n'abaisse pas un level calé : l'écart est signalé.
   - Seul le pôle nommé change. Une seule entrée : Gare de l'Est.
3. **Phrase des altitudes de la fiche** (demande du coordinateur, voir la fin).

## 1. Saint-Michel - Notre-Dame

- Objets : 181 avant, 181 après. Rien d'ajouté. 9 annotations, 17 objets OSM annotés. Qualité « complet » (inchangée).
- Annotations, toutes à rapprochement supposé sauf l'ascenseur :
  - salle des échanges B-C (relation 13760536) ;
  - gaines quais B -> salle (6 volées) ;
  - palier de l'accès sud (602251056, 787482187) ;
  - couloir sous la rue de la Harpe (1488525718, 1028124968) ;
  - salle Cluny (1028124969) et salle Petit Pont (421837399) ;
  - accès nord (1182269307, 1028125006) ;
  - salle des billets M4 (597725691) ;
  - ascenseur Xavier-Privas (1028124976, nœud 1079716564), rapprochement écrit en mots.
- Statut des cotes : la figure n'écrit pas « NGF ». Le Documentaliste les tient pour NGF par recoupement écrit (étiage
  26,50 NGF dans le texte, (26.50) sur la figure). C'est dit dans chaque entrée (`text_ngf`).

Écarts entre modèle et textes (modèle - écrit, en m) :

| objet | écrit | modèle | écart | faits |
|---|---|---|---|---|
| salle des échanges (plancher) | 21,50 | 23,74 | +2,24 | smn_eq_046 |
| quais RER B | 8,90 | 8,99 | +0,09 | smn_eq_047 |
| quai C du modèle (« Quai B » OSM, sud) | 28,25 | 28,65 | +0,40 | smn_eq_052 |
| surface OSM « Quai A » (nord) | 28,25 | 26,89 | -1,36 | smn_eq_052 |
| sol de référence de l'échelle | 35,15 | 32,69 | -2,46 | smn_eq_044 |
| palier de l'accès sud | 20,50 | 23,74 | +3,24 | smn_eq_048 |
| couloir rue de la Harpe | 29,70 | 27,74 | -1,96 | smn_eq_056 |
| salle Cluny | 31,70 | 27,74 | -3,96 | smn_eq_041 |
| salle Petit Pont | 32,70 | 28,90 | -3,80 | smn_eq_054 |
| couloir nord (confiance basse) | 13,40 | 18,82 | +5,42 | smn_eq_051 |
| dénivelée quais B -> salle | 12,50 | 14,75 | +2,25 | smn_eq_015, 068 |
| salle -> quai C Orsay | 6,70 | 4,92 | -1,78 | smn_eq_018, 069 |
| salle -> « Quai A » (Austerlitz) | 6,60 | 3,15 | -3,45 | smn_eq_021 |
| quai B -> palier sud | 11,30 | 14,75 | +3,45 | smn_eq_032 |
| palier sud -> couloir Harpe | 9,00 | 4,00 | -5,00 | smn_eq_031 |
| salle Petit Pont -> quai C | 4,45 | 0,25 | -4,20 | smn_eq_054, 052 |
| quai B -> couloir nord | 4,80 | 9,83 | +5,03 | smn_eq_026 |
| couloir nord -> couloir L-2 | 11,40 | 9,83 | -1,57 | smn_eq_024 |
| quais M4 -> salle M4 | 12,00 | 9,98 | -2,02 | smn_eq_086 |

Longueurs (objet / écrit) :
- salle des échanges 28 / 22 m (+27 %) ;
- palier sud 22,6 / 22 m ;
- couloir Harpe 129 m (surface) et 155 m (cheminement) / 100 m environ (+29 %, +55 %) ;
- salle Cluny 22 / 18,8 m ; salle Petit Pont 19 / 10,5 m ;
- couloir nord 58 / 50 m.

Choix consigné : l'ordre des gaines de l'accès sud n'est pas écrit. Avec quai B (8.90) et couloir de la Harpe (29.70),
seule la gaine de 11,30 m en bas s'accorde avec le palier (20.50). C'est dit « supposé ».

**Calage des niveaux : proposé, non fait.** Le mécanisme n'existait pas au moment de traiter ce pôle (points fixes =
sol IGN et quais). La consigne était alors de le décrire. Les cotes contredisent l'échelle de la station
saint_michel_notre_dame sur quatre niveaux : sol (-2,46 m), level -1 (salle Petit Pont, -3,80), level -3 (+2,24), level -4
(+5,42, cote de confiance basse). Les levels -2 et -6 sont déjà tenus par les quais du modèle, à 0,40 et 0,09 m des cotes.

Ce qu'il faudrait. Le mécanisme `written_floor_levels.yaml`, créé ensuite pour Gare de l'Est, le permet sans code nouveau,
en relatif aux quais :
- level -3 = quai RER B + 12,50 m (smn_eq_015, smn_eq_068), soit 21,49 m (contre (21.50) écrit) ;
- level -1 (station saint_michel_notre_dame) = quai RER C du modèle + 4,45 m (smn_eq_054 - smn_eq_052, même figure).

Ce n'est pas fait, pour respecter la consigne de ce pôle. Points à trancher avant :
- le level -1 OSM porte aussi des objets qui ne sont pas la salle Petit Pont ;
- la cote du couloir nord est incohérente ((13.40) contre (28.00)) : ne pas caler le level -4 ;
- le sol de référence (10e centile du relief IGN, tiré vers le bas par les berges) n'a pas de mécanisme de calage. Il
  faudrait un champ `written_ground` par station.

Autres constats :
- Les deux quais RER C sont à 1,76 m l'un de l'autre au modèle. La surface « Quai A » est un plancher abaissé sous le
  relief de la berge. Le texte les met au même niveau.
- L'ascenseur Xavier-Privas s'arrête au level -3 dans OSM. Le texte de 1988 le fait descendre au quai B. Désaccord gardé.
- Désaccords gardés : 6,60 / 6,70 m ; 9 / 11,30 contre 9,10 / 11,40 m ; 13 m environ contre 13,65 m ; 18,80 x 8,50 m
  contre 21.00 / 17.00 ; (13.40) contre (28.00) ; 21 m écrits contre 26,3 m au nord ; 1 ou 2 escaliers mécaniques par
  gaine.
- Altitudes des voies non touchées (travail du Modélisateur).

## 2. Gare de l'Est

- Objets : 189 avant, 189 après. Rien d'ajouté. Qualité « complet ».
- **Calage appliqué.** Level -1 = quai M7 du modèle (38,59) + 4,25 m = 42,84 m. Avant, ce level était à 40,22 et 40,44 m.
  - Écrit : le couloir de sortie est « au niveau du quai M7 direction Ivry » (gde_eq_018). Deux escaliers mécaniques de
    4,25 m en montent à la salle des pas perdus (gde_eq_021).
  - Supposé : le rapprochement entre le level -1 OSM et la salle des pas perdus.
  - Recoupement par la ligne 4 : quai M4 + 6 + 4,25 donne 42,91 m (+0,07 m).
- Annotations : salle des pas perdus (relations 6037970 à 6037972) ; volées M4 -> niveau M5/M7 (453109326, 453109363) ;
  galerie SNCF (453109411, 453109367 ; rapprochement faible).

Contrôles (écrit / modèle / écart, en m) :

| liaison | écrit | modèle | écart |
|---|---|---|---|
| quai M7 -> pas perdus (gde_eq_018, 021) | 4,25 | 4,25 | 0,00 (calé) |
| quai M4 -> pas perdus (6 + 4,25, somme de deux valeurs écrites) | 10,25 | 10,18 | -0,07 |
| pas perdus -> quais de banlieue (gde_eq_017) | 3,70 | 2,96 | -0,74 |
| quai M4 -> quais M5/M7 (gde_eq_019, Génie civil 1906) | 6,00 | 5,93 | -0,07 |
| idem, côté Orléans (gde_eq_020) | 5,65 | 5,93 | +0,28 |
| quai M7 -> galerie SNCF (gde_eq_015) | 4,50 | 4,25 | -0,25 |

- Effets signalés par le calage :
  - le plancher est au-dessus de la couverture type sur quatre groupes. Le relief le plus bas, au bord sud, est à
    43,3-43,9 m ;
  - 16 salles ont une hauteur ramenée à 2,5 m ;
  - le contrôle interne « plafond au-dessus du relief » compte 1.
  - Ce sont des contrôles du rapport des pôles, pas des violations de `pipeline.checks`.
- Désaccords gardés : 4,50 contre 4,55 m ; 1970 contre 29 janvier 1972 ; salle des billets 1,60 m sous les pas perdus
  contre 1 en valeurs rondes ; 6 contre 5,65 m ; 17 marches écrites contre 10 dans OSM.
- Non ajouté :
  - escaliers mécaniques de 1975 (6 et 5,65 m) : lequel des deux quais M4 (même nom OSM) va vers Clignancourt n'est pas
    dit, le couloir de sortie n'est pas identifiable dans OSM, et l'existence actuelle des appareils n'est pas écrite ;
  - salle des billets RATP 18 x 25 m : elle est peut-être déjà dans le level -1 OSM. Doublon possible, non tranché ;
  - galerie nord vers Château-Landon : hors emprise du pôle.
- Niveaux ronds (31) (37) (40) (41) (45) : différences seules, en recoupement.

## 3. Bastille

- Objets : 19 avant (4 supposés génériques), 22 après (7 supposés, tous documentés). Qualité : « accès et liaisons
  seulement » avant, « fragments » après. 5 composantes.
- **Règle « reconstitué d'après des textes » : ne s'applique pas.** Aucun espace n'a de niveau écrit par rapport à un
  quai, ni de cote NGF. Le carrefour « 3 à 3,65 m sous le trottoir » est une déduction du Documentaliste. Le pôle est déjà
  exporté (15 objets OSM souterrains), mais sans salle : OSM n'en décrit aucune.
- Tracés (tracé, palier et escaliers supposés). Les deux liaisons génériques disparaissent :
  - `bas_couloir_1_8`, côté est (bas_eq_052) : 248 m en plan, 11,2 m de dénivelée ;
  - `bas_couloir_1_5`, extrémité sud de M5 (bas_eq_054) : 126 m ;
  - `bas_couloir_5_8`, nord de la colonne (bas_eq_055) : 81 m, `distinct` (couloir écrit à part).
  - Le côté écrit (sud, nord) de M5 n'a pas pu s'appliquer : M5 n'a pas de quai dans le modèle (note au rapport).
  - Le passage au-dessus du canal n'est pas imposé (le canal n'est pas un objet du modèle).
- **Way 859801251 vérifiée.** Elle porte railway=platform, public_transport=platform, ref 2, bridge=yes, level -1 (lot
  19 de l'extraction OSM). C'est le quai n° 2 de la ligne 1, pas une salle. Ce que j'en fais :
  - je l'annote (`bas_quai_m1_2`) et je signale que son altitude (26,95 m) est fausse : le quai 1 est à 34,19 m ;
  - je ne la supprime ni ne la retype pas. La correction générique toucherait 16 objets de 10 pôles : proposée, non
    faite.
- Escalier mécanique OSM 805587630 : il est au droit de l'accès 7 Place de la Bastille, pas de l'accès 5 Bourdon. Il
  n'est pas rapproché de l'appareil de 6,65 m de 1973.
- Non tracés :
  - escalier de 6,65 m et salle de 1962 : existence actuelle non écrite, aucun objet OSM près de l'accès 5 ;
  - escalier compact de 1974 : rue Saint-Antoine ou Faubourg Saint-Antoine, non tranché ;
  - escalier public vers le port de l'Arsenal : pas un accès du métro, non tracé (garde dans le test).

## 4. Gare d'Austerlitz (ajout du coordinateur)

- Objets : 67 avant, 72 après. Qualité « complet ». 9 supposés.
- **Ajout : salle de distribution de la ligne 10.** OSM ne la décrit pas : ses salles souterraines sont celles du RER C.
  - Plancher = quai M10 du modèle (25,23) + 6,85 m = 32,08 m. C'est l'écart de deux cotes d'un même croquis de 1977 :
    (28.55) - (21.70) (aus_eq_020).
  - Position (le long des quais M10, au droit de l'accès 1 Boulevard de l'Hôpital) et emprise (20 x 10 m type) : supposées.
- Liaisons tracées :
  - salle -> quai M10 : volée de 6,85 m écrits ;
  - salle -> accès 1 : 6,3 m au tracé, contre 5,72 à 5,92 m écrits. Écart rapporté.
- Annotation : salle d'échanges du RER C (relations 6113098, 10103138), au niveau - 2 sous les voies (1969, 2020).
- Écart vu, non corrigé : quais M10 du modèle à 9,2 m sous le sol environ, contre 12,67 m écrits (aus_eq_022).

## 5. Phrase des altitudes de la fiche (ajout du coordinateur)

- `parts_altitudes` compte les objets par nature d'altitude :
  - cote écrite dans un document ;
  - hauteur écrite par rapport à un quai ;
  - étages OSM ;
  - tracés supposés placés entre les espaces qu'ils relient ;
  - valeur type.
- `sentence_altitudes` écrit la phrase à partir de ce compte. Les deux champs sont dans `quality_detail` (`poles.json`).
  `tiles.py` exporte la phrase (une clé) ; `panel.ts` l'affiche, avec l'ancienne phrase par défaut ; `data.ts`
  ajoute le champ.
- Exemple, Place d'Italie : « 2 à une altitude NGF écrite dans un document… ; 10 tracés supposés placés entre les espaces
  qu'ils relient ; 2 à une valeur type ».
- République (1 objet), Auber (4) et Gare de l'Est (65) citent la hauteur écrite par rapport à un quai.

## Tests

Écrits avant le code, vus en échec :
- `tests/test_saint_michel_documented.py` : 5 échecs ;
- `tests/test_rail_station_of_is_documented.py` : 5 échecs ;
- `tests/test_documented_bastille.py` : 4 échecs, 1 test de garde passant ;
- `tests/test_gare_d_austerlitz_documented.py` : 3 échecs ;
- `tests/test_sentence_altitudes.py` : 6 échecs.

Ajustement d'un de mes tests : dans `test_bastille_documente.py`, le contrôle « liaison générique M5 - M8 remplacée »
comptait aussi les liaisons documentées. Je l'ai restreint aux liaisons sans `doc_id`.

## Contrôles finaux (dernier passage, codes de sortie vérifiés)

| commande | code de sortie | sortie |
|---|---|---|
| `uv run python -m pipeline.export.hub_interiors` | 0 | « 194 pôles exportés, 203 sans intérieur » |
| `uv run python -m pipeline.export.canonical` | 0 | — |
| `uv run python -m pipeline.checks` | 0 | « 0 violations » |
| `uv run pytest tests -q` | 0 | « 355 passed, 32 warnings » |
| `npx tsc --noEmit` (viewer) | 0 | — |

La même suite a été rejouée après chaque pôle, chaque fois avec le code 0, 0 violation et aucun test en échec (307,
319, 332, puis 355 tests). Aucun échec passager du Modélisateur n'a été vu.

## Fichiers

- Créés :
  - `data/interim/hubs/written_floor_levels.yaml` ;
  - les cinq fichiers de tests ci-dessus ;
  - ce rapport.
- Modifiés :
  - `pipeline/export/hub_interiors.py` ;
  - `pipeline/export/tiles.py` (une clé) ;
  - `viewer/src/panel.ts`, `viewer/src/data.ts` (une ligne chacun) ;
  - `data/interim/hubs/documented_annotations.yaml`, `documented_connections.yaml`, `documented_halls.yaml`.
- Régénérés : `data/interim/parts/*_hubs.parquet`, `data/interim/hubs/hubs.json`, `reports/hub_interiors.md`,
  `data/canonical/`.

## Pas vérifié

- Rien n'a été vu à l'écran : ni carte, ni fiche, ni phrase des altitudes. Captures et reste de la chaîne non rejoués.
- Les rapprochements entre objets OSM et objets des textes sont supposés. Ils sont jugés par niveau, position en mots
  et dimensions du modèle.
- Les citations n'ont pas été relues sur les documents. Les faits ont été contrôlés par les Documentalistes.
- Les autres pôles n'ont pas été comparés objet par objet avant et après. La table des levels calés ne nomme que Gare
  de l'Est, et République garde une liste vide (test).
