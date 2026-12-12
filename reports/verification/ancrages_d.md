# Vérification D : ancrages lus par Antigravity sur Hervieu (1903 et 1908)

Contrôle à 100 % (CONSIGNE §12), contexte neuf, sans lancer les tests. Sources : PDF de `data/raw/archiveorg_lechemindefermt0{0,1}biengoog/`.
Vues de travail dans `<dossier temporaire de session>/verif_agy/`. Pixels à 400 dpi, sauf mention contraire.

Constats sur les sources :
- Tome 1 : une image JBIG2 à 600 dpi par page.
- Tome 2, fig. 135, 145 et 174 : le dessin n'est que dans un calque couleur JPX d'environ 150 dpi. Les chiffres y font 4 à 5 px et les rendus à 900-1200 dpi sont interpolés.
- Un OCR djvu existe dans `data/raw` (`*_djvu.txt`). Il a servi à recouper Opéra.

## Lot 1 : agy_planches.jsonl (8 cotes écrites)

| id | lot | relu | verdict |
|---|---|---|---|
| pl_001 Concorde M1 rail | 27,36 | **27,38** (8 : boucle haute pleine) ; géométrie 27,34 | accord (corr. 27,38) |
| pl_002 Opéra M3 rail | 28,70 | **29,73** ; texte p. 346 : « rail … prévu à la cote 29,73 m., sol 35,54 » | désaccord |
| pl_003 Opéra M3 quai | 29,50 | **30,58** (= 29,73 + 0,85) | désaccord |
| pl_004 Sentier M3 rail | 29,52 | **29,63** (rendu ; = quai 30,48 − 0,85) | désaccord |
| pl_005 Sentier M3 quai | 30,48 | 30,48 | accord |
| pl_006 Gambetta rail | 75,27 | 75,27 ; vaut pour la demi-station NE, aujourd'hui M3bis, pas pour la station M3 de 1969 | indécidable (proposé : M3bis) |
| pl_007 Châtelet M1 rail | 28,15 | **28,65** (3e chiffre de pleine largeur) ; géométrie 28,55 | désaccord |
| pl_008 Étoile « Rail 42,60 » | M6 | cote d'un ouvrage à voie unique dessiné sous la station (« … Porte Dauphine (intérieur) ») ; rail de station dessiné ≈ 47,8 | désaccord, à retirer |

Contrôles géométriques sur les fig. 24 et 25, faits avec l'échelle des hauteurs imprimée sur chaque figure :
- Fig. 25 : graduations 0-10 m = 532 px ; plan de comparaison 10,00 = trait souligné y=2425 ; rail de la station y=1502,5. On obtient 27,34, ce qui valide la méthode à ±0,05 m.
- Fig. 24 : graduations = 528,5 px ; plan de comparaison y=2471 ; rail y=1490,5. On obtient 28,55, ce qui exclut 28,15.

La règle du texte (p. 362 : quai à 0,85 m au-dessus des rails) recoupe Opéra et Sentier.

Cohérence avec le champ `ground` (IGN) de rail_stations, profondeur du rail :

| Station | Profondeur | Remarque |
|---|---|---|
| Concorde | 5,9 m | |
| Opéra | 6,1 m | |
| Sentier | 7,0 m | |
| Châtelet | 7,3 m | |
| Gambetta M3bis | 11,9 m | crête de Belleville ; plausible |
| Étoile, avec 42,60 | 14,5 m | hors plage, confirme le désaccord |

Les sols de l'époque recoupés (Concorde 33,6 contre 33,24 IGN ; Opéra 35,54 contre 35,79) montrent que le nivellement de 1900 colle à l'IGN à ±0,4 m. L'étiquette « non converti » reste juste ; l'écart est inférieur au sigma.

**Taux de désaccord : 5/8 = 62 %. Lot rejeté** (à refaire une fois).
- Faits à retirer : pl_008.
- Faits à corriger : pl_002, pl_003, pl_004 et pl_007 (valeurs ci-dessus) ; pl_001 passe à 27,38.
- Gambetta : ne pas l'utiliser pour M3.

## Lot 2 : agy_profils.jsonl (9 mesures graphiques)

