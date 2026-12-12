# Lecture de la pl. XXIII du Génie civil, t. XLII (1903) : cotes du rail de la Circulaire Sud (M6) et de la ligne n° 5 (M5)

Source : `archiveorg_geniecivil4219unse`, vues 432 et 433 (moitiés gauche et droite de la planche). La vue 434 est
blanche (verso) et ne prolonge pas la planche. Sortie : `data/interim/depth-hunter/gc42_m6_m5.jsonl`
(20 valeurs). Les bruts n'ont pas été modifiés. Les découpes sont dans
`<dossier temporaire de session>/gc42_m6/`, hors dépôt.

## Organisation de la planche

- **Bande haute, vues 432 puis 433** : de l'origine du projet (K.1.602,20, place du Trocadéro) au boulevard Edgar-Quinet.
  Tableau à y≈1650-1960 (vue 432) et y≈1690-2010 (vue 433).
- **Bande basse, vue 432** : du boulevard Raspail à la place d'Italie (fin de la 1re partie). Tableau à y≈3240-3620.
- **Bande basse, vue 433, à gauche** : 2e partie, de K.0 (place d'Italie, terminus de la ligne n° 5) à Saint-Marcel.
  Tableau à y≈3300-3560. Les petits profils de droite (demi-boucles, raccordements de service) n'ont pas été lus.
- Les lignes du tableau sont, de haut en bas : souterrains, tranchées et viaducs ; distances entre stations (K de chaque
  axe de station, en rouge) ; ordonnées (en rouge : rail ; en noir : terrain) ; kilomètres et hectomètres ; paliers et
  pentes (fraction « pente ‰ / longueur ») ; alignements et courbes ; plan de comparaison.
- Les cotes du rail ne sont écrites qu'aux changements de déclivité. Les stations sont toutes sur un palier : la cote du
  rail à la station est celle du palier, écrite à ses deux extrémités. Cette double écriture sert de contrôle (c).

## Échelles et plan de comparaison

- Les échelles sont écrites : longueurs 1/12 500, hauteurs 1/500. Un hectomètre mesure environ 111 px, soit environ
  353 dpi. Un mètre de hauteur mesure donc environ 27,8 px en théorie. La valeur mesurée sur les rails est de 28,3 px :
  le rail entre le palier à 53,36 (origine) et celui à 43,00 descend de 282 px.
- Le plan de comparaison porte la cote 13,00 dans les quatre bandes (vérifié). Calé sur le rail de Quai de Grenelle
  (43,00 à y=1197), il tombe à y≈2046 dans la vue 432 haute, sur la ligne « Plan de comparaison » du tableau, étiquette
  13,00 à y≈2052. Positions retenues pour les autres bandes : y≈2086 (vue 433 haute), y≈3621 (vue 432 basse) et y≈3672
  (vue 433 basse, recalé de 1,6 m sur le rail dessiné).
- Contrôle (b) : on superpose la cote lue au dessin (`chk_*.png`, montages `m1.png` à `m4.png`). Dans chaque bande, le
  rail fin dessiné tombe à la cote lue, avec un décalage constant d'au plus 0,4 m après calage. En souterrain, ce trait
  se trouve environ 0,8 m au-dessus du radier.

## Valeurs rendues (cote du rail du projet, nivellement de l'époque, non converti)

| Nom écrit (1903) | station_id | Ligne | Rail | Terrain lu (proche de l'axe) | Écart terrain - rail | Situation | Contrôles | Conf. | Position (vue : x, y) |
|---|---|---|---|---|---|---|---|---|---|
| Place du Trocadéro (origine K.1.602,20) | trocadero | M6 | 53.36 | 60.70 | +7,3 | souterrain (existant) | a, b ; lu à l'origine, pas à l'axe | 0,5 | 432 : 1658, 1795 |
| Quai de Passy | passy | M6 | 43.00 | 48.26 / 36.55 (escarpement) | ≈ +5 / -6 | transition (au flanc du coteau) | c, a, b | 0,9 | 432 : 2172 et 2863, 1795 |
| Quai de Grenelle | bir_hakeim | M6 | 43.00 | 35.86 / 36.55 | -7,1 | viaduc | c, b | 0,9 | idem ; axe 2810 |
| Rue Dupleix | dupleix | M6 | 40.64 | 32.70 | -7,9 | viaduc | a (écart 0,02), b | 0,8 | 432 : 2980, 1795 |
| Av. de La Motte-Picquet | la_motte_picquet_grenelle_6 | M6 | 43.04 | 35.68 | -7,4 | viaduc | c, b | 0,9 | 433 : 137 et 322, 1835 |
| « Ligne Auteuil-Opéra, Rail (28.24) » | la_motte_picquet_grenelle_8_10 | M8 | 28.24 | - | - | souterrain | b seul | 0,75 | 433 : 150-280, 1647 |
| Place Cambronne | cambronne | M6 | 44.24 | 36.41 / 37.30 | -7,8 | viaduc | c, a, b | 0,9 | 433 : 483 et 1283, 1835 |
| Avenue de Suffren | sevres_lecourbe | M6 | 44.24 | 35.88 | -8,4 | viaduc | c, b | 0,9 | idem ; axe 1137 |
| Rue de Vaugirard | pasteur | M6 | 38.60 | 47.87 | +9,3 | souterrain | a (deux pentes), b | 0,85 | 433 : 1543, 1835 |
| Gare Montparnasse | montparnasse_bienvenue | M6 | 44.30 | 52.54 / 50.30 | +6 à +8 | souterrain | c, a, b | 0,9 | 433 : 2297 et 2457, 1835 |
| Boulevard Edgar-Quinet | edgar_quinet | M6 | 47.54 | 56.46 | ≈ +9 | souterrain | c (palier de 740 m sur deux bandes), a | 0,85 | 433 : 2690, 1835 ; 432 : 920, 3370 |
| Boulevard Raspail | raspail | M6 | 47.54 | 56.76 / 56.82 | +9,2 | souterrain | c, a, b | 0,9 | 432 : 920, 3370 |
| Pl. Denfert-Rochereau | denfert_rochereau | M6 | 48.50 | 61.92 / 61.40 | +13 | souterrain | c, a, b | 0,9 | 432 : 1218 et 1378, 3370 |
| Pl. Saint-Jacques | saint_jacques | M6 | 51.46 | 56.45 / 49.74 (dessin ≈ 53,5 à l'axe) | ≈ +2 | transition, tranchée ouverte | c, a, b | 0,9 | 432 : 1680 et 1847, 3370 |
| Rue de la Glacière | glaciere | M6 | 51.40 | 46.28 / 40.60 | ≈ -8 | viaduc | c (51.42 / 51.40), a, b | 0,8 | 432 : 2168 et 2610, 3370 |
| Rue Corvisart | corvisart | M6 | 53.00 | 49.43 / 57.07 (terrain au niveau du rail à l'axe) | ≈ 0 | transition, viaduc vers souterrain | c, a, b | 0,9 | 432 : 2697 et 2967, 3370 |
| Pl. d'Italie (Circulaire Sud) | place_d_italie | M6 | 52.28 | 60.80 | +8,5 | souterrain | a ; fin du palier dans la reliure | 0,6 | 432 : 3290, 3370 |
| Pl. d'Italie (terminus ligne n° 5) | place_d_italie | M5 | 52.28 | 61.75 | +9,5 | souterrain | c (trois fois), a, b | 0,85 | 433 : 245, 293, 363 ; 3390 |
| Rue de Campo-Formio | campo_formio | M5 | 48.16 | 57.82 / 55.12 | ≈ +7 | souterrain | c, a (exact), b | 0,9 | 433 : 780 et 965, 3390 |
| Boulevard Saint-Marcel | saint_marcel | M5 | 39.85 | 53.17 / 47.60 | ≈ +8 | souterrain | c, a, b | 0,9 | 433 : 1197 et 1430, 3390 |

Lecture du tableau :

- L'écart vaut terrain moins rail : positif, le rail est sous le terrain ; négatif, il est au-dessus (viaduc).
- Le terrain n'est jamais écrit exactement à l'axe d'une station. Ce sont les ordonnées écrites les plus proches, sans
  interpolation.
- Contrôles : (a) pente écrite × longueur écrite depuis la cote voisine ; (b) dessin calibré sur le plan de comparaison ;
  (c) même cote écrite aux deux extrémités du palier. Les pentes sont écrites arrondies au ‰ : on admet un écart de
  0,02 à 0,06 m en (a).
- Les situations (viaduc, souterrain, transition) concordent avec le texte (OCR, p. 363-364) : six stations en viaduc,
  six en souterrain et trois « presque à fleur de sol » (Passy, Saint-Jacques et Corvisart).
- Sigma : lecture (0,15 à 0,5 m) ⊕ tolérance de projet de 0,5 m, soit 0,52 à 0,71 m. La confiance est notée dans la
  `note` de chaque valeur, car le schéma des lots existants n'a pas de champ dédié.

## Choix, doutes et valeurs écartées

- **Place d'Italie.** Le texte dit que la place a deux stations : celle de la Circulaire Sud et le terminus de la ligne
  n° 5. J'ai rendu deux valeurs : M6 (vue 432) et M5 (vue 433). Elles valent toutes deux 52.28. La valeur M6 a une
  confiance de 0,6, pour trois raisons :
  - l'axe de la station et la fin du palier sont dans la reliure ;
  - la longueur du palier est mal lue (« 0/105 » ou « 0/205 ») ;
  - la station n'est rattachée au palier que par la position de l'étiquette.

  La station M6 actuelle (boucle) a pu être construite autrement : je ne spécule pas.
- **Trocadéro.** 53.36 est lu à l'origine du projet (raccord avec la station existante de la ligne 2 Sud), pas à l'axe.
  Le dessin montre un profil horizontal jusqu'à l'axe. Confiance 0,5.
- **Dupleix.** Le 40.64 de l'extrémité du palier tombe dans la reliure (vue 432, x≈3455) et est illisible. Le dernier
  chiffre (« 4 » ou « 6 ») est tranché par la graphie et par le contrôle (a), qui donne 40.66.
- **Glacière.** Les deux extrémités du palier se lisent 51.42 (x≈2168) et 51.40 (x≈2610). Je retiens 51.40, que donnent
  aussi les deux pentes voisines.
- **Pasteur.** La fin du palier (x≈1763, vue 433) est un rouge pâle sous la cote noire 51.39. Elle est compatible avec
  38.60, mais pas lisible seule. 38.60 est recoupé par les deux pentes.
- **Edgar-Quinet.** Aucune cote n'est écrite à l'axe. La station est au milieu du palier de 740 m à 47.54 (écrit à ses
  deux extrémités, sur deux bandes) ; valeur rendue.
- **Passy.** Le palier se lit « 0/544.17 », mais sa longueur sur le dessin est plutôt de 630 m (544 ou 644 ?). Cela ne
  change pas la cote : 43.00 aux deux extrémités.
- **Ligne Auteuil-Opéra (M8).** La cote 28.24 n'est pas dans le tableau mais en légende du croquis sous La
  Motte-Picquet ; seul le contrôle (b) la recoupe. Rendue avec une confiance de 0,75.
- **Non rendus :**
  - les cotes « T.C. » et « T.O. » : longueurs de tranchée couverte ou ouverte, ce ne sont pas des altitudes ;
  - les cotes de rail hors station ;
  - les petits profils des demi-boucles et des raccordements (vue 433, droite) ;
  - la cote illisible de la reliure à K.3,25.
- **Noms :**
  - « Avenue de Suffren » est identifiée comme Sèvres-Lecourbe : c'est la seule station entre Cambronne et Pasteur, à
    528,45 m de Cambronne.
  - « Rue de Vaugirard » est identifiée comme Pasteur.
  - Les autres identifications sont directes.

## Comparaison avec le sol IGN actuel (indicatif, rien n'est ajusté)

MNT du projet (`data/interim/terrain/dem.tif`, pas de 10 m, IGN) relevé au point de la station donné par
`station_join.parquet` :

| Station | Terrain 1903 (plus proche) | MNT actuel |
|---|---|---|
| Trocadéro | 60.70 | 61.5 |
| Passy | 48 / 37 | 42.7 |
| Bir-Hakeim | ≈ 36 | 33.2 |
| Dupleix | 32.70 | 32.4 |
| La Motte-Picquet | 35.68 | 35.3 |
| Cambronne | 36.4 | 36.2 |
| Sèvres-Lecourbe | 35.9 | 35.7 |
| Pasteur | 47.9 | 42.4 |
| Montparnasse | 50.3 à 52.5 | 49.7 |
| Edgar-Quinet | 56.5 | 55.8 |
| Raspail | 56.8 | 55.0 |
| Denfert-Rochereau | 61.4 à 61.9 | 62.8 |
| Saint-Jacques | ≈ 53.5 (dessin) | 53.5 |
| Glacière | 40.6 à 46.3 | 43.5 |
| Corvisart | 49.4 à 57.1 | 51.2 |
| Place d'Italie | 60.8 à 61.75 | 60.2 |
| Campo-Formio | 55.1 | 55.0 |
| Saint-Marcel | 47.6 à 53.2 | 47.4 |

Sur les points de terrain plat, l'accord est de -0,3 à +1,5 m. Ces écarts sont compatibles avec la différence de repère
(non convertie ici) et avec la distance entre le point du profil et le point de la station. Les grands écarts (Pasteur,
Bir-Hakeim, Passy) tiennent au relief local, coteau ou quai, et à la position du point de jointure. Ils ne mettent pas en
cause les cotes du rail.

## Découpes utilisées (scratchpad, pour le vérificateur)

- Vues d'ensemble : `ov432.png` et `ov433.png` (au quart), `ov434.png` (vue blanche).
- Tableau : `tabU_432_x*_y1650-1960.png`, `tabU_433_x*_y1690-2010.png`, `tabL_432_x*_y3240-3620.png` et
  `tabL_433_x*_y3300-3560.png` (bandes de 350 px, agrandies 3 fois). Le nom du fichier donne la position dans la vue.
- Ordonnées pivotées : `ordU_432_x*_y1755-1832.png` (agrandies 4 fois).
- Détails agrandis 6 à 8 fois :
  - `c432_2930_1740_3060_1960.png` (40.64) ;
  - `c433_60_1790_360_1880.png` (43.04) ;
  - `c433_1720_1790_1800_1880.png` et `c433_1500_1790_1580_1880.png` (38.60) ;
  - `c432_2150_3330_2190_3410.png` et `c432_2590_3330_2630_3410.png` (51.42 / 51.40) ;
  - `c433_120_1600_320_1680.png` (Rail 28.24) ;
  - `c432_3380_1740_3511_1990.png` et `c433_0_1740_120_1990.png` (reliure illisible).
- Contrôle (b) : `chk_<vue>_<station>.png`, montages `m1.png` à `m4.png` (vert : rail lu ; bleu : terrain lu).
- Scripts : `crop.py`, `strips.py`, `ov2.py`, `red.py` et `build.py` (génération du JSONL).
