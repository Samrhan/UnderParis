# Modeleur d'intérieurs : Champs-Élysées - Clemenceau, Miromesnil, Porte Maillot, Porte de Clichy, Odéon, Saint-Lazare et Opéra

Date : 2026-12-14. Aucun commit, aucun accès réseau. **Rien n'a été vu à l'écran** : pas de captures.
Faits : les pôles 1 à 5. Pas fait : Réaumur - Sébastopol, Strasbourg - Saint-Denis, Arts et Métiers (contexte).

## État de départ (avant tout changement)

| commande | code | sortie |
|---|---|---|
| `pipeline.export.hub_interiors` | 0 | 194 pôles exportés, 203 sans intérieur ; 6274 objets |
| `pipeline.export.canonical` | 0 | – |
| `pipeline.checks` | 0 | 0 violations |
| `pytest tests -q` | 1 | 2 failed, 402 passed |

- Les deux échecs (`test_ecart_miromesnil.py` : `ec_013` absent, `hl_081`/`hl_082` absents de `DISCARDED`) portent sur
  `pipeline/inference/line_offsets.py`, chantier du Modélisateur. Ils ont disparu au passage suivant (passagers).
- `pipeline.checks` rend le code 0 même avec une violation (vu en cours de tâche) : il faut lire la sortie.

## Demande du coordinateur : phrase des altitudes de la fiche

