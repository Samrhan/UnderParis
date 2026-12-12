# Désaccords entre faits (pôle Châtelet-Les Halles)

Relevé du greffier des entités, 2026-12-12. Faits lus dans `data/interim/facts/<batch>.jsonl` (identifiants finaux de
`ENTITES.yaml`). Un désaccord = même entité, même grandeur, valeurs différentes. Rien n'est arbitré ici : chaque ligne
donne les faits en présence, leur état (E = existant, P = projeté), leur preuve, et ce qui peut expliquer l'écart.

Dates des documents : clh_concertation2007 (février 2007, alias de `clh_aut` dans le registre des sources),
clh_3e0e (7 septembre 2009), clh_276c (décembre 2009), clh_38cb et clh_b00e (19 juillet 2010), clh_8e95 (18 janvier 2011).

Méthode : regroupement automatique par (entité, grandeur, état), puis relecture, parce que les lots ne nomment pas
les grandeurs de la même façon (`flux_passengers_jour` / `flux_passengers_by_jour`, `surface_gagnee` /
`augmentation_surface`). Les faux positifs du regroupement (entités de contexte) ne sont pas repris.

## 1. Géométrie : désaccords entre documents

| # | Entité | Grandeur | Valeurs et faits | Remarque (sans arbitrage) |
|---|---|---|---|---|
| G1 | `clh_edicule_saint_honore` | hauteur au-dessus du sol | 9 m : `clh_3e0e_p27_9` (P, cote sur coupe, « +9m » sous 44,5) ; 7,4 m : `clh_8e95_p8_19` (P, cote) ; 7,6 m : `clh_8e95_p9_6` (P, cote) | Deux états du projet (2009, 2011). Les sigmas (1,4 ; 0,79 ; 0,81) ne se recouvrent qu'en limite. |
| G2 | `clh_salle_echanges` | longueur | 160 m : `clh_8e95_p5_1` (P, texte, « longueur restituée ») ; 185 m : `clh_concertation2007_p1_15` (E, mesure sur image, sigma 32,75, confiance 0,35) | Grandeurs nommées différemment (`length`, `length_drawn_footprint`). La mesure de 2007 inclut les amorces d'accès ; écart inférieur à son sigma. Hors faits : le polygone OSM de la salle (relation 13878511) tient dans un rectangle de 162,5 × 69,6 m. |
| G3 | `clh_salle_echanges` | surface de l'extension | 4 000 m² : `clh_38cb_p21_1`, `clh_b00e_p8_1` (P, texte, « soit 50 % ») ; 2 700 m² : `clh_38cb_p107_1` (P, étude de faisabilité) ; 2 500 m² de commerces : `clh_38cb_p115_3` (P) ; +1 200 m² d'espaces publics intérieurs (5 500 → 6 700) : `clh_38cb_p21_3`/`p21_4`, `clh_b00e_p8_5`/`p8_6` ; +4 400 m² d'espace public au niveau -4 (7 200 → 11 600) : `clh_38cb_p21_5`/`p21_6`, `clh_b00e_p8_7`/`p8_8` | Périmètres différents et non définis (surface totale, espace public de la salle, espace public du niveau). « 4 000 m² soit 50 % » suppose 8 000 m² existants, valeur absente des faits. |
| G4 | `clh_salle_echanges` | augmentation relative | 50 % de surface : `clh_b00e_p8_2` (P) ; « plus de 50 % » d'espace de circulation : `clh_276c_p2_16` (P) ; +22 % et +61 % d'espace public (calculés à partir de G3) | Même cause que G3. |
| G5 | `clh_salle_echanges` | emprise en plan contre surfaces | 160 × 55 m (E, `clh_8e95_p5_1`, `p5_3`) = 8 800 m² ; 160 × 68 m (P, `clh_8e95_p5_1`, `p5_2`) = 10 880 m² ; contre 5 500 / 7 200 m² (E) et 6 700 / 11 600 m² (P) d'espaces publics | Pas une contradiction stricte : le rectangle englobant compte les locaux, les lunules et les parois. À savoir avant de dessiner la salle comme un rectangle plein. |
| G6 | `clh_sortie_1_porte_saint_honore` → `clh_metro_m4` | niveau de la desserte de Châtelet ligne 4 depuis le nouvel accès | -3 : `clh_concertation2007_p3_6` (P, texte) ; -4 : `clh_276c_p2_6` (P, texte, « lignes 4 et 14 ») | Projet de 2007 contre projet de 2009. `clh_3e0e_p33_6` (2009) dessine les quais de la ligne 4 à côté du palier du niveau -3 ; `clh_concertation2007_p3_16` place la station vers -3bis / -3. Hors faits : OSM donne `level=-3.5` aux quais de Châtelet ligne 4. |
| G7 | `clh_mail_marguerite_de_navarre` / `clh_galerie_laterale` | niveau du « mail » | -3 : `clh_276c_p2_68` (P, légende), `clh_b00e_p10_1` (P, texte) ; -4 : `clh_38cb_p24_2` (P, texte, confiance 0,5) | Le rapport d'enquête emploie « mail » pour deux objets (mail du -3, galerie du -4 ; voir aussi `clh_38cb_p115_1`, `p115_2`). Les deux entités figurent dans `clh_38cb_p24_2`. |
| G8 | `clh_parking_berger` | niveau | « niveau -3 » : `clh_3e0e_p33_4` (E, légende), `clh_276c_p2_72`, `clh_b00e_p8_13`, `clh_38cb_p80_2` ; niveau C de plain-pied avec le -4 : `clh_276c_p2_60`, `clh_b00e_p10_13`, `clh_38cb_p22_11` ; dénivelé de 0 à 60 cm avec la salle : `clh_38cb_p115_4`, `p115_5` | Parc de trois niveaux A, B, C (`clh_38cb_p23_5`) : pas de contradiction si le -3 est le niveau A ou B, ce qu'aucun document ne dit. |

