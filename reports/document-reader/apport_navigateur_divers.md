# Lot apport_navigateur_divers : documents déposés par l'utilisateur (navigateur)

Consigne : `data/interim/document_campaign/consigne_apports.md`. Aucun téléchargement, aucune requête réseau ; dépôt
d'apports lu sans rien y modifier. Exception admise : un groupe de fichiers pour un seul lecteur.

Sorties :
- faits : `data/interim/document-reader/apport_navigateur_divers.jsonl` (48 faits) ;
- entités proposées : `data/interim/document-reader/apport_navigateur_divers_entites.yaml` (6 entités gdn_*, 1 reprise) ;
- travail (hors Git) : `data/interim/document-reader/apport_navigateur_divers/` (pages à 200 dpi, recadrages, textes,
  scripts ; le fichier de faits est produit par `scripts/facts.py`, qui vérifie les citations).

Contrôles faits : chaque ligne est du JSON valide ; chaque citation a 12 mots au plus ; les citations des PDF à couche
texte sont retrouvées automatiquement dans le texte de la page (champ `citation_dans_couche_texte: true`) ; les autres
(cotes lues sur les figures, pages en image JPEG, page de chiffres du dossier de presse dont la couche texte est
dispersée) ont été relues sur l'image et portent `citation_dans_couche_texte: false`. Aucun chemin absolu dans les fichiers
écrits. Champs ajoutés au schéma, comme les lots voisins : `file`, `proposed_entities`, `station_id`, `line`,
`measured_object`, `reference`, `republishable`, `printed_page`, et `sigma_reading` pour les cotes.

Règle de sigma : `sigma` suit la règle du rôle (au moins la résolution, +10 % de la valeur si projet). Pour une
altitude de projet, cela donne des sigmas de plusieurs mètres (10 % de 36 m) qui n'ont pas de sens physique ; la note
de chaque fait le dit, et `sigma_reading` donne l'incertitude propre de la lecture. Pour une profondeur, c'est la
différence sol-rail d'une même figure qui compte.

Aucun fichier du groupe ne contient de texte adressé à un agent.

## 1. SNCF Gares & Connexions, « Gare du Nord 2015-2023, transformations », dossier de presse du 24 juin 2015

`source_id` : `apport_garesetconnexions_gdn_dp_2015` ; 52 pages lues (texte et images). 12 faits.

Ce que le document donne :
- 5 niveaux, 80 000 m² (p. 3), sans nom ni cote de niveau ;
- vue éclatée schématique répétée p. 13, 15, 21, 23, 25, 27, 30, 32 : en haut les quais Eurostar, Grandes Lignes et
  Transilien, au milieu la salle d'échanges RER avec une galerie en peigne (le souterrain Maubeuge, p. 27), en bas les
  quatre quais RER B et D. Sans échelle ni cote : faits `observation_image` sans valeur ;
- accès aux quatre quais RER par escaliers mécaniques remplacés en 2015-2016 (p. 14) ; galerie marchande RER de 4 000 m² ;
- quai transversal relié « aux niveaux RER et Métro » (p. 32) ; projet d'« un accès supplémentaire entre le métro et
  les quais 7 et 8 » (p. 33, ligne non nommée) ;
- lounge Eurostar au « niveau 2 » (étage) ;
- projet Wilmotte 2018-2023 : passerelle au-dessus des voies combinée au souterrain Maubeuge (« depuis le haut et le bas »).

Ce que le document ne donne pas (recherché) : aucune profondeur, aucune cote, aucun nom de niveau souterrain (N-1,
-2…), aucune dimension de quai ni de couloir ; rien sur les liaisons vers les lignes 4 et 5 nommément, rien sur le
couloir vers La Chapelle (ligne 2), et sur Magenta seulement la date (1999) et le mot « correspondance ». Le couloir
Gare du Nord - La Chapelle de `reports/hub_interiors.md` (140 ou 170 m écrits) n'est ni confirmé ni contredit.

## 2. Le Génie civil, fascicule et planches venus de Gallica

Identification :
- `…bpt6k64900724.pdf` (22 p.) : **Le Génie civil, 41e année, tome LXXVIII, n° 12 (n° 2014), samedi 19 mars 1921**,
  p. 245-264. Article de L. Biette, « Le chemin de fer métropolitain de Paris. Ligne de la Porte de Saint-Cloud au
  Trocadéro et prolongement de cette ligne jusqu'à l'Opéra » (ligne 9 actuelle), p. 245-251 (PDF p. 3-9). La planche II
  (profil en long, plan de la station Porte de Saint-Cloud) annoncée au sommaire **n'est pas dans le PDF** ni parmi
  les images.
