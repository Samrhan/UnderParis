# Vérification du lot `campagne_apports` (ap_001 à ap_007) et question du RER C

Vérificateur, 2026-12-13. Écrit seulement dans `reports/verification/`. Aucune requête réseau, aucun téléchargement.
Les documents sont sous droits : aucune image de page n'est reproduite ici, les citations sont courtes, et les images
de travail sont restées dans le dossier temporaire de la session.

Fichiers rendus :
- `reports/verification/ancrages_campagne_apports_lectures.md` : lectures à l'aveugle, écrites avant toute comparaison ;
- `reports/verification/ancrages_campagne_apports.json` : verdicts ;
- ce rapport.

## 1. Méthode, et respect de l'aveugle

1. **Étape 1, à l'aveugle.** Seul fichier du lot lu : `reports/verification/apports_questions.md`. J'ai mis en image à
   300 dpi (PyMuPDF, `uv run python -I`) les pages PDF 25, 29, 48 et 58 d'`EOLE-EIA-Chapitre2.pdf` et les pages 7 à 9
   de l'avis Ae 2015, puis rendu des zooms découpés de 400 à 900 dpi. J'ai aussi lu la couche texte des pages 29, 48 et
   58. Les lectures ont été écrites dans le fichier `_lectures.md` avant d'ouvrir le lot.
2. **Ce qui a pu entamer l'aveugle, dit franchement :**
   - le message de mission donnait déjà des écarts relatifs : ap_006 « 8 m au-dessus du modèle », ap_004 « 0,5 m
     au-dessus de la coupe de 2020 », profondeurs 30, 30 et 35 m à Porte Maillot, ap_003 « ouvrage à double voûte » ;
   - j'ai lu l'entrée `igedd_ae_eole_defense_2015` de `SOURCES.yaml` pour trouver le fichier ; elle ne contient aucune
     valeur candidate.

   Aucune valeur candidate n'a été affichée par une commande avant l'écriture des lectures.
3. **Étape 2.** Ouverture de `data/interim/depth-hunter/campagne_apports.jsonl` et de
   `reports/modeler/contributions_candidates.md`, puis consultation de `reports/anchors.md`,
   `data/interim/anchors_detail.parquet` et `data/interim/document-reader/apport_gares_poles.jsonl` (faits hsl_*).
4. **Étape 3.** Lecture de `reports/source-scout/contributions_sncf.md`, des Parquet de `data/interim/contributions/sncf/`
   (déclivités, gares, formes des voies), de `data/canonical/` (nœuds, entités, `z_values`), du relief
   (`data/interim/terrain/dem.tif` via `pipeline.adapters.terrain.altitude`), de
   `data/interim/document-reader/genie_civil_1898_rer_c.jsonl` et des faits de `archiveorg_geniecivil3418unse`.
5. **Tests :** `uv run pytest tests -q` donne `67 passed, 2 warnings in 3.82s`. Aucun test n'a été sauté pendant ce
   passage. Les `pytest.skip` présents sont conditionnels (données absentes). `git diff -- tests` est vide pour les
   fichiers suivis. Les cinq fichiers de test nouveaux ne sont pas suivis par Git : je n'ai donc pas d'historique pour
   juger s'ils ont été assouplis.

## 2. Verdicts

| Id | Verdict | Valeur relue | Correction | Motif court |
|---|---|---|---|---|
| ap_001 | accord | 10,85 « Z Rail » | — | NGF écrit sur la figure (pas sur la cote), même repère que l'Ae 2015 ; projet 2018, sigma 1,0 |
| ap_002 | accord | 28,130 « Quai Métro » | — | ligne 1 d'après le texte de la page ; quai |
| ap_003 | accord | 27.04 IGN 69 | sigma 1,0 (au lieu de 2,0) | voie de la station de la ligne 1 à Porte Maillot (figure titrée Porte Maillot), attribution confirmée par deux documents |
| ap_004 | accord | 25.92 IGN 69, quai | — | projet 2018 ; garder avec cn_031 |
| ap_005 | accord | 38.01 m NGF, quai du RER A, niveau fini | — | texte explicite |
| ap_006 | accord | 12,66 env (rail), quai 13,62 env | profondeur 19,17 (terrain 31,83 de la même coupe) | dans la station ; très plausible |
| ap_007 | accord | 21,04 env | — | objet inconnu, étiquette honnête, sigma 2 suffit |

