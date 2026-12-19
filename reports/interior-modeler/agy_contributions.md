# Modeleur d'intérieurs : faits des apports lus par Antigravity, intégrés aux pôles

Date : 2026-12-14. Demande : « intègre les faits vérifiés dans les pôles ». Aucun commit, aucun accès réseau.
Entrée : `data/interim/document-reader/apports_agy_retenus.jsonl` (493 faits : 224 `verified`, 269 `accepted_by_sample`).
Non touchés : `pipeline/export/network.py`, `pipeline/inference/`, `pipeline/export/canonical.py`, `pipeline/export/tiles.py`,
catacombes, `data/canonical/` (sauf régénération par `canonical`).

## 1. Bilan chiffré

- **88 faits intégrés** sur 493, dans 23 pôles ; 405 non intégrés, chacun avec son motif (section 6).
- **Aucun objet ajouté ni déplacé.** Même nombre d'objets (6 322), aucune géométrie ni altitude des pôles changée par ce lot.
  - Vérifié contre une copie d'avant.
  - Seule différence d'altitude : 4 lignes de Porte de Clichy (couloir M13_M14 devenu M14_M13), présentes avant tout changement de ma part. Elles viennent du canonique relu (déjà signalé dans `apres_reglage_d030.md`). Deux exécutions de suite donnent le même résultat.
- **40 objets annotés** dans 9 pôles portent la provenance de chaque apport dans `doc_text` : source, page, citation de 12 mots au plus, et la mention « lu par Antigravity, vérifié » ou « accepté par échantillon ».
  - Les suivis de `poles.json` (annotations, salles, correspondances, contrôles) portent la même provenance dans une clé `contributions` : 60 entrées.
- **35 contrôles écrits** dans 19 pôles : 18 dénivelées ou profondeurs, 11 ordres, 6 niveaux nommés.
  - **7 désaccords de plus de 1 m** parmi ces contrôles, plus 1 dans un contrôle d'annotation (escalier de 25 m à La Défense) et une incohérence de niveaux (section 4).
  - Rien n'est corrigé.
- **3 ordres connus ajoutés** : La Défense RER E sous RER A, RER E sous M1, Auber RER A sous M3.
- **Rattachements** : 102 des 139 faits sans `station_id` sont rattachés quand le nom écrit ne désigne qu'une station du modèle. Les 37 autres restent sans station : liaison entre deux gares, ligne entière, ou nom absent.

## 2. Mécanismes (tests écrits avant le code : `tests/test_contributions_agy_hubs.py`, 16 tests)

`pipeline/export/hub_interiors.py` :

- **Garde de chargement** (`verify_contributions`) : chaque table refuse un `agy_ap_*` absent des faits retenus.
  - Les 9 faits retirés par le Vérificateur (0182, 0183, 0241, 0242, 0244, 0247, 0338, 0342, 0557) ne peuvent donc pas être cités.
  - Le test `test_refused_loading_a_fact_removed` le vérifie.
- **Provenance** (`provenance_contributions`, `mention_contributions`, `short_quote`) : ajoutée automatiquement à la fiche de tout objet dont l'entrée cite un apport (annotations, salles, correspondances).
- **Table nouvelle `data/interim/hubs/written_checks.yaml`** (`written_check`, clé `written_checks` de `poles.json`, section du rapport `reports/hub_interiors.md`). Trois types :
  - `dz` : valeur, borne (`dz_min`, `dz_max`) ou plage ;
  - `order` ;
  - `floor_level` : numérotation, admise seulement dans un groupe où l'étage 0 est écrit comme la rue.
- **Bouts communs** : la fonction de calcul des bouts de contrôle des annotations est sortie telle quelle en `z_reference`, avec un bout de plus, `{salle_doc}`. Aucun test existant n'a été modifié.
- **Nouveau module `pipeline/export/contributions_agy_sorting.py`** : trie les 493 faits dans `data/interim/interior-modeler/contributions_agy_sorting.json` (intégré : entrées qui le citent ; sinon le motif).

## 3. Par pôle

