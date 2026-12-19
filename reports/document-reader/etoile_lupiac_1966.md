# Lecteur de documents, lot « etoile_lupiac_1966 » (2026-12-13)

Document : L. Lupiac, « Ligne régionale Est-Ouest. Construction de la station Étoile », Annales de l'ITBTP n° 226,
octobre 1966, tiré à part encarté au bulletin RATP de janvier 1967 (source `histolab_ratp_per001_196701_supplement2`,
36 pages PDF, droits réservés : faits seulement, `republiable: non`).

## Livrables
- `data/interim/document-reader/etoile_lupiac_1966.jsonl` : 125 faits `etlup_001` à `etlup_125`.
  Champs du schéma de la section 7, plus `figure`, `written_object`, `position_on_drawing`, `written_value`,
  `possible_readings`, `legibility`, `sigma_reading`, `datum_altimetric`, `republishable`.
- `data/interim/document-reader/etoile_lupiac_1966_entites.yaml` : 11 entités reprises, 7 proposées.
- Images de travail (non versionnées, `git check-ignore` vérifié) : `data/interim/document-reader/etoile_lupiac_1966_work/`.

## Méthode
- Couche texte extraite (PyMuPDF, `uv run python -I`, scripts hors du dépôt) ; 36 pages rendues à 200 dpi ; figures
  cotées recadrées à 400-1200 dpi. **Limite** : chaque page du PDF est une image numérisée d'environ 1652 × 2124 px,
  soit environ 200 dpi. Rendre à 600 ou 1200 dpi agrandit sans ajouter de détail. Les cotes de 2 mm de la fig. 2
  restent illisibles quel que soit le rendu.
- Les citations de texte (36 faits `text` ou `legend`) ont été retrouvées dans la couche texte, aux coupures de
  ligne près. Pour les figures, la citation reproduit l'inscription du dessin.
- Aucune mesure sur dessin : il n'y a pas d'échelle graphique. Les positions sont décrites en mots ; une différence ou
  une somme n'apparaît que sous l'étiquette « calcul ». État : métro (lignes 1, 2, 6) et gros oeuvre RER (voûte, culées,
  radier, quais, pénétrations) `existing` ; rail RER (voies non posées), gaine d'escalier mécanique, accès et couloirs
  `projected`. Sigma : la résolution pour les cotes existantes ; plus 10 % de la valeur si `projected` (règle de la
  section 7 appliquée telle quelle) ; une lecture douteuse prend un sigma qui couvre toutes ses lectures possibles.

## Pages lues
Toutes, texte et image. Pages utiles : 4 (résumé), 7 (fig. 2), 8 (texte et fig. 3), 9 (fig. 4 et 5), 10 (texte,
fig. 7), 11, 12 (fig. 8), 13 (fig. 9, 10), 14 (fig. 11), 16 (fig. 15), 17, 18 (fig. 16), 19, 22, 23 (fig. 22, 23),
27 (fig. 33), 28 (fig. 34), 30 (fig. 38, 39), 31, 32, 34. Pages 1-3, 5-6, 15, 20-21, 24-26, 29, 33, 35-36 : rien sur
les altitudes ni la disposition (procédés, essais, photographies, discussion).

## Repère altimétrique
**Non écrit.** Aucune occurrence de « NGF », « nivellement », « Bourdaloue », « orthométrique » ni de « cotes
rapportées à » dans le texte, les légendes et les figures. Il n'y a pas de cartouche. Le texte dit seulement « la
cote 33,14 », « la cote 31,39 », « la cote 32,08 », et p. 26 « la cote théorique définie au projet ». Rien n'est
converti.

## Figures décrites
- **Fig. 2 (p. 7)**, coupes transversales de cinq stations ; la coupe « STATION ETOILE » est pivotée de 90°. On y voit
  les stations des lignes 1 et 6 côte à côte, la ligne 2 dessous, puis la voûte du RER, et à côté le passage souterrain
  pour voitures projeté. Le mot « RAIL » est écrit pour les lignes 1, 6, 2 et le RER, mais les chiffres des lignes 1
  et 6 sont illisibles.
