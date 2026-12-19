# Lectures à l'aveugle : lot `campagne_apports` (Vérificateur, étape 1)

Écrit avant toute ouverture du lot des candidats, du rapport du Modélisateur, de `reports/campaign_anchors.md` et
des fichiers `apport_*`. Seul fichier du lot lu : `reports/verification/apports_questions.md`. Pages mises en image
à 300 dpi (zooms de 400 à 900 dpi sur zones découpées) avec PyMuPDF, dans le dossier temporaire de la session.
Aucune image reproduite ici ; citations courtes.

Documents : `data/raw/apport_utilisateur/EOLE-EIA-Chapitre2.pdf` (étude d'impact actualisée Eole, pagination
imprimée « Page N / 1037 » ; page PDF 25 = p. 55 imprimée, 29 = 59, 48 = 78, 58 = 88) ;
`data/raw/docs/igedd_ae_eole_defense_2015/150527_eole_loi_sur_l_eau_gare_la_defense.pdf` (avis Ae du 27 mai 2015,
page PDF 8). Les figures d'Eole p. 25 et p. 29 sont des images matricielles de faible définition incrustées
(les cotes y sont floues) ; la figure 4 de l'Ae est vectorielle/nette ; p. 48 et p. 58 sont du texte ou des
étiquettes nettes.

Certitude : « sûre » = chiffre net ; « probable » = chiffre flou mais un seul choix cohérent ; « incertaine » =
deux lectures possibles.

## ap_001 : Eole 2018, p. 29 (fig. 52 « Coupe de la gare Porte Maillot », source SED)

- Valeur lue : **+10.85**, étiquette « Z Rail » (le rail du RER E, sous la voûte de la gare Eole). Certitude :
  probable-sûre (10.85 ; seul le dernier chiffre est un peu flou, 10.85 cohérent avec le reste).
- Autres cotes de la même coupe : « +11.770 Sol fini » (niveau du quai Eole, 0,92 m au-dessus du rail),
  « +13.010 Axe tunnelier », dalle de couverture « +39.000 », mention « Quais à -29.23 environ du TN < 30m »
  (donc TN implicite ≈ 11,77 + 29,23 = 41,0).