**Taux d'erreur de lecture : 0 sur 7.** Les sept valeurs du lot sont celles que j'ai lues à l'aveugle. Taux de
désaccord : 0 %. Le lot est accepté, avec deux corrections mineures : le sigma d'ap_003 et le choix du terrain
d'ap_006. Aucun fait n'est à retirer.

Points d'étiquette relevés :
- ap_006 : le terrain de la coupe de la chambre D (31,84) a remplacé celui de la coupe même de la ligne 14 (31,83).
  C'est sans effet chiffré, mais la règle doit viser la même coupe quand elle en porte un.
- ap_003 : le champ `file` pointe vers une copie (`data/raw/igedd_ae_eole_ladefense_2015/opinion.pdf`) dont le SHA-256
  est identique à celui du fichier du registre.

## 3. Avis sur les points demandés

**ap_006, Saint-Lazare ligne 14.** La cote est dans la station : « +12,66env » est écrite dans le volume étiqueté
« Station Saint Lazare », à côté de « Quai+13,62env ». Elle n'est pas dans le tunnel « Vers Madeleine ».

La prémisse « rail et sol pas sur la même coupe » ne tient pas. La coupe 5-5 (« Chambre sous ligne 14 ») porte son
propre terrain, « T.N. +31,83 env », puis « +32,85 env » plus à l'est. Le Modélisateur a pris celui de la coupe D, mais
la coupe de la ligne 14 en a un.

La valeur est plausible, et c'est le modèle qui est faux :
- sur cette coupe, la ligne 14 est posée sur la chambre Eole avec 0,30 m d'intervalle. Le dessin coté donne, depuis le
  « +0.00 » : 9,61 m de chambre, 0,30 m, puis 6,13 m de boîte de la ligne 14 ;
- la boîte de la ligne 14 commence donc vers 10-11, et le rail ne peut pas être à 5,6. C'est exactement « au contact
  au-dessus » (hsl_012) ;
- les voisines encadrent la valeur : Madeleine 8,0 et Pont Cardinet 16,0 ;
- l'article de l'apport hsl (fig. 8) écrit « ZTN +32.27 NGF » et « Z rail +19,? NGF » pour la ligne 13 au même endroit.
  Cela concorde avec les 19,13-19,16 de cette figure et montre que le repère de la fig. 47 est, en fait, le NGF.

Je garde pourtant la règle « différence », parce que le repère n'est pas écrit sur la figure. Sigma 2 m.

**ap_007, ligne 13, objet inconnu.** Un appui à objet inconnu peut entrer si l'étiquette reste « inconnu » et si le
sigma couvre l'écart rail-quai : c'est le cas ici (≈ 0,9 m contre 2 m). L'absence d'appui pour cette station x ligne
plaide pour l'entrée. La série des cotes de la ligne 13 et le « Z rail » de l'article laissent penser que c'est le
rail. C'est une déduction tirée d'un autre document : à noter, pas à étiqueter.

Note de lecture : sur la coupe 5-5, la cote de la ligne 13 se lit à l'œil « 13,16 ». La géométrie l'exclut, il faut
lire 19,16. Elle n'est pas dans le lot. Tout futur lecteur de cette figure floue devrait contrôler les chiffres 3 et 9
par la géométrie.

**ap_001, Porte Maillot RER E.** D'accord avec la proposition du Modélisateur : la cote écrite doit passer avant les
trois profondeurs rondes, qui deviennent des recoupements.
- La même figure dit « Quais à -29.23 environ du TN < 30m » : les « 30 m » publiés sont cette profondeur arrondie, et
  le « 35 m » (dossier de presse du tunnelier) est l'aberrant. Il désigne probablement le radier ou le fond de fouille.
- Le risque projet / ouvrage construit est faible : le tunnel et la boîte ont été réalisés après 2018 sur ce dessin
  (axe du tunnelier coté à 13,01).
- Le sigma de 1,0 m couvre ce risque.
- Le passage par la médiane rendrait la cote inopérante (8,88 resterait). Il faut donc bien une règle de priorité dans
  `pipeline/inference/anchors.py`, comme pour cn_031.

**ap_004, La Défense RER E, 2018 contre 2020.** Il faut garder les deux, selon la règle de la section 5 :
- l'écart (0,5 m) tient dans les deux sigmas ;
- les deux sont des documents de projet ;
- le schéma Unibail est moins précis (mezzanine 32,59 contre 32,34 « niveau fini » dans le texte du même document),
  ce que son sigma de 1,5 traduit déjà.