- **Fig. 3 (p. 8)**, plan d'implantation : PK, lots 5bis, 6a, 6b et 6c, puits, stations des lignes 1, 6 et 2 (voir
  « Disposition »).
- **Fig. 4 (p. 9)**, coupe schématique avec l'Arc de Triomphe en élévation : aucune cote d'altitude ; 7.80 m, 20.87 m,
  30.13 m.
- **Fig. 5 (p. 9)**, profil en long de la gare de l'avenue de la Grande-Armée (côté « NEUILLY ») à l'avenue de
  Friedland (côté « AUBER »). Échelle verticale différente de l'horizontale (sections des tunnels étirées) ; pas
  d'échelle graphique.
- **Fig. 7 (p. 10)**, a) projet initial abandonné (rail (33,58)) ; b) projet retenu (32.08).
- **Fig. 8 (p. 12) et 10 (p. 13)**, coupe de la partie ouest : NIVEAU DU RAIL (32,08m).
- **Fig. 11 (p. 14)**, puits principal : SOL (55,80), (56,70), (41,88) DESSUS RENFORCEMENT VOUTE, (37,98) FOND DE
  PUITS.
- **Fig. 15 (p. 16)**, coupe de la partie est : (40,51) à la clé, NIVEAU DU RAIL (32.08).
- **Fig. 16 (p. 18)**, coupe au droit de l'anneau 198 : LIGNE N°6 « Rail (48,16) » au-dessus de la voûte.
- **Fig. 22 (p. 23)**, puits d'accès est : SOL (56,66) et cinq cotes de limites de couches.
- **Fig. 33 (p. 27)**, plan du croisement avec la ligne 2 : anneaux numérotés de 91 à 156.
- **Fig. 34 (p. 28) et 38 (p. 30)**, ligne 2 au-dessus de la voûte : NIVEAU DU RAIL (41,78) ; fig. 34 aussi NIVEAU
  DU RAIL (32.08) pour le RER.
- **Fig. 39 (p. 30)**, pénétrations et gaine d'escalier mécanique : Quai (33,18).
- **Fig. 41 (p. 31)**, photographie du couloir d'intercommunication avec les lignes existantes, sans cote.

## Tableau des cotes (altitudes écrites)
Lisibilité : « lisible » = tous les chiffres lus ; « douteux » = lectures possibles données ; résolution de lecture
0,005 m (demi-centième) sauf indication.