- Repère : le mot NGF **est écrit sur la figure**, mais une seule fois, sur une autre cote : « SELON GC NGF + 20.00 »
  au pied du parking du Palais des Congrès. Les cotes du rail et du quai sont des nombres nus « +10.85 ». Le repère
  est donc écrit sur la figure mais pas sur la cote elle-même ; tout le dessin est visiblement dans le même système
  (la même mention « NGF + 20.00 » au même endroit figure sur la coupe de l'Ae 2015, qui est en NGF/IGN 69).
- Objet : rail du RER E, gare Porte Maillot (Eole).
- État : **projet** à la date du document (étude d'impact actualisée, verbes au futur : « La gare disposera… »).

## ap_002 : même coupe

- Valeur lue : **+28.130**, étiquette « Quai Métro », dans la voûte elliptique à droite de la gare Eole.
  Certitude : probable-sûre.
- Ligne : non écrite sur la figure ; le texte de la même page dit que la salle d'échanges est « située au niveau
  des quais de la ligne M1 » et que la correspondance avec M1 « s'effectue à niveau avec le quai direction La
  Défense ». Il s'agit donc de la **ligne 1**, quai direction La Défense (déduction du texte de la page, pas
  étiquette du dessin).
- Repère : comme ap_001 (NGF écrit ailleurs sur la figure, nombre nu ici). Objet : quai (niveau fini du quai, pas
  le rail). État : ouvrage existant (station de ligne 1 existante), représenté sur une coupe de projet.
- Recoupement : rail de la ligne 1 ≈ 28,13 − ~1,05 ≈ 27,1, à comparer avec ap_003.

## ap_003 : Avis Ae 2015, p. 8, figure 4

- Attention : la figure 4 est titrée « **Coupe en phase finale des travaux de la Porte Maillot** » (source : dossier
  loi sur l'eau, p. 122), pas La Défense, même si le titre du document mentionne La Défense.
- Valeur lue : **27.04 IGN 69**, écrite sous un trait horizontal au fond de la voûte gauche de l'ouvrage à double
  voûte, entre les appuis des deux dalles de quai. Certitude : sûre (texte vectoriel net).
- Repère : **écrit** sur la cote même (« IGN 69 ») ; les autres niveaux de la figure sont en « NGF » (37.1 NGF,
  28.3 NGF, 13.9 NGF…).
- Objet : niveau bas de la voûte entre les quais, c'est-à-dire la voie (rail ou plateforme de voie ; le dessin ne dit
  pas « rail »). Certitude sur l'objet : moyenne ; ce n'est en tout cas pas le quai (les dalles de quai sont au-dessus
  du trait).
- L'ouvrage est-il la station de la ligne 1 ? Ce n'est **pas écrit** sur la figure. Indices : ouvrage existant en
  marnes et caillasses à côté de la gare Eole de Porte Maillot, avec dalles de quai ; le quai métro de ap_002 (28,13)
  est 1,09 m au-dessus de 27,04, ce qui est la hauteur d'un quai de métro au-dessus du rail. Conclusion : très
  probablement la station Porte Maillot de la ligne 1 (déduction, pas texte).
- État : existant (figure d'état final, la ligne 1 préexiste).
- Autres cotes : niveau 35.40 (au-dessus de l'ouvrage), RER A en tunnel circulaire sous l'ouvrage (13.9 NGF est une
  limite de couche, pas le RER A).

## ap_004 : Eole 2018, p. 58 (fig. 94 « Schéma des dispositions physiques CNIT / EOLE », source Unibail-Rodamco)

- Valeur lue : « Niv L > QUAI EOLE (- 2.62m) **+25.92 IGN 69** ». Certitude : sûre.
- Repère : **écrit** (IGN 69) sur la ligne même.
- Objet : **niveau du quai** Eole (niveau L), pas le rail. Rail ≈ 25,92 − ~0,9 à 1,0 (déduction).
- Contexte : Niv 0 Place Malraux +62.48 IGN 69 ; Niv J mezzanine gare Eole +32.59 IGN 69 ; Niv N +20.03.
  Petite incohérence interne : p. 48 donne la mezzanine à +32.34 m NGF « niveau fini » (0,25 m d'écart avec 32.59) ;
  le schéma Unibail est un schéma de niveaux, probablement niveaux bruts de dalle, précision ~0,3 m.
- État : **projet** (gare Eole sous le CNIT, en projet en 2018).

## ap_005 : Eole 2018, p. 48 (texte sous la figure 82)

- Texte : « La galerie souterraine permet de relier le niveau +32.34 m NGF (niveau fini) de la gare de La Défense -
  CNIT au niveau du quai du RER A (**+38.01 m NGF – niveau fini**) ». Certitude : sûre (texte extractible).
- Repère : **écrit** (NGF).
- Objet : **niveau fini du quai du RER A** à La Défense (gare RER A existante, quai où arrive la correspondance),
  pas le rail. Rail ≈ 38,01 − ~0,9 à 1,0 (hauteur de quai RER, à déduire). La phrase vise bien le quai du RER A,
  pas la galerie : la galerie monte de 32,34 à 38,01.
- État : la cote décrit un ouvrage existant (quai du RER A), donnée dans un dossier de projet ; la correspondance
  est en projet.

## ap_006 : Eole 2018, p. 25 (fig. 47 « Plan et coupes des chambres de l'entonnement Haussmann-Saint-Lazare »)

Six coupes ; aucune légende de repère ; chaque coupe porte un trait rouge « +0.00 » sous les chambres Eole, et des
cotes de terrain naturel « T.N. +31,83 env » etc. Les cotes du rail Eole (+3,0 à +3,7) et du TN (+31,7 à +32,9) ne
sont compatibles qu'avec un zéro NGF (ou un zéro local très proche) ; mais **le mot NGF n'est écrit nulle part sur
cette figure**.

- Coupe « Chambre sous ligne 14 » (en bas à gauche, coupe 5-5 du plan, longitudinale le long de la ligne 14) :
  - ligne 14 : **+12,66 env** (certitude probable ; 12,66 ou 12,68), flèche vers un trait tireté dans le volume
    étiqueté « **Station Saint Lazare** », à gauche de la cote de quai. Le trait tireté court aussi dans le tunnel
    « Vers Madeleine » ; c'est le niveau de voie (rail). L'étiquette « rail » n'est pas écrite.
  - quai : « **Quai+13,62env** » (certitude probable ; 13,62, éventuellement 13,82 ; 13,62 donne 0,96 m quai-rail,
    cohérent).
  - La cote +12,66 est **dans le volume de la station** Saint-Lazare de la ligne 14 (entre le début de la boîte de la
    station et la cote de quai), pas dans le tunnel.
  - sol : « T.N. » **+31,83 env** (Place Gabriel Péri) et +32,85 env plus à droite, **sur la même coupe**.
    Différence TN − rail ≈ 31,83 − 12,66 = 19,2 m (au droit de la place Gabriel Péri, pas au droit exact de la
    cote).
  - Géométrie : ligne 14 posée sur la chambre Eole avec 0,30 m d'intervalle (cotes 9,61 / 0,30 / 6,13). Cela rejoint
    « au contact au-dessus ».
- Repère : non écrit (seulement « +0.00 » et « env »). Toutes les cotes portent « env ».
- État : ligne 14 existante ; chambres Eole en projet.

## ap_007 : même figure, ligne 13

- Série des cotes de la ligne 13, chaque fois flèche vers un trait tireté au bas intérieur de la voûte (niveau non
  nommé : rail ou quai, le dessin ne le dit pas) :
  - coupe « Chambre démontage tunnelier » (6-6) : **+19,13 env** (probable), ligne 13 en tunnel ;
  - coupe « Chambre sous ligne 14 » (5-5) : **+1?,16 env**, deuxième chiffre illisible (3 ou 9). Je lis à l'œil
    « 13,16 » mais la géométrie de la coupe (ligne 13 au-dessus de la boîte de la ligne 14, dont le rail est à
    12,66) et la série voisine imposent ~19 : **19,16 probable, 13,16 exclu par le dessin**. Certitude : incertaine
    sur le chiffre lu, forte sur l'ordre de grandeur ;
  - coupe « Chambre A » (4-4) : **+19,72 env**, « Ligne 13 », tunnel ;
  - coupe « Chambre B » (3-3) : **+20,47 env**, « Métro Ligne 13 Station Saint-Lazare » ;
  - coupes « Chambre C » et « Chambre D » : **+21,04 env**, « METRO LIGNE 13 STATION SAINT-LAZARE ».
- Objet : non écrit (rail, quai ou radier intérieur ?). Le trait est au bas du volume intérieur ; pour la ligne 3
  (+25,29 env / +25,28 env, voûte sous la chaussée) le même type de trait est cohérent avec le rail. Je ne peux pas
  trancher rail contre quai (≈ 1 m d'écart).
- Station ou tunnel : station pour +20,47 et +21,04 (étiquetées), tunnel pour +19,13, +19,16 et +19,72.
- Repère : non écrit. TN de ces coupes : +31,72 à +31,92 env.