- `sentence_altitudes` : la phrase générique (« déduites des étages d'OpenStreetMap ») ne sort plus que si tous les objets
  ont leur altitude des étages d'OSM. Un tracé supposé, une valeur type, une hauteur ou une cote écrite suffit pour la
  phrase détaillée. Modification d'une condition (`pipeline/export/hub_interiors.py`) ; `tiles.py` exportait déjà la clé.
- Stalingrad : « 8 déduites des étages d'OpenStreetMap ; 7 tracés supposés placés entre les espaces qu'ils relient ;
  1 à une valeur type ». Phrase générique : 23 pôles sur 196.
- Test : `tests/test_sentence_assumed_altitudes.py` (vu en échec avant).

## 1. Champs-Élysées - Clemenceau

- Avant : pas d'intérieur (2 objets OSM). Après : 16 objets, « reconstitué d'après des textes, positions supposées »,
  14 supposés (12 d'après des textes), 204 m dont 166 m supposés.
- Choix consigné : les deux salles sont calées sur le **quai M1 du modèle**. Les liaisons à dénivelée d'équipement écrite
  partent vers la ligne 1 (3,20 m environ) ; les deux salles gardent alors leur écart écrit de 5,23 m.
- Salle intermédiaire = quai M1 − 3,23 m (27,05 − 23,82 ; hl_081, hl_083, dlb_eq_002). Salle des contrôles = quai M1
  + 2,00 m (29,05 − 27,05 ; hl_084). Position et emprise (20 × 10 m) supposées.
- Ordre ajouté à `KNOWN_ORDERS` : M13 sous M1 (hl_086, campagne_m1_063).

| liaison | écrit | au tracé | statut |
|---|---|---|---|
| salle → quai M1 Vincennes (quai sud, supposé) | 3,20 (dlb_eq_001) | 3,23 | tracé, 45 m |
| salle → quai M1 Neuilly (couloirs sous la ligne 1) | 3,20 | – | refusé par les gardes |
| salle → quai M13 ouest | 3,77 (cotes) | – | refusé par les gardes |
| salle → quai M13 est | 3,77 (cotes) | 2,57 | tracé, écart −1,20 rapporté |
| salle intermédiaire → salle des contrôles | 5,23 (cotes) | 5,23 | tracé |
| salle des contrôles → sortie 1 (supposée) | non écrite | 5,3 | tracé (volée supposée) |

- **Modèle entre les quais L1 et L13 : 5,80 m (25,65 − 19,85) contre 7,00 m écrits : −1,20 m.** Rapporté au Modélisateur.
- Garde contre l'écrit : les couloirs vers Neuilly passent sous les voies L1 (écrit). Au modèle, ils seraient à −2,4 m
  sous le rail ; la garde type en demande 3,1. Les cotes écrites laissent aussi moins de 3,1 m (différence non relue
  dans le document). Refus gardé, jamais forcé.
- Quai M13 ouest : le tracé couperait les voies M13 (+3,4 m ; garde 4,4 m).
- Désaccord gardé : 3,20 m (élévation) contre 3,23 m (cotes). Entrée directe vers le quai Vincennes : annotation seule.

## 2. Miromesnil

- Avant : pas d'intérieur. Après : 19 objets, « reconstitué d'après des textes », 18 supposés (16 d'après des textes).
- Le modèle n'a **aucun quai M13** : la liaison s'appuie sur la voie M13 (+1 m).
- Mécanisme ajouté : `position.au_droit_de: {ligne}`. Une salle `long` est centrée au croisement de l'axe des quais
  avec les voies de cette ligne (« au-dessus de la station de la ligne 13 », écrit en mots). Le côté vient de `to`.
- Salles :
  - salles d'échanges nord et sud = quai M9 + 0,29 m (25,60 − 25,31, même planche) ;
  - salle des billets = quai M9 + 3,29 m (28,60 − 25,31), au-dessus des quais au droit de la sortie 1 ;
  - salle des recettes de 1963 : 19,20 × 10,30 m écrits ; level −1 et position supposés.
- Désaccord gardé : salles « au niveau » des quais M9 (texte) contre 0,29 m (planche).
- Ordre ajouté : M13 sous M9 (hl_072).

| liaison | écrit | au tracé | statut |
|---|---|---|---|
| salles d'échanges → quais M9 (« à niveau ») | 0,29 (cotes) | 0,3 | tracés, 11 m |
| salle des billets → salles d'échanges | 3 m (dla_eq_030) | – | refusés par les gardes (les deux) |
| salle d'échanges sud → M13 | 6,25 (hl_071) | 1,10 | tracé, écart −5,15 rapporté |
| salle d'échanges nord → M13 | 6,25 | – | refusé (coupe la voie M9) |
| salle des billets → sorties 1 et 2 | 3,75 (32,35 − 28,60) | 5,24 et 4,87 | tracés, écarts +1,49 et +1,12 |
| salle 1963 → sortie 3, → quais M9 (existence déduite) | – | 3,7 ; 4,1 | tracés |

- **Écart du modèle : quai M9 − M13 environ 0,8 m (rails 1,0 m) contre 5,96 m (quais) et 5,98 m (rails) écrits.**
  Rapporté (l'écart écrit `ec_012` est déjà dans le lot du Modélisateur).
- Garde contre l'écrit : d'après les cotes de la planche, le sol de la salle des billets est environ 4,1 m au-dessus du
  rail M9 (valeur à relire). La garde type demande 4,4 m. Les deux escaliers de 3 m sont refusés.
- Hauteur écrite 2,37 m (plafond 30,97) **non appliquée** : sous le minimum de réalisme de `pipeline.checks` (2,5 m).
  Elle a produit 1 violation au premier essai. Elle reste citée en désaccord ; l'objet garde la hauteur type.

## 3. Porte Maillot

- Avant : 156 objets, 8 supposés. Après : 156 objets, 7 supposés, « complet ». Rien d'ajouté.
- Calage : level −2 d'OSM = quai RER E + 18,033 m (+29,803 − 11,770, même coupe de l'étude d'impact, état projeté
  2018). Il est appliqué : 29,85 m. Avant, ce level était à 31,4 m. Rapprochement supposé : coursives au level −2.
  24 objets sont désormais à une hauteur écrite par rapport à un quai.

| contrôle | écrit | modèle | écart |
|---|---|---|---|
| escalier mécanique OSM way 1318511012 (couloir latéral → salle Neuilly, supposé) | 6,20 (mcl_eq_008) | 6,88 | +0,68 |
| quai M1 − quai RER E | 16,36 (cotes) | 16,15 | −0,21 |
| coursives − quai RER E | 18,033 | 18,03 | 0,00 (calé) |
| NGF quai RER E | 11,770 | 11,82 | +0,05 |
| NGF coursives | 29,803 | 29,85 | +0,05 |
| NGF quai M1 | 28,130 | 27,97 | −0,16 |

- Salle Neuilly : la salle OSM way 1318511014 (level −1) est rapprochée, sans que ce soit écrit. Les levels −3 et −1
  sont tenus par des quais : pas de calage.
- Désaccords gardés : profondeur RER E (−29,23 du TN, 30 m, « plus de 30 m », 30 contre 35 m) ; 8 escaliers par quai
  écrits contre 4 dans OSM.
- Non fait : le couloir vers le Palais des Congrès et le hall Pereire. Le rapprochement avec OSM n'est pas sûr.

## 3 bis. Porte de Clichy

- Avant : 115 objets, 2 composantes. Après : 116 objets, 1 composante, « complet ».
- La partie « Tribunal de Paris » est désormais reliée. OSM dessine déjà le couloir TGI au level −4 jusque sous la
  boucle M13. Il ne manquait qu'un raccord de 6,4 m entre deux nœuds OSM (`8330829292@-4` → `8330829293@-4`). Ce
  raccord est tracé (supposé), avec `passage: {au_dessous_de: M13}`.
- Mécanismes ajoutés :
  - bout `{osm: "osm:node:…"}` = nœud du graphe ;
  - `passage_admitted` accepte `at_below_of`.
- Le rameau de 19 m n'est pas imposé : sa place dans le couloir n'est pas écrite.
- Escalier mécanique de 7,78 m (1976) : annotation seule (`tracer: false`), aucun objet OSM rapproché avec sûreté.
- Vu, non corrigé : deux quais OSM « Quai 14 ». L'un est attribué à M13 (23,86 m, level −5), l'autre à M13;M14
  (6,96 m), sur le même level. Mauvaise attribution probable, comme à Bibliothèque. À signaler au Modélisateur.

## 4. Odéon (pôle Saint-Michel - Notre-Dame)

- Le modèle n'a **aucun quai à Odéon**, et OSM n'y décrit aucun espace intérieur. Rien n'est placé, rien n'est tracé.
- Entrées gardées pour ce qui est écrit :
  - `ode_palier_commun` (`placer: false`, motif) ;
  - `ode_palier_quais_m4` (22 et 27 marches, 4,83 m) ;
  - `ode_couloir_1972` (65 m, escalier de 5,44 m).
- **Écart du modèle : rails M10 (21,73) et M4 (21,44) à 0,3 m l'un de l'autre, contre 4,83 m écrits entre les quais.**
  Rapporté (`ec_013` est dans le lot du Modélisateur).
- Désaccords gardés : marches de 22 et 18 cm ; 0,93 m non écrit entre le palier et le pied de l'escalier de 5,44 m.

## 5. Saint-Lazare et Opéra

- Avant : 774 objets, 65 supposés. Après : 780 objets, 71 supposés, « complet ».
- Ajouts :
  - salle Caumartin (M12, 1974), au-delà du bout est des quais M12, vers la sortie 10 ; level −1, emprise et position
    supposés ;
  - deux liaisons, vers les quais (30 m) et vers la sortie 10 (15 m).
- Auber est intact (test `test_auber_intact`).

| contrôle (rapprochement supposé) | écrit | modèle | écart |
|---|---|---|---|
| Opéra, quai M8 → M3, escalier OSM 1319689526 (8,30 + 3,30) | 11,60 | 11,64 | +0,04 |
| idem, 475595396 (8,60 + 3,30) | 11,90 | 11,64 | −0,26 |
| Opéra, quais M3 − M8 (schéma 1972, valeurs rondes) | 10 | 11,64 | +1,64 |
| Opéra, sortie M7 475595289 / 475595391 | 6,05 / 6,55 | 7,03 | +0,98 / +0,48 |
| Opéra, sortie M3 Gallieni 475595405 | 3,10 | 1,15 | −1,95 |
| Saint-Lazare, quais M12 → couloir bas 701578849 | 5,30 | 5,06 | −0,24 |
| Saint-Lazare, centre commercial → pas perdus (zones OSM nommées) | 4,40 | −0,40 | −4,80 |

- Cités, non rapprochés d'objets OSM : 9,30 ; 7,80 ; 2,70 ; 4 m (Saint-Lazare) ; 6,75 ; 4,78 (Opéra).
- 10,84 et 7,50 m : non dessinés, comme le prédécesseur l'avait déjà décidé dans `auber_opera`.
- OSM met la « Salle des Pas Perdus » sous le centre commercial ; les textes la mettent au-dessus. Rapporté.
- Désaccords gardés :
  - 4,78 contre 4,80 m ;
  - 8 contre 7,80 m ;
  - 10 contre 11,60 à 11,90 m ;
  - 2 contre 3,10 m.

## État final

| commande | code | sortie |
|---|---|---|
| `pipeline.export.hub_interiors` | 0 | 196 pôles exportés, 201 sans intérieur ; 6320 objets |
| `pipeline.export.canonical` | 0 | – |
| `pipeline.checks` | 0 | 0 violations |
| `pytest tests -q` | 0 | 444 passed |

## Fichiers

- Modifiés :
  - `pipeline/export/hub_interiors.py` (phrase, `KNOWN_ORDERS`, `at_right_of`, bout nœud OSM, `at_below_of`) ;
  - les quatre tables de `data/interim/hubs/` (salles, correspondances, annotations, niveaux écrits).
- Créés :
  - `tests/test_sentence_assumed_altitudes.py` ;
  - `tests/test_champs_elysees_clemenceau_documented.py` ;
  - `tests/test_documented_miromesnil.py` ;
  - `tests/test_porte_maillot_documented.py` ;
  - `tests/test_porte_de_clichy_documented.py` ;
  - `tests/test_documented_odeon.py` ;
  - `tests/test_saint_lazare_documented_opera.py`.
- Régénérés : `data/interim/parts/*_hubs.parquet`, `poles.json`, `reports/hub_interiors.md`, `data/canonical/`.
- Non touchés : `tiles.py`, `viewer/src/*.ts`.

## Tests

- Aucun test existant n'a été modifié.
- Trois de mes tests ont été assouplis après le premier essai :
  - Miromesnil : escaliers de 3 m « tracés ou refusés » ;
  - Miromesnil : hauteur 2,37 m citée, non appliquée ;
  - Porte de Clichy : 19 m non imposés, composante comptée par `components` (le champ `isolated_components` décrit
    OSM avant réparation).

## Non vérifié

- Rien n'a été vu à l'écran.
- Les citations n'ont pas été relues dans les PDF.
- Les rapprochements OSM sont tous supposés.
- Les altitudes des voies seront recalculées : les écarts ci-dessus changeront. Aucune altitude n'est figée dans les tests.

## Complément : quais à plusieurs lignes et quais supposés (D-029)

- Nouvelle fonction `platforms_line` : elle prend d'abord les quais dont la ligne effective est la ligne cherchée. Sinon, elle
  prend ceux dont l'étiquette contient cette ligne (« RER B;RER D »). Elle sert aux contrôles, aux levels calés et aux
  appuis des lignes absentes.
- Un quai supposé (`assumed`, ou `rule:quai_type_suppose`) ne sert jamais de point fixe de l'échelle des niveaux.
- Un level calé sur un quai supposé est appliqué, mais il le dit dans son statut et son libellé. Il a le poids
  ordinaire 1, pas le poids 10 d'un point écrit.
- Une salle placée par rapport à un quai supposé porte son propre libellé de méthode. La phrase des altitudes la compte
  à part.
- Chaque contrôle porte `assumed_platform`.
- Test : `tests/test_platforms_assumed_multiline.py` (5 tests, vus en échec avant).
- Gare de Lyon : le contrôle RER A repasse, mais contre les quais « Voies 1 et 3 / 2 et 4 », qui sont ceux du RER D.
  Le résultat est faux (3,1 m au modèle contre 11,2 m écrits). Il redeviendra juste quand les quais seront étiquetés
  RER D et que le quai supposé RER A existera. Le contrôle dira alors `quai_suppose: true`.

## Complément 2 : pôles dont tous les quais sont supposés

- Cause : `isolated_discard` garde une composante loin des quais si elle est près des voies d'une station sans quai. Ce
  repli ne joue que si le pôle n'a aucun quai. Avec des quais supposés, il ne jouait plus. Les composantes étaient
  écartées et le pôle passait sous le seuil d'existence (rambuteau, riquet, hopital_bicetre).
- Correction : les quais supposés ne portent plus la structure du pôle. Le graphe, l'échelle, le repli et la qualité
  sont construits comme sans eux. Les liaisons génériques et documentées s'appuient sur les quais d'OSM et les voies.
- Les quais supposés servent seulement aux levels calés, aux salles et aux contrôles qui les citent, et le disent.
- Test : `tests/test_hub_platforms_assumed_all.py`.
- Comparaison sur tout le réseau, avec et sans quais supposés : 196 pôles exportés dans les deux cas. Qualité,
  nombre d'objets, échelle et phrase des altitudes sont identiques pour tous les pôles.
- Un premier essai sans cette dernière partie changeait 6 pôles, à cause des liaisons appuyées sur des quais supposés :
  arts_et_metiers, bastille, bercy, marcadet_poissonniers, place_de_clichy, saint_lazare_auber_opera.
