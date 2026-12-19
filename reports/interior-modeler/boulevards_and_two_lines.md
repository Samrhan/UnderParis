# Modeleur d'intérieurs : boulevards et pôles à deux lignes (2026-12-14)

Aucun commit, aucun accès réseau. **Rien n'a été vu à l'écran** : pas de captures.
Faits : les six groupes demandés (Bibliothèque François Mitterrand non touchée).
Ces pôles ont peu de valeurs chiffrées. Une seule dénivelée d'escalier mécanique s'applique (Réaumur, 6,15 m), et les
gardes la refusent aujourd'hui. Le reste : ordres écrits, annotations, contrôles rapportés.

## État de départ (avant tout changement)

| commande | code | sortie |
|---|---|---|
| `pipeline.export.hub_interiors` | 0 | 196 pôles exportés, 201 sans intérieur ; 6320 objets |
| `pipeline.export.canonical` | 0 | – (quais : 276) |
| `pipeline.checks` | 0 | 0 violations |
| `pytest tests -q` | 0 | 444 passed |

## Mécanismes ajoutés (`pipeline/export/hub_interiors.py`)

- `volee_ecrite.complement: {marches, faits, texte}` (fonction `split_flight`). Une volée de dénivelée écrite suivie
  d'un escalier fixe de marches écrites est coupée en deux :
  - escalier mécanique de la dénivelée écrite, côté palier ;
  - escalier fixe du reste, côté bout, dit « hauteur de marche type ».
  Si la volée tracée est plus basse que la dénivelée écrite, rien n'est coupé.
- `bouts_stricts: true` (correspondances) : seuls les nœuds des quais nommés sont essayés. Sans lui, le traceur
  partait d'un nœud au niveau du sol de la composante M3 (essai vu, puis corrigé).
- `known_orders` dans chaque fiche de `poles.json` : le contrôle de chaque ordre de `KNOWN_ORDERS` contre les points
  fixes (« respecté » ou « contredit »). Avant, il n'était écrit au rapport que pour les grands pôles.
- `KNOWN_ORDERS` : Réaumur (M3 sous M4), Strasbourg (M9 sous M8, M8 sous M4), Arts et Métiers (M11 sous M3),
  Pigalle (M12 sous M2), Sèvres - Babylone (M10 sous M12).
- Non ajoutés (ordre des tunnels au croisement, pas des stations) : Franklin D. Roosevelt, Trocadéro, Duroc.

## 1. Réaumur - Sébastopol

- Avant : 19 objets, 4 supposés génériques. Après : 19 objets, inchangé. « accès et liaisons seulement ».
- Couloir `rs_couloir_m3_lilas_m4_orleans` : **refusé par les gardes**, la liaison générique reste.
  - Écrit : descente sous la ligne 3, escalier mécanique de 6,15 m (bvd_eq_017), escalier fixe de 15 marches (bvd_eq_020, bvd_eq_021).
  - Palier = quai M4 − 8,55 m : 6,15 écrits + 15 × 0,16 m type (2,40 m, supposé). `passage: {au_dessous_de: M3}`.
  - Quais : sud pour M3 vers Lilas, ouest pour M4 vers Orléans. Côté déduit de la circulation à droite : supposé.
  - Motifs : avec niveau, le palier serait 1,8 m sous le rail M3 (garde 3,1 m) ; sans niveau, il couperait M3 à +4,0 m.
  - Si les voies prennent l'écart écrit de 4,50 m, le palier passerait sous M3 (environ 3,2 m) : à rejouer.
- Salle des billets de 1904 (17,20 × 8 m, 2,20 m de haut) : `placer: false`. Position en long et niveau non écrits ;
  aucune salle OSM rapprochée avec sûreté. 2,20 m est sous le minimum de réalisme (2,5 m).
- Non repris : largeurs de 1908 (3,30 ; 4 ; 2 ; 1,50 m) ; aucun objet OSM rapproché.

## 2. Strasbourg - Saint-Denis et Arts et Métiers

- Strasbourg : 8 objets avant et après (« fragments »).
  - Entrée `ssd_couloir_m8m9_quai_m4`, `tracer: false`. Largeur existante en 1966 : 4 m (bvd_eq_001).
  - Projet de 1966 : 6 m, 16 m de plus, nouveau débouché. Achèvement non écrit, non tracé comme existant.
  - Non tracé, car le modèle des voies contredit l'ordre écrit (voir tableau). Un tracé monterait de M4 vers M8/M9.
- Arts et Métiers : 5 objets avant et après.
  - Entrée `aem_escalier_mecanique_l11`, `tracer: false`. Escalier mécanique de 4,40 m, départ et arrivée non écrits.
  - Le fait `cp_m10m14_f074` est dans le lot du Chasseur. Les tables ne le chargent pas : il est cité en texte seulement.
  - Ordre M11 sous M3 : composition de deux relations écrites, dite telle.

