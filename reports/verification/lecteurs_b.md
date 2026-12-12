# Vérification des lecteurs de documents, lots clh_276c, clh_concertation2007, clh_38cb et clh_b00e

Vérificateur à contexte neuf, 12 décembre 2026. Détail par fait : `clh_276c.json`, `clh_concertation2007.json`, `clh_38cb.json` et `clh_b00e.json` dans ce dossier.

## Résultat

| Lot | Faits du lot | Contrôlés | Désaccords | Taux | Verdict |
|---|---|---|---|---|---|
| clh_276c | 103 | 22 (1 obligatoire + 21 tirés) | 1 | 4,5 % | accepté |
| clh_concertation2007 | 107 | 27 (7 obligatoires + 20 tirés) | 2 | 7,4 % | accepté |
| clh_38cb | 196 | 59 (24 obligatoires + 35 tirés) | 1 | 1,7 % | accepté |
| clh_b00e | 80 | 23 (8 obligatoires + 15 tirés) | 0 | 0,0 % | accepté |

Aucun lot n'est rejeté. Aucun fait n'est classé « indécidable ». Sur les 131 faits contrôlés, 4 désaccords ; 10 accords portent une correction mineure proposée.

clh_concertation2007 est le lot le plus proche du seuil : un troisième désaccord l'aurait fait rejeter (3 sur 27 = 11,1 %).

## Les quatre désaccords

| Fait | Nature | Correction |
|---|---|---|
| `clh_concertation2007_p1_18` | Mesure sur image non reproduite : largeur de la bande « tapis roulants » lue 8 m ± 2,2 ; relecture 13 m contours compris, 8 m pour l'aplat seul. Résolution déclarée (1 m) inférieure au pixel natif (1,38 m). | Retirer le fait. À défaut : 10 m, résolution 1,4 m, sigma d'au moins 4 m. |
| `clh_concertation2007_p2_2` | Valeur et citation justes (92 000 correspondants), mais `from` = quai 1 et `to` = quai 2 décrivent une liaison entre deux quais. Le document parle de correspondances sur un même quai. | `from` et `to` à null ; ne pas créer d'arc piéton quai 1 - quai 2. |
| `clh_276c_p1_13` | Preuve « texte » pour une déduction : la citation donne le niveau -3 du Forum des Images ; la Place Carrée est rattachée d'après le nom de la sortie indiquée dans l'adresse. | Retirer `clh_place_carree` des entités. |
| `clh_38cb_p23_5` | Citation hors sujet : « TOTAL 748 455 293 » ne dit rien du nombre de niveaux du parking Berger. La page 106 invoquée en note parle de trois parkings sur trois niveaux, pas du seul parking Berger. | Citer les libellés « Niveaux A+B » et « Niveau C », dire que 3 est déduit, ou retirer le fait. |

Faits à retirer avant intégration : `clh_concertation2007_p1_18`. Les trois autres se corrigent sans perte.

## Point particulier : les six mesures sur image de clh_concertation2007

L'échelle graphique 0-50-100-200 est bien sur le même dessin que les objets mesurés : coin bas gauche du plan « Le pôle d'échanges s'étend de la Seine au Forum » (page 1), à côté de la flèche du nord, dans la même image incrustée. Elle est linéaire (36, 37 et 72 px natifs pour 50, 50 et 100 unités). 200 unités font 145 px natifs, soit 1,38 m par pixel ; le lecteur annonce 1,4.

L'unité n'est pas imprimée. Le mètre est confirmé par deux contrôles indépendants du texte :
- Fontaine des Innocents - Tour Saint-Jacques : 306 unités sur le plan, pour environ 300 m réels ;
- axe de la ligne 1 (rue de Rivoli) - axe de la ligne 11 (avenue Victoria) : 98 unités, pour environ 100 m réels.

Les distances réelles sont estimées de mémoire à partir de la position connue des lieux, pas relevées dans le socle OSM. L'accord à quelques pour cent près suffit à exclure toute autre unité.

