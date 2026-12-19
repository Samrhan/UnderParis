# Lecteur de documents, lot « etoile_rer_1965_1967 » (2026-12-13)

Sorties : `data/interim/document-reader/etoile_rer_1965_1967.jsonl` (81 faits, `etrer_001` à `etrer_081`, tous
`republiable: non`), `data/interim/document-reader/etoile_rer_1965_1967_entites.yaml`. Images de travail dans
`data/interim/document-reader/etoile_rer_1965_1967_work/` (ignoré par Git, vérifié avec `git check-ignore`).

## Méthode
- PyMuPDF lancé par `uv run python -I`, scripts hors de `data/raw` ; aucun fichier de `data/raw` modifié ; aucun accès réseau.
- Couche texte extraite, puis pages rendues à 150 dpi ; figures cotées recadrées et agrandies (Lanczos x3 à x10).
- **Résolution native des scans : 200 dpi** (une image pleine page de 1652 x 2124 px par page, dans les deux PDF).
  Un rendu à 300-1200 dpi n'ajoute aucune information : les chiffres de 2 mm de haut tiennent sur 10 à 15 px. Les
  chiffres flous le restent.
- Aucune mesure sur dessin (D-015) : aucune figure ne porte d'échelle graphique. Section « mesuré sur dessin » vide.
- Sigma : règle de la fiche appliquée à la lettre (résolution + 10 % de la valeur pour un état « projete »). Pour une
  cote absolue cela donne 1 à 6 m ; l'incertitude de lecture seule est la résolution (0,005 m) ou l'écart des
  lectures possibles. Les cotes suivies de « env » gardent sigma = résolution (rien dans la règle ne les élargit) :
  à reprendre par le Modélisateur.
- Cotes floues : `value` nulle, `possible_readings` renseigné, sigma = demi-écart + résolution. Rien n'est tranché.

## Pages lues
- **1965** (`histolab_ratp_per001_196505_supplement`, 20 p.) : toutes. Figures cotées : p. 7 (Doc. 121, La Défense),
  p. 9 (Doc. 125, injections, nappe (24,00)), p. 10 (Doc. 127, Seine), p. 13 (Doc. 133, Étoile), p. 14 (Doc. 135,
  Friedland), p. 15 (Doc. 136 parking Haussmann, Doc. 137 Saint-Augustin), p. 16 (Doc. 138, Auber). Plans sans cote :
  p. 4, 6, 8. p. 19-20 vides.
- **1967** (`histolab_ratp_per001_196701_supplement1`, 32 p.) : toutes. Figures cotées : p. 7 (Doc. 242-243,
  Nanterre), p. 8 (Doc. 244 station « M », Doc. 245 sous SNCF), p. 11 (Doc. 121 repris), p. 13 (Doc. 125 repris),
  p. 14 (Doc. 127 repris), p. 18 (Doc. 256, avenue de Neuilly), p. 19 (Doc. 258, coupe schématique Étoile, sans cote
  de niveau), p. 20 (Doc. 135 repris), p. 21 (Doc. 136-137 repris), p. 22 (Doc. 260, Auber), p. 26 (Doc. 266,
  Nation), p. 27 (Doc. 268, garage), p. 28 (Doc. 269, Courteline). p. 29-32 vides.
- Figures reprises en 1967 (Doc. 121, 125, 127, 135, 136, 137) : comparées une à une, **valeurs identiques** ; un
  seul fait par cote (source 1965), la reprise est notée dans le fait.

## Repère des cotes
**Non écrit.** Aucune occurrence de « NGF », « repère », « nivellement » ou « altitude » dans les couches texte ;
aucune légende de repère sur les figures. Rien n'est converti. Cohérence interne seulement : à Auber (1967) sol
(34,20) - quai (2,80) = 31,40, égal à hl_001 (« quais à 31,40 m sous le niveau de la rue ») ; à Étoile (1965) sol
[57 42] - rail [32 08] = 25,34 (hl_018 : 25 m).

