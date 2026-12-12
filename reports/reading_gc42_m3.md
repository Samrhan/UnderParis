# Lecture du Génie civil t. XLII, pl. XXV (ligne n° 3, Villiers - Gambetta) et fig. 8 de la vue 460

Date : 2026-12-12. Source : `archiveorg_geniecivil4219unse` (bruts non modifiés). Sortie :
`data/interim/depth-hunter/gc42_m3.jsonl`, 20 lignes (`gc42_b_001` à `gc42_b_020`) : 15 cotes de rail de la
ligne 3 et 5 cotes d'autres lignes. Toutes portent `republiable: non` et `repere_altitude: nivellement de l'époque (non converti)`.
Les lignes ont un champ `confidence` en plus des champs du lot `relecture_hervieu` (la consigne le demande).

## Méthode

- Découpes PIL (`uv run --with pillow`) dans `<dossier temporaire de session>/gc42_m3/crops/` :
  - `st_<station>_ctx.png` : tableau non pivoté (x de l'axe ± 330 px, rangée des distances jusqu'à celle des paliers), agrandi 1,4 fois ;
  - `st_<station>_val.png` : rangée des ordonnées pivotée de 90°, agrandie 2,2 fois ;
  - `z_*.png` : chiffres douteux agrandis 5 à 7 fois (`z_vil`, `z_stl`, `z_cau`, `z_bou`, `z_am`, `z_eur`, `z_men`, `z_nad`, `z_l2`, `z_l5`, `z_l48`, `f8_z1`, `f8_z2`, `f8_z3`).
  - Scripts : `crop.py`, `st.py`, `meas.py` (mesure du rail sur le dessin), `terr.py`, `write.py` (écrit le jsonl).
- Rangées du tableau (y en pixels) : bande du haut, vues 456 et 457 : ordonnées y 2140-2235, paliers y 2290-2335 ;
  bande du bas, vue 456 : ordonnées y 4050-4142, paliers y 4170-4200 ; panneaux du bas, vue 457 : ordonnées y 4070-4150.
- La légende (vue 456, x 300-1300, y 2150-2440) confirme que les cotes rouges sont les « Ordonnées du Projet (cotes du rail) »
  et les noires les « Ordonnées du terrain ».
- L'axe de chaque station est donné par la rangée « Distances entre Stations » (K.0,208.50 … K.7,197.50).
  La cote de la station est celle du palier (pente 0) qui contient l'axe.
- Contrôle (a) : toute cote de rail est rejointe par la précédente avec la pente et la longueur écrites (‰ x m).
  Une seule chaîne ne ferme pas : le passage sous le canal (voir Parmentier). Contrôle (b) : la cote retrouvée sur le dessin (ci-dessous).
  Contrôle (c) : texte OCR (17 stations, rampes de 4 %, 20,13 à 16 m sous le sol de l'Opéra, quais de la ligne 2 à 13 m sous le sol au boulevard de Ménilmontant).
  Contrôle (d) : les témoins.

## Échelles et plan de comparaison (vérifiés)

- Longueurs : 107,2 px pour 100 m (hectomètres 6 à 9 de la bande du bas), soit 1/12 500 à environ 340 dpi.
- Hauteurs : 26,1 à 27,3 px par mètre (République/Parmentier, Saint-Maur/Ménilmontant), soit 1/500 (26,8 px/m attendus).
- Plan de comparaison : trait bleu sous le tableau (y≈2439 sur la vue 456 en haut, 2456 sur la vue 457 en haut, 4351 sur la vue 456 en bas, 4358 sur la vue 457 en bas).
  Il vaut 0.00 sur la bande du haut et sur la bande du bas jusqu'au ressaut x≈2430 (vue 456), puis 20.00 (étiquette bleue x≈1980-2000), et 40.00 sur les panneaux de Gambetta (vue 457).
- Contrôle (b) : on prend le bord supérieur de la bande rouge basse (le rail ; la bande haute est l'extrados, environ 5,7 m plus haut) et on recalcule le plan de comparaison à partir de chaque cote lue.
  On retrouve -0,15 à +0,3 m pour le plan 0.00 (Parmentier : +0,56), 20,5 à 20,7 pour le plan 20.00, et 39,8 pour le plan 40.00.
  Le dessin confirme donc chaque cote à mieux que 0,7 m : il écarte une erreur sur le chiffre des unités ou des dizaines, pas sur les décimales, que contrôle la chaîne (a).

## Tableau station par station (ligne 3, projet de 1903)

Profondeur = terrain - rail, valeur dérivée. La position x est celle des nombres rouges lus dans la vue.

| # | Nom écrit (pl. XXV) | station_id | Vue, x des cotes lues | Rail | Terrain à l'axe | Prof. | Contrôles | Conf. |
|---|---|---|---|---|---|---|---|---|
| 1 | Av. de Villiers (K.0,208.50) | villiers | 456 : 2836 | 39.06 (dernier chiffre 6 ou 8) | ≈50,0 interpolé | ≈11,0 | a (deux chaînes donnent 39,06), b | 0,8 |
| 2 | Place de l'Europe (K.0,841.50) | europe | 456 : 3330, 3395 | 36.74 | 43.34 | 6,6 | a, b, c (rampe de 4 %) | 0,9 |
| 3 | Gare St-Lazare (K.1,280.50) | saint_lazare | 457 : 175, 215, 385 | 25.58 | ≈32,1 | 6,5 | a, b | 0,9 |
| 4 | Rue Caumartin (K.1,636.50) | havre_caumartin | 457 : 618, 704, 757 | 26.48 | ≈33,0 | 6,6 | a, b, d | 0,9 |
| 5 | Place de l'Opéra (K.1,984.50) | opera | 457 : 910, 1062, 1128 | 29.73 | 36.15 / 36.18 | 6,4 | = témoin ; non rendu | – |
| 6 | Rue du 4-Septembre (K.2,399.50) | quatre_septembre | 457 : 1451, 1525, 1640 | 28.14 | ≈35,3 | 7,2 | a, b | 0,9 |
| 7 | Place de la Bourse (K.2,759.50) | bourse | 457 : 1846, 2034 | 28.73 | ≈35,7 (chiffre mal imprimé) | ≈7,0 | a, b | 0,9 |
| 8 | Rue du Sentier (K.3,149.50) | sentier | 457 : 2271, 2353, 2382 | 29.71 | 37.35 | 7,6 | a, b ; témoin 29,63 | 0,85 |
| 9 | Rue St-Denis (K.3,546.50) | reaumur_sebastopol | 457 : 2639 à 2953 (5 fois) | 24.28 | ≈34,9 | 10,6 | a, b, c | 0,9 |
| 10 | Arts-et-Métiers (K.3,900.50) | arts_et_metiers | 456 : 552, 648 | 27.40 | ≈35 ± 0,7 | ≈7,5 | a, b | 0,9 |
| 11 | Rue du Temple (K.4,231.50) | temple | 456 : 943, 1027, 1050 | 27.40 | 34.50 | 7,1 | a (palier de 450 m commun), b | 0,9 |
| 12 | Place de la République (K.4,553.50) | republique | 456 : 1218, 1298, 1490 | 23.52 | 37.37 | 13,9 | a, b | 0,9 |
| 13 | Avenue Parmentier (K.5,274.50) | parmentier | 456 : 2032, 2135, 2208 | 28.88 | ≈43,3 | 14,4 | a (côté aval seulement), b | 0,85 |
| 14 | Rue St-Maur (K.5,691.50) | rue_saint_maur | 456 : 2491, 2507, 2575, 2670 | 39.16 | ≈48,7 | 9,5 | a, b | 0,9 |
| 15 | Bd de Ménilmontant (K.6,229.50) | pere_lachaise | 456 : 3134, 3191 | 51.28 | ≈57,3 | 6,0 | a, b | 0,9 |
| 16 | Place Martin-Nadaud (K.6,965.50) | (vide) | 457 : 253, 360 | 74.92 | ≈85,8 | 10,9 | a (vers Gambetta), b, d | 0,85 |
| 17 | Place Gambetta, arrivée (K.7,197.50) et départ (K.7,192.50) | – | 457 : 418, 553, 612, 876 ; panneau 2 : 1150, 1237, 1325, 1569 | 75.27 | ≈86,6 | ≈11,3 | = témoin ; non rendu | – |

Chaîne complète des cotes de rail (‰ / m, telles qu'écrites) : boucle 33.46, 0/50, +40/140 → Villiers 39.06, 0/113, -5/464 → Europe 36.74, 0/162,
-40 → St-Lazare 25.58, 0/195, +4,1/221 → Caumartin 26.48, 0/135, +23,2/140 → Opéra 29.73, 0/201, -20,3/66 → 28.39, -8,4/56 → 27.92, 0/50,
+1,9/115 → 4-Septembre 28.14, 0/163, +3/197 → Bourse 28.73, 0/172, +4,5/218 → Sentier 29.71, 0/100, -22,9/237 → St-Denis 24.28, 0/281,
+28,9/108 → Arts-et-Métiers et Temple 27.40, 0/450, -23,9/162 → République 23.52, 0/262, -40/165, 0/50, +40/28? → Parmentier 28.88, 0/160,
+40/257 → St-Maur 39.16, 0/160, +40/231 → 48.40, 0/100, +40/72 → Ménilmontant 51.28, 0/135, +40 sur environ 590 m → Martin-Nadaud 74.92, 0/105, +10/35 → Gambetta 75.27, 0/427.
Chaque maillon ferme à 0,02 m près, sauf le passage sous le canal (la chaîne donne 28,12 ou 28,48 selon la lecture de la longueur, 280 ou 289, contre 28,88 lu).

Les terrains « ≈ » sont interpolés entre les deux cotes noires qui encadrent l'axe (positions dans la note de chaque ligne).
À Bourse et à Arts-et-Métiers, le chiffre au droit de l'axe est mal imprimé ; le terrain est indicatif.

## Comparaison aux témoins

| Témoin (Hervieu, ouvrage exécuté) | Pl. XXV (projet 1903) | Écart | Explication |
|---|---|---|---|
| Opéra M3 rail 29,73 | 29.73 (3 fois) ; fig. 8 « Rail (29,73) » | 0 | identique ; ligne non rendue |
| Sentier M3 rail 29,63 | 29.71 (3 fois), refermé par la chaîne des deux côtés | +0,08 | cote de projet contre cote d'exécution (ou point différent) ; les deux sont gardées (gc42_b_007) |
| Gambetta (station de 1905, aujourd'hui 3 bis) rail 75,27 | 75.27 (arrivée et départ) | 0 | identique ; ligne non rendue |

La lecture de la planche s'accorde avec les témoins à 0,08 m près. Le terrain de la planche à l'Opéra (36.15 / 36.18)
s'accorde aussi avec le sol de la fig. 8 (36,22).

## Vue 460, fig. 8 (coupe de l'ouvrage commun de l'Opéra)

- Rail (29,73) : ligne 3, x≈1740-1820, y≈3110 ; identique au témoin, non rendu.
- Rail (25,23) : ligne 7, x≈2330-2570, y≈3240-3265. Le texte donne l'ordre depuis le sol (ligne 3, puis 7, puis 8) ; la profondeur (11,0 m sous le sol à 36,22) concorde avec la Revue de Paris 1906 (« environ 11 m »). Ligne gc42_b_016, sigma 0,5 m (ouvrage en projet).
- Rail (20,13) : ligne 8, x≈2370-2560, y≈3380-3400. Recoupé par le texte de la même page (20,13, 16 m sous le sol) et par la pl. XXV (vue 457, « Ligne N° 8 R.(20.13) »). Ligne gc42_b_017, sigma 0,5 m.
- Les autres cotes de la coupe ne sont pas des rails : (36,22) sol, (32,16), (24,10) dessus des massifs, (15,00) fond des fondations. Elles ne sont pas rendues.

## Valeurs annexes rendues avec réserve

- gc42_b_018, ligne 5 à République, « R.30.12 » (projet ; point de croisement, environ 40 m à l'est de l'axe) : confiance 0,4, sigma 1 m.
- gc42_b_019, ligne 4 au boulevard de Sébastopol, « r.28.78 » (dernier chiffre 8 ou 6 ; projet ; croisement) : confiance 0,4, sigma 1 m.
- gc42_b_020, ligne 2 Nord sous le boulevard de Ménilmontant, « R(45.07) » (existant) : la cote est concordante avec les quais « à 13 mètres au-dessous du sol » du texte p. 382 (vue 462).
  Elle est prise au croisement et non forcément à l'axe de la station de la ligne 2 : confiance 0,6, sigma 0,3 m.

## Écartés ou non rendus, et pourquoi

- Opéra M3 et Gambetta (arrivée et départ) : ils répètent rel_h_001 et rel_h_005.
- Place Gambetta du panneau 2 (K.7,192.50, branche gauche du triangle) : même cote 75.27, même raison.
- Le nombre rouge « 70.99 » sur le trait de la première 74.92 (Martin-Nadaud) : rôle inconnu, non interprété.
- (40.31) et (35.81) près de Villiers : ouvrage d'égout (siphon dessiné en bleu), pas un rail. Canal Saint-Martin (29.54) et (27.20) ; chemin de fer de Ceinture R.(64.65) : hors métro.
- Fond du passage sous le canal (≈16,9 d'après la chaîne) : non écrit en rouge, il n'est donc pas rendu.

## Choix et doutes

- Villiers : la cote imprimée se lit 39.06 ou 39.08. On rend 39,06, valeur que donnent les deux chaînes de pentes indépendantes ; la note le dit.
- Martin-Nadaud : station_id laissé vide. La station a été fermée et son site repris par la station Gambetta de la ligne 3 (1969) ; la consigne interdit d'attribuer la cote à `gambetta`.
  Faut-il une entité pour la station disparue ? À proposer au greffier, ce lot n'en crée pas.
- État : `projected` pour toutes les cotes de la ligne 3 (la planche est un projet ; seul le passage sous le canal y est marqué « partie en cours d'exécution »), et pour les lignes 4, 5, 7 et 8.
  `existing` pour la ligne 2 Nord. Sigma de la ligne 3 : 0,2 m (lecture 0,15 plus l'écart projet-exécution observé au Sentier, 0,08 m).
  La règle « +10 % de la valeur » de la section 7 n'est pas appliquée : la consigne de ce lot fixe la tolérance.
- Pour les cotes « nivellement de l'époque », aucune conversion en NGF n'est faite.