## 2. Liaisons verticales : nombres et niveaux desservis

| # | Entité | Grandeur | Valeurs et faits | Remarque (sans arbitrage) |
|---|---|---|---|---|
| V1 | `clh_ascenseurs_saint_honore` | niveaux desservis | surface ↔ S3 : `clh_8e95_p8_6`, `clh_8e95_p9_4` (P, légendes « ascenseurs », « vers ascenseurs S3 ») ; niveaux 0, -3 et -4 : `clh_38cb_p63_10` (P, texte), `clh_38cb_p62_12` (place ↔ salle), `clh_3e0e_p36_4` (accès ↔ salle) | Le nombre (2) concorde : `clh_3e0e_p32_5`, `clh_276c_p2_10`, `clh_38cb_p62_12`. Hors faits : les nœuds OSM 6466296811 et 9545122411 portent `level=-4;-3;0`. |
| V2 | `clh_porte_lescot` | nombre d'ascenseurs et niveaux | 1 ascenseur du -4 au -1 : `clh_38cb_p22_3`, `clh_b00e_p9_1` (P, texte) ; 1 ascenseur de la salle à la surface sous la Canopée : `clh_276c_p2_15` (P, texte) ; 2 ascenseurs du rez-de-chaussée au -4 : `clh_38cb_p63_1`, `clh_38cb_p66_5` (P, texte) ; symbole à deux cases : `clh_3e0e_p36_2` (P, légende) | Désaccord interne au rapport d'enquête (p. 22 contre p. 63 et 66) et entre documents. Hors faits : OSM a deux nœuds « Ascenseurs Lescot », `level=-4;-3;-2;-1;0`. |
| V3 | `clh_sortie_1_porte_saint_honore` | nombre d'escaliers mécaniques | 4 au total : `clh_276c_p2_8`, `clh_b00e_p8_18`, `clh_38cb_p21_10` (P, texte) ; 2 par sens : `clh_3e0e_p32_3` (P, texte ; soit 4 sur la volée haute) ; « deux en parallèle » : `clh_38cb_p96_1` (P) ; 4 sur chacune des deux volées, soit 8 : `clh_8e95_p9_2` (S4-S3, confiance 0,6) et `clh_8e95_p9_3` (S3-surface, confiance 0,7), comptages visuels sans valeur chiffrée | La répartition des 4 appareils entre les deux volées n'est donnée par aucun texte. Le plan de 2011 en dessine 4 par volée. |
| V4 | `clh_sortie_5_porte_berger`, `clh_porte_rambuteau` | appareils du prolongement S3-S4 | 2 escaliers mécaniques et 1 escalier fixe par accès : `clh_3e0e_p34_1`, `p34_2`, `p34_4`, `p34_5`, `clh_276c_p2_26`, `p2_27`, `p2_30`, `p2_31` (P, texte) ; « deux volées d'escaliers mécaniques et d'escaliers fixes » : `clh_38cb_p66_3` (P, texte, ambigu : au total ou par accès) ; un escalier mécanique et un escalier fixe à Berger : `clh_8e95_p18_3` (P, perspective, confiance 0,65) | La perspective de 2011 ne montre qu'une partie de la trémie. |
| V5 | `clh_porte_rambuteau` | ascenseurs créés | 2 ascenseurs du rez-de-chaussée au -3 : `clh_38cb_p62_13` (état inconnu) ; aucun ascenseur pour Rambuteau et Berger : `clh_38cb_p66_4` (P) | Désaccord interne au rapport ; le premier fait désigne probablement le groupe existant (`clh_38cb_p62_9`). |
| V6 | `clh_salle_echanges` ↔ quais | rangées de trémies (comptages visuels, sans valeur chiffrée) | Existant : 2 rangées d'environ 8 : `clh_8e95_p4_2` ; 2 rangées de 6 édicules ronds coupées de blocs rectangulaires : `clh_3e0e_p35_9`. Projeté, rangée opposée à la galerie : 6 blocs : `clh_8e95_p5_16` ; 4 à 5 édicules : `clh_3e0e_p30_10` ; 8 escaliers : `clh_276c_p2_53` | Les deux rangées centrales de 8 et la rangée de 7 côté galerie concordent dans les trois lots (`clh_8e95_p5_16`, `p15_3`, `clh_3e0e_p20_2`, `p30_10`, `clh_276c_p2_51`, `p2_52`). |