| Valeur telle qu'écrite | Objet tel qu'écrit | Ouvrage | Figure | Page | Lisibilité | Position sur le dessin (si pas d'objet) |
|---|---|---|---|---|---|---|
| (45,84) | objet non écrit | ligne 1, section « L.n°1 », partie ouest | fig. 5 | 9 | lisible (45,64 peu probable) | en bas dans la section, sur un trait horizontal au-dessus du radier |
| (48,17) | objet non écrit | ligne 1, section « L.n°1 », extrémité est | fig. 5 | 9 | lisible (48,12 peu probable) | en bas dans la section, soulignée |
| RAIL (4?,?8) | RAIL | ligne 1, « LIGNE N°1 STATION ETOILE » | fig. 2 | 7 | illisible : 48,28, 46,28, 48,20 ou 46,20 | — |
| (48,28) ou (46,28) | objet non écrit | ligne 6, section « L.n°6 » au puits secondaire | fig. 5 | 9 | douteux : 2e chiffre 8 ou 6, dernier 8 ou 0 | en bas dans la section, soulignée |
| (48,28) ou (48,20) | objet non écrit | ligne 6, section « Ligne n°6 » (station) | fig. 5 | 9 | douteux sur le dernier chiffre | entre deux murets, sous les traits épais des quais |
| Rail (48,16) | Rail | ligne 6, coupe au droit de l'anneau 198 | fig. 16 | 18 | lisible | — |
| RAIL (illisible) | RAIL | ligne 6, « LIGNE N°6 STATION ETOILE » | fig. 2 | 7 | illisible | — |
| (41,78) | objet non écrit | ligne 2, section « L.n°2 » | fig. 5 | 9 | lisible | en bas dans la section, entre crochets |
| RAIL (41,78) | RAIL | ligne 2 | fig. 2 | 7 | à peine lisible (41,76 ou 41,70 possibles) | — |
| NIVEAU DU RAIL (41.78) | NIVEAU DU RAIL | ligne 2 au-dessus de la voûte | fig. 34 | 28 | lisible | — |
| NIVEAU DU RAIL (41,78) | NIVEAU DU RAIL | ligne 2 (mise sur tirants) | fig. 38 | 30 | lisible | — |
| 33,14 | quais | RER | texte | 10 | lisible | — |
| Quai(33,18) | Quai | RER | fig. 5 | 9 | lisible | — |
| Quai (33,18) et QUAI (33,18) | Quai | RER | fig. 39 (coupe A-B et plan) | 30 | lisible | — |
| 32,08 | niveau du rail | RER | texte | 10 | lisible | — |
| Niveau du rail (32,08) | Niveau du rail | RER | fig. 5 | 9 | lisible | — |
| NIVEAU DU RAIL (32,08m) | NIVEAU DU RAIL | RER, partie ouest | fig. 8 et fig. 10 | 12, 13 | lisible | — |
| NIVEAU DU RAIL (32.08) | NIVEAU DU RAIL | RER, partie est | fig. 15 et fig. 34 | 16, 28 | lisible | — |
| RAIL (32,08) | RAIL | RER | fig. 2 | 7 | à peine lisible | — |
| (32.08) | objet non écrit | RER, projet retenu | fig. 7 b | 10 | lisible | sur l'axe tireté de la voie |
| (33,58) | objet non écrit | RER, projet initial abandonné | fig. 7 a | 10 | lisible | sur l'axe tireté de la voie |
| 31,39 | radier | RER | texte | 10 | lisible | — |
| (39,88) | objet non écrit | voûte RER, à l'est de la ligne 2 | fig. 5 | 9 | lisible | trait de rappel sur le bord supérieur de la bande hachurée de la voûte |
| (40,51) | objet non écrit | voûte RER, partie est | fig. 15 | 16 | lisible (40,57 peu probable) | au sommet, sur la clé, au niveau du trait d'extrados |
| (41,88) | DESSUS RENFORCEMENT VOUTE | voûte au puits principal | fig. 11 | 14 | lisible | — |
| (37,98) | FOND DE PUITS | puits principal | fig. 11 | 14 | lisible | — |
| (56,70) | objet non écrit | puits principal | fig. 11 | 14 | lisible | au-dessus de la tête du puits |
| (28,30) | objet non écrit | sous le puits principal | fig. 5 | 9 | lisible | au fond de l'approfondissement sous le puits |
| (50,85) ? | objet non écrit | passage souterrain pour voitures, projeté | fig. 2 | 7 | douteux : 50,85, 50,65 ou 50,83 | dans le cadre du passage |
| Sol (56,50) | Sol | av. de la Grande-Armée, puits principal | fig. 5 | 9 | lisible | — |
| Sol (57,42) | Sol | milieu de la place | fig. 5 | 9 | lisible | — |
| Sol (56,39) | Sol | av. de Friedland, puits est | fig. 5 | 9 | lisible | — |
| Sol (57,42) env. | Sol | place, au-dessus des lignes 1 et 6 | fig. 2 | 7 | lisible | — |
| SOL (55,80) | SOL | av. de la Grande-Armée, à côté du puits principal | fig. 11 | 14 | lisible | — |
| SOL (56,66) | SOL | puits d'accès est, place de l'Étoile | fig. 22 | 23 | 56,66 ou 56,68 | — |
| (55,36) (45,41) (40,27) (32,53) (30,02) | objet non écrit | limites de couches au puits est | fig. 22 | 23 | lisibles | sur les traits ondulés entre couches |
| (24,37) | objet non écrit | collecteur Marceau | fig. 5 | 9 | lisible | trait de rappel au bas de la section |
| Nappe (22,00) env. / Nappe (22,20) env | Nappe | — | fig. 5 / fig. 2 | 9 / 7 | lisibles | — |

## Sol et ouvrage sur la même figure
Une différence n'est donnée ci-dessous qu'avec l'étiquette « calcul » et le signalement de la position.

| Ligne | Figure | Cote de l'ouvrage | Cote du sol et où elle est posée | Sol au droit de l'ouvrage ? |
|---|---|---|---|---|
| 1 (ouest) | fig. 5 | (45,84), objet non écrit | (56,50) au puits principal, Grande-Armée, extrémité ouest ; (57,42) au milieu | **non** : aucune cote de sol au droit de la section |
| 1 (est) | fig. 5 | (48,17), objet non écrit | (56,39) au puits est, Friedland, juste à l'est de la section | presque : la cote de sol est contiguë (calcul 8,22 m) |
| 1 (station) | fig. 2 | RAIL illisible | Sol (57,42) env., au-dessus des stations 1 et 6 | oui, mais la cote de l'ouvrage est illisible |
| 6 (ouest) | fig. 5 | (48,28) ou (46,28) | aucune au puits secondaire | **non** |
| 6 (station) | fig. 5 | (48,28) ou (48,20) | (56,39) à l'extrémité est ; (57,42) au milieu | **non** |
| 6 (station) | fig. 2 | RAIL illisible | Sol (57,42) env. | oui, mais la cote de l'ouvrage est illisible |
| 6 (anneau 198) | fig. 16 | Rail (48,16) | aucune cote de sol | **non** |
| 2 | fig. 5 | (41,78), objet non écrit | (57,42) posée à peu près à l'aplomb de la section L.n°2 | à peu près (calcul 15,64 m) |
| 2 | fig. 2 | RAIL (41,78), à peine lisible | Sol (57,42) env. | oui (calcul 15,64 m) |
| RER | fig. 5 | Niveau du rail (32,08) ; Quai (33,18) | (56,50) Grande-Armée, (57,42) milieu, (56,39) Friedland | oui : rail sur toute la longueur (calculs 24,42 / 25,34 / 24,31 m) |
| RER | fig. 2 | RAIL (32,08) | Sol (57,42) env. | oui (calcul 25,34 m) |
| puits ouest | fig. 11 | (41,88), (37,98) | SOL (55,80) et (56,70) | ce ne sont pas des cotes de rail |

## Position en long (question 4)
- Ordre d'ouest en est sur la fig. 5 : puits principal (avenue de la Grande-Armée) ; **L.n°1 (45,84)** dans la partie
  ouest (50 m), entre le puits principal et le puits secondaire ; limite des parties ouest et est ; **L.n°6 (48,28 ou
  46,28)**, juste à l'est de cette limite, traversée par le contour du puits secondaire ; **L.n°2 (41,78)** vers le
  milieu du profil, posée sur la voûte ; (39,88) ; **station Ligne n°6 (48,28 ou 48,20)** dans la partie est ;
  **L.n°1 (48,17)**, accolée à l'est de la station de la ligne 6, juste à l'ouest du **puits est (avenue de
  Friedland)**.
- (45,84) : section libellée « L.n°1 », dessinée en tunnel sans quais, dans la partie ouest, côté Grande-Armée. Le
  texte p. 11 : la partie ouest « passe entièrement sous la ligne no 1, qui traverse en biais ». La fig. 3 montre la
  ligne 1 qui recoupe la partie ouest en biais.
- (48,17) : section libellée « L.n°1 » (pas « station »), dessinée en tunnel, à l'extrémité est près du puits est.
  Sur la fig. 3, la station de la ligne 1 est au nord de la gare RER, au-dessus de la culée nord, et la ligne 1 recoupe
  l'extrémité est de la gare vers les Champs-Élysées. Le document ne dit pas si (48,17) est déjà dans la station ou
  dans le tunnel est ; non tranché.
- **La station de la ligne 1 n'est pas cotée sur la fig. 5.** Elle n'est cotée que sur la fig. 2 (« LIGNE N°1 STATION
  ETOILE », « RAIL (4?,?8) »), où les chiffres sont illisibles.
- Repères texte : anneaux de 0,80 m (p. 16) numérotés depuis l'extrémité est du lot de 175 m (p. 17). La ligne 6 passe
  au-dessus de l'anneau 198 (calcul : 198 × 0,80 = 158 m depuis l'extrémité est, soit environ 17 m à l'est de la
  limite des parties ouest et est, ce qui correspond à la section L.n°6 de la fig. 5). Les lignes 1 et 6 passent
  au-dessus de l'anneau 15 (environ 12 m de l'extrémité est). La fig. 33 place le tunnel de la ligne 2 vers les anneaux
  118 à 128 (lecture approximative).