Ne garder que 2020 serait aussi défendable, mais l'effet n'est que de 0,25 m : pas de raison de déroger à la règle.

**ap_005, La Défense RER A.** Oui, c'est le quai du RER A : « au niveau du quai du RER A (+38.01 m NGF – niveau fini)
[…] en accédant à l'un des deux quais du RER A ».
- Les quatre profondeurs écartées dans `anchors_detail` concernent le RER E (« 32 ou 36 m », « 36 m sous le
  parvis »), pas le RER A.
- Avec le parvis à 62,48 IGN 69, le quai du RER A serait à 24,5 m sous la dalle : c'est cohérent avec une station
  sous le Cœur Transport.
- Le modèle (34,5) est interpolé sans appui : l'écart de 2,5 m est le sien.

**ap_002 et ap_003, ligne 1 à Porte Maillot.** C'est le même ouvrage décrit par deux documents. La voie (ap_003) est
l'objet direct ; je recommande de l'utiliser comme appui principal, avec ap_002 en recoupement. Garder les deux ne
déplace l'appui que de 0,1 à 0,2 m. Les 1,09 m mesurés entre quai et voie contredisent le gabarit de 0,85 m utilisé
pour la conversion des quais de métro, au moins pour la ligne 1.

## 4. Question du RER C : Saint-Michel - Notre-Dame -> Paris-Austerlitz souterrain

**Réponse : l'écart est réel et un point d'appui est faux : `chasseur_rer_a22` (Wikipédia, Gare de Paris-Austerlitz,
« Banlieue : 28 m », objet inconnu).** Le modèle, qui place les quais d'Austerlitz RER C à 25,15 à partir de ce seul
point d'appui, est faux avec lui. L'hypothèse de l'agent principal est réfutée : la rampe de 8,5 à 12,8 mm/m est
avant les quais, pas après. La position de la gare dans `gares_pk.parquet` est conventionnelle, mais ce n'est pas elle
qui crée l'écart.

Ce que montrent les données :

1. **D'où vient la position de la gare.** Dans `gares_pk.parquet` (jeu `liste-des-gares`), « Paris-Austerlitz-Souterrain »
   a deux lignes : 984000 PK H+566 et 570000 PK 000+000.
   - Ses coordonnées (653543 ; 6860236) sont strictement identiques à celles de « Paris-Austerlitz » (surface) : c'est
     un point conventionnel du bâtiment, pas le centre des quais.
   - H+566 est la fin de la ligne 984000, c'est-à-dire sa jonction avec 570000 (fichier de formes : V1 et V2 finissent
     en (653513 ; 6860426), où commencent les voies 570000 V1S, V2S, 3S et 4S).
2. **Où sont les quais.**
   - Dans le modèle (OSM, entités « Quai A », « Quai B », voies `paris_austerlitz_rer`, niveau −1), les voies à quai
     vont d'environ (653490-653509 ; 6860335) à (653589-653606 ; 6860160), soit environ 200 m.
   - Les aiguilles d'entrée sont en (653426-653433 ; 6860443).
   - Dans le référentiel SNCF, les quais sont donc sur 570000, après H+566. Cette section n'a aucune déclivité publiée.
3. **Où est la rampe.**
   - H+241 est en (653356 ; 6860707), à 1,9 m d'un nœud RER C du modèle, au débouché du quai Saint-Bernard.
   - Le long de la voie OSM d'approche (way 30835563), il y a environ 280 m de H+241 aux aiguilles : la rampe
     H+241 -> H+519 (278 m) couvre exactement l'approche, de la berge aux aiguilles.
   - Elle finit à environ 100 à 180 m de l'extrémité nord des quais, par OSM ou par les coordonnées SNCF, qui sont
     décalées de 40 à 60 m vers l'est au-delà de H+291.
