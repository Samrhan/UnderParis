# Modeleur d'intérieurs : pôles après le réglage D-030

Date : 2026-12-14. Aucun commit, aucun accès réseau. Rien n'a été vu à l'écran : pas de captures.
Non touchés : `pipeline/export/network.py`, `pipeline/inference/`, `data/canonical/` (hors régénération par `canonical`).

## 1. Madeleine : test `test_level_wedged_on_platform_m12`

### Le défaut est bien corrigé

Rails à Madeleine (`z_rail`, nœuds des stations) :

| ligne | avant D-030 | après D-030 | écart |
|---|---|---|---|
| M8 | 15,74 | 21,02 | +5,28 |
| M12 | 21,56 | 15,26 | −6,30 |
| M14 | 8,16 | 8,67 | +0,51 |

- Avant, la ligne 12 était au-dessus de la ligne 8, contre `or_001`. Elle est maintenant dessous, comme le veut l'ordre écrit.
- Quais : M8 à 21,87, M12 à 16,11. Le dédoublement du level −2 donne « confirme », et l'ordre connu donne `order_ok`.
- Une reconstitution de l'état d'avant (section 3) redonne bien `inverse` et `ordre_inverse`.

### Assertion réécrite

L'ancienne assertion exigeait `"inverse"` : elle figeait le défaut. La nouvelle vérifie trois choses, sans figer le sens :
- la décision vaut `confirmed` si le quai M12 du modèle est sous le quai M8, sinon `inverse` ;
- l'ordre connu donne `order_ok` ou `ordre_inverse`, en cohérence avec cette décision ;
- l'export des pôles ne touche pas aux voies : aucun objet `track` ou `platform` sous `poles:madeleine:`, et les voies et quais de Madeleine du canonique ont les mêmes coordonnées (z compris) que `features_network`.

Le changement est signalé dans le fichier. La docstring est mise à jour.

### Couloirs de la ligne 8 (`documented_connections.yaml`)

Les entrées passent en `tracer: true`, avec leurs notes. Résultat :

| entrée | résultat |
|---|---|
| `mad_couloirs_m8_m14` | tracée (supposée) : 85,2 m, dénivelée 12,3 m. Elle remplace la liaison générique M8 ↔ M12/M14 (81,7 m). |
| `mad_couloirs_sortie_m8` | tracée (supposée) : 84,3 m, dénivelée 2,0 m, jusqu'à la sortie 1. Elle part de la composante qui contient le quai `osm:way:678701627`. |
| `mad_couloir_sortie_m8_second_quai` (nouvelle) | **refusée par les gardes** : couperait la voie M8 `osm:way:313420254:1` et `:2` à +2,8 m, alors que la garde exige 4,4 m au-dessus. Gardée refusée, pas forcée. |

