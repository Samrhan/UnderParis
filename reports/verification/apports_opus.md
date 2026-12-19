# Vérification du lot apports_opus (cinq lecteurs Opus, D-031)

Vérificateur à contexte neuf, 2026-12-14, sans accès réseau. Chaque fait a été relu à la page dite, dans le PDF (couche texte pymupdf), et les 83 faits lus sur une figure ont été rouverts sur la page rendue et zoomée (200 à 600 dpi). Les rendus sont dans `scratchpad/verif_opus/`, hors dépôt. Le détail fait par fait est dans `reports/verification/apports_opus.json` (verdict, motif, correction).

## Verdict en tête : les points prioritaires

| point | verdict | ce qu'on peut en tirer |
|---|---|---|
| **Croisement des lignes 3, 9 et 12 sous le bd Haussmann** (Génie civil 1921, fig. 18 à 20, p. 8) | **accord sur les 10 faits**. Relu : sol (31,97), rail de la L3 (25,33), rail de la L9 (20,109), rail du Nord-Sud (15,60). Le « 20,109 » à trois décimales est net sur la fig. 19. Les différences sont justes (6,64 / 11,86 / 16,37 / 5,22 / 4,51). | Les cotes ont un repère non nommé : seules les différences de la fig. 18 entrent. Modèle aux croisements : L3 − L9 = 5,74 (écrit 5,22), L9 − L12 = 5,68 (écrit 4,51), profondeur de la L3 4,76 (écrit 6,64), de la L9 10,47 (écrit 11,86), de la L12 16,41 (écrit 16,37). Aucun écart ne dépasse 2 m ; le plus fort est 1,88 m sur la L3. |
| **Créteil-L'Échat M8** (délib. 256, p. 80, fig. 71) | **accord** : quai +38,40 NGF, salle des billets +32,91 NGF, rue Albert Einstein +34,24 NGF, toutes trois avec « NGF » écrit. **Imprécis** pour les rails 37,48 et 37,50 « env. » : « NGF » n'est pas écrit à côté. Le lecteur a aussi omis la voie A, « Rail (37,53)env. ». | Rail ≈ 37,49, soit 0,91 m sous le quai, sur la même figure. Modèle : 37,21 ± 0,5 (cité), écart +0,28 m. **Compatible.** |
| **Val de Fontenay** (schéma de principe 2019, p. 76, fig. 65) | **accord sur la lecture** : quais du RER E 64,4 m, quai 1 du RER A « environ 57,9 m », Dh = 6,5 et Dh = 5,7. **NGF : non.** La fig. 65 n'écrit pas « NGF ». La fig. 64 de la même page écrit « 23.60 ngf » pour le quai M1 projeté, que la fig. 65 met aussi à 23,60 m : les cotes sont donc très probablement NGF, mais c'est une déduction. | Utiliser la dénivelée écrite **quai RER E − quai RER A = 6,5 m (sigma 0,3)**. Les valeurs absolues ne sont pas des NGF écrits ; si l'agent principal les retient, sigma ≥ 1 m. Modèle : rail RER E − rail RER A = 5,78 m, à 0,7 m de l'écrit, compatible. **Contradiction entre sources** : v4_ra_f014 met les quais du RER E à « 62 m d'altitude », soit 2,4 m de moins. Garder les deux, sigma élargi. |
| **Gare de l'Est** (plaquette 1931 p. 68-69 ; DOCP 2015 p. 23 et 25) | 1931 : **accord** sur vestibule et quai de tête (45.73), salle des pas perdus (42.13), buffet (53.92) et dénivelée de 3,60 m. DOCP p. 25 : **accord** sur le souterrain Château-Landon (41,50 dans le texte, 41.30 sur la figure : garder les deux), les quais (45.60) et la rue de Dunkerque (54.00). **Imprécis** pour « 39.00 / 43.50: RER » : le rattachement à la Gare du Nord est une hypothèse du lecteur. | Aucun repère n'est écrit, rien n'est converti. Différences dans un même document : 3,60 m entre le quai de tête et la salle des pas perdus, 7,33 m jusqu'à la cour inférieure (1931) ; 4,30 m entre les quais et le souterrain, 8,40 m entre la rue et les quais (fig. 16, 2008). Le 45.73 de 1931 et le 45.60 de 2008 se recoupent à 0,13 m, ce qui ne vaut pas conversion. |
| **Magenta, niveaux 48,00 / 43,50** (DOCP p. 128) | **accord**. Le repère n'est pas écrit. | Différence entre les niveaux -1 et -2 : 4,50 m. Le fait vérifié rer_de_036 (« +43.83 NGF », niveau N-2) concorde à 0,33 m, mais ne fait pas des cotes du DOCP des NGF écrits. |
| **Profondeurs des quais de la M14 nord** (dossier de presse 2020, p. 6-8, encarts) | **accord** sur les 4 : Pont Cardinet 20 m, Porte de Clichy 26 m, Saint-Ouen 18,3 m, Mairie de Saint-Ouen 21 m. Chaque chiffre est bien apparié à sa station sur l'image. | Ils redisent les ancrages en place (Wikipédia : rail = quai + 0,85 m) et les faits l14_eq_055 et mcl_eq_052. Modèle (quai ≈ rail + 1 m, valeur type) : +1,7 / −1,2 / +0,1 / 0,0 m. Sigma 1 m. |
| **Dénivelés voirie/quai, stations RATP en correspondance avec la L15 Sud** (délib. 256) | **accord** sur les 12 valeurs du texte et les 8 dénivelés des figures (35, 40, 30, 32, 20, 24, 60, 8 m). | Voir le tableau des altitudes du rail : **Villejuif-Louis Aragon M7 et Bagneux M4 contredisent le modèle de plus de 2 m.** |
| **Nationale** (RATP Études-Projets 1989, p. 30) | **accord** : 2 escaliers mécaniques de 8,67 m de dénivelée, un par quai, et un escalier fixe de 18 marches. | **Contredit le modèle d'environ 6 m.** Le modèle met le rail 1,5 m au-dessus du sol (49,33, interpolé), alors que cette station sur viaduc a des quais vers le sol + 8,7 m. |
| **Cotes de radier de la ligne 11** (Bulletin du Muséum 1936) | **accord** : +20.50 (fosse de visite à l'origine), +19.30 (sous la L1), +15.20 (République, point bas), +103.20 (pignon des Lilas), 88 m, 20 à 25 m et 40 mm/m. **Imprécis** pour « +22.00 env. », qui est la cote de la nappe au niveau de la voûte. | Repère non nommé. Les cotes sont dans un même paragraphe, pas sur une figure : c'est à l'agent principal de dire si la règle des différences s'y applique. Modèle : Châtelet − République = 3,86 m (écrit 5,30 au radier de la fosse) ; Hôtel de Ville − République = 2,74 m (écrit 4,10). Les écarts restent sous 2 m, mais vont dans le même sens. |

## Bilan

| périmètre | n | accord | imprécis | désaccord |
|---|---|---|---|---|
| périmètre complet | 250 | 240 | 8 | 2 (0,8 %) |
| échantillon liaison/disposition | 54 | 49 | 4 | 1 (1,9 %) |
| total contrôlé | 304 sur 517 | 289 | 12 | 3 (1,0 %) |

- **Périmètre complet (250 faits)** :
  - les 202 faits avec une valeur ;
  - tous les `order_vertical` (39), `floor_level` (19), `elevation` (20) et `altitude` (16) ;
  - les 83 faits lus sur une figure, tous rouverts sur la page.
- **Échantillon** : 54 faits tirés parmi les 267 `link` et `layout` restants (graine 20261214), répartis sur 21 documents. Le tirage est stratifié comme pour apports_agy : documents mélangés, puis un fait par document à tour de rôle. **Taux d'erreur : 1/54 = 1,9 %** (7,4 % en comptant les imprécis), sous le seuil de 10 %.
- **Verdict du lot : accepté, avec corrections.** Aucune famille ne dépasse 10 % de désaccord. Celle qui s'en approche le plus est `order_vertical` : 2 sur 39, soit 5 %, et ce sont deux ordres déduits.
- Les 77 citations non retrouvées littéralement dans la couche texte s'expliquent toutes :
  - 83 faits sont lus sur une figure ;
  - les autres sont des erreurs d'OCR (« -j- » pour « + », « lm20 », « om 80 ») ou des césures ;
  - pour les Annales 1934, la couche texte Gallica est décalée de 3 pages : la citation est bien sur l'image de la page dite (p. 81 = impr. 238).

## Faits à retirer (désaccord)

- **opus_anciens_a_003** (Porte de Champerret, M3 sous le souterrain routier) : l'ordre est déduit de la hauteur libre de 4 m, il n'est pas écrit.
- **opus_travaux_livrets_036** (Le Raincy, hall sous les voies) : le texte ne parle que d'infiltrations et d'étanchéité des ponts-rails. Déduit.
- **opus_anciens_b_026** (échantillon ; Gare de l'Est, salle des pas perdus contiguë à la salle des billets du métro) : la contiguïté est déduite d'une légende de photo, avec une preuve « texte ».

## Imprécis (corrections dans le JSON)

- **Objet mal nommé** :
  - anciens_a_009 : « voûte », pas « naissances » ;
  - anciens_b_007 : 22,00 est la cote de la nappe, pas celle de la voûte.
- **Rattachement non écrit** :
  - anciens_a_004 : la ligne 7 n'est pas nommée ;
  - projets_016 et 017 : « 39.00 / 43.50: RER », station et ligne à vider.
- **Repère** : pour projets_083 et 084 (rails de Créteil), « NGF » n'est pas écrit à côté de la cote.
- **Note fausse** : projets_078 donne 2,40 m comme « cohérent » avec la fig. 71, alors que la rue Einstein y est 4,16 m sous le quai.
- **Échantillon** :
  - projets_029 : rue Saint-Martin, pas Faubourg-Saint-Martin ;
  - projets_085 : le 2e quai de Créteil-L'Échat est en service depuis le 12/02/2021 (m8_034), donc `existing` ;
  - travaux_040 : « souterrain » n'est pas écrit ;
  - travaux_088 : Abbesses a un ascenseur, « escaliers uniquement » est à retirer.

## Erreurs typiques d'Opus

Elles sont moins nombreuses que celles d'Antigravity.

1. **Ordre vertical déduit et présenté comme écrit** (2 cas). Le lecteur le signale souvent dans la note ou par la confiance, mais pas dans la preuve.
2. **Repère étendu par voisinage** : « m NGF » mis sur une cote voisine de cotes NGF (Créteil, rails).
3. **Notes de cohérence non vérifiées** (projets_078).
4. **Omissions** : la voie A de Créteil (37,53), les cotes (52.18) et (44.47) de la plaquette de l'Est p. 69, (26,51) de la fig. 16 de 1921.
5. **État périmé** : les documents de projet de 2015-2016 décrivent des ouvrages ouverts depuis (2e quai de Créteil en 2021). Pour la L15 Sud, l'état « projet » est gardé : sa mise en service ne peut pas être vérifiée sans réseau.

Aucune ancienne cote n'a été convertie en NGF. Les cotes de 1921, 1931 et 1936 portent toutes leur repère d'époque.

## Faits utiles aux altitudes du rail

Sauf mention, « modèle » désigne `z_rail` (moyenne sur les nœuds de la station) et `ground` désigne `rail_stations`. Pour comparer une profondeur de quai à celle du modèle, j'ai compté environ 1 m entre le quai et le rail : c'est une valeur type, pas un fait.

| fait(s) | lieu | contenu (accord) | sigma recommandé | modèle | écart |
|---|---|---|---|---|---|
| anciens_a_025, 026 | croisements L3/L9 (rue de Rome) et L9/L12 (rue du Havre) | rail L3 − rail L9 = 5,22 ; rail L9 − rail L12 = 4,51 (fig. 18) | **0,5 m** : coupe schématique, deux croisements à « quelques mètres » | 5,74 ; 5,68 | 0,5 ; 1,2 |
| anciens_a_022 à 024 | idem, sous le sol du bd Haussmann | profondeur du rail : L3 6,64 ; L9 11,86 ; L12 16,37 | **1,0 m** : sol coté en un seul point | 4,76 ; 10,47 ; 16,41 | 1,9 ; 1,4 ; 0,0 |
| projets_080 à 084 | Créteil-L'Échat M8 | quai +38,40 NGF (écrit) ; rail 37,48 à 37,53 env. | rail **37,49 ± 0,15** (ou quai 38,40 ± 0,05 et hauteur de quai 0,91 écrite par différence) | 37,21 ± 0,5 | +0,28 |
| m1_014 | Val de Fontenay | quai RER E − quai RER A = 6,5 (Dh écrit) | **0,3 m** (« environ 57,9 ») | rails : 5,78 | 0,7 |
| m1_012, 013 | Val de Fontenay | 64,4 et ~57,9 m, NGF non écrit | si utilisés : ≥ 1 m, étiquetés « NGF déduit » | rails 63,09 et 57,31 | compatibles |
| projets_139, 142, 145, 148 | M14 nord | quais à 20 / 26 / 18,3 / 21 m de profondeur | 1,0 m | profondeur du rail 22,68 / 25,83 / 19,36 / 22,03 | ≤ 1,7 m |
| anciens_b_012 | Nationale M6 (viaduc) | escaliers mécaniques de 8,67 m de dénivelée, un par quai | contrainte quai − rue = 8,67 ± 0,5 | rail 49,33, sol 47,81 | **≈ 6 m (contradiction)** |
| projets_070 | Villejuif-L. Aragon M7 | voirie/quai ≈ 8 m | 1,0 m | quai ≈ 12,3 m sous le sol (heuristique ± 7,1) | **4,3 m** ; m7_068 (« profil s'abaisse à 11 m ») va dans le sens du document |
| projets_053 | Bagneux-L. Aubrac M4 | quais à 6 m en moyenne (valeur de projet 2015) | 1,5 m (valeur de projet) | quai ≈ 9,1 m ; ancrage cité 8,85 m au rail (quai ≈ 8,0) | **3,1 m au modèle, 2,0 m à l'ancrage** : garder les deux, médiane |
| travaux_114, 115 | Assemblée nationale M12 | rue-quai entre 6 et 7,5 m (livret) | plage, 1,0 m | quai ≈ 11,8 m (interpolé ± 1,6) | **4,3 m (contradiction)** |
| travaux_095, 124, 132, 133, 136, 137, 140, 141 | Saint-Georges, Rennes, Falguière, Pasteur, Volontaires M12 | classes de profondeur | plage, 1,0 m | compatibles à 1,4 m près (Pasteur, au-delà de 7,5 m) | – |
| projets_032, 090 | Pont de Sèvres M9 ; Saint-Maur-Créteil RER A | 7 m (sous la voirie) ; 6,5 m (au-dessus) | 1,0 m | quai ≈ 8,1 m ; rail 4,3 m au-dessus du sol | 1,1 ; compatible (quai RER A 44,40 NGF dans apport_avp_l15s_livret2) |
| projets_046, 047, 062 | Châtillon M13 ; Arcueil-Cachan RER B (quais au-dessus de la voirie) | 8,5 / 7 m ; 7 m | 1,0 m | le rail du modèle suit le MNT du talus | **non jugé** : l'altitude de la voirie manque (79.21 à Châtillon, sans repère) |
| projets_137 | Nanterre-Préfecture RER A (« Nanterre-La Folie » 1972) | voie à 20 m sous la surface (surface de 1972) | 2,0 m (identification et surface d'époque) | profondeur 15,1 m (10,7 à 19,2 ; interpolé ± 4,5) | **≈ 5 m** |
| projets_130 | Auber RER A | fond de fouille à 36 m sous la chaussée | borne maximale du rail, pas un ancrage | profondeur du rail 31,5 m | compatible |
| m1_001, 002 | arrière-gare de Château de Vincennes M1 | voûte à 2 m sous la surface ; profil à 8 m | 1,5 m (objet probable : le rail) | station à 10,3 m (heuristique) | 2,3 m (pas le même point) |
| anciens_b_002 à 009 | ligne 11 (radiers) | voir plus haut | différences ≥ 1,0 m (radier ≠ rail ; fosse de visite) | – | < 2 m |
| projets_111 | L15 à Villejuif-L. Aragon | zrail 69,10 NGF (écrit) | projet | – | – |

**Valeurs à ne pas utiliser pour le rail** :
- les dénivelés de correspondance vers la L15 (projets) ;
- Magenta 48,00 et 43,50 (niveaux de salle, repère non écrit) ;
- 21,35 (cote de l'eau) ;
- 23,39 (cote isolée) ;
- les cotes de 1931 (bâtiment).

## Contradictions à signaler (rien n'est corrigé ici)

Contre le modèle, à plus de 2 m :
- Nationale M6, environ 6 m ;
- Assemblée nationale M12, 4,3 m ;
- Villejuif-Louis Aragon M7, 4,3 m ;
- Nanterre-Préfecture RER A, environ 5 m ;
- Bagneux M4, 3,1 m (2,0 m contre son ancrage).

Entre sources :
- Val de Fontenay, quais du RER E : 64,4 contre 62 m (v4_ra_f014) ;
- souterrain Château-Landon : 41,50 contre 41,30 sur la même page ;
- Auber : 39 × 19 × 230 m (Informes 1972) contre 40 × 20 × 250 m (v4_ra_f001 à 003) ;
- Château de Vincennes, arrière-gare : 8 m, 5 m et 2 m de couverture. Ce sont probablement trois objets différents.

## Faits utiles aux pôles, par station (accord, ou imprécis corrigé)

- **Gare du Nord** :
  - 5 niveaux : +1 gare routière, surface, -1 transition, -2 salle d'échanges RER sous contrôle, avec accès aux quais de la M4, -3 quais RER B/D et M5 ;
  - 9 sorties numérotées (plan 2026) ;
  - couloir du niveau -2 vers Magenta.
- **Magenta** :
  - 4 niveaux, quais du RER E au niveau -4 ;
  - le niveau -1 mène au niveau -1 hors contrôle de la Gare du Nord, les deux niveaux -2 à la salle RER ;
  - les niveaux -1 et -2 sont à 4,50 m l'un de l'autre ;
  - accès rue de l'Aqueduc avec ascenseur.
- **Gare de l'Est** :
  - niveau -1 pôle métro, -2 quais M5/M7, -3 quais M4 (concorde avec le modèle : M4 32,5 < M7 37,0 < M5 38,1) ;
  - souterrain Château-Landon à deux niveaux, à 230 m du quai transversal ;
  - M4 sous le 50 rue d'Alsace (coupe) ;
  - escalier de la rue d'Alsace de 52 marches ;
  - 1931 : salle des pas perdus de 2 250 m², 3,60 m sous le quai de tête, au-dessus de la voûte de la L7.
- **Créteil-L'Échat** :
  - salle des billets au niveau -1, sous les voies ;
  - quai central de 105 × 5 m ;
  - 2e quai central, existant depuis 2021 ;
  - coupe NGF (voir plus haut).
- **Châtillon-Montrouge M13** : salle des billets au niveau de la voirie, sous les voies ; quais de 80 × 5,40 m et 78 × 3,40 m ; passerelle projetée 6 m au-dessus des quais.
- **Villejuif-Louis Aragon M7** : salle des billets au niveau -1 ; quais de 78 × 4 m.
- **Arcueil-Cachan RER B** : quais de 220 × 3 m, 1,5 m au-dessus de la salle des billets.
- **Bagneux M4** : quais de 4,75 m et 7,5 m, sans niveau intermédiaire.
- **Saint-Maur-Créteil** : quais de 225 × 4 m ; 2 ascenseurs voirie/quais ; couloir existant au rez-de-chaussée sous les voies.
- **Pont de Sèvres M9** : sous la gare routière.
- **M14 nord** :
  - Pont Cardinet : 3 niveaux, mezzanine en araignée, accès par le parking ;
  - Porte de Clichy : 7 niveaux, correspondance directe avec la M13 ;
  - Saint-Ouen : accès principal dans la gare RER C ;
  - Mairie de Saint-Ouen : 5 niveaux ;
  - dimensions : 120,5 × 20,65 m (160 × 15,7 m à Saint-Ouen).
- **République M8** : niveau -1 salle SA200, niveau -2 couloirs.
- **La Défense RER A** : voies 1, A, B et 2, deux quais centraux, trottoir de manœuvre (schéma 2012).
- **Étoile et Val de Fontenay RER A** : 2 voies, 2 quais latéraux.
- **Invalides** : second trottoir roulant de 168 m entre les lignes 8/13 et le RER C (1988).
- **Bastille** : couloir et 3 accès vers l'Opéra.
- **Saint-Lazare** : couloir entre les lignes 3 et 13 (1988).
- **Château de Vincennes M1** : arrière-gare à 3 voies, puis tunnel nord en cul-de-sac à 3 voies et tunnel sud vers l'AMT.
- **Alma-Marceau M9** : voûte en anse de panier de 12,70 × 3,40 m ; rail à plus de 2 m sous la nappe.
- **Chaussée d'Antin** : L9 sous L7.
- **Châtelet et République L11** : L11 au-dessus de la L4 (Sébastopol), sous la L1, sous les 4 lignes de République.

## Doutes et choix

- **Règle NGF** : je n'ai accepté « NGF » que là où il est écrit. Il est écrit à Créteil fig. 71 (quai, salle, rue), à Val de Fontenay fig. 64 (M1 projeté) et pour la L15 p. 11. Partout ailleurs, la cote reste sans repère, même quand une source voisine concorde.
- **Différences dans un même texte** (ligne 11, 1936) : elles ne sont pas sur une figure. Je les donne, mais c'est à l'agent principal de dire si la règle s'y applique.
- **Correspondance quai-rail** : j'ai pris une valeur type d'environ 1 m, seulement pour comparer au modèle.
- **Connaissances extérieures au corpus**, signalées dans les motifs :
  - Nationale est sur viaduc ;
  - ouverture de Bagneux-Lucie Aubrac (2022) ;
  - nom de chantier « Nanterre-La Folie » pour Nanterre-Préfecture, que le texte place après La Défense.
- **État de la L15 Sud** : laissé à « projet », faute de réseau pour vérifier une ouverture.

## Tests

`pytest -q` (2026-12-14) : `575 passed, 1 skipped, 52 warnings in 23.08s`. Le test sauté est `tests/test_same_tracks_line.py:181` (« UNDERPARIS_Z_RAIL non fourni »), un saut conditionnel déjà présent. `tests/acceptance` n'a pas changé depuis c9f18e5 : rien de modifié, de sauté ni d'assoupli.