| pôle | ajouté / annoté | contrôlé (modèle ; écart) | non intégré, refusé |
|---|---|---|---|
| saint_lazare_auber_opera | annotation nouvelle `sl_salle_m14` : espace OSM level -3 au-dessus des quais M14, rapprochement supposé, 7 faits. Auber : `auber_salle_echanges` +5, `auber_mezzanine_centre` +1, `auber_opera` +1, `auber_haussmann_direct` +1, `auber_salle_quai_a`/`_b` +1 (culées à escaliers mécaniques), `auber_mezzanine_centre_salle` +1. Ordre connu RER A sous M3. | Niveaux M14 : voir section 4. Ordre salle au-dessus du quai M14 : tenu (+11,53). RER A sous M3 : tenu (+26,85). Quai RER A sous la salle d'échange : tenu (+5,20). Auber à 30 m (sigma 5) : 29,98 (−0,02). | Haussmann « niveau -5 » : étage 0 non écrit comme la rue. Rotonde M12/M13 : aucun espace sûr. Ascenseurs M14 : absents d'OSM. Doublons 0534, 0538, 0540, 0541. Dimensions de la salle des trains (225 × 24 m) et de la cavité : pas d'objet du pôle (les quais sont au réseau). |
| pont_cardinet | `pc_ascenseurs_quais` +7 faits (étages -1, -3, 0 ; ascenseurs -1↔0 et -1↔-3) | Niveaux : rue 35,67 ; salle (haut de l'ascenseur) 25,33 ; quais 15,00 ; level OSM -2 pour les deux. Ordre salle au-dessus des quais : tenu (+10,33). | — |
| madeleine | `mad_couloir_m12_m14` +4 (puits de correspondance, ascenseurs depuis le palier M12 « étage -2 ») | — | 0557 retiré (étage 0). Sortie 1 « dans la salle d'échanges » : salle non identifiable. Église au-dessus : rien à contrôler. |
| gare_de_lyon | `gdl_salle_echanges` +7 : ascenseurs vers RER A et D (voies 1-3, 2-4), escaliers mécaniques 959 et 961, ouvrage commun sous la SNCF | Fouille de 23 m, borne maximale pour le quai RER D : 12,49, tenu. | 19 faits d'inventaire SNCF (halls, voies de surface). Accès 1 à 15. M1 (largeur 23,90 m, voies) : réseau. « Niveau -2, Gare RER » (plan SNCF). Escalier « direction Paris » : ligne non identifiable. |
| la_defense | `ldf_emergence_grande_arche` +0016 et contrôle à 25 m. `ldf_salle_echanges` +3 (sous la dalle, dessertes). 2 ordres connus. | Escalier mécanique 25 m : 17,57 (**−7,43**). RER E sous RER A : `order_ok` (28,5 / 37,9) et tenu (+9,38). Sous M1 : tenu (+20,10). Salle sous la dalle : tenu (+3,74). Plus de 36 m : 24,09 (**−11,91**). | Ascenseurs aux extrémités des quais RER A, T2, parvis : 11 faits non rapprochés (quais RER A en plusieurs relations OSM, extrémités ambiguës). Variantes de 2010 : 11 faits. |
| porte_maillot | `pm_gare_rer_e` +8 : hall 155 × 25, partie souterraine 70 × 15 × 14, quais 225 m, hall vers M1, RER C, T3 | Plus de 30 m : 27,68 (**−2,32**). Au plus 35 m (fond de boîte) : tenu. | Verrière 110 m ou 120 m : désaccord gardé, pas d'objet. |
| montparnasse_bienvenue | `mpb_galerie_trottoirs` +6 (10 m de large, 3 trottoirs de 185 m) | (contrôles de longueur existants) | 14 faits : accès 1 à 8, positions sous les boulevards, correspondances déjà tracées. |
| nation | `nat_ascenseur_bel_air` +0200 (sortie 6 à ascenseur) | — | Sorties 1 à 5 : rien à placer. Sortie 4 à escalier mécanique : **absente d'OSM**. Salle d'échange M1/M2/M6. |
| porte_de_saint_ouen | correspondance nouvelle `pso_quai_saint_denis_sortie_3`, `tracer: false` | — | **Liaison manquante** : OSM n'a pas de quai M13 (quais supposés, D-029), et D-029.3 interdit d'y appuyer une liaison. |
| stalingrad | `sta_salle_1942` +0264, `sta_salle_m2` +0270 (escalier central) | Viaduc M2 à plus de 5 m : 4,79 (−0,21, dans le mètre). M2 au-dessus de M5 : tenu (+19,60). M2 au-dessus de M7 : tenu (+13,31). | — |
| gare_d_austerlitz | — | M10 à 10 m (sigma 3) : 8,33 (**−1,67**, dans le sigma). M5 au-dessus de M10 : tenu (+13,31). | 0244, 0247 retirés. RER C quais A et B, ascenseurs SNCF : pas d'objet sûr. Viaducs : réseau. |
| bastille | — | M1 au-dessus de M5 : tenu (+5,67) | « au-dessus du Pavillon de l'Arsenal » (légende fausse) |
| 11 pôles des livrets | contrôles de plage | voir section 4 | — |
| denfert_rochereau | — | — | 0241, 0242 retirés. Trois quais RER B. Ascenseur du quai nord vers la sortie 4 **absent d'OSM**. |
| chatelet_les_halles (pilote) | — | Quai partagé : au canonique, les quais 1 et 2 portent « RER A;RER B ». **Disposition tenue.** | 9 faits non intégrés : table du pilote non modifiée. |
| pyramides, val_de_fontenay, magenta | — | — | Pyramides : pôle non exporté. Val de Fontenay : projets. Magenta : inventaire de 41 équipements sans position. |

## 4. Contrôles : désaccords de plus de 1 m (rien de corrigé)

| contrôle | écrit | modèle | écart | remarque |
|---|---|---|---|---|
| `ldf_profondeur_rer_e` | plus de 36 m | 24,09 | −11,91 | « below ground » vise sans doute la dalle ; le sol de l'échelle est le relief IGN |
| `ldf_emergence_grande_arche` (annotation) | 25 m | 17,57 | −7,43 | même écart que les 24,73 m de l'étude d'impact (−7,16) |
| `livret_felix_faure_m8` | 6 à 7,5 | 13,58 | +6,08 | rail interpolé |
| `livret_ledru_rollin_m8` | 6 à 7,5 | 12,14 | +4,64 | quai supposé |
| `livret_chemin_vert_m8` | 6 à 7,5 | 11,01 | +3,51 | quai supposé |
| `livret_pont_neuf_m7` | 6 à 7,5 | 10,67 | +3,17 | heuristique |
| `pm_profondeur_rer_e_min` | plus de 30 m | 27,68 | −2,32 | quai à la cote de l'étude d'impact (11,77 NGF) ; borne « gare », référence non dite |
| `aus_profondeur_m10` | 10 m ± 3 | 8,33 | −1,67 | dans le sigma écrit |

**Niveaux nommés de Saint-Lazare M14.** Écrit : rue 0, salle -4, quais -5. Modèle : rue 32,01, salle 24,33, quai 12,80.
- La rue et la salle sont à 7,68 m pour quatre niveaux écrits (1,92 m par niveau).
- La salle et le quai sont à 11,53 m pour un seul niveau écrit.
- Une numérotation régulière est donc incompatible avec le modèle. Le quai est à une cote de document ; le level -3 suit l'échelle. Signalé, non corrigé.

**Niveaux nommés de Pont Cardinet.** Écrit : rue 0, salle -1, quais -3. Modèle : 10,34 m entre la rue et la salle, 20,67 m entre la rue et les quais.
- La rue Cardinet est un pont au-dessus des voies : un étage n'y a pas de hauteur régulière.
- Rapporté, pas un désaccord.

Dans le mètre ou dans la plage :
- Auber (−0,02), Stalingrad (−0,21) ;
- Kléber, Dugommier, Filles du Calvaire (+0,21), Saint-Sébastien-Froissart (+0,92), Jacques Bonsergent, Pasteur, Saint-Marcel ;
- fouille de Gare de Lyon, fond de boîte de Porte Maillot ;
- les 11 ordres (tous tenus) et les 3 ordres connus ajoutés.

## 5. Faits pour les altitudes du rail : listés, NON intégrés

Profondeur du quai au canonique, sous le relief IGN au centre du quai. Ce n'est pas le sol de l'échelle du pôle, d'où de petits écarts avec la section 4.

| fait | station, ligne | écrit | quai du modèle (méthode) | écart |
|---|---|---|---|---|
| 0396 | Danube M7bis | 6 à 7,5 | 20,43 (interpolation) | **+12,93** |
| 0316 | Montgallet M8 | 6 à 7,5 | 17,88 (heuristique, quai supposé) | **+10,38** |
| 0386 | Sully-Morland M7 | 6 à 7,5 | 15,30 (heuristique, quai supposé) | **+7,80** |
| 0385 | Pont Marie M7 | 6 à 7,5 | 14,51 (heuristique, quai supposé) | **+7,01** |
| 0308 | Félix Faure M8 | 6 à 7,5 | 13,27 (interpolation) | **+5,77** |
| 0383 | Pont Neuf M7 | 6 à 7,5 | 12,53 (heuristique) | **+5,03** |
| 0314 | Ledru-Rollin M8 | 6 à 7,5 | 12,29 (heuristique, quai supposé) | **+4,79** |
| 0312 | Chemin Vert M8 | 6 à 7,5 | 11,20 (heuristique, quai supposé) | **+3,70** |
| 0303 | Bel-Air M6 | ≤ 6 (très peu profonde) | 9,24 (heuristique) | **+3,24** |
| 0304 | Picpus M6 | ≤ 6 | 8,33 (heuristique, quai supposé) | **+2,33** |
| 0311 / 0367 | Saint-Sébastien-Froissart M8 / Richard-Lenoir M5 | 6 à 7,5 / ≤ 6 | 8,65 / 7,11 | +1,15 / +1,11 |
| 0246 et 0341 (un seul texte) | Gare d'Austerlitz M10 | 10 m | 8,73 (heuristique) | −1,27 (sigma 3 recommandé) |
| 0369 | Quai de la Rapée M5 | dénivelé de 1,3 m depuis la rue d'accès | quai 0,74 m au-dessus du relief | −2,04 : ne pas convertir (rue d'accès, place Mazas) |
| 0012 / 0147 / 0043 | La Défense RER E / Porte Maillot RER E | plus de 36 / plus de 30 / fond de 35 | 22,12 / 28,32 | bornes de la gare, pas des ancrages |
| 0267 | Stalingrad M2 | viaduc à plus de 5 m | quai 4,18 m au-dessus du relief | borne minimale ; rail heuristique trop bas (Vérificateur) |
| 0098, 0413, 0250 | Auber, Gare de Lyon (fouille, M1 « à fleur de sol ») | 30 / 23 au plus / qualitatif | 30,43 / tenu / 7,57 | compatibles |