## 3. Franklin D. Roosevelt, Pyramides, Palais Royal

- Franklin D. Roosevelt : 8 objets avant et après. Entrée `fdr_couloir_l1_l9` (1942), `tracer: false`.
  « Environ 200 m » est une distance entre stations, pas une longueur de couloir : non imposée.
- Pyramides : pas d'intérieur exporté. Aucun espace à niveau écrit : la règle « reconstitué d'après des textes » ne
  s'applique pas. Rien d'ajouté.
- Palais Royal : 15 objets, inchangé. Galerie Valois (40 × 6 m) non rapprochée d'un couloir OSM avec sûreté.

## 4. Pigalle, Jussieu, Sèvres - Babylone

- Pigalle : 68 objets, inchangé. Ordre M12 sous M2 : respecté par les points fixes. L'escalier mécanique de 1911 est
  un projet : non tracé.
- Jussieu : 44 objets, inchangé, « complet ». Annotation `jus_passages_piedroit` posée sur quatre couloirs OSM
  transversaux du level -3 (rapprochement supposé).
  - Contrôle : quai M10 Boulogne − quai M7 Villejuif = 2,87 m au modèle, contre « au même niveau » écrit (en mots).
  - Désaccord gardé : trois passages (fr) ou quatre (de). OSM en dessine quatre.
- Sèvres - Babylone : pas d'intérieur exporté (D-019). L'ordre est seulement consigné.

## 5. La Motte-Picquet - Grenelle, Trocadéro, Duroc

- La Motte-Picquet : pas d'intérieur exporté. Aucun espace à niveau écrit. Rien d'ajouté.
- Trocadéro : 8 objets, inchangé. Aucune dénivelée écrite. Ordre écrit au croisement seulement.
- Duroc : 12 objets, inchangé. Salle de recette (dlc_eq_031) annotée sur la salle OSM `osm:way:676996727`
  (rapprochement supposé).

## 6. Saint-Ouen et Pont Cardinet

- Saint-Ouen : 88 objets, inchangé. Annotation `so_ascenseurs_quais` sur les quatre ascenseurs « -2;-4 ».
- Pont Cardinet : 52 objets, inchangé. Annotation `pc_ascenseurs_quais` sur deux ascenseurs.
- OSM y nomme trois « salles » du level -1 « Voie B », « Voies C et D », « Voies E et F » : ce sont des quais SNCF.
  Signalé, non corrigé.

## Écarts entre le modèle et l'écrit (modèle − écrit ; rapportés, rien corrigé)

| pôle | objet | écrit | modèle | écart |
|---|---|---|---|---|
| Réaumur | rail M4 − rail M3 (bvd_eq_030) | 4,50 | 5,89 | +1,39 |
| Réaumur | palier sous M3 (quai M4 − 8,55) − rail M3 | ≤ −3,1 (garde) | −1,8 | refusé |
| Strasbourg | M4 au-dessus de M8/M9 (campagne_m4_074) | ordre | rail M4 ≈ 5,6 m sous M8/M9 | **inverse** |
| Strasbourg | M8 au-dessus de M9, à l'aplomb (bvd_eq_009) | ordre | rails à 0,1-0,2 m | non tenu |
| Jussieu | quai M10 − quai M7 (dla_eq_008) | 0 (en mots) | 2,87 | +2,87 |
| Saint-Ouen | sol − quai M14 (l14_eq_048) | 18,3 | 18,42 | +0,12 |
| Saint-Ouen | sol de l'échelle contre terrain de l'ouvrage cadre (l14_eq_020, autre lieu) | 31 NGF | 30,67 | −0,33 |
| Pont Cardinet | sol − quai M14 (l14_eq_055) | 20 | 20,81 | +0,81 |
| Pigalle | M12 sous M2 | ordre | M12 46,5 ; M2 57,4 | respecté |

Valeurs du modèle de ce jour. Les voies vont être recalculées : aucune n'est figée dans un test ni une table.

## Ce que les gardes ont refusé

- Réaumur, `rs_couloir_m3_lilas_m4_orleans` : voies M3 osm:way:483666085:0 et 483666081:0 (−1,8 m avec niveau,
  +4,0 m sans niveau).

## Désaccords gardés

- Réaumur : 53 marches écrites, environ 8,5 m de montée (calcul, non écrit) ; rail M3 24,08 ou 24,28 (1903).
- Strasbourg : 4 m existants contre 6 m projetés ; piédroit central de L8 seule ou de tout l'ouvrage.
- Jussieu : 3 ou 4 passages.
- Saint-Ouen : 18,3 m (quai), 20 m (boîte), 25 m (fouille) ; « tunnel de correspondance » de 26 m contre ouvrage cadre.
- Pont Cardinet : 20 m (quai) contre 21 m (boîte).