a) Traits et stations.
- Les traits sont bien identifiés : trait fin = sol, trait épais haut = voûte, trait épais bas = radier. Le rail est le trait fin (tireté sur la vue 286) juste au-dessus du radier, comme sur les fig. 24 et 25, où il porte le libellé « rail ».
- Attribution des stations correcte : St Paul → M1, Rue Marbeuf → FDR, Av. de l'Alma → George V, Kléber, Boissière et Trocadéro → M6, Blanche, Pigalle et Anvers → M2.
- La planche 286 est photographiée en pans décalés. Le code exclut à juste titre les stations à gauche du pli (Porte de Vincennes, Hôtel de Ville, Étoile).
- Le plan de comparaison est le trait du bas du cartouche (même convention que les fig. 24 et 25).

b) Remesure indépendante, au rail dessiné et non au radier + 1 m.

Vue 286 :
- Échelle 0,042 m/px, tirée de trois estimations : Marbeuf/Alma par le plan (0,0417 et 0,0420) et par deux sols (0,0426). C'est environ 10 % de plus que le 1/600 nominal (0,0381) : la planche est réduite.
- Le 1/600 nominal mettrait les sols 2 à 3,5 m sous l'IGN : il est exclu.

Vue 306 :
- Échelle 0,0498 m/px, calée sur les sols de Blanche et d'Anvers (1/750 nominal : 0,0476).

| Station | sol px | rail px | Mesure (m) | Lot (m) | Écart (m) |
|---|---|---|---|---|---|
| Saint-Paul | 851,5 | 1029,5 | 27,06 (26,86 à 27,26) | 26,16 | +0,90 |
| FDR | 1993,5 | 2187 | 27,06 | 26,51 | +0,55 |
| George V | 1704,5 | 1909,5 | 38,79 | 37,99 | +0,80 |
| Kléber | 2906,75 | 3107,75 | 49,38 | 49,10 | +0,28 |
| Boissière | 2874,5 | 3054 | 51,80 | 51,36 | +0,44 |
| Trocadéro | 2855,5 | 3045,5 | 52,17 | 51,76 | +0,41 |
| Blanche | 422 | 572,5 | 53,94 | 53,70 | +0,24 |
| Pigalle | 370,5 | 521 | 56,71 | 56,25 | +0,46 |
| Anvers | 301,5 | 447,5 | 60,15 | 59,71 | +0,44 |

Tous les écarts sont inférieurs à 1 m : accord sur les 9. **Taux de désaccord 0/9 : lot accepté.**

**Biais systématique** : les mesures du lot sont trop basses de 0,25 à 0,9 m, 0,5 m en moyenne.
- Cause : `DELTA_RAIL` = 1,0 m est ajouté au *dessous* du trait épais bas.
- Sur la fig. 25, qui sert de référence au code, le rail dessiné est 1,25 m au-dessus du dessous de ce trait, et 0,94 m au-dessus de son milieu.
- L'épaisseur d'un trait de plume n'est pas à l'échelle : il vaut mieux viser directement le trait fin du rail.
- Je recommande de remesurer au trait du rail, ou d'ajouter environ +0,5 m. Je ne le corrige pas ici : chaque écart reste sous le seuil.

c) Étalonnage sur l'IGN.
- Sur ces places et boulevards, les chaussées de 1900 et le nivellement ancien collent à l'IGN à ±0,4 m (recoupé sur Concorde et Opéra).
- L'étalonnage est acceptable. Il absorbe aussi la réduction de la planche.
- Le rail revient en pratique à « sol IGN − profondeur dessinée ». L'erreur d'échelle (±5 %, soit ±0,4 m sur 8 m), celle du sol (±0,4 m) et le biais ci-dessus (0,5 m) se cumulent.
- Le sigma de 1,0 à 1,3 m est honnête tant que le biais est corrigé. Sans correction, 1,0 m est juste et Saint-Paul garde 1,3 m.

d) Vue 306.
- L'altitude 21,28 du niveau de référence ne pèse pas : la mesure est différentielle par rapport au sol, et la profondeur dessinée vaut environ 150 px, soit environ 7,5 m.
- Les trois sols ne couvrent que 6 m de relief, d'où une échelle à ±5 %, soit ±0,4 m sur le rail.
- La mesure est assez sûre : accord, pas « indécidable ».
- Les « Ordonnées du rail » écrites sur la planche sont illisibles (vérifié à 600 dpi).