- `…bpt6k64900724_1.jpeg` : la p. 245 du même numéro (image en double du PDF p. 3) ; ses faits sont rattachés au PDF.
- `…bpt6k6490073j_3.jpeg` : **Le Génie civil du 26 mars 1921, p. 267** : début de la « suite et
  fin » du même article (station Alma-Marceau). La suite (p. 268 et au-delà) n'est pas dans le dépôt.
- `…bpt6k64898517_1.jpeg` : Le Génie civil, tome LXII, n° 2 (n° 1587), 9 novembre 1912, p. 21 : Salon de la
  locomotion aérienne. **Hors sujet, aucun fait.**

Recouvrement avec les lots déjà lus : aucun. Les lots `genie_civil_*` et `hervieu_genie_civil_1900_m1` portent sur
1898-1906 (archive.org) ; la ligne 9 n'avait qu'un ancrage (Richelieu-Drouot) dans `reports/anchors.md`.

Faits (32) : liste des stations et correspondances (M3 à Havre-Caumartin, M7 à Chaussée d'Antin, M1 au Rond-Point,
M6 au Trocadéro) ; gabarits (station renforcée 75 m x 14,14 m, hauteur 6,20 m ; souterrain à deux voies 6,60 m) ;
Porte de Saint-Cloud (projet en 1921 : 5 voies, 3 quais de 75 m, 27,70 m entre culées, tiroir à trois voies de 160 m) ;
Saint-Augustin (16,80 m d'ouverture, 6,86 m de haut, quais de 75 m, trois voies) ; Alma-Marceau (voûte de 12,70 m).

Cotes, avec le repère tel qu'il est écrit (aucun repère n'est nommé ; rien n'est converti en NGF) :

| station | objet | cote écrite | sol sur la même figure | page | remarque |
|---|---|---|---|---|---|
| Porte de Saint-Cloud (fig. 5) | rail | R.(27,48) | (36,200) à gauche, (36,100) à droite | p. 248 (PDF 6) | projet 1921 ; rail 8,62 à 8,72 m sous le sol (différence calculée) |
| Alma-Marceau (place de l'Alma, sous le collecteur Marceau) | rail, point bas | (20,03) | aucun | p. 245 (PDF 3) | « à 6m45 en contre-bas du niveau d'étiage de la Seine » |
| Alma-Marceau | rail | « plus de 2 mètres » sous la nappe | — | p. 267 (JPEG) | borne inférieure |
| tronçon Trocadéro-Opéra | rail | seuil 26,50 | — | p. 246 (PDF 4) | imprimé « tombe au-dessus » ; le sens attendu est « au-dessous » (doute consigné) |
| La Muette (fig. 7) | rail de la ligne de l'État (Auteuil), pas du métro | Rail (41,22) | aucun | p. 249 (PDF 7) | le métro passe au-dessus, 4,83 m de gabarit sous son tablier |
| Saint-Augustin (fig. 8) | sol seul | (30,95) | — | p. 250 (PDF 8) | aucune cote de rail sur la figure : pas de profondeur |

Relations sans cote : ligne 9 sous la ligne 7 rue de la Chaussée-d'Antin ; intercalée entre la ligne 3 et le Nord-Sud
(ligne 12) près de la rue de Rome ; au-dessus de la ligne de l'État à la Muette ; « rail à assez grande profondeur »
de la rue de l'Arcade à la rue Taitbout.

Recoupement : aucune valeur déjà retenue pour ces stations de la ligne 9 (`data/interim/anchors.parquet` : rien pour
porte_de_saint_cloud, alma_marceau, saint_augustin, la_muette). Rien à confirmer ni à contredire.

## 3. Annales des ponts et chaussées, `…bpt6k1342375c_115.jpeg`

Une page (p. 274, « Mémoires et documents ») : tableau IV des flèches mesurées en 1932-1934 sur un tablier métallique
à trois travées. Ni le pont ni le lieu ne sont nommés sur la page. **Hors sujet, aucun fait.** (L'image porte en marge
une mention « Evaluation only » d'un logiciel de numérisation, sans incidence.)

## 4. Coupe géologique du prolongement de la ligne 9 à Montreuil (1937), `h__ark__…0020….pdf`

`source_id` : `apport_h_ark_73873_pf0000856049_0020_3394336a0c_c1036bd608cd8436bd4`. Titre des métadonnées du PDF :
« Chemin de fer métropolitain. Coupes géologiques. Prolongement de la ligne n° 9, de la porte de Montreuil, 1937 ».
Une feuille (vue 0020), image de 4 252 x 1 270 px : de Croix de Chavaux à la « fin du projet » (K. 2 570,76),
2e lot (1 175,76 m), boulevard Rouget-de-l'Isle puis boulevard de Belfort ; stations Croix de Chavaux et Mairie de
Montreuil. 4 faits, tous à confiance basse :
- le cartouche du bas porte des lignes de chiffres **sans intitulé sur cette feuille** (la légende est sans doute sur
  une autre vue) ; la 1re ligne vaut 56,80 aux deux bouts du palier « 0 / 104,50 » qui porte Croix de Chavaux,
  d'où l'attribution probable au rail ; la 2e ligne (60,63 et 59,08, lectures incertaines) donnerait un rail à
  2,3-3,8 m sous le sol, trop peu pour un souterrain : l'attribution au terrain est douteuse et la valeur est laissée
  nulle ;
- radiers d'égouts « type 1,80 » : R.(67,00), R.(67,50), R.(70,24), R.(70,30) près de Mairie de Montreuil, au-dessus
  du souterrain ;
- les chiffres font une dizaine de pixels : la résolution de l'image limite la lecture à ±0,05 au mieux ;
- pas d'échelle graphique repérée : aucune mesure à la règle.

## 5. Inventaire EAD, `export486697650010111207.xml`

`source_id` : `apport_export486697650010111207`. Ce n'est **pas** un fonds Nord-Sud : c'est l'inventaire de la
**Bibliothèque historique de la Ville de Paris (BHVP), Fonds général, séries 107 à 135 (X : histoire civile et
administrative)**, publié par la BnF (CCFr, identifiant FRCGMSUP-751045102-FG05c), 2 222 composants. La partie utile
est le dossier **M314, « Auguste Dollot, ingénieur en chef du chemin de fer métropolitain de Paris. Papiers relatifs
à ses travaux d'ingénieur » (1867-1924)**, série 125. Aucun fait de profondeur n'en est tiré. Pistes (plans, coupes,
profils en long), cote BHVP ; ancienne cote CP entre parenthèses :

| cote | date | contenu (abrégé) |
|---|---|---|
| 2-MS-5401 (CP-4904) | 1898-1917 | Géologie de Paris : fouilles d'immeubles, agrandissements de la gare de l'Est, coupe composée Montmartre - craie |
| 4-MS-6569 (CP-4907) | s. d. | Ligne 1, rive droite : documents des profils géologiques |
| 2-MS-5409 (CP-4909) | 1898-1903 | Ligne 2 Sud Trocadéro - Austerlitz, lots 1 à 5, coupes des puits |
| 4-MS-6575, 2-MS-5408, 4-MS-6576 (CP-4909) | 1902-1903 | Ligne 2 Sud, lots 6 à 11 ; profil en long Trocadéro - pont d'Austerlitz |
| 4-MS-6574, 4-MS-6573, 2-MS-5406, 4-MS-6571, 4-MS-6572, 2-MS-5405 (CP-4908) | 1900-1903 | Ligne 2 Nord Étoile - Nation, lots 1 à 9, coupes détaillées, viaduc bd de la Chapelle |
| 2-MS-5407 (CP-4908) | 1902 | Ligne 2 Nord : profil en long géologique (minute) |
| 4-MS-6570 (CP-4907) | 1908-1909 | Ligne 2 Nord : profil en long et coupes détaillées lithographiés |
| 2-MS-5411, 2-MS-5412, 4-MS-6577, 2-MS-5410, 2-MS-5413 (CP-4909) | 1901-1918 | Ligne 3 (Villiers - Gambetta, lots 1 à 6), 3 bis, 3 ter, passage sous le canal Saint-Martin |
| 4-MS-6578 (CP-4910) | 1918 | Ligne 3 Champerret - Lilas : profil en long géologique |
| 2-MS-5414, 4-MS-6579, 2-MS-5415, 2-MS-5416 (CP-4910) | 1904-1918 | Ligne 4, lots 1 à 12, traversée de la Seine |
| 2-MS-5417 (CP-4910) | s. d. | Ligne 4 : coupe de la station Saint-Germain-des-Prés (ligne 8 abandonnée dessous) ; profils en long |
| 4-MS-6580 / 4-MS-6581 (CP-4910/4911) | s. d. / 1918 | Ligne 4 : plans ; profil en long géologique 1905-1908 |
| 2-MS-5418 (CP-4911) | 1905-1907 | Ligne 5 : coupe du puits à l'est de la station Boulevard Denain vers la gare du Nord ; lots 1 à 4 ; plan général et profil en long bd de Strasbourg - Austerlitz |
| 4-MS-6582, 2-MS-5419, 4-MS-6583 à 6585 (CP-4911) | 1904-1913 | Ligne 6 (et 2 Sud) : plans, profils en long, coupes détaillées |
| 2-MS-5420, 4-MS-6586 (CP-4912) | 1911-1913 | Ligne 8 Auteuil - Opéra : profils géologiques par lot, boucle d'Auteuil, avant-projet |
| 2-MS-5404 (CP-4907) | 1904-1912 | Sondages, dont place de l'Alma pour la ligne Porte de Saint-Cloud - Opéra (1912) |
| 2-MS-5421 (CP-4912) | 1912-1916 | Ligne 9 : relevés géologiques lots 1 à 4, coupe place du Trocadéro (1913) |
| 2-MS-5422 (CP-4912) | 1910-1911 | Ligne 9 : plans, plan Trocadéro - Opéra kil. 4,490 à 8,539, profil en long annoté (1910) |
| 4-MS-6589, 4-MS-6590, 4-MS-6588 (CP-4913) | 1906-1907 | Nord-Sud rive gauche, lots 1 à 3 |
| 2-MS-5423 (CP-4912) | 1908-1914 | Nord-Sud rive droite, lots 4 à 7 (Concorde, Saint-Lazare, Pigalle, Jules Joffrin, porte de La Chapelle) |
| 4-MS-6591 (CP-4913) | 1907-1908 | Nord-Sud : plans et profils en long lithographiés ; types des ouvrages courants |
| 4-MS-6592 à 4-MS-6597 (CP-4913) | 1907-1910 | Nord-Sud : plans et profils en long par lot (porte de Versailles - Jules Joffrin ; Saint-Lazare - porte de Saint-Ouen) |
| 4-MS-6567 (CP-4907) | 1919 | Plan des lignes dont les profils géologiques sont établis ; types courants |
| 4-MS-6560 à 4-MS-6566, 2-MS-5403 (CP-4905/4906) | 1902-1920 | Égouts et collecteurs (Coteaux, Ouest, Bièvre), dont déviation du collecteur des Coteaux pour la ligne 4 |
| 8-MS-6616 à 8-MS-6621 (CP-4912/4913) | 1901-1916 | Carnets de notes de Dollot (lignes 2, 3, 4, 5, 7, 8, 9, Nord-Sud) |

Liste complète extraite : `data/interim/document-reader/apport_navigateur_divers/texts/ead_metro.txt` (hors Git).

## 6. Le Bonbon, « le plus long changement de métro de Paris » (13 mars 2024)

`source_id` : `apport_lebonbon_plus_long_changement`. 2 faits, confiance 0,4 : la correspondance Opéra (M3, M7, M8) -
Saint-Augustin (M9) est donnée pour « pas moins de 15 minutes », par Saint-Lazare, Haussmann (RER E) et Auber
(RER A). C'est une durée, pas une longueur : aucune longueur de couloir n'en est tirée (addendum D-022).

## Choix et doutes

- Les entités du socle ne couvrent que Châtelet-Les Halles : `entites: []` partout, propositions dans
  `proposed_entities` et le fichier d'entités ; stations par `station_id` (`stations_modele.txt`).
- Les cotes du Génie civil de 1921 et de la coupe de 1937 sont dans un ancien repère non nommé : seule la différence
  sol-rail d'une même figure (Porte de Saint-Cloud) peut servir.
- Porte de Saint-Cloud : valeurs d'un **projet de 1921** (l'exécution a pu différer).
- « tombe au-dessus de la cote 26,50 » gardé tel qu'imprimé, sens douteux.
- Coupe de 1937 : attribution des lignes du cartouche déduite, légende absente ; à relire avec la vue qui porte la
  légende.

## Ce qui n'a pas été vérifié ou lu

- La planche II du Génie civil du 19 mars 1921 (profil en long de la ligne 9 et plan de Porte de Saint-Cloud) et la
  suite de l'article du 26 mars 1921 après la p. 267 : absentes du dépôt.
- Les pages 10 à 22 du fascicule de 1921 (autres articles, annonces) : parcourues en vignettes seulement.
- Les autres vues de la coupe de 1937 (légende du cartouche, partie Porte de Montreuil - Croix de Chavaux).
- Les composants de l'EAD hors du dossier Dollot : filtrés par mots-clés seulement.
- Aucun contrôle par un second lecteur.