## 3. Flux (utiles au dimensionnement, pas à la géométrie)

| # | Entité | Grandeur | Valeurs et faits | Remarque |
|---|---|---|---|---|
| F1 | `clh_gare_rer` | voyageurs par jour | 493 000 : `clh_concertation2007_p1_4` ; 515 000 : `clh_concertation2007_p2_1` ; 520 000 : `clh_3e0e_p8_2` ; 550 000 : `clh_38cb_p20_1`, `clh_b00e_p7_3` ; 131 millions par an (environ 359 000 par jour) : `clh_38cb_p26_4`, `clh_b00e_p9_9` | Périmètres et dates de comptage non précisés. |
| F2 | `clh_salle_echanges` | voyageurs par jour | 423 000 : `clh_concertation2007_p2_3` ; 440 000 : `clh_3e0e_p8_3` ; 520 000 : `clh_38cb_p18_2`, `clh_b00e_p22_2` (citation du PLU) | Pour clh_3e0e, 520 000 est le chiffre de la gare, dont 440 000 par la salle. |
| F3 | `clh_place_carree` | entrants et sortants par jour | 7 % de 423 000, soit environ 29 600 : `clh_concertation2007_p2_5` ; 44 000 : `clh_38cb_p48_4` | L'accès Lescot concorde (16 % de 423 000 ≈ 67 700 : `clh_concertation2007_p2_4` ; 68 000 : `clh_38cb_p48_3`). |
| F4 | `clh_salle_echanges` ↔ métro Châtelet | correspondances par jour | 27 % de 423 000, soit environ 114 000 : `clh_concertation2007_p2_9` ; « 114 voyageurs » : `clh_38cb_p48_9` (confiance 0,3) | Faute de frappe probable dans le rapport (114 pour 114 000), valeur enregistrée telle quelle. |
| F5 | `clh_salle_echanges` ↔ ligne 4 | correspondances par jour | 19 % de 423 000, soit environ 80 000, avec Les Halles ligne 4 : `clh_concertation2007_p2_8` ; 82 000 « avec la ligne 4 du Métro » : `clh_38cb_p48_10` | Valeurs voisines ; la station du second fait n'est pas nommée (`clh_metro_m4` et `clh_metro_m4_les_halles` y figurent tous deux). |
| F6 | `clh_sortie_1_porte_saint_honore` | part du flux captée | 20 % de la fréquentation de la salle : `clh_38cb_p84_1` ; 20 % des entrants, soit 24 000 par jour : `clh_38cb_p85_1` ; 10 % des flux surface-Forum-gare : `clh_38cb_p87_2` | Trois assiettes différentes dans le même rapport. |
| F7 | `clh_porte_rambuteau` / `clh_acces_rambuteau_m4` | entrants et sortants par jour | 10 000 à l'état existant : `clh_38cb_p48_5` (confiance 0,6) | Pas un désaccord de valeur : l'accès Rambuteau du Forum ne descendait pas à la gare ; le chiffre peut viser l'accès de la station Les Halles. Les deux entités figurent dans le fait. |
| F8 | `clh_forum` | nombre de parcs de stationnement | 3 : `clh_b00e_p11_9` ; 5 : `clh_38cb_p106_1` | Forum (3 parcs) contre complexe des Halles (5, avec Sébastopol et Halles Garage). |