4. **Une source indépendante confirme le sens et l'ampleur.** Le Génie civil de 1898-1899 (A. Boudon, même source que
   l'appui de Saint-Michel cn_081) donne, dans un même repère :
   - rail de la gare du quai Saint-Michel 28,17, en rampe de 4 mm/m vers l'est (gc98_rerc_073 et 077, rer_c_c_020) ;
   - rail 28,12 au pont Sully (082) ;
   - rail 29,57 à la tête du tunnel de la place Walhubert, sur le quai Saint-Bernard (068) ;
   - rail 32,02 sous le tablier de la place Walhubert (066) ;
   - puis 66 m sous les bâtiments de l'administration « en rampe de 0,011 » vers la gare (rer_c_c_015), avec une voie
     « supérieure à la retenue normale » (016).

   De Saint-Michel au bout de cette rampe : environ +4,6 m (28,17 -> ≈ 32,75). De la tête du tunnel au bout de la
   rampe : +3,2 m, contre +3,0 m pour la rampe SNCF H+241 -> H+519 (calcul à la main :
   50 x 8,5 + 100 x 11,0 + 44 x 12,8 + 84 x 11,0 mm). La SNCF (+3,6 m mesurés, +5,3 m avec lacune) et 1898 (+4,6 m)
   concordent. Le sens est donc confirmé, ce que l'Éclaireur n'avait pas pu vérifier sur 984000 elle-même.
5. **Le placement de la gare ne peut pas expliquer l'écart.** Pour que les quais soient 2,65 m sous Saint-Michel, il
   faudrait redescendre de 6 à 8 m entre H+519 et le début des quais (100 à 180 m). Cela demande 35 à 80 mm/m :
   au-delà du plafond de 35 mm/m du RER C, et contraire au texte de 1898 (la rampe continue vers la gare).
6. **Les points d'appui.**
   - Saint-Michel (cn_081, profondeur 5,68 m tirée de 1898) est cohérent avec ce profil.
   - Austerlitz (chasseur_rer_a22) ne l'est pas : c'est une altitude Wikipédia sans objet ni source. Elle désigne
     peut-être le sol du hall banlieue, ou bien elle est fausse.
   - Le modèle est calé dessus (`z_values`, méthode `elevation_document`, ancrage `chasseur_rer_a22`).
7. **Ce que les données ne permettent pas de dire : l'altitude absolue des quais d'Austerlitz.**
   - Saint-Michel (29,73) + 4,6 donne un rail vers 34,3.
   - Le relief IGN au droit des quais OSM est vers 34,1-34,3, ou 36,0 au droit des voies SNCF V1S. Cela ferait une
     gare « souterraine » presque au niveau du sol, ce qui reste à expliquer : référence du sol du MNT à cet endroit,
     cour ou bas-port, ou appui de Saint-Michel trop haut. Le repère de 1898 (Cie d'Orléans) n'est pas raccordé à
     l'IGN 69.
   - Je ne propose donc aucune valeur de remplacement. Je propose seulement de retirer chasseur_rer_a22 comme appui
     (ou de le porter à un sigma qui ne contraint plus rien), et d'entrer les différences le long de la voie
     (recommandation 2 de l'Éclaireur, 984000 compris).

**Ce qui manquerait pour fixer l'altitude des quais :**
- le profil en long de la gare souterraine d'Austerlitz (travaux de 1979 de la jonction du RER C ou planche de 1900) ;
- les déclivités de 570000 V1S, V2S, 3S et 4S (PK 0 à 0+447) ;
- une cote du rail ou du quai d'Austerlitz RER C dans un repère écrit ;
- un raccord du repère de la Cie d'Orléans à l'IGN 69, par exemple un repère de nivellement commun cité dans
  l'article de 1898 ;
- la cote du hall ou de la cour au-dessus des quais.

## 5. Ce que je n'ai pas vérifié

- Je n'ai pas rouvert la coupe IESF 2020 (cn_031) ni les sources des profondeurs rondes de Porte Maillot : j'ai lu
  leurs citations dans `anchors_detail`.
- Pour les figures matricielles de la p. 25, la résolution d'origine limite la lecture. 12,66 contre 12,68 et 13,62
  contre 13,82 restent possibles ; c'est sans effet au regard du sigma.
- Je n'ai pas contrôlé l'emplacement en plan des coupes de la fig. 47 par rapport aux quais OSM de Saint-Lazare
  (lignes 13 et 14) : seule l'étiquette « Station Saint Lazare » du dessin fonde « dans la station ».
- RER C :
  - la conversion des PK en position repose sur la voie OSM et sur les coordonnées SNCF, décalées de 40 à 60 m au-delà
    de H+291, sans arbitrage ;
  - je n'ai pas relu les planches de 1898 (j'ai lu les faits extraits par les Lecteurs) ;
  - la position du tunnel de la place Walhubert sur les PK (tête vers H+241) est mon interprétation de la carte et du
    texte, pas une cote écrite.
- Je n'ai pas vérifié les conversions quai -> rail du pipeline au-delà de la remarque sur la ligne 1.