## Écarts verticaux écrits
| Fait | Valeur et objet tels qu'écrits | Page |
|---|---|---|
| etlup_049 | « sa voûte étant calée directement sous le radier » de la ligne 2 | 4 |
| etlup_076 | radier de la ligne 2 « à quelques centimètres seulement au-dessus de la voûte » | 27 |
| etlup_066 | partie ouest : sous la ligne 1 et partiellement sous la ligne 6, « charge de terre intermédiaire d'environ 4 m » ; on ne sait pas si les 4 m portent sur la ligne 6 seule ou sur les deux lignes | 11 |
| etlup_069 | « La ligne no 6 passe à 6 m environ au-dessus de la moitié Nord de l'anneau 198 » ; objet (radier ou rail) non écrit | 17 |
| etlup_070 | lignes 1 et 6 « à la même distance de l'anneau 15, sur les trois quarts Sud » | 17 |
| etlup_108 | fig. 16 : 8,00 m de la face inférieure de l'ouvrage de la ligne 6 jusqu'à la voûte, à l'aplomb de son axe (cote de dessin, objet non écrit) | 18 |
| etlup_053 | 17 m environ : profondeur occupée par les lignes 1, 6 et 2 | 8 |
| etlup_056 | couverture de marnes et caillasses de 3 à 4 m au-dessus de la voûte | 10 |
| etlup_028 | fig. 2 : 0,60 m ou 0,40 m, cote verticale au-dessus de la clé, sous la ligne 2 | 7 |