e) Recoupement ligne 1.
- Valeurs de référence : Concorde 27,38 et Châtelet 28,65 (fig. 24 et 25).
- Saint-Paul (26,2 dans le lot, 27,1 remesuré) et FDR (26,5 dans le lot, 27,1 remesuré) sont compatibles avec un rail entre 27 et 29 sous Rivoli. La fig. 25 montre une cuvette sous le collecteur d'Asnières à l'ouest de la Concorde, puis la remontée vers FDR et George V (environ 18 ‰).
- Les valeurs remesurées tombent dans la plage ; celles du lot sont un peu en dessous, ce qui confirme le biais.

## Fiabilité du lecteur tiers (D-014)

Sur les cotes écrites, 5 lectures fausses sur 8 :
- deux chiffres faux à Opéra, alors que la valeur exacte est écrite en toutes lettres dans le texte ;
- un 6 lu 1 à Châtelet ;
- Sentier annoncé « net » mais faux ;
- une cote d'ouvrage annexe prise pour une cote de station à Étoile.

Ses repérages de traits et de stations sur les profils sont, eux, justes. À utiliser pour le repérage seulement. Toute cote lue par lui doit être recoupée par la géométrie de la figure, la règle quai = rail + 0,85, ou l'OCR du texte.

## Lot 2, seconde passe : rail mesuré au trait fin, plus quatre stations nouvelles

**Neuf mesures corrigées.** Le code vise maintenant le trait fin du rail. Comparaison avec mes remesures, écart = lot − ma remesure :

| Station | Lot | Ma remesure | Écart |
|---|---|---|---|
| Saint-Paul | 26,58 | 27,06 | −0,48 |
| FDR | 26,90 | 27,06 | −0,16 |
| George V | 38,43 | 38,79 | −0,36 |
| Kléber | 49,61 | 49,38 | +0,23 |
| Boissière | 51,85 | 51,80 | +0,05 |
| Trocadéro | 52,19 | 52,17 | +0,02 |
| Blanche | 54,18 | 53,94 | +0,24 |
| Pigalle | 56,71 | 56,71 | 0,00 |
| Anvers | 60,33 | 60,15 | +0,18 |

Écart moyen −0,03 m, écart absolu maximal 0,48 m : le biais a disparu. Les 9 sont en accord.

**Quatre mesures nouvelles, remesurées sur l'image.** Échelle 0,042 m/px pour la vue 286, 0,0498 m/px pour la vue 306.

| Station | Sol dessiné (px) | Rail (px) | Ma remesure (m) | Lot (m) | Écart (m) |
|---|---|---|---|---|---|
| Porte de Vincennes, axe x=614 | 427,5 | 606,5 | 51,1 − 7,52 = 43,6 | 43,64 | +0,04 |
| Hôtel de Ville, axe x≈693 | 2039,25 | 2193,75 | 34,42 − 6,49 = 27,93 | 27,99 | +0,06 |
| Belleville, axe x≈963 | 1882,5 (en pente) | 2056 | 47,36 | 47,48 | +0,12 |
| Couronnes, axe x≈1440 | 1932,75 | 2082,5 | 46,04 | 46,19 | +0,15 |

Les quatre sont en accord. Lot 2 au total : 0 désaccord sur 13, **accepté**.

- **Porte de Vincennes.** Le terminus de 1900 se composait de deux demi-stations sur la boucle. En 1934, la boucle est supprimée ; les quais sont allongés sous un plafond qui prolonge la voûte d'origine, et une voie de chaque demi-station est abandonnée (page Wikipédia en cache). Les quais actuels sont ceux de 1900, sur les mêmes voies : la cote vaut pour eux.
- **Hôtel de Ville.** La valeur est cohérente avec un rail entre 27 et 29 sous Rivoli.
- **Belleville et Couronnes : deux lectures possibles.**
  - Profondeur sous le sol IGN de chaque station : Belleville 46,06, Couronnes 47,34.
  - Niveau commun ajusté sur les deux sols : Belleville 47,36, Couronnes 46,04.
  - La seconde est la plus défendable. La première ferait monter le rail de 1,3 m vers Couronnes, alors que le dessin le fait descendre de 1,32 m (26,5 px).
  - L'écart de ±1,3 m entre sols dessinés et sols IGN s'explique par la pente du sol dessiné à l'axe de Belleville (environ 2,4 %) : un décalage de 50 m entre l'axe de 1900 et le point OSM suffit. Ce n'est donc pas un défaut du dessin.
  - Attribution sûre : noms lisibles, ordre des stations, quais de la ligne 2 inchangés.
  - Sigma honnête : **1,5 m** au lieu de 1,35 (correction proposée).