Les mesures sont donc recevables comme `measured_image`, avec trois limites :
- l'image native est à 150 dpi : un objet de 8 m fait 6 pixels ;
- ce sont des symboles d'un plan de communication, pas des emprises d'ouvrage ;
- mes relectures sont plus longues que celles du lecteur de 5 à 25 % sur les cinq longueurs. Le lecteur a segmenté l'aplat de couleur, qui exclut les contours et les extrémités estompées.

| Fait | Objet | Lecteur | Relecture | Verdict |
|---|---|---|---|---|
| p1_15 | Emprise dessinée de la salle d'échanges | 185 m ± 32,75 | 194 m | accord |
| p1_17 | Bande « tapis roulants » nord, longueur | 80 m ± 14,5 | 88 m | accord |
| p1_18 | Même bande, largeur | 8 m ± 2,2 | 8 à 13 m | désaccord |
| p1_19 | Second tronçon vers la ligne 1 | 20 m ± 5,5 | 22 à 28 m | accord, en limite |
| p1_21 | Couloir sud entre axes M1 et M11 | 90 m ± 16 | 98 m | accord |
| p1_22 | Couloir sud, longueur totale dessinée | 120 m ± 20,5 | 133 à 141 m | accord, en limite |

Les six sigmas respectent la règle (résolution + 15 %). Pour p1_19 et p1_22, élargir le sigma à 8 m et 25 m, ou reprendre les valeurs relues.

## Erreurs types

1. **Champ structuré qui en dit plus que la citation.** C'est le défaut commun à trois des quatre désaccords : une entité, un `from`/`to` ou un décompte ajouté par raisonnement, alors que la valeur et la citation sont justes. Même défaut, sans conséquence, dans `clh_38cb_p90_1` (`means` = « couloir » déduit) et `clh_concertation2007_p1_5` (800 m rattachés à un couloir).
2. **Largeur d'un symbole mesurée sous la résolution de l'image** (`p1_18`). Les longueurs tiennent, la largeur non.
3. **Citation coupée avant le mot qui change le sens** : `clh_276c_p2_16` commence après « plus » (« de plus de 50 % »). La note rétablit la borne inférieure.
4. **Type « dimension » ou « profondeur » sans valeur ou sans ouvrage.** `clh_38cb_p69_1` est une dimension sans chiffre. Dans clh_38cb, aucun des 9 faits de type « profondeur » n'est un ancrage de profondeur d'ouvrage : ce sont une cote de crue, un rabattement de nappe, des dénivelés relatifs et des faits qualitatifs.

## Étiquettes de preuve

Une seule étiquette fausse parmi les faits contrôlés : `clh_276c_p1_13` (« texte » pour une déduction). Les 11 faits « legende », les 11 « observation_image » et les 6 « mesure_image » contrôlés portent la bonne étiquette. Aucun fait « observation_image » des quatre lots n'a de valeur chiffrée.

## Réserves d'usage, sans désaccord

