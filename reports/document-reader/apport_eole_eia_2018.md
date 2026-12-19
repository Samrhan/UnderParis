# Lecteur de documents, lot apport_eole_eia_2018 (étude d'impact actualisée d'Eole, 2018)

Lecture : 2026-12-13. Consigne : `data/interim/document_campaign/consigne_apports.md`. Aucune requête réseau, aucun
téléchargement ; le dépôt d'apports n'a pas été touché.

## Sources

| source_id | fichier | pages |
|---|---|---|
| `apport_eole_eia_2018_chap2` | `data/raw/apport_utilisateur/EOLE-EIA-Chapitre2.pdf` | 144 (pages 31 à 174 de l'étude) |
| `apport_eole_eia_2018_chap3_rnt` | `data/raw/apport_utilisateur/EOLE-EIA-Chapitre3_Rsum-non-technique.pdf` | 39 |

Les deux fichiers figurent dans `apport_utilisateur_journal.yaml`. Les pages citées sont les pages du PDF ; le champ
`page_document` donne la page de l'étude (page PDF + 30). Aucun texte des fichiers ne s'adresse à l'agent.

## Ce qui a été fait, volumes

- Couche texte extraite en entier pour les deux fichiers (`apport_eole_eia_2018/ch2_texte.txt`, `ch3_texte.txt`, ignorés par Git).
- Pages 1 à 88 du chapitre 2 et page 11 du chapitre 3 converties en images à 200 dpi
  (`data/interim/document-reader/apport_eole_eia_2018/pages/`, ignorées par Git grâce au `.gitignore` local).
  Les images incorporées sont de basse définition (souvent 900 à 1600 px de large) : les cotes ont été lues sur des
  zooms à 400-600 dpi (`pages/z*.png`).
- **125 faits** dans `data/interim/document-reader/apport_eole_eia_2018.jsonl` : 80 `text`, 43 `elevation_on_plan`,
  2 `observation_image` ; 100 `projected`, 25 `existing`. 50 niveaux, 37 dimensions, 18 liaisons, 10 espaces,
  8 profondeurs, 2 accès.
- 25 entités nouvelles dans `apport_eole_eia_2018_entites.yaml` ; 12 identifiants du lot eole_coupes réutilisés.
  `ENTITIES.yaml` ne couvre aucune de ces gares : `entities` est vide, `proposed_entities` est rempli.
- Script : `apport_eole_eia_2018/scripts/facts.py` (relance : `uv run python -I` depuis la racine).

### Pages lues en image et pages lues en texte seulement (chapitre 2)

- **Lues en image (vue entière ou zoom)** : 7 (fig. 24 Magenta, fig. 25 HSL), 13 (coupe type du tunnel), 14 (profil en long,
  3 zooms), 23 (typologie des puits), 25 (entonnement HSL, 6 zooms), 29 (coupe Porte Maillot, 2 zooms), 30, 37, 38,
  39 (coupe longitudinale La Défense), 46 (zoom de l'axonométrie), 48, 50 (2 zooms), 57, 58 (zoom du tableau des niveaux).
- **Converties mais lues en texte seulement** : 1-6, 8-12, 15-22, 24, 26-28, 31-36, 40-45, 47, 49, 51-56, 59-88.
  Les figures de ces pages (plans de situation, perspectives, phasages, plans d'accessibilité p. 42-45, synthèses de flux)
  n'ont pas été regardées une à une.
- **Ni converties ni regardées** : 89-144 (gares existantes du groupe V, Poissy-Mantes, énergie), sauf un balayage de la couche texte
  des pages 136-142 (rien sur les profondeurs).
- **Chapitre 3** : couche texte entière ; page 11 convertie en image, lue en texte.

## Trouvailles principales et recoupements (valeur contre valeur)

### La Défense - Grande Arche (gare sous le CNIT)

- **Tableau des niveaux en IGN 69 (p. 58, fig. 94, page 88 de l'étude)** : place Malraux 62,48 ; A 57,74 ; B 55,44 ; C 53,14 ;
  D « 55,44 » ; E 47,34 ; F 44,84 ; G (dalle de transfert) 44,04 ; H 39,54 ; I 36,24 ; **J mezzanine 32,59** ;
  K 28,54 ; **L quai Eole 25,92** ; M 23,20 ; N 20,03. La chaîne I → N est cohérente avec les écarts écrits.
  Deux erreurs du document : D devrait valoir 49,84 (la valeur écrite est celle de B) ; l'écart G-H écrit (5,50) ne colle pas (1 m d'écart).
- **Quai** : 25,92 IGN 69 (fig. 94) contre **25,460 et 25,401** (IESF 2020, diapositive 21, avant-gare Est, lot eole_coupes) :
  le document de 2018 place le quai **0,46 à 0,52 m plus haut**. Les deux sont gardés. Ancrage actuel (`reports/anchors.md`) :
  rail 24,51 ; avec un quai à 0,92 m du rail, 25,92 donnerait un rail vers **25,00** (déduction, +0,49 m). La pente du quai
  vers l'est mesurée sur la coupe IESF ne suffit pas à expliquer l'écart ; il peut venir d'une évolution du projet entre 2014 et 2020.
- **Profondeur** : 62,48 - 25,92 = 36,56 m sous la place Malraux ; texte p. 36 : quais « plus de 35 m » sous le parvis,
  corps de gare « à une profondeur de 36 m ». Cohérent. **Le parvis manquait dans eole_coupes : il est ici (62,48 IGN 69).**
  La déduction du lot précédent (parvis vers 61,5-62,5) est confirmée.
- **Mezzanine J** : trois valeurs écrites, 32,34 NGF (p. 48), 32,59 IGN 69 (p. 58), 32,74 NGF (p. 50), et 32,83 sur une axonométrie (p. 46, flou).
  Écart 0,4 m. Le texte p. 48 dit que la galerie RER A part « du niveau du quai », mais la figure est un « PLAN NIVEAU J » : je rattache 32,34 à la mezzanine.
- **Dalle de transfert** : 44,04 IGN 69 (fig. 94) **confirme** le dessus de dalle 44,04 lu flou sur la diapositive IESF (eole_coupes).
- **Correspondances, avec altitudes** : quai du RER A **+38,01 m NGF** (texte p. 48, existant) ; quai non exploité du T2 **55,70 m NGF** ;
  couloir sous les quais Transilien **50,70 m NGF** (p. 46) ; niveau A de la cour anglaise 57,47 NGF (p. 50) contre 57,74 (fig. 94),
  probable inversion de chiffres. Correspondance Transilien/T2 : mezzanine vers 32,8-33,0, palier vers 42,3-42,5, arrivée vers 50,5 (repères flous, p. 46).
- **Intérieur** : huit niveaux G à N sous le niveau F du CNIT, deux publics (L quai, J mezzanine) ; mezzanine = deux mezzanines
  d'extrémité reliées par deux coursives autour du vide central ; partie centrale 121 m, deux zones voûtées de 52 m, quai central
  225 m, environ 25 m de large ; grand volume 15 m x 121 m x 33 m.
  Accès au niveau J : nord-ouest Transilien/T2 (couloir de 9 m, 4 escaliers mécaniques, 1 escalier fixe) ; sud vers le CNIT par la Faille
  (environ 90 x 8 x 20 m, 2 ascenseurs, 6 escaliers mécaniques en 12 volées, 1 escalier fixe en 7 volées) jusqu'au niveau C ;
  sud-ouest émergence Grande Arche vers le niveau A (1 escalier de 4 UP, 3 escaliers mécaniques, 7,4 m de large) ; sud-est couloir RER A
  (2 ascenseurs, 4 escaliers mécaniques, 2 escaliers fixes). Au niveau L : sortie Gambetta, couloir d'environ 130 m pour 30 m de dénivelé.
  Ascenseurs A2 et A4 (J → L), A10 (T2 → L), A11 (couloirs Transilien → L), A8 et A9 (quais RER A → couloir J).
  Le RNT ajoute les lignes Transilien L et U et les deux gares routières (Jules Verne et RATP).
- **Page 66 signalée par l'Ae** : c'est la page 67 de l'étude (PDF p. 37, fig. 62, coupe longitudinale) et la page 69 (PDF p. 39, fig. 67) :
  aucune cote sur ces deux coupes. Les altitudes sont sur la fig. 94 (page 88 de l'étude).

### Porte Maillot

- **Coupe de la gare (p. 29, fig. 52, échelle 1/100, référence « SELON GC NGF + 20.00 » écrite)** : **Z rail +10,85** ;
  **quai (sol fini) +11,770** ; axe du tunnelier +13,010 ; sols finis +14,960, +20,760, +24,957, **coursives +29,803**, +34,525 ;
  dalle de couverture +39,000 ; **quai de la ligne 1 +28,130** ; « Quais à -29.23 environ du TN ».
  Les planchers du parking dessinés à gauche (34,95 à 22,57) sont ceux de l'avis Ae 2015 : même repère.
- Recoupements : quai 11,77 contre 11,6 **mesuré** sur l'Ae 2015 (eole_coupes, mesure_image) : accord à 0,2 m ; plancher des voies mesuré vers 10,2
  contre rail 10,85. **Ancrage actuel : rail 8,9 m** (ancrages.md) : le document place le rail **1,95 m plus haut**. C'est la première cote de
  rail écrite pour Porte Maillot RER E.
- **Ligne 1** : quai 28,13 contre voie 27,04 IGN 69 sur l'Ae 2015 : différence 1,09 m, hauteur de quai métro plausible. L'ouvrage à double voûte
  non nommé de l'Ae est donc bien la station de la ligne 1 (la confiance de 0,55 du lot eole_coupes peut monter).
- **Terrain** : 11,77 + 29,23 = 41,00 (déduit) contre sol 35,40 coté sur l'Ae 2015 : désaccord de 5,6 m, non résolu (point de terrain différent ?).
  ancrages.md donne une profondeur de 30,9 m pour un rail à 8,9, soit un sol vers 39,8 : plus proche de 41.
- **Intérieur (texte p. 29)** : six niveaux ; -6 technique sous quais ; -5 quais (deux quais latéraux ; par quai 8 escaliers dont 5 mécaniques et
  2 ascenseurs PMR) ; -4 et -3 techniques ; -2 coursives nord et sud et passerelles portant les escaliers vers les quais ; -1 et -2 Hall Pereire,
  salle d'échanges au niveau des quais de la ligne 1 ; 0 parvis Pereire. Station de 21 m entre parois moulées ; corps principal dans 30 m entre M1 et parking.
- **Correspondances** : M1 à niveau avec le quai direction La Défense (ouvertures dans la voûte), quai direction Château de Vincennes via la salle des billets ;
  RER C et Palais des congrès par l'accès est 1 et le Hall Pereire ; accès est 2 par un couloir de 6 m ; accès ouest mutualisé avec la ligne 1.
  Aucune longueur de couloir de correspondance n'est écrite.

### Haussmann - Saint-Lazare et Saint-Lazare

- **Entonnement (p. 25, fig. 47)** : cotes de voie +3,719 (chambre de démontage), +3,426 (chambre sous ligne 14), +2,946 (chambre B), **+2,479 (chambre D,
  la plus proche de la gare)** ; terrain naturel +31,83 à +31,92 env. **Le repère n'est pas écrit** (un « +0.00 » est dessiné sous chaque chambre).
  Profondeur du rail sous le sol à la chambre D : **29,4 m** (31,84 - 2,48, différence de deux cotes de la même figure).
  Indice en faveur du NGF : le sol de Saint-Lazare vaut environ 31,8 m NGF d'après ancrages.md (M3 : rail 25,6 + 6,2). Si c'est du NGF, le rail à l'entrée
  de la gare serait vers 2,5, contre **1,1 dans ancrages.md** (Wikipédia, profondeur 31,9). Non converti, conformément à la consigne.
- Sur la même figure : **ligne 14, station Saint-Lazare : rail +12,66 env, quai +13,62 env** ; ligne 13, station Saint-Lazare +21,04 env (et +20,47 sur une autre coupe) ;
  tunnel de la ligne 13 +19,13 et +13,16 env. Même réserve sur le repère.
- Texte : quatre voies, deux quais centraux (comme Magenta) ; quais de 115 cm à l'origine, voie relevée de 23 cm ; entonnement de 173 m environ,
  à très faible distance sous le radier de la ligne 14. Aucune cote de quai d'HSL n'est lisible sur la fig. 25.

### Magenta

- Fig. 24 (p. 7) : **« 27.47 » posé sur chacun des deux quais**, repère non écrit. Si NGF : rail d'origine vers 26,32, rail relevé vers 26,55, contre **26,0 ± 2,4**
  dans ancrages.md (écart de +0,3 à +0,55 m) et un plancher N-2 à 43,83 NGF (JNGG 2026, eole_coupes) : cohérent. Confiance 0,55.

### Tunnel et Nanterre

- Profil en long géotechnique (p. 14, fig. 31) : **aucune altitude lisible** (image native de 1635 px pour toute la ligne). Seules des longueurs se lisent mal :
  intergare Porte Maillot - HSL 3201,39 m, gare Porte Maillot 226,00 m. Les points bas ne sont pas localisés par écrit ; à l'œil, la ligne descend de Porte Maillot vers
  Carnot-Friedland, remonte à Messine, redescend vers HSL, et plonge sous la Seine (observation sans valeur).
- Tunnel : 8 km en tout, 6,1 km au tunnelier, diamètre excavé 11 m, couverture d'environ 15 m sous la Seine, neuf puits permanents, rayon de 230 m sous le CNIT.
  Côté La Défense : monotube 170 m, entonnement Est 48 m (couverture 24 à 25 m sous les voiries), bitube 240 m ; à l'ouest bitube 174 m, entonnement 77 m,
  tranchée couverte 303 m jusqu'au PK 10+084.
- Nanterre La Folie (gare de surface) : point bas du plan de voie vers 37 m NGF, nappe 27 à 30,4 m NGF, voies abaissées de 3,5 m, 6 voies à quai, quais de 225 m.

## Doutes et choix

1. **État et sigma.** Tout ce qui est à construire est `projected` (règle du rôle), avec la majoration de 10 % : 2,6 m sur 25,92, ce qui n'a pas de sens pour une
   cote. Chaque note rappelle que l'incertitude propre d'une cote écrite est de l'ordre de 0,05 m. Les ouvrages existants (parvis, niveaux A à F du CNIT,
   quais RER A, T2, ligne 1, lignes 13 et 14, terrain) sont `existing`, sans majoration.
2. **Repère implicite** (HSL fig. 47, Magenta fig. 24) : valeurs notées telles qu'écrites, unité « m (repère non écrit) », jamais converties.
3. **Valeurs contradictoires internes** (mezzanine 32,34 / 32,59 / 32,74 ; niveau A 57,47 / 57,74 / 57,81 ; niveau D) : toutes gardées, chacune avec sa page.
4. **Lectures floues** (axonométrie p. 46, plan p. 50, profil p. 14, coupes HSL p. 25, Magenta p. 7) : `citation_verifiee: false`, confiance 0,35 à 0,55.
   Les lectures nettes (fig. 52 Porte Maillot, fig. 94 La Défense) ont une confiance de 0,8 à 0,85.
5. **Attribution des niveaux intermédiaires de Porte Maillot** (14,96 ; 20,76 ; 24,96 ; 34,53) aux niveaux -4, -3, -1 : déduite, dite dans les notes.
6. Les types de fait « observation » n'existent pas dans le schéma : les deux observations sont typées `link` et `space` avec la preuve `observation_image`.

## Ce que je n'ai pas vérifié

- Les figures des pages lues en texte seulement (liste plus haut), en particulier les plans d'accessibilité p. 42-45 et la fig. 79 (p. 46, plan du couloir Transilien),
  qui portent peut-être d'autres repères d'altitude.
- Les pages 89-144 du chapitre 2 : lues ensuite, voir la section « Pages 89 à 144 ».
- Les coupes de la chambre A et de la chambre C de l'entonnement HSL n'ont pas été reprises en faits (lecture trop incertaine de +3,087 et +2,080).
- Les citations des cotes lues sur image ne sont pas dans la couche texte (43 faits, champ `citation_dans_couche_texte: false`) : elles ont été contrôlées à l'œil sur
  les zooms seulement.

## Contrôles faits

- Chaque ligne du `.jsonl` est du JSON valide (relu par Python) ; 125 lignes.
- Les 80 citations de preuve `text` sont retrouvées mot pour mot dans la couche texte de la page indiquée (contrôle automatique après normalisation des espaces et des apostrophes) ;
  toutes les citations font 12 mots au plus.
- Aucun chemin absolu dans les fichiers écrits (recherche du préfixe du dossier personnel : zéro occurrence).

## Pages 89 à 144

Lecture demandée en complément. Méthode : couche texte des 56 pages d'abord (repérage par mots-clés et par
légendes de figure), puis image à 200 dpi des seules pages utiles : p. 92 (seule figure cotée, fig. 130),
p. 136, 137, 140 et 141 (tunnel, Nanterre La Folie, liaisons souterraines). Script d'ajout :
`data/interim/document-reader/apport_eole_eia_2018/scripts/facts_suite.py`. Il repart des 125 premiers faits et
doit être relancé si `facts.py` est relancé.

**Faits ajoutés : 5** (126 à 130), tous en preuve `text`. Leurs citations sont retrouvées mot pour mot.
- 126-127 (p. 136). Une section neutre de la caténaire sera aménagée dans le tunnel, à 600 m environ à l'ouest de
  Porte Maillot, entre Porte Maillot et La Défense – CNIT. Elle comprend six armoires et une guérite, soit 50 m²
  environ. Elle pourrait disparaître si le schéma d'alimentation alternatif est retenu. Entité proposée :
  `eole_tunnel_section_neutre`. Le texte ne dit pas d'où partent les 600 m.
- 128-129 (p. 141). Les nouvelles liaisons souterraines HT de Nanterre La Folie mesurent 3 km environ. Sur certains
  tronçons, elles passent à 1,30 m sous le plan de roulement des futures voies d'Eole. Cette profondeur est
  comptée depuis le rail, pas depuis le terrain. Entité proposée : `nlf_liaisons_souterraines_ht`.
- 130 (p. 140). La liaison 25 kV actuelle mesure 2 649 m (existant). Ses câbles sont posés en caniveaux en
  bord de voie, donc l'ouvrage est quasi en surface.

**Surface seule, sans fait (une ligne chacune) :**
- p. 89-91 : plan de voies et signalisation de Poissy.
- p. 92-93 : 3e voie Épône – Mantes Station, sur remblai et mur de soutènement. La fig. 130 est une coupe de voie
  cotée (entraxe 4,00, servitude 5,30), hors sous-sol.
- p. 94-99 : carrefour de Mantes-la-Jolie, viaduc, voies de service, poste, PN 1 des Piquettes.
- p. 96 : « 28 trains par heure dans le tunnel ». C'est une donnée d'exploitation, sans géométrie, donc aucun
  fait n'en est tiré.
- p. 100-135 : adaptation des gares existantes de Houilles à Mantes-la-Jolie (quais à 920 mm, passerelles,
  passages souterrains piétons sous les voies de gares de surface, vues aériennes) et relogements. Ces passages
  souterrains, hors Paris et hors ENTITES, n'ont pas de cote.
- p. 137 : harmonisation des sections de séparation (Villennes Pk 28+731, entrée de Nanterre La Folie) et
  commutation de puissance en gare de Pantin par balises. Il n'y a ni ouvrage ni cote. Rosa Parks n'est cité que
  comme limite de zone d'alimentation électrique.
- p. 138-140 : sous-stations des Martraits, de Noisy-le-Sec et de La Morue (puissances et postes), en surface.
- p. 139 : création de 2 postes à autotransformateurs « de part et d'autre du tunnel », sans position ni dimension.
- p. 141-142 : sites de remisage (Gretz, Gargenville, Nanterre La Folie, Mantes) et parc de matériel.
- p. 143-144 : pages vides.

**Absent des pages 89-144 :** aucun profil en long du tunnel, aucun puits, aucune cote d'Haussmann - Saint-Lazare,
de Magenta, de Rosa Parks ou de Pantin, et aucun phasage des travaux souterrains. Le chapitre 2 se termine
p. 142 par l'exploitation.

**Non lu en image :** les pages 89-91, 93-135, 138, 139, 142-144. Leur couche texte a été lue en entier.
Leurs figures sont des vues aériennes, des schémas de voies ou des photos de sous-stations, sans cote d'ouvrage
souterrain (d'après les légendes). Je n'ai pas zoomé sur les images de p. 136, 137 et 141, qui ne portent pas
de figure.

**Champ `sigma_reading` (demande du coordinateur).** Le champ est ajouté aux faits de cote, soit 58 des 125
anciens et le fait nouveau 128. Un fait de cote est une valeur numérique de type `floor_level` ou `depth`, ou
toute valeur `elevation_on_plan`. Rien d'autre n'a changé dans les 125 faits : comparaison automatique avant/après,
0 différence hors ce champ. `sigma` garde la valeur que donne la règle du rôle. Valeurs retenues pour
`sigma_reading` :

| Cas | `sigma_reading` |
|---|---|
| Cote écrite dans le texte | sa résolution (0,005 m pour les cotes au centimètre, 0,5 m pour « 35 m ») |
| Cote nette lue sur dessin (fig. 94 La Défense, fig. 52 Porte Maillot, 29,23 sous TN) | 0,01 m |
| Axonométrie floue p. 46 (faits 022-026) | 0,1 m |
| Plan flou p. 50 (fait 055) | 0,3 m |
| Rails HSL p. 25 (faits 092-095) | 0,1 m |
| Autres cotes HSL p. 25 (faits 096-099) | 0,2 m |
| Magenta p. 7 (fait 106) | 0,2 m |
| Profil p. 14 (faits 091 et 114) | 1 m |

Le niveau D du CNIT (55,44, fait 005) garde 0,01 : la lecture est nette, c'est le dessin qui semble faux.

**Contrôles refaits :**
- 130 lignes de JSON valide, identifiants uniques ;
- YAML des entités valide (27 entités proposées) ;
- citations de 12 mots au plus ;
- 0 chemin absolu dans le jsonl, le script et ce rapport ;
- `data/raw/apport_utilisateur/` non modifié.
