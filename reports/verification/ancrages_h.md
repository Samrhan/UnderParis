# Vérification de la vague 4 : lots v4_m08_m10 et v4_rer_bd_m7_m12 (ancrages H)

Date : 2026-12-12. Vérificateur à contexte neuf. Contrôle à 100 % : 2 + 11 lignes.
Verdicts : `reports/verification/ancrages_v4_m08_m10.json` et `reports/verification/ancrages_v4_rer_bd_m7_m12.json`.
Découpes et mesures : `<dossier temporaire de session>/verif_v4_a/`. Chaque valeur a été relue sur l'image
native ou dans le texte en cache avant d'être comparée à celle du chasseur. Aucun accès réseau. Aucun fichier modifié hors de `reports/`.

## Résultat

| Lot | Lignes | Accord | Désaccord | Invérifiable | Erreurs de lecture |
|---|---|---|---|---|---|
| v4_m08_m10 | 2 | 1 (Javel) | 0 | 1 (Mirabeau) | 0 |
| v4_rer_bd_m7_m12 | 11 | 4 (x_001, x_002, x_003 avec correction d'objet ; x_007 Pigalle) | 6 (x_004, x_005, x_006, x_008, x_009, x_010) | 1 (x_011) | 0 |

- **Taux d'accord** : 50 % (1/2) pour le premier lot, 36 % (4/11) pour le second.
- **Erreurs de lecture : 0 sur 13.** Toutes les cotes et citations sont exactes, mot pour mot : 27.00, 25.30, (21.28), (11.07), (19.32), 13 m, 25 m, 12 m, 30 Meter, 24 m.
- **Recommandation : ni l'un ni l'autre lot n'est à refaire.** Le seuil de 10 % porte sur les erreurs de lecture, et il n'y en a aucune. Les désaccords portent sur
  l'usage : étiquette de preuve, rattachement à une station, valeurs de projet. Ils retirent les faits concernés des ancrages sans mettre la lecture en cause.

## Causes des désaccords

1. **Étiquette fausse sur trois valeurs déduites** (x_004, x_005, x_006 : rail = dessous du tube + 1,22). Elles portent `preuve: cote_sur_plan`.
   `anchors.py` (l. 176-177) les classerait en `elevation_document`. Il ne lit pas `evidence` dans `correction`, et le champ `methode: deduction` n'est lu
   nulle part : le pipeline ne sait pas porter la bonne étiquette, d'où le désaccord. Les notes disent bien « Valeur DÉDUITE ».
   Les valeurs elles-mêmes sont justes (voir la règle plus bas).
2. **Rattachement à une station faux** (x_004 → `assemblee_nationale`, x_006 → `concorde`) : ces points sont des bouts de tube, hors des stations.
   Pour x_001 et x_003, la lecture est juste mais l'objet « radier » aurait été converti à + 0,7 m au lieu de + 1,25. Correction
   `objet_mesure: dessous_tube` : le pipeline les écarte alors des ancrages de station (« pas un ancrage du rail ») sans perdre la valeur.
3. **Valeurs de projet de 1911 contredites par l'ouvrage réalisé** : Abbesses 25 m (x_008), Lamarck 12 m (x_009). Les quais actuels sont à 36 m et
   à 25 m sous l'entrée (Wikipédia FR, avec référence). Les deux écarts vont dans le même sens, de 11 à 13 m : la ligne a été approfondie sous la butte après 1911.
4. **Wikipédia DE non sourcée** : Abbesses 30 m (x_010) contredit la même page (36 m). Lamarck 24 m (x_011) est une variante non sourcée du même fait
   que les 25 m déjà ancrés. Si on les retenait, la médiane dégraderait un ancrage solide. Pour mémoire, le pipeline écarte de la même façon un verdict
   « invérifiable » et un verdict « desaccord ».

## Points demandés

- **Mirabeau (27,00)** : la lecture est juste et la chaîne ferme exactement. Dans le dessin de 1911, c'est bien la voie à quai : le palier est à 0 ‰ sur 72,40 m,
  et l'autre voie, à 40 ‰, s'écarte de 72,4 × 0,04 = 2,9 m, ce qui correspond aux « 3 metres apart » de The Builder. Le palier « RUE MIRABEAU » est la station
  du projet de 1911. Mais la fig. 1 de la même planche le place à l'ouest de la rue Wilhem, alors que la station actuelle est à l'est de cette rue : entre la rue Wilhem
  et la place de Barcelone selon Wikipédia FR, avec une sortie sur l'avenue de Versailles, ce que confirment le quai et les entrées OSM.
  Le terrain écrit (35,77 / 35,24) se retrouve sur le sol IGN 150 à 200 m plus à l'ouest que le quai OSM. L'écart de 2 m avec le sol du modèle vient donc de
  la position, et non du repère. À l'emplacement actuel, le profil de 1911 est en pente de 40 ‰, et le niveau construit pourrait être plus bas de plusieurs mètres.
  À Javel, la comparaison avec OSM donne aussi un écart d'environ 90 m. Les sources en cache ne permettent pas de trancher. Verdict : **invérifiable**.
  Si l'on veut quand même s'en servir, il faut un sigma d'au moins 3 m.
- **Javel (25,30)** : le palier 0 se poursuit après la fin du lot, jusqu'à l'axe « RUE DE JAVEL » et au-delà. La distance de 39 m ne compte donc pas,
  puisque la cote vaut pour tout le palier. La station existait en 1911, et sa place dans la « rue Frémicourt prolongée » (avenue Émile-Zola) concorde
  avec Wikipédia. Verdict : **accord**, sigma 1,0. Le rail est à 7,0 m sous le sol IGN et 3,6 m sous les rails du RER C ; le modèle (16,4) remontera d'environ 9 m.
- **Règle « rail = dessous + 2,62 − 1,40 »** : je l'ai mesurée moi-même sur la fig. 3 de La Revue électrique (vue087.jpg). Le cercle extérieur
  ajusté a un rayon de 831,7 px, soit 317 px/m pour 5,240 ; l'écartement 1.440 (457 px) donne la même échelle. De l'axe au plan de roulement, il y a
  1,37 ± 0,05 m : « 1.400 » est confirmé, et « 1.600 » est exclu, car le rail tomberait dans les traverses. On obtient rail = dessous + 1,25 ± 0,05,
  contre + 1,22 pour le chasseur. La règle est légitime : c'est le même ouvrage (traversée Berlier, deux tubes à voie unique de 5 m intérieur et 5,24 m extérieur)
  et la même section courante en fonte. Van Bonn confirme que la ligne basse de sa fig. 2 est le dessous du tube. Le sigma de 0,5 est honnête : il couvre
  le repère ancien, l'extérieur ou l'intérieur de l'anneau (0,12 m) et la mesure (0,05 m).
- **Assemblée nationale** : 21,28 → rail ≈ 22,5 vaut pour l'origine des tubes, environ 25 m au-delà du pignon de la station, et non pour la station.
  Le document établit seulement : fond de fouille de la station 22,10, extrados 29,40, chaussée 33,10, fond de fouille de la chambre de raccordement 20,145.
  On en tire rail de la station > 22,10. Le modèle (17,8) est donc trop bas d'au moins 4 m. Même constat à Concorde M12 : le modèle est à 17,7, alors que
  le rail est à 20,6 à l'arrivée des tubes, avec la station plus haut.
- **Pigalle M12, 13 m** : ce sont des quais, dans une station réalisée (ouverte le 8 avril 1911, article du 28 juillet 1911, verbe au présent).
  Verdict : **accord**. Rail ≈ 48,6, soit 7,7 m sous la ligne 2, ce qui est cohérent.

## Points de tunnel utilisables (traversée Assemblée nationale - Concorde, M12, deux tubes à voie unique)

Rail = dessous du tube lu (accord) + 1,25 (mesure sur la fig. 3). C'est une déduction, à étiqueter comme telle dans `tunnel_points.py`, qui pour l'instant
ne lit que le lot m01_m04 et met `methode: "cite"`. Il ne faut pas reprendre la règle « radier + 0,7 ».

| Point | Dessous du tube (lu) | Rail (déduit) | Sigma | Position |
|---|---|---|---|---|
| v4_x_001 / x_004 | 21,28 | 22,53 | 0,5 | Origine des tubes, sous le bd Saint-Germain côté Seine, environ 25 m au-delà du pignon nord de la station Assemblée nationale |
| v4_x_002 / x_005 | 11,07 | 12,32 | 0,5 | Point bas sous le lit, environ 80-90 m du mur du quai d'Orsay, un peu au-delà du milieu du fleuve (largeur 150 m) ; repère `seine:assemblee_nationale:concorde` |
| v4_x_003 / x_006 | 19,32 | 20,57 | 0,5 | Arrivée des tubes sous la place de la Concorde, au pignon de l'ouvrage de raccordement, avant la station Concorde M12 |

Sur le placement : le chasseur situait le point bas « à environ 150 m de la rive gauche ». C'est faux : la barre de 150 m de la figure mesure la largeur du fleuve.
Il est aussi possible de placer un point de tunnel sur la ligne 10 : point bas à 14,75 (rail coté, 75 m de palier sous le lit de la Seine, près du pont
Mirabeau). Il figure dans les faits du lot v4_m08_m10 ; il n'a pas été vérifié ici, car il est hors des deux lignes d'ancrage.

## Tests

`.venv/bin/python -m pytest -q` : `38 passed, 2 warnings in 3.24s`. Les tests d'acceptation (`tests/acceptance`) n'ont été
ni sautés, ni marqués xfail, ni assouplis depuis leur création. Le seul changement d'assertion remplace `.type` par `["type"]`, ce qui est équivalent.