## Dimensions et disposition
- Gare RER (gros oeuvre existant) : longueur intérieure 225 m (p. 8 ; fig. 3 écrit aussi 228 m, objet non écrit) ;
  partie ouest 50 m et partie est 175 m ; PK 4041,50, 4091,50 et 4266,50 (fig. 3) ; ouverture 20,87 m (21 m au
  résumé) ; largeur hors culées 30,13 m (partie est) et 28,37 m (partie ouest) ; deux quais de 7,00 m et entre-quai de
  6,87 m ; piédroits de 1,65 m au-dessus des quais ; flèche 5,05 m ; intrados R 13,30 m ; radier 1,75 m sous les
  quais ; clé 0,60 m (partie est) et 1,20 m (partie ouest) ; culée 4,63 m en plan. Hauteurs cotées : 8,50 m et 9,10 m
  (fig. 15), 7,80 m (fig. 4), 5,10 m + 2,70 m (fig. 8), 8,70 m et 6,70 m (fig. 7 b), 1,10 m entre rail et quai
  (fig. 15).
- Puits : principal, Ø intérieur 13 m, désaxé de 2,15 m, prévu en partie comme ouvrage d'aération (p. 34, projeté) ;
  secondaire, Ø 5 m ; puits est (puits Friedland), Ø 5 m ; chambre de départ de 8,70 m de large.
- Ouvrages voyageurs : pénétrations de 3,20 m exécutées dans les culées (existant) vers le « réseau de couloirs et
  d'intercommunications desservant les quais » (p. 31) ; fig. 39 : deux pénétrations côte à côte (trumeau de 4,80 m,
  lecture douteuse : 1,80), hautes de 2,80 m au-dessus du quai (ou 2,60), donnent sur un vestibule derrière la culée,
  puis sur une gaine voûtée parallèle à la gare (9,08 m entre la culée et le mur extérieur, ou 9,00) où montent
  plusieurs escaliers mécaniques, avec une machinerie dessous (projeté). La culée est commune avec la gaine (p. 19).
  Passage de 3,50 m réservé contre le piédroit (p. 32). Environ quarante escaliers mécaniques prévus (p. 34, projeté).
  Couloir d'intercommunication avec les lignes existantes : photographie seule (fig. 41).