Compatibles à moins de 1 m : Kléber, Boissière, Pasteur, Edgar Quinet, Raspail, Saint-Jacques, Dugommier, Filles du Calvaire, Porte de Charenton, Jacques Bonsergent, Oberkampf, Bréguet-Sabin, Saint-Marcel, Campo-Formio, Corentin Cariou, Cadet, Le Peletier.

Sans quai au modèle : Corvisart (station aérienne).

À ne pas utiliser (Vérificateur) : 0039 (43 m), 0144 (30 m), 0330 (plus de 20 m), 0050 (projet), 0053 (variante).

## 6. Tri des 493 faits (`data/interim/interior-modeler/contributions_agy_sorting.json`)

| décision ou motif | n |
|---|---|
| intégré (cité par une table ou un ordre connu) | 88 |
| aucun objet OSM rapprochable avec sûreté ni mécanisme pour le placer | 137 |
| projet, variante, historique, hypothèse (pas l'existant) | 72 |
| inventaire d'équipements SNCF sans position (Magenta 41, Gare de Lyon 19) | 60 |
| présence d'équipement ou quai en courbe (livrets), sans position | 52 |
| altitudes du rail (section 5) | 24 |
| station sans intérieur exporté | 19 |
| dimension d'un tunnel ou d'un ouvrage de ligne | 15 |
| Châtelet-Les Halles (pilote) | 9 |
| doublon (même page sous deux adresses) | 4 |
| motifs particuliers (numérotations non fiables, liaisons absentes d'OSM, Pyramides, rotonde, Madeleine) | 13 |

Les 137 du premier motif se répartissent ainsi :
- Gare de Lyon 32 ;
- La Défense 19 ;
- Saint-Lazare-Auber 15 ;
- Montparnasse 14 ;
- Gare de l'Est 13 ;
- Austerlitz 9 ;
- Saint-Michel 7 ;
- divers 28.

## 7. Liaisons manquantes (écrites, non tracées)

- **Porte de Saint-Ouen :** escalier mécanique du quai M13 direction Saint-Denis vers la sortie 3. OSM n'a pas de quai M13 : seuls des quais supposés existent.
- **Saint-Lazare M14 :** ascenseurs entre le quai, la salle -4 et la Cour de Rome.
- **Nation :** escalier mécanique de la sortie 4.
- **Denfert-Rochereau :** ascenseur du quai RER B nord vers la sortie 4.
- **Raison commune :** l'objet est absent d'OSM, et les correspondances documentées ne savent pas tracer un ascenseur supposé.

## 8. Doutes et choix

- **Doublons :** une page publiée sous deux adresses n'est citée qu'une fois (Saint-Lazare M14 : 0224 gardé, 0538 écarté). Pour Austerlitz, 0246 et 0341 sont cités ensemble, mais comptés comme un seul texte.
- **Ordre RER A sous M3 :** il n'est pas jugé par l'échelle, parce que le pôle a une échelle par station et aucun journal d'ordre. Le contrôle écrit le juge : tenu.
- **Contrôles en profondeur :** ils comparent au sol de l'échelle (relief IGN), pas à la rue d'accès ni à la dalle. C'est la cause probable des écarts de La Défense.
- **Provenance dans `doc_text` :** les fiches citant beaucoup d'apports s'allongent (Pont Cardinet : 7 citations).

## 9. Commandes (état final)

| commande | code | sortie |
|---|---|---|
| `uv run python -m pipeline.export.hub_interiors` | 0 | `196 pôles exportés, 201 sans intérieur (31 s)` ; `pôles : 6322 objets ({'couloir': 3424, 'escalier': 1403, 'escalier_mecanique': 684, 'salle': 566, 'ascenseur': 245}), 16783 altitudes, 9541 nœuds, 14026 arcs` |
| `uv run python -m pipeline.export.contributions_agy_sorting` | 0 | `493 faits : non intégré 405, intégré 88` ; `rattachés : 102 sur 139 sans station_id` |
| `uv run python -m pipeline.export.canonical` | 0 | – |
| `uv run python -m pipeline.checks` | 0 | `0 violations` |
| `uv run pytest tests -q` | 0 | `575 passed, 1 skipped, 52 warnings in 24.45s` |

Avant mon travail, la suite donnait `1 failed, 559 passed, 1 skipped`.
- L'échec était `tests/acceptance/test_v0.py::test_c7_carte_construite_et_captures` (`KeyError: 'catacombes'`), du ressort de l'autre Modeleur.
- Il passe maintenant, après la régénération du canonique.
- Mes 16 tests s'ajoutent aux 559.

## 10. Fichiers

**Code :**
- `pipeline/export/hub_interiors.py` :
  - provenance, garde, `z_reference` ;
  - contrôles écrits et section du rapport ;
  - 3 ordres connus.
- `pipeline/export/contributions_agy_sorting.py` (nouveau).

**Tables :**
- `data/interim/hubs/written_checks.yaml` (nouvelle, 35 contrôles).
- `documented_annotations.yaml` : `sl_salle_m14` nouvelle, 7 entrées complétées, un contrôle de 25 m.
- `documented_halls.yaml` : 3 entrées complétées.
- `documented_connections.yaml` : 7 entrées complétées, `pso_quai_saint_denis_sortie_3` nouvelle.

**Tests :** `tests/test_contributions_agy_hubs.py` (nouveau, 16 tests).

**Sorties régénérées :**
- `data/interim/hubs/hubs.json` ;
- `data/interim/parts/*_hubs.parquet` ;
- `reports/hub_interiors.md` ;
- `data/canonical/*` ;
- `data/interim/interior-modeler/contributions_agy_sorting.json`.