## À signaler au Modélisateur (voies et quais, non corrigés)

- Strasbourg - Saint-Denis : rail M4 vers 25,6 m sous les rails M8 et M9 (31,0 à 31,3 m). Les textes mettent M4 au-dessus
  de M8 et M9, et M8 au-dessus de M9. Ordre inverse.
- Réaumur - Sébastopol : 5,89 m entre les rails M4 et M3 contre 4,50 m écrits (`ec_006`).
- Jussieu : quais M10 2,87 m au-dessus des quais M7, contre « au même niveau ».
- Madeleine (vu au passage) : ordre M12 sous M8 toujours contredit par les points fixes.
- Gare de Lyon et Gare du Nord : depuis la sortie de `features_network.parquet` de 07:23, le canonique n'a plus de quai
  « RER A » ni « RER D » seul à Gare de Lyon (deux quais « RER A;RER D »). Il n'a plus de quai RER B ni RER D à Gare du
  Nord. 276 quais au départ, 259 à la fin. Deux tests existants échouent pour cette raison (ci-dessous). Objets des
  pôles : 6320 au départ, 6317 à la fin, avec Réaumur revenu à 19. Je n'ai pas vérifié à quels pôles tient l'écart de 3.

## Sorties exactes (fin)

| commande | code | sortie |
|---|---|---|
| `pipeline.export.hub_interiors` | 0 | 196 pôles exportés, 201 sans intérieur ; 6317 objets |
| `pipeline.export.canonical` | 0 | – (quais : 259) |
| `pipeline.checks` | 0 | 0 violations |
| `pytest tests -q` | 1 | 2 failed, 500 passed |

- Échecs : `test_gare_de_lyon_documente.py::test_salle_osm_annotee_non_deplacee`, `test_gare_du_nord_documente.py::test_annotated_objects`.
  Les contrôles écrits ne trouvent plus les quais RER (« aucun quai RER A du modèle »). Rejoués une fois : même résultat.
  Ils viennent du canonique des voies, pas de mes tables.
- Passages intermédiaires : jusqu'à 13 échecs et 3 erreurs dans `test_quais_supposes.py` et `test_quais_rail.py`.
  Ces tests ont été écrits pendant ma tâche (07:32), dans le chantier du Modélisateur. Ils passent tous au dernier
  passage.

## Fichiers

- Modifiés :
  - `pipeline/export/hub_interiors.py` (`split_flight`, `tips_strict`, `KNOWN_ORDERS`, clé `known_orders`) ;
  - `data/interim/hubs/documented_halls.yaml`, `documented_connections.yaml` (en-tête et entrées), `documented_annotations.yaml`.
- Créés :
  - `tests/test_reaumur_sebastopol_documented.py`, `tests/test_strasbourg_saint_denis_documented.py`, `tests/test_arts_et_metiers_documented.py` ;
  - `tests/test_franklin_d_roosevelt_documented.py`, `tests/test_pyramides_palais_royal_documented.py` ;
  - `tests/test_documented_pigalle.py`, `tests/test_documented_jussieu.py`, `tests/test_sevres_babylone_documented.py` ;
  - `tests/test_documented_duroc.py`, `tests/test_trocadero_motte_picquet_documented.py` ;
  - `tests/test_saint_ouen_documented.py`, `tests/test_pont_cardinet_documented.py` ; ce rapport.
- Régénérés : `data/interim/parts/*_hubs.parquet`, `poles.json`, `reports/hub_interiors.md`, `data/canonical/`.
- Non touchés : `tiles.py`, `viewer/src/*.ts`, `written_floor_levels.yaml`.

## Tests

- Aucun test existant modifié.
- Deux fichiers regroupent deux pôles sans valeur à appliquer : Pyramides et Palais Royal, Trocadéro et La Motte-Picquet.
  Leurs tests passaient avant le code : ce sont des gardes « rien d'inventé ».
- Un de mes tests a changé avant de passer. Pigalle : le contrôle de l'ordre était lu dans le rapport des pôles, qui ne
  l'écrit que pour les grands pôles. Il est maintenant lu dans `poles.json` (clé ajoutée).
- Le test de Réaumur admet « tracé ou refusé ». S'il est tracé, il exige un escalier mécanique de 6,15 m et un escalier
  fixe de 2,40 m. Le mécanisme a aussi un test unitaire.

## Non vérifié

- Rien n'a été vu à l'écran.
- Les citations n'ont pas été relues dans les documents.
- Les rapprochements OSM sont tous supposés.
- Les côtés des quais à Réaumur viennent de la circulation à droite, pas d'un texte.