- Disposition (fig. 3, lecture du plan, rien de recopié) : gare RER ouest-est, de la Grande-Armée à Friedland, au nord
  de l'Arc. Station de la ligne 1 au nord de la gare, au-dessus de sa moitié est. Station de la ligne 6 accolée au sud
  de celle de la ligne 1, au-dessus de la gare. Station de la ligne 2 au nord, sous l'avenue de Wagram ; tunnel de la
  ligne 2 en biais (45° environ, p. 27). Ligne 1 recoupant la gare à l'ouest et à l'est ; ligne 6 recoupant la gare
  près du puits secondaire et à l'extrémité est.
- Ligne 2 (fig. 33, 34) : tunnel de 8,60 m (et 7,10 m), radier de 6,50 m d'ouverture, 0,60 m d'épaisseur, 0,55 m de
  flèche.

## Désaccords avec les faits du Documentaliste (`etoile_cotes_f…`)
1. `f015` place Sol (57,42) au « centre de la place (puits secondaire) ». À l'image, l'étiquette est posée vers le
   milieu du profil, à peu près à l'aplomb de la section L.n°2, nettement à l'est du puits secondaire.
2. `f013` lit (48,28) pour la section L.n°6 de l'ouest. Lecture ici : 48,28 ou 46,28 (2e chiffre), et dernier chiffre 8
   ou 0. De plus, la fig. 16 (p. 18), que le Documentaliste n'a pas relevée, écrit « Rail (48,16) » pour la ligne 6 à
   l'anneau 198, à l'endroit où le texte place la ligne 6 côté ouest.
3. `f012` lit (48,28) pour la station de la ligne 6. Lecture ici : 48,28 ou 48,20.
4. `f017` lit SOL (56,66). Lecture ici : 56,66 ou 56,68.
5. `f010` et la synthèse du Documentaliste rapportent « station M6 9,1 m et M1 est 9,2 m » au sol du centre de la
   place. Or aucune cote de sol n'est posée au droit de la station de la ligne 6 sur la fig. 5 ; seule (56,39) est
   contiguë à L.n°1 (48,17).
6. `f021` attribue les 4 m à « la ligne 1 et la voûte ». Dans le texte, la proposition suit « partiellement sous la
   ligne n° 6 » : elle peut ne porter que sur la ligne 6.
7. Le Documentaliste lit « (50,85 ?) » pour le passage pour voitures. Lecture ici : 50,85, 50,65 ou 50,83 ; douteux.
8. Non relevés par le Documentaliste : (40,51) à la clé (fig. 15), (41,88) DESSUS RENFORCEMENT VOUTE et (37,98) FOND
   DE PUITS (fig. 11), (28,30) (fig. 5), cinq cotes de couches (fig. 22), (33,58) du projet abandonné (fig. 7 a), 8,00 m
   et 7,45 m (fig. 16), dimensions de la fig. 39.
9. Accord : (45,84), (48,17), (41,78) et son objet « niveau du rail » (fig. 38), (39,88), 33,14 et 33,18, 32,08,
   31,39, (56,50), (57,42), (56,39), (55,80), (56,70), et le repère non écrit.

## Illisible ou absent
- Illisibles : les chiffres de RAIL des stations des lignes 1 et 6 sur la fig. 2 (image source à environ 200 dpi).
- Absent : aucune cote d'altitude de la station de la ligne 1 sur une figure lisible ; aucun mot d'objet pour les
  cotes des sections de la fig. 5 (lignes 1, 6, 2) ; aucun repère altimétrique ; aucune cote de sol au droit des
  sections L.n°1 ouest, L.n°6 ouest et de la station de la ligne 6 ; aucune longueur de couloir ni position chiffrée
  des pénétrations le long des quais.
- Aucune source inaccessible ; aucun accès réseau.
