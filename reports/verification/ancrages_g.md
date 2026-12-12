# Vérification du lot gc42_m3 (Génie civil t. XLII, 1903, pl. XXV et fig. 8) : ancrages G

Date : 2026-12-12. Vérificateur à contexte neuf. Lot : `data/interim/depth-hunter/gc42_m3.jsonl`, 20 lignes, contrôlées à 100 %.
Verdicts : `reports/verification/ancrages_gc42_m3.json`.

## Méthode

- Bruts : `vue456.jpg`, `vue457.jpg`, `vue460.jpg` et `vue462.jpg`, avec les SHA-256 contrôlés (OK). Les bruts n'ont pas été modifiés.
- Les découpes ont été refaites de zéro, sans réutiliser celles du lecteur : `<dossier temporaire de session>/verif_gc42_b/`.
  Elles sont pivotées de 90° et agrandies 2,5 à 8 fois. Chaque cote rouge a été lue avant d'être comparée à la valeur du lecteur.
- Chaque maillon de la chaîne palier / pente / longueur a été relu. Les cellules de la rangée « Paliers, pentes et rampes » ont été mesurées
  au pixel (bords des cellules par profil de colonnes) : 107 px pour 100 m, calés sur le palier de République (280 px pour 262 m).
- J'ai vérifié que l'axe de chaque station (repère K.x) tombe sur le palier dont on prend la cote.
- Texte OCR p. 377-383 : liste des 17 stations, ordre de superposition à l'Opéra, cote 20,13 à 16 m sous le sol, quais de la station
  inférieure à 15 m, passages sous les lignes 4 et 2.
- Vraisemblance : sol IGN au point de chaque station × ligne (`data/interim/model/rail_stations.parquet`, colonne `ground`).

## Résultat

| Verdict | Nombre | Identifiants |
|---|---|---|
| accord | 15 | b_001 à b_006, b_008 à b_014, b_016, b_017 |
| desaccord | 1 | b_007 (Sentier) |
| invérifiable | 4 | b_015 (Martin-Nadaud), b_018 (M5 République), b_019 (M4 Sébastopol), b_020 (M2 Ménilmontant) |

- **Désaccords de lecture : 0 sur 20 (0 %).** Les 20 nombres relus sont ceux du lecteur. Villiers se lit 39.0? : le dernier chiffre est illisible, et les deux chaînes donnent 39,06.
- Le seul désaccord porte sur l'usage : Sentier est un doublon moins fiable d'une cote d'exécution déjà vérifiée.
- Les 4 invérifiables sont des lectures justes, mais pas des ancrages de station.
- **Lot accepté** : il est sous le seuil de 10 % de section 12 et n'est pas à refaire.

## Corrections

- **Parmentier (b_012)** : la valeur est juste, mais l'explication du lecteur est fausse. La chaîne par le canal ferme exactement si l'on lit
  la descente **40/155** et non 40/165. Les mesures de cellule le confirment : 165 px, soit 154 m, pour la descente ; 53 m pour le palier
  de 50 m ; 288 m pour la rampe de 289 m. On a donc 23,52 − 6,20 = 17,32, puis + 11,56 = 28,88. La réserve « chaîne non fermée à 0,4-0,8 m » est levée.
- **Sigmas des lignes 7 et 8 à l'Opéra** : 0,5 m est trop serré. Correction à 1,1 (M7) et 1,6 (M8), soit 10 % de la profondeur (section 7).
- **Sigmas ligne 3** : le lecteur a mis 0,2 m. Le pipeline relève de toute façon un ancrage « projete » à 1,0 m au moins. La règle des 10 % ne dépasse
  ce plancher qu'aux stations profondes, d'où les corrections Villiers 1,1, République 1,3 et Parmentier 1,4.
  Les témoins d'exécution montrent un écart projet-exécution très faible sur cette ligne : Opéra 0, Sentier 0,08, Gambetta 0.
  Le plancher de 1,0 m est donc prudent.

## Points d'attention demandés

- **Villiers** : on garde 39,06. Les deux chaînes indépendantes donnent 39,06, et l'écart possible de 0,02 m est négligeable.
  La profondeur de 10,75 m sous l'IGN est anormale pour la ligne, mais le texte l'explique : les voies de la ligne 3 ont été abaissées sous la Circulaire.
- **Sentier** : pour l'ouvrage actuel, c'est la cote **29,63** d'Hervieu qui fait foi. C'est une cote d'exécution sur le plan de la station construite,
  recoupée par le quai 30,48 − 0,85. La cote 29,71 est celle du projet de 1903. La ligne b_007 est à écarter comme doublon moins fiable.
  Elle ne pèserait presque rien dans la médiane, qui resterait à 29,63, mais elle n'apporte rien.
- **Martin-Nadaud** : la lecture est juste (74,92, et la chaîne vers Gambetta ferme à 75,27). Comme la station n'a pas d'identifiant, ce n'est pas un ancrage.
  Aucune cote de la planche n'est attribuée à `gambetta` M3, ce qui est conforme.