## 4. Désaccords internes à un document (déjà signalés par les lecteurs)

| # | Entité | Grandeur | Valeurs et faits | Remarque |
|---|---|---|---|---|
| I1 | `clh_sortie_1_porte_saint_honore` (place) | largeur de façade à façade, sens « face » | 68,4 m : `clh_8e95_p8_22` ; 72 m : `clh_8e95_p9_8` | Plans de coupe sans doute différents ; sigma élargi à 3,6 m par le lecteur. |
| I2 | `clh_sortie_1_porte_saint_honore` (place) | largeur de façade à façade, sens « profil » | 67,6 m : `clh_8e95_p8_17` ; 68 m : `clh_8e95_p9_7` | Écart inférieur aux sigmas. |
| I3 | `clh_edicule_saint_honore` | hauteur de la voûte | 7,4 m : `clh_8e95_p8_19` ; 7,6 m : `clh_8e95_p9_6` | Voir G1. |
| I4 | `clh_gare_rer` | débit d'évacuation | 3 425 → 5 533 personnes par minute : `clh_38cb_p72_3`, `p72_4` | Le texte annonce +42 %, le rapport des deux chiffres donne +62 %. |
| I5 | `clh_parking_berger` | places du niveau C | 282 : `clh_38cb_p23_3`, `clh_b00e_p11_3` ; 285 (p. 107, en note de `clh_38cb_p107_1`) | Sigma élargi à l'écart par le lecteur. |

## 5. Numérotation des sorties (documents contre OSM)

| Entité | Numéro | Source |
|---|---|---|
| `clh_sortie_5_porte_berger` | 5 | CONSIGNE.md §3 ; signalétique figurée `clh_8e95_p18_1` (2011, « Sortie 5 Porte Berger ») |
| `clh_sortie_5_porte_berger` | 2 | OSM, `ref=2` sur node/3753296381 et node/9554596030 |
| `clh_porte_saint_eustache` | 5 | OSM, `ref=5` sur node/663713699 et node/9554596026 |
| `clh_sortie_1_porte_saint_honore` | 1, « Porte Saint Honoré » | CONSIGNE.md §3 ; signalétique figurée `clh_8e95_p15_4` |
| `clh_sortie_1_porte_saint_honore` | 1, « Porte Marguerite de Navarre » | OSM, `ref=1` sur node/5321652781, node/9554596034, node/9554596035 |

Les deux numérotations sont gardées dans `ENTITES.yaml` (champ `numerotations`), sans arbitrage. La signalétique de
2011 est celle d'une image de projet ; OSM décrit l'état relevé sur place.

## 6. Concordances notables (pour mémoire)

- Niveau de la salle d'échanges : -4 dans les six lots. Niveau des quais : -5 (`clh_3e0e_p10_15`, `clh_276c_p2_36`,
  `clh_concertation2007_p2_27`, `clh_38cb_p48_8`).
- Quatre ascenseurs entre la salle et les quais : `clh_276c_p1_5`, `clh_concertation2007_p2_14`, `clh_38cb_p63_4`.
- 92 000 correspondants de quai à quai : `clh_concertation2007_p2_2`, `clh_38cb_p48_7` (rattachés aux quais 1 et 2
  par l'un, aux quatre quais par l'autre).
- 110 000 correspondances RER/RER par la salle : 26 % de 423 000 (`clh_concertation2007_p2_7`) et `clh_38cb_p48_6`.
- Altitude du sol : R0 = 35,5 (`clh_3e0e_p27_1`, référentiel non écrit) est au-dessus de la cote des plus hautes eaux
  connues, 33,5 m NGF IGN 69 (`clh_38cb_p77_1`), comme le rapport le dit de tous les accès de surface.