## 1. Coupe de l'Étoile, 1965, PDF p. 13 (Doc. 133, p. imprimée 11)
Titre : « Section La Défense - Étoile, STATION ÉTOILE, Coupe transversale, TERRASSEMENTS DE LA VOUTE A PLEINE
SECTION ». Elle passe **par la station de la ligne 1 et par celle de la ligne 6** (« station "ETOILE" » écrit dans
chacune, côte à côte) et **par le tunnel de la ligne 2** (« ligne n°2 », sans le mot « station »), qui repose sur la
voûte RER. Séparateur décimal : un blanc (« 48 29 »). Délimiteurs lus comme crochets ; parenthèses non exclues à
200 dpi.

| Cote écrite | Objet tel qu'écrit | Ligne | Lisibilité | Lectures possibles | Résolution | Fait |
|---|---|---|---|---|---|---|
| [48 29] | Rail | 1 | dernier chiffre flou | 48,29 ; 48,28 | 0,005 | etrer_001 |
| [48 25] | Rail | 6 | dernier chiffre couvert par un trait | 48,25 ; 48,28 ; 48,29 | 0,005 | etrer_002 |
| [41 78] | Rail | 2 | lisible | 41,78 | 0,005 | etrer_003 |
| [32 08] | Rail | RER | lisible | 32,08 | 0,005 | etrer_004 |
| [57 42] env | aucun (sur la ligne du sol) | sol de la place | lisible | 57,42 | 0,005 | etrer_005 |
| [58 62] env | aucun (sol au pied de l'Arc) | sol | 2e chiffre barré | 58,62 ; 50,62 | 0,005 | etrer_006 |
| [50 83] | aucun (ouvrage en tiretés, « passage souterrain pour voitures (projeté) » sur Doc. 258 de 1967) | — | 2e et dernier chiffres incertains | 50,83 ; 50,85 ; 58,83 | 0,005 | etrer_007 |
| 700, 700, 2087, 3013, 463, 463 | aucun (unité non écrite, cm) | RER | lisible | — | — | etrer_008-010 |
| 5600 | aucun (sous le soubassement de l'Arc, près de l'axe) | — | lisible | — | — | non relevé (objet inconnu) |

Cote du sol de la même coupe : [57 42] env (à gauche de l'Arc) et [58 62] env (au pied du soubassement).

## 2. Tableau des cotes par station et ouvrage
Lisibilité « lisible » sauf mention. Résolution 0,005 pour toutes les cotes à deux décimales.

| Valeur écrite | Objet tel qu'écrit | Ouvrage | Station / lieu | Figure | Page PDF | État | Fait |
|---|---|---|---|---|---|---|---|
| (61,81) | parvis | dalle du parvis | La Défense | Doc. 121 (1965 et 1967) | 1965 p. 7 ; 1967 p. 11 | projeté | etrer_016 |
| (55,50) | aucun | plancher latéral | La Défense | Doc. 121 | 7 | projeté | etrer_017 |
| (51,50) | aucun (« salle des échanges ») | plancher | La Défense | Doc. 121 | 7 | projeté | etrer_018 |
| (44,73) | aucun | plancher niveau mezzanine | La Défense | Doc. 121 | 7 | projeté | etrer_019 |
| (37,73) | aucun | dalle près des voies (quai probable) | La Défense | Doc. 121 | 7 | projeté | etrer_020 |
| (36,63) | aucun | trait au niveau des roues | La Défense | Doc. 121 | 7 | projeté | etrer_021 |
| Rail (9,80) | Rail | caisson RER | Seine, grand bras | Doc. 127 | 1965 p. 10 ; 1967 p. 14 | projeté | etrer_024 |
| SEINE (23,20) | SEINE | plan d'eau | Seine | Doc. 127 | 10 | existant | etrer_025 |
| (18,97) | aucun | dessus du béton coulé sous l'eau | Seine | Doc. 127 | 10 | projeté | etrer_026 |
| Niveau du Rail (22,62) | Niveau du Rail | tunnel M1 | avenue de Neuilly | Doc. 256 | 1967 p. 18 | existant | etrer_049 |
| Rail(12,08) | Rail | tunnel RER | avenue de Neuilly | Doc. 256 | 1967 p. 18 | projeté | etrer_050 |
| (34,23) | aucun (« Contre allée NORD ») | sol | avenue de Neuilly | Doc. 256 | 1967 p. 18 | existant | etrer_051 |
| Rail [48 29] / [48 25] / [41 78] / [32 08] | Rail | M1 / M6 / M2 / RER | Étoile | Doc. 133 | 1965 p. 13 | voir §1 | etrer_001-004 |
| Rail (25 53) | Rail | tunnel RER | avenue de Friedland | Doc. 135 | 1965 p. 14 ; 1967 p. 20 | projeté | etrer_027 |
| Sol (48 92) | Sol | chaussée | avenue de Friedland | Doc. 135 | 14 | existant | etrer_028 |
| Nappe (16 50) | Nappe | — | avenue de Friedland | Doc. 135 | 14 | existant | etrer_029 |
| (16,40) | aucun | trait au niveau des roues | parking Haussmann | Doc. 136 | 1965 p. 15 ; 1967 p. 21 | projeté | etrer_030 |
| Rail (6.40) | Rail | tunnel RER | sous Saint-Augustin | Doc. 137 | 1965 p. 15 ; 1967 p. 21 | projeté | etrer_033 |
| Rail (23,00) (x2) | Rail | station M9 | Saint-Augustin | Doc. 137 | 15 | existant | etrer_034 |
| Sol(31,67) | Sol | boulevard Haussmann | Saint-Augustin | Doc. 137 | 15 | existant | etrer_035 |
| Rail(120) | Rail | station RER | Auber | Doc. 138 | 1965 p. 16 | projeté | etrer_036 (virgule non visible) |
| (2,80) | aucun (sur le quai) | quais | Auber | Doc. 138 / Doc. 260 | 1965 p. 16 ; 1967 p. 22 | projeté | etrer_037, etrer_057 |
| (8,00) | aucun (1967 : « Salle des Echanges ») | plancher | Auber | Doc. 138 | 16 | projeté | etrer_038 |
| (11,50) | aucun (1967 : « Mezzanines ») | plancher | Auber | Doc. 138 | 16 | projeté | etrer_039 |
| Rail (22,18) | Rail | tunnel M3 | rue Auber | Doc. 138 | 1965 p. 16 | existant | etrer_040 |
| RAIL (28,18) | RAIL | tunnel M3 | rue Auber | Doc. 260 | 1967 p. 22 | existant | etrer_059 |
| RAIL (1,70) | RAIL | station RER | Auber | Doc. 260 | 1967 p. 22 | projeté | etrer_056 |
| (34,20) | aucun | chaussée rue Auber | Auber | Doc. 260 | 1967 p. 22 | existant | etrer_058 |
| -(2,00) | aucun | sous le radier | Auber | Doc. 260 | 22 | projeté | etrer_060 |
| Nappe (16,00) | Nappe | — | Auber | Doc. 138 | 16 | existant | etrer_041 |
| RAIL (24,09) | RAIL | station RER | Nation | Doc. 266 | 1967 p. 26 | projeté | etrer_063 |
| (25,19) (x2) | aucun (sur les quais) | quais RER | Nation | Doc. 266 | 26 | projeté | etrer_064 |
| (49,38) ENV. | aucun | place | Nation | Doc. 266 | 26 | existant | etrer_065 |
| RAIL (43,58) | RAIL | station M2 | Nation | Doc. 266 | 26 | existant | etrer_066 |
| RAIL(43,05) ; RAIL (42,89) | RAIL | raccordements 1-2 et 2-9 | Nation | Doc. 266 | 26 | existant | non dupliqués (hlra_006-007) |
| Rail (23.66) (x2) | Rail | souterrains de garage | ouest de Nation | Doc. 268 | 1967 p. 27 | projeté | etrer_068 |
| Sol (44.93) | Sol | — | ouest de Nation | Doc. 268 | 27 | existant | etrer_069 |
| Rail (34.20) | Rail | tunnel RER | avenue Courteline | Doc. 269 | 1967 p. 28 | projeté | etrer_070 |
| Sol ( 50,92) | Sol | — | avenue Courteline | Doc. 269 | 28 | existant | etrer_071 |
| Rail (27.10) ; Sol (34.40) env. | Rail ; Sol | souterrain hors nappe | Nanterre | Doc. 242 | 1967 p. 7 | projeté / existant | etrer_072-073 |
| Rail (20.08) ; Sol (29.50) env. | Rail ; Sol | souterrain dans la nappe | Nanterre | Doc. 243 | 1967 p. 7 | projeté / existant | etrer_074-075 |
| (41,10) ; (34,10) | aucun | niveaux haut et bas de la station | station « M » | Doc. 244 | 1967 p. 8 | projeté | etrer_076-077 |
| Sol actuel (51,50) ENV. ; Sol futur(65,20) | Sol actuel ; Sol futur | — | station « M » | Doc. 244 | 8 | existant / projeté | etrer_078 |
| (36.68) ; (36.69) | aucun | voies RER I, II, garage | sous SNCF Paris-Versailles | Doc. 245 | 1967 p. 8 | projeté | etrer_079 |
| Rail (54.41) | Rail | voies SNCF | sous SNCF Paris-Versailles | Doc. 245 | 8 | existant | etrer_080 |

## 3. Sol et ouvrage sur la même figure
| Figure | Sol (écrit) | Ouvrage (écrit) | Écart (soustraction, pas une mesure) |
|---|---|---|---|
| Doc. 133 Étoile | [57 42] env | Rail RER [32 08] ; Rail M2 [41 78] ; Rail M1 [48 29] ; Rail M6 [48 25] | 25,34 ; 15,64 ; 9,13 ou 9,14 ; 9,13 à 9,17 |
| Doc. 121 La Défense | sol non coté ; parvis (61,81) | (37,73) quai probable ; (36,63) | 24,08 ; 25,18 |
| Doc. 127 Seine | pas de sol (SEINE (23,20)) | Rail (9,80) | 13,40 sous le plan d'eau |
| Doc. 256 av. de Neuilly | (34,23) contre-allée nord | Rail M1 (22,62) ; Rail RER (12,08) | 11,61 ; 22,15 |
| Doc. 135 Friedland | Sol (48 92) | Rail RER (25 53) | 23,39 |
| Doc. 136 parking Haussmann | **sol non coté** (hauteur 24,28 cotée) | (16,40) | — |
| Doc. 137 Saint-Augustin | Sol(31,67) | Rail M9 (23,00) ; Rail RER (6.40) | 8,67 ; 25,27 |
| Doc. 138 Auber 1965 | **sol non coté** | Rail(120) ; (2,80) ; Rail M3 (22,18) | — |
| Doc. 260 Auber 1967 | (34,20) | RAIL (1,70) ; (2,80) ; RAIL M3 (28,18) | 32,50 ; 31,40 ; 6,02 |
| Doc. 266 Nation | (49,38) ENV. | RAIL RER (24,09) ; (25,19) ; RAIL M2 (43,58) | 25,29 ; 24,19 ; 5,80 |
| Doc. 268 garage ouest Nation | Sol (44.93) | Rail (23.66) | 21,27 |
| Doc. 269 Courteline | Sol ( 50,92) | Rail (34.20) | 16,72 |
| Doc. 242 / 243 Nanterre | Sol (34.40) env. / Sol (29.50) env. | Rail (27.10) / Rail (20.08) | 7,30 / 9,42 |
| Doc. 244 station « M » | Sol actuel (51,50) ENV. | (41,10) ; (34,10) | 10,40 ; 17,40 |
| Doc. 245 sous SNCF | pas de sol (Rail SNCF (54.41)) | (36.68) | 17,73 sous le rail SNCF |

## 4. Profondeurs, dimensions et dispositions écrites (texte)
- « implantation profonde (20 à 25 m sous la chaussée) » au centre (1965 p. 5 ; 1967 p. 5) : etrer_015.
- Étoile : 225 m, deux quais de 7 m, voûte de 21 m (0,60 m en clef, 1 m aux naissances), hors nappe, « sous trois
  lignes de métro en exploitation » (1965 p. 13) ; gros oeuvre « terminée depuis octobre 1965 » (1967 p. 18) ; voûte
  « directement bloqué au radier » du tunnel M2 (1967 p. 19).
- Ouest de l'Étoile : extrados de la voûte RER tangent au radier de la ligne 1 (1967 p. 16) ; Robbins 2 900 m (1965)
  ou 2 700 m (1967) attaqué depuis l'Étoile.
- La Défense : quatre voies, 225 m, 65 m x 27 m, 5 niveaux de circulation (1965 p. 6 ; 1967 p. 10).
- Auber : 39 m x 19 m, quais latéraux de 8,50 m, deux étages de planchers, culées creuses de 13 m avec escaliers
  fixes et mobiles, voûte d'environ 24 m, rue de 22 m ; reliée aux six lignes de Saint-Lazare, Havre-Caumartin et
  Opéra ; garage de 700 m à l'est (1967 p. 22).
- Nation : 225 m, quais de 7 m et 11 m, voûte de 25 m, sous deux lignes de métro (1967 p. 25).
- Station « M » (Nanterre) : deux niveaux superposés (« VERS BANLIEUE » en haut, « VERS PARIS » en bas).
- La Défense ouest : « Couloir pour piétons S.N.C.F. - R.E.R. » sous la ligne Paris-Versailles RD (etrer_081).
- Charge d'eau sous la rue Auber : 25 m (1965 p. 14) ; 18 m (1967 p. 20).

## Désaccords et confirmations
- **Documentaliste** :
  - etoile_cotes_f011 (M1 « Rail [48 29] », dernier chiffre « 9 probable ») : même lecture probable ; je laisse 48,28
    possible et ne tranche pas (etrer_001). Sa note dit à la fois « crochets » et « entre parenthèses ».
  - Rapport, § 2 : M6 « Rail [48 29] ». Je lis « [48 25] », dernier chiffre couvert par un trait (5, 8 ou 9) :
    **désaccord sur le dernier chiffre de M6** (etrer_002).
  - [41 78], [32 08], [57 42] env : d'accord. Il ne cite pas [58 62] env ni [50 83] sur Doc. 133.
  - etoile_cotes_f024 (Neuilly, Niveau du Rail (22,62), sol (34,23), rail RER (12,08)) : confirmé (etrer_049-051).
  - Rapport : Doc. 258-259 « identique à la fig. 4 » de Lupiac : non vérifié ici (autre document).
- **histolab_rer_a_coupes** : Nation hlra_001-012 confirmés à l'identique par Doc. 266 (1967) ; Étoile hlra_013-015
  (30,13 ; 20,87 ; 7,80) confirmés par Doc. 258 et par Doc. 133 (3013, 2087) ; Auber hlra_017-020 (RAIL (1,70),
  (2,80), (8,00), (11,50)) confirmés par Doc. 260 de 1967, mais **1965 Doc. 138 écrit « Rail(120) »** pour le rail.
- **Entre les deux notices** : rail M3 sous la rue Auber, « Rail (22,18) » (1965) contre « RAIL (28,18) » (1967),
  6 m d'écart ; rail RER d'Auber 1,20 (1965) contre 1,70 (1967) ; charge d'eau rue Auber 25 m contre 18 m. Rien n'est
  tranché ; les deux valeurs sont gardées.
- **campagne_histolab** : hl_001 (Auber, quais à 31,40 m sous la rue) et hl_018 (Étoile, rail à 25 m sous le sol)
  sont cohérents avec les écarts sol-ouvrage des figures. hl_019 (228 m) contre 225 m (deux notices).

## Illisible, absent, non relevé
- Dernier chiffre de M1 et de M6 sur Doc. 133 (scan à 200 dpi : rien de plus à tirer d'un rendu plus fin).
- Sol non coté : Doc. 136 (parking Haussmann), Doc. 138 (Auber 1965), Doc. 121 (La Défense : parvis seulement).
- Objet non écrit pour la plupart des cotes de quai et de plancher (La Défense, Auber, Nation, station « M »).
- Aucune cote de niveau à l'Étoile dans la notice de 1967 (Doc. 258 : dimensions seulement).
- Non relevés (lignes géologiques ou objets inconnus) : couches (32 60), (18 40), (17,80), (21,00), (19,00),
  (-13,90), (12,05), (11,85), (0,55), nappe (24,00) de Doc. 125, « 5600 » de Doc. 133, égouts « R » de Doc. 135,
  137, 256, 268.
- Positions le long du tracé (avenue de Neuilly, Friedland, Haussmann, Nanterre, garage de Nation) : non écrites.
- Sources inaccessibles : aucune (pas d'accès réseau dans ce lot).