- **Attributions 1903 → actuel** : les attributions sont justes.
  - Av. de Villiers → villiers ; Place de l'Europe → europe ; Gare St-Lazare → saint_lazare ; Rue Caumartin → havre_caumartin.
  - Rue St-Denis → reaumur_sebastopol, quais **M3** ; Arts-et-Métiers → arts_et_metiers, quais **M3** et non M11.
  - Rue du Temple → temple ; Place de la République → republique, quais **M3**.
  - Bd de Ménilmontant → pere_lachaise, quais **M3** (la ligne 2 passe dessous).
  - Chaque axe tombe sur le palier de la cote retenue.
- **Opéra M7, 25,23** : la valeur **confirme** l'ancrage Biette m05_m09_a006 (« au point de croisement, à 11 mètres environ » : 36,2 − 11 = 25,2).
  Le fait texte m01_m04_f044 (Mémoires ICF) donne aussi 25,23. C'est le même point et le même projet, donc un doublon en substance, mais la cote écrite est plus précise.
  Biette converti avec le sol IGN du point M7 du modèle (34,78) donne 23,78, soit 1,45 m trop bas : la médiane (≈ 24,5) sera biaisée.
  Je recommande que 25,23 prime, ou que la conversion de Biette prenne le sol de la place (≈ 36,2).
  Le niveau a été figé dès 1903-1904 par l'ouvrage commun construit avec la ligne 3. Il reste une réserve : la valeur est prise au croisement,
  et non à l'axe de la station de la ligne 7 (fig. 5 : la station suit l'avenue de l'Opéra).
- **Opéra M8, 20,13** : elle est recoupée trois fois : par le texte de la même page, par la pl. XXV et par « quais à 15 m » (station inférieure, p. 382).
  Il n'y a pas d'ancrage concurrent, car « plus de 16 m » a été jugé être une borne.
- **Valeurs annexes** : les trois sont invérifiables comme ancrages de station.
  - M5 30,12 : c'est un projet, pris au croisement ≈ 35 m à l'est de l'axe M3. Le point M5 du modèle est à ≈ 110 m.
  - M4 28,78 : c'est un projet. L'objet est incertain : le « r » minuscule peut désigner le rail ou le radier. Le point est au croisement, ≈ 80 m de l'axe M3, et le point M4 du modèle est à ≈ 60 m.
  - M2 45,07 : la ligne existait. La valeur est prise au croisement. Le texte dit les stations « voisines » et non superposées, et le point M2 du modèle est à ≈ 110 m.
  - Ces trois valeurs servent au mieux de contraintes d'ordre vertical (M5 et M4 au-dessus de M3, M2 dessous) ou de points de tunnel.
  - Le document ne dit pas si le tracé exécuté des lignes 4 et 5 reprend ces cotes, et le dépôt ne permet pas de l'établir.

## Vraisemblance (sol IGN)

Aucun écart de plus de 2 m entre le terrain de la planche et le sol IGN. Les plus grands :

| Station | Écart terrain planche − IGN | Explication |
|---|---|---|
| Europe | 1,5 m | place sur pont au-dessus des voies |
| Opéra M7 | 1,44 m | point du modèle à ≈ 90 m de la place |
| M2 au croisement | 1,2 m | — |
| Ailleurs | 0,9 m au plus | — |

Profondeurs du rail sous l'IGN :

- 6,2 à 6,9 m sur la partie centrale : Saint-Lazare, Caumartin, Quatre-Septembre, Bourse, Sentier, Arts-et-Métiers, Temple, Père Lachaise.
- 8,1 m à l'Europe.
- 9,1 à 10,8 m à Villiers, Saint-Denis et Saint-Maur : abaissement à Villiers, dépression sous la ligne 4, rampe vers Ménilmontant.
- 13,4 à 13,5 m à République et Parmentier : passage sous le canal.
- Opéra : 9,5 m pour M7 et 15,5 m pour M8.

Tout est vraisemblable.

## Étiquettes

- `preuve: cote_sur_plan` : juste pour les 20 lignes. Ce sont des cotes écrites, et non des mesures du dessin.
- `etat: projete` : juste pour la ligne 3 (planche de projet), ainsi que pour les lignes 4, 5, 7 et 8. `existing` est juste pour la ligne 2.
- `republiable: non` et `repere_altitude: nivellement de l'époque (non converti)` : conformes.
- Aucune étiquette fausse.

## Tests

`uv run pytest -q` : **38 passed, 2 warnings in 3.03s**. Les avertissements sont des dépréciations OSQP, `polish` et `raise_error`.

Historique de `tests/acceptance` depuis la création (b0fb43e) : un seul fichier modifié, `test_v0.py`, en 5 lignes. Chaque changement remplace `p.type`
par `p["type"]` : c'est un accès de colonne équivalent, sans seuil relevé ni assertion retirée. Aucun `skip` ni `xfail` dans les tests d'acceptation.
Il y a deux `pytest.skip` conditionnels hors acceptation, dans `test_relief.py` et `test_adapters_osm.py`, quand les données sont absentes.
Rien n'a été modifié dans `tests/` depuis le dernier commit.