- La nouvelle entrée correspond au second couloir écrit (« un par quai », mêmes faits que l'entrée précédente). Elle part du quai `osm:way:678701620`.
- Avec l'ancien modèle, cette entrée passait.
- **Liaison manquante :** le quai M8 `osm:way:678701620` reste seul dans sa composante. Le passage entre les deux quais M8 est aussi refusé (+0,9 m).

Madeleine passe de 27 à 29 objets. Le test `test_tables` passe de `tracer is False` à `True`, avec un commentaire. Un test est ajouté, `test_corridors_m8_after_d030` : les deux couloirs sont tracés, et le second est soit tracé, soit refusé avec son motif.

### À rapporter au Modélisateur

`or_001` est tenu surtout en baissant la ligne 12 (−6,3 m), plus qu'en montant la ligne 8 (+5,3 m).

| | profondeur du quai M12 sous le sol (35,00) |
|---|---|
| écrit | 11 m (recoupement : 3 m + 7,55 à 7,95 m) |
| modèle avant D-030 | 12,6 m |
| modèle après D-030 | 18,9 m |

- La salle des billets de la ligne 12 (quai + 7,75 m) passe de 30,16 à 23,86, soit 11,1 m sous le sol.
- C'est le point « ligne 12 près de Concorde (`or_001`) » de D-030 qui empire. Je n'ai rien corrigé.

## 2. République : `rep_salle_quai_l9_pont_de_sevres`, 4,16 m

### Cause

Le palier du couloir est calé à quai L9 (30,284) − 4,16 = 26,124. La salle est calée à quai L5 (31,32) − 5,12 = 26,20.

- Avant D-030, les deux niveaux différaient de 0,82 m : une volée de raccord était tracée, et l'escalier tenait 4,16 m.
- Depuis D-030, M5 est monté de 1,90 m et M9 de 1,00 m. L'écart tombe à 0,076 m.
- Dans `path`, un écart de moins de 0,5 m ne fait pas de volée, et le palier prenait alors le niveau du départ (`zpal = za`). La volée finale valait donc 30,284 − 26,20 = 4,084 m.

Les autres pistes sont écartées :
- le bout n'est pas recalé ;
- le quai visé n'est pas supposé (`heuristic`) ;
- aucune garde n'intervient ;
- la liaison des voies M9 n'est pas en cause.

### Correction (`pipeline/export/hub_interiors.py`, `path`)

Le palier tient le niveau écrit quand trois conditions sont réunies :
- le niveau est écrit ;
- il est à moins de 0,5 m du départ ;
- l'écart tient dans une pente douce du couloir, au plus 5°.

Résultat : couloir de 40,0 m de 26,20 à 26,124 (pente 0,1°), puis escalier mécanique de 26,124 à 30,284, soit **4,16 m au tracé**. Aucune garde n'est touchée.

Seul ce tracé change sur les 196 pôles : la comparaison des objets avant et après la correction ne montre que ces deux objets modifiés.

## 3. Pôles dont un contrôle ou un ordre a changé

`poles_head.json` (commit 530ba22, du 13 décembre) n'a ni `known_orders`, ni `checks`, ni correspondances documentées : il ne permet pas d'isoler D-030.

J'ai donc reconstitué l'état d'avant dans une copie hors dépôt :
- le code et les tables d'aujourd'hui ;
- `modele_avant_D` ;
- les commandes `network`, `canonical` et `hub_interiors`.

Les écarts ci-dessous sont dus à D-030 seul.

### Contrôles `dz_model` contre `written_dz` (changement de plus de 1 m, ou passage du seuil de 1 m)

| pôle | contrôle | écrit | modèle avant → après | écart avant → après |
|---|---|---|---|---|
| gare_de_l_est | `gde_escaliers_m4_m7` #0 (quai M7 → quai M4) | 6,0 | 5,93 → 4,49 | −0,07 → **−1,51** |
| gare_de_l_est | `gde_escaliers_m4_m7` #1 | 5,65 | 5,93 → 4,49 | +0,28 → **−1,16** |
| gare_de_l_est | `gde_salle_pas_perdus` #1 (plancher → quai M4) | 10,25 | 10,18 → 8,74 | −0,07 → **−1,51** |
| montparnasse_bienvenue | `mpb_salle_echange_gare` #0 (deux planchers) | 4,5 | 3,98 → 9,08 | −0,52 → **+4,58** |
| saint_lazare_auber_opera | `sl_couloir_bas_m12` #0 (haut → pied de l'escalier) | 5,3 | 5,06 → 3,20 | −0,24 → **−2,10** |
| porte_maillot | `pm_salle_neuilly` #0 | 6,2 | 6,88 → 7,25 | +0,68 → +1,05 |
| gare_de_lyon | `gdl_salle_echanges` #1 (plancher → quai RER D) | 5,0 | 3,10 → 4,56 | −1,90 → −0,44 (mieux) |
| gare_de_lyon | `gdl_salle_echanges` #2 (quai RER D → quai RER A) | 6,2 | 8,99 → 6,97 | +2,79 → +0,77 (mieux) |

### Volées de dénivelée écrite (au tracé)

| pôle | entrée | écrit | avant → après |
|---|---|---|---|
| champs_elysees_clemenceau | `cec_salle_quai_l13_est` | 3,77 | 2,57 → 4,00 (mieux) |
| miromesnil | `mir_echanges_sud_m13` | 6,25 | 1,10 → 5,91 (mieux) |
| miromesnil | `mir_billets_sortie_1` / `_2` | 3,75 | 5,24 / 4,87 → 5,06 / 4,68 |
| stalingrad | `sta_couloir_sous_m7` | 5,30 | 4,14 → 4,18 |
| place_d_italie | `pit_cr218_*` | 5,0 | 6,63 → 6,64 |

### Ordres connus et dédoublements

- **Madeleine :** M12 sous M8 passe de `ordre_inverse` / `inverse` à `order_ok` / `confirmed`.
- **Franklin D. Roosevelt :** le level −2 est désormais dédoublé d'après le modèle, sans confirmation écrite : M1 à 28,6 m, M9 à 21,9 m (lignes dessoudées).
- Aucun autre ordre connu ne change. Invalides, Denfert-Rochereau, Gare de Lyon, Réaumur et Pigalle restent `order_ok`.

### Liaisons : ce qui passe maintenant, ce qui ne passe plus

**Passent maintenant :**
- Miromesnil `mir_echanges_nord_m13` : 5,91 m au tracé pour 6,25 écrits.
- Miromesnil `mir_billets_echanges_sud` : 3,00 m au tracé pour 3 écrits.
- Madeleine `mad_couloirs_m8_m14` et `mad_couloirs_sortie_m8`.
- Pasteur : les liaisons M6 ↔ M12 et M6 ↔ M6, refusées avant, passent ; reste une composante M12 seule.

**Ne passent plus (liaisons manquantes nouvelles) :**
- **Grands Boulevards :** M8 et M9 étaient reliés par le nœud soudé (0,1 m). Ils sont maintenant dans deux composantes. La liaison générique est refusée : elle couperait M8 à +1,0 m.
- **Place de Clichy :** la liaison générique M2 ↔ M13 (90,9 m) est refusée : elle couperait M2 à +1,4 et +1,2 m. Les deux lignes sont séparées.
- **Madeleine :** le second couloir de sortie M8 (voir point 1).
- **Concorde :** le refus M12 ↔ M8 devient M8 ↔ M12, avec une coupe de la voie M12 à +3,4 m au lieu de +0,8 m. Rien n'était tracé, rien ne l'est.

**Pôles cités dans la demande :**
- **Gare de Lyon, `gare_de_lyon_rer_m1` :** toujours refusé. Il ne coupe plus la voie RER D (+4,4 m avant), mais coupe toujours M1;M5 à −1,1 m (−1,3 avant). La boucle générique relie toujours M1 (58,4 m).
- **Strasbourg - Saint-Denis :** M8 et M9 ne sont plus soudés. La liaison générique passe de 0,1 m à 19,1 m (dénivelée 0,3 m) et passe les gardes ; tout le pôle reste relié. Aucun refus.
- **Réaumur - Sébastopol, `rs_couloir_m3_lilas_m4_orleans` :** toujours refusé. Il coupe M3 à −2,3 m (−1,8 avant). La liaison générique M3 ↔ M4 reste (39,4 m, dénivelée de 4,1 à 4,8 m). L'ordre M3 sous M4 est respecté (26,3 contre 29,9).
- **Jussieu :** inchangé. Le plain-pied écrit des passages (`jus_passages_piedroit`) est à 3,40 m au modèle (2,87 avant).
- **Denfert-Rochereau, `den_m4_m6` :** toujours refusé, pour les mêmes coupes (M4 +1,0 m, M6 +4,1 m). La composante M4 reste seule.
- **Invalides :** inchangé à moins de 0,2 m près. Contrôle M8 → M13 : 8,94 pour 4,74 écrits (9,12 avant).

### Remarque

Porte de Clichy a une liaison générique M13 ↔ M14 de 59,9 m (dénivelée 17,0 m). La sortie du coordinateur donnait 29,3 m (dénivelée 7,9 m).
- L'écart ne vient ni de ma correction (vérifié en la retirant) ni de D-030 (même résultat avec l'ancien modèle).
- Il vient vraisemblablement du canonique relu : `hub_interiors` lit `data/canonical/`, que la chaîne avait régénéré après son passage. Ce n'est pas démontré.