- `clh_38cb_p77_1` (33,5 m NGF IGN 69) : cote des plus hautes eaux connues, exacte. C'est une borne inférieure du sol aux accès, à convertir en inégalité seulement. Le relief du projet donne 34,98 m place Marguerite-de-Navarre (`reports/audit_terrain.md`), ce qui est cohérent.
- `clh_38cb_p77_3` (rabattement de 5 à 9 m) et `clh_38cb_p78_3` (venues d'eau de nappe) : à ne pas convertir en profondeur d'ouvrage.
- `clh_38cb_p115_5` : 0 cm traduit « à niveau » ; aucun chiffre n'est imprimé.
- `clh_276c_p2_64` et `p2_66` : couloirs dessinés en blanc sur le plan projeté, enregistrés « projete » par prudence ; ils existent sans doute déjà.
- `clh_b00e_p9_3` : la note suppose la station Les Halles pour les escaliers de la ligne 4 ; les lots clh_38cb (p. 97) et clh_276c désignent Châtelet.
- Sigma des numéros de niveau et des décomptes : la règle est appliquée mécaniquement (0,9 pour un niveau -4 projeté). Les quatre lecteurs le signalent ; ces sigmas n'ont pas de sens métrique.

## Méthode

- Strate obligatoire : faits de type « dimension » ou « profondeur », et faits de preuve « mesure_image ». Strate tirée : 20 % des autres faits, arrondi au supérieur, par `random.Random(42).sample(sorted(ids), n)`, graine 42 pour chaque lot.
- Lots textuels (clh_38cb, clh_b00e) : texte de chaque page extrait par PyMuPDF, citation recherchée mot pour mot après normalisation des espaces et des apostrophes, puis lecture du passage autour de la citation.
- Faits lus sur image : rendu de la page à 200 dpi et recadrages de 300 à 500 dpi ; pour les mesures, relevé sur l'image à sa résolution native avec une grille de coordonnées et des profils de pixels. Images dans `<dossier temporaire de session>/verif_b/`, rien dans le dépôt hors de `reports/verification/`.
- Règle de sigma appliquée de façon additive : résolution, plus 10 % de la valeur si projeté ou inconnu, plus 15 % si mesure_image. Un sigma supérieur est accepté.
- Empreintes SHA-256 des quatre PDF conformes aux fichiers `.sha256`.

Contrôle automatique passé en plus sur les 486 faits des quatre lots :
- sigma : aucune valeur sous le minimum de la règle ;
- citations : aucune de plus de 12 mots ;
- citations « texte » : toutes retrouvées dans la couche texte de leur page, sauf six à une césure ou une ligature près, et `clh_38cb_p104_1` à `p104_3`, tirées d'une page scannée sans couche texte.

Non contrôlé : les trois faits de la page 104 de clh_38cb (hors tirage) ; les citations « legende » et « observation_image » hors tirage, qui ne se vérifient que sur l'image ; le rattachement des faits aux entités proposées. `pytest` n'a pas été rejoué, ce n'était pas dans la mission de ce contrôle.

Constat annexe : le test d'acceptation `tests/acceptance/test_v0.py` a été modifié par le commit `a1b733f` (5 lignes). Le changement remplace `p.type` par `p["type"]` ; aucune assertion n'est retirée, aucun seuil n'est modifié.

## Identifiants contrôlés

Préfixe du lot omis.

**clh_276c**
- obligatoire : p2_16
- tirés : p1_5, p1_7, p1_8, p1_12, p1_13, p2_7, p2_10, p2_19, p2_20, p2_21, p2_22, p2_24, p2_28, p2_45, p2_54, p2_59, p2_60, p2_64, p2_66, p2_74, p2_81

**clh_concertation2007**
- obligatoires : p1_5, p1_15, p1_17, p1_18, p1_19, p1_21, p1_22
- tirés : p1_4, p1_6, p1_9, p1_12, p1_13, p1_25, p2_2, p2_18, p2_19, p2_21, p2_25, p2_42, p3_2, p3_4, p3_6, p3_13, p3_18, p4_1, p4_4, p4_14

**clh_38cb**
- obligatoires : p20_5, p21_1, p21_3, p21_4, p21_5, p21_6, p56_1, p63_5, p63_6, p63_9, p63_11, p69_1, p76_1, p77_1, p77_3, p78_3, p78_5, p78_7, p78_8, p102_2, p107_1, p115_3, p115_4, p115_5
- tirés : p16_1, p18_2, p21_9, p21_10, p22_1, p22_9, p23_5, p23_6, p23_7, p24_1, p26_1, p48_10, p48_11, p51_1, p52_1, p63_2, p63_10, p66_2, p72_4, p74_1, p74_5, p78_1, p79_2, p84_1, p86_3, p90_1, p90_2, p96_1, p97_1, p100_2, p100_7, p100_8, p101_1, p115_1, p115_2

**clh_b00e**
- obligatoires : p7_7, p8_1, p8_2, p8_5, p8_6, p8_7, p8_8, p10_7
- tirés : p5_1, p6_1, p6_4, p8_19, p9_3, p9_9, p10_2, p10_9, p10_10, p10_11, p10_12, p11_4, p11_10, p11_11, p22_2