## Commandes (état final)

| commande | code | sortie |
|---|---|---|
| `uv run python -m pipeline.export.hub_interiors` | 0 | `196 pôles exportés, 201 sans intérieur (31 s)` ; `pôles : 6322 objets ({'couloir': 3424, 'escalier': 1403, 'escalier_mecanique': 684, 'salle': 566, 'ascenseur': 245}), 16783 altitudes, 9541 nœuds, 14026 arcs` |
| `uv run python -m pipeline.export.canonical` | 0 | – |
| `uv run python -m pipeline.checks` | 0 | `0 violations` |
| `uv run pytest tests -q` | 0 | `546 passed, 1 skipped, 52 warnings in 23.62s` |

Le test ignoré est `test_voies_meme_ligne.py:181` : `UNDERPARIS_Z_RAIL` n'est pas fourni. `or_060` et `or_062` passent aussi au moment du passage.

## Fichiers modifiés

- `pipeline/export/hub_interiors.py` : palier au niveau écrit (`path`).
- `data/interim/hubs/documented_connections.yaml` :
  - Madeleine : deux entrées passent en `tracer: true` ;
  - une entrée nouvelle, `mad_couloir_sortie_m8_second_quai` ;
  - en-tête de section mis à jour.
- `tests/test_documented_madeleine.py` : assertion d'ordre réécrite, `draw` passé à `True`, nouveau test des couloirs M8.
