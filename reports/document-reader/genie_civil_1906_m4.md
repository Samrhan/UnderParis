# Lecteur de documents, lot genie_civil_1906_m4

Date : 2026-12-13. Document : Le Génie civil, t. XLVIII, n° 25 (21 avril 1906), article de A. Dumas « Le Métropolitain de
Paris » (p. 409-428) avec les planches XXV à XXIX (`archiveorg_geniecivil4819unse`). Le Documentaliste de la ligne 4 l'avait
signalé (ses faits : `data/interim/documentalist/campagne_m4_faits.jsonl`). Complément demandé en cours de mission : la planche XXVII (ligne 5).

## Ce qui a été fait
- **Pages lues sur l'image** (environ 330 dpi) :
  - p. 415-417 (vues n494-n496) : fig. 8 à 15, plus le texte sur le tracé, les stations et les travaux ;
  - **pl. XXVI** (vues n509-n510) : profil en long de toute la ligne 4 ;
  - **pl. XXVII** (vues n513-n514) : profil en long de la ligne 5.
- **Localisation des planches**. J'ai téléchargé `scandata.xml`, puis 12 aperçus réduits (n504-n515). Les planches XXV à XXIX
  sont reliées **après la p. 424**, sur des feuillets sans folio :
  - XXV (plan du réseau) : n505-n506 ;
  - XXVI : n509-n510 ;
  - XXVII : n513-n514.
  Seules n509 et n510 ont été téléchargées en pleine résolution. Tous les téléchargements sont passés par
  `pipeline.adapters.download` (robots.txt respecté, une requête à la fois, délai de 3 à 5 s, SHA-256). Ils sont déclarés
  dans `data/interim/new_sources/genie_civil_1906_m4.yaml`. Les recadrages de lecture sont restés hors du dépôt.
- **Volume** : 95 faits dans `data/interim/document-reader/genie_civil_1906_m4.jsonl`.
  - pl. XXVI : 26 rails de station, 26 terrains, 8 autres cotes ;
  - figures : 11 cotes ;
  - textes : 3 faits ;
  - pl. XXVII : 21 cotes.
  Les faits du Documentaliste (`campagne_m4_043` à `064`, `campagne_m5_*`) n'ont pas été refaits.
- **Méthode de lecture des profils**. Chaque station est encadrée par un palier (déclivité « 0 » sur la ligne « Paliers, pentes
  et rampes »). Les ordonnées du rail sont écrites aux deux bouts du palier.
  - La cote de rail d'une station est donc la valeur écrite du palier qui la contient. Je l'ai contrôlée par les pentes écrites :
    par exemple, 47.54 + 31 ‰ × 260 m = 55.60 (Denfert).
  - Le rattachement d'une ordonnée de terrain à une station, et la distance indiquée (« à environ 25 m »), viennent de la position
    relative sur l'image. Ce n'est **pas une mesure** (D-015) ; c'est consigné dans chaque note.
  - Les profondeurs du tableau sont des **différences calculées** entre deux cotes écrites.
- **Sigma** : la règle littérale s'applique (résolution + 10 % de la valeur, état projeté). Le champ `sigma_reading` porte
  l'incertitude de lecture propre (chiffre douteux). Pour une profondeur, il vaut mieux combiner les `sigma_reading` que les sigma
  réglementaires (plusieurs mètres sur une altitude, ce qui n'a pas de sens).

## Repère altimétrique (rien n'est converti)
- Ni l'article ni les planches ne nomment le repère.
- **Indices** :
  - « Seine Fl. (27.20) » sur la pl. XXVI (petit bras, Saint-Michel) ;
  - Seine (27.20) sous le viaduc d'Austerlitz, pl. XXVII ;
  - le texte de Dumas p. 67 : rail à la « cote 16,05, c'est-à-dire à 11m15 au-dessous du niveau de la Seine (27m20) ». Ce fait
    est déjà relevé par le lot m01_m04 ;
  - « Plan de comparaison 20m » (ligne de base du dessin), 10 m et 5 m sur la pl. XXVII.
- Les deux planches et le texte emploient donc le même repère, où la Seine est à 27.20. C'est aussi l'ordre de grandeur de la
  retenue de Suresnes (27.70) du lot genie_civil_1898_rer_c, dans un autre repère de compagnie.
- **Point à signaler au Modélisateur** : ces cotes paraissent hautes pour du NGF. Le sol de Gare du Nord est à 52.94-52.98 ici ;
  Barbès est à 60.56 et Château-Rouge à 66.09. Le calage doit se faire par un plan d'eau ou un point connu, pas par une hypothèse.
- Les **profondeurs sous le terrain** (tableau) ne dépendent pas du repère.

## Point d'appui ? Ligne 4 (pl. XXVI, rail et terrain écrits sur la même figure)
« Oui » : la cote de terrain est écrite dans l'emprise de la station (à moins d'environ 40 m de l'axe). « Partiel » : terrain plus
loin, ou chiffre douteux.

| Station | Rail écrit | Terrain écrit (position) | Rail sous terrain (calculé) | Point d'appui ? |
|---|---|---|---|---|
| Porte de Clignancourt | 40.32 | 50.90 (sur l'axe) | 10.58 | **Oui** |
| Simplon | 45.09 | aucun dans l'emprise (52.15 à ~160 m) | — | Non (rail seul) |
| Marcadet - Poissonniers | 50.43 | aucun | — | Non (rail seul) |
| Château Rouge | 58.19 | 66.09 (~27 m) ; 64.71 ou 61.71 (~50 m) | 7.90 | **Oui** (66.09) |
| Barbès - Rochechouart | 52.49 | 60.56 (~20 m) | 8.07 | **Oui** |
| Gare du Nord | 45.00 | 52.98 (~25 m) ; 53.10 (~70 m) | 7.98 | **Oui**. Concorde avec fig. 10 : sol 52.94, rail 44.59 en bout de station |
| Gare de l'Est | 31.00 | 44.20 / 44.32 (sur l'axe) | 13.20 / 13.32 | **Oui**. Quai fig. 14 à 31.85, soit le rail + 0.85 |
| Château d'Eau | 28.93 | 37.11 (~50 m) | 8.18 | Partiel |
| Strasbourg - Saint-Denis | 28.82 | 35.78 (~75 m) | 6.96 | Partiel |
| Réaumur - Sébastopol | 28.78 | 35.37 (~58 m) | 6.59 | Partiel |
| Étienne Marcel | 27.32 | 34.75 (~25 m) | 7.43 | **Oui** |
| Les Halles (M4) | 26.80 | 35.51 (~25 m) | 8.71 | **Oui** |
| Châtelet (M4) | 22.68 | 36.26 (~35 m) | 13.58 | **Oui** |
| Cité | 16.05 | 35.86 (~15 m) | 19.81 | **Oui**. Texte Dumas : quais à « environ 19 mètres » sous la chaussée ; 19,83 dans m01_m04 |
| Saint-Michel | 19.17 | 35.32 (~40 m) ; 33.82 (~55 m) | 16.15 / 14.65 | **Oui, avec réserve** (deux terrains) |
| Odéon | 23.28 | 35.76 (~25 m) | 12.48 | **Oui** |
| Saint-Germain-des-Prés | 28.70 | 36.45 ? (~75 m) | 7.75 ? | Partiel (chiffre taché) |
| Saint-Sulpice | 28.32 | 36.51 (~37 m) | 8.19 | **Oui** (rail 28.32 ou 28.39) |
| Saint-Placide (« rue de Vaugirard ») | 32.22 | 40.84 (~45 m) | 8.62 | Oui, à la limite |
| Montparnasse - Bienvenüe | 41.58 (ou 41.78) | 50.49 ? (~70 m) | 8.91 ? | Partiel (zone pâle de la reliure) |
| Vavin | 43.08 | 53.19 (~40 m) | 10.11 | **Oui** |
| Raspail | 47.54 | 55.04 (~30 m) | 7.50 | **Oui** |
| Denfert-Rochereau | 55.60 | 62.89 (sur l'axe ; premier chiffre pâle) | 7.29 | **Oui, avec réserve** |
| Mouton-Duvernet | 55.60 | aucun dans l'emprise | — | Non (rail seul) |
| Alésia | 56.47 | 66.11 (~40 m) | 9.64 | **Oui** |
| Porte d'Orléans | 62.44 | 66.97 (~25 m) | 4.53 | **Oui** |

## Point d'appui ? Ligne 5 (pl. XXVII), et autres lignes croisées

| Station (ligne) | Rail écrit | Terrain écrit | Différence | Point d'appui ? |
|---|---|---|---|---|
| Gare du Nord (M5) | illisible (zone pâle) ; figures : 39.17 (fig. 10), 38.83 (fig. 11), 38.80 (fig. 9), 39.02 (pl. XXVI) | sol 52.94 (fig. 10) | 13.77 (fig. 10) | **Oui**, par la fig. 10 (déjà au lot m4) |
| Gare de l'Est (M5, M7) | 37.00 (fig. 14-15 et pl. XXVI) | aucun sur ces figures ; terrain M4 voisin 44.20-44.32 | ~7.2-7.3 | Partiel (le terrain est celui de la station M4 voisine) |
| Jacques Bonsergent | dans la reliure | — | — | Non |
| République (M5) | 30.12 (~75 m avant l'axe, sur rampe) | 36.88 (~45 m) | — | Partiel |
| Oberkampf | 26.68 (26 ou 25) | 36.32 (~15 m) | 9.64 | **Oui, avec réserve** |
| Richard-Lenoir | 29.48 (par le palier « 0/854 ») | aucun | — | Non (rail déduit du palier) |
| Bréguet - Sabin | 29.48 | 35.90 (sur l'axe) | 6.42 | **Oui** |
| Bastille (M5) | 28.50 | aucun dans l'emprise (37.48 à ~85 m) | — | Partiel ; M1 : Rail (34.83), voir plus bas |
| Arsenal (fermée) | 30.25 | 37.15 (~40 m) | 7.10 | Oui (station fantôme, entité proposée) |
| Quai de la Rapée (« Place Mazas ») | 35.61 | 36.05 (~10 m) | 0.44 | **Oui** (station à l'air libre) |
| Gare d'Austerlitz (M5) | 41.35 ou 41.39 | 33.49 (~30 m) | rail 7.9 **au-dessus** | Oui (viaduc) |
| Saint-Marcel | 39.85 | 47.60 ? (premier chiffre douteux) | 7.75 ? | Partiel |
| Campo-Formio | 48.16 (~105 m) ; ordonnée de l'axe illisible | 55.12 (~35 m) | — | Partiel |
| Place d'Italie | illisible (ordonnées superposées) | 61.60 / 61.16 ? | — | Non |
| Réaumur (M3) | R(24.28), pl. XXVI | — | — | Rail seul ; la M3 est sous la M4 |
| Denfert (M6, ex-2 Sud) | R(48.50), pl. XXVI | 62.89 (M4) | ~14.4 | Partiel |

**Vérification demandée « Rail (34.85) » de la ligne 1 à Bastille** : l'image (vue n514) porte **« Ligne N°1 Rail (34.83) »**.
Le dernier chiffre se lit 3 ; un 5 n'est pas exclu à cette résolution. Le dessin place la ligne 1 **au-dessus** de la ligne 5
(rail M5 28.50, soit 6,33 m plus bas), environ 2,6 m sous le terrain voisin (37.48).

## Ce que montrent les coupes (p. 415-417)
- **Fig. 8 (plan)** : la station M4 « Gare du Nord » est sous la rue de Dunkerque, au sommet de la boucle de la ligne 5.
- **Fig. 9 (coupe EF)** : voûte elliptique de 14,14 m.
  - Rail M4 à 45,00, naissances à (46,50), **intrados à la clé (50,20)**. Je corrige `campagne_m4_056`, qui disait « extrados ».
  - Le tunnel M5 est **dessous et décalé** sur un côté : extrados (44,20), naissance (41,23), bas à (38,80) (rail probable).
- **Fig. 10 (coupe AA'B)** : sol (52,94), extrados à la clé (51,70).
  - Naissances (45,05), rail M4 (44,59), rampe de 0,04 p.m.
  - Tablier métallique (44,09), hauteur libre de 3,62 au-dessus du rail M5 (39,17), qui passe **directement dessous**.
- **Fig. 11 (coupe CD, axe de la station)** : rail M4 (44,99) sur un plancher métallique. La M5 est juste dessous, rail (38,83).
- **Fig. 13 à 15 (Gare de l'Est)** : la station M4 est **perpendiculaire** aux stations M5 et M7, qui sont côte à côte sous un même
  plancher voûté.
  - M5 et M7 : sous-face (41,96), rail (37,00), quais (37,85).
  - La M4 passe **sous** elles : quai (31,85), soit 6,00 m plus bas (différence calculée).
  - Cotes hautes non légendées : (43,78), (43,75) ; dessous du tablier (42,73). Aucun couloir n'est coté.
- **Couloirs** : aucune des figures ne dessine de couloir de correspondance coté. Le texte dit seulement que les stations
  « communiquent » (faits du Documentaliste).

## Doutes et choix
- Le rail de chaque station est la valeur écrite du palier qui la contient. Deux exceptions :
  - Richard-Lenoir : le palier est écrit (« 0/854 »), mais sa cote n'est écrite qu'au droit de Saint-Sabin ;
  - République et Campo-Formio : la cote lue est hors de la station.
  La confiance de ces faits est abaissée.
- Chiffres douteux, consignés avec un `sigma_reading` élargi :
  - Château-Rouge 64.71 ou 61.71 ;
  - Saint-Sulpice 28.32 ou 28.39 ;
  - Montparnasse 41.58 ou 41.78 (41.58 retenu par la rampe écrite) ;
  - Denfert 62.89 (premier chiffre pâle) ;
  - Oberkampf 26.68 ou 25.68 ;
  - Saint-Marcel 47.60 ou 42.60 ;
  - Bastille M1 34.83 ou 34.85.
- La bande de reliure masque un peu du profil entre Barbès et Gare du Nord (pl. XXVI) et Jacques Bonsergent (pl. XXVII).
  Le haut gauche de la pl. XXVII (Gare du Nord - Gare de l'Est, ligne 5) est trop pâle pour être lu.
- Article de Dumas p. 65-72 : ses cotes (16,05 ; Seine 27,20 ; Cité 19 m ; Saint-Michel) sont déjà au lot m01_m04. Rien n'est
  ajouté.
- `ENTITIES.yaml` ne couvre que Châtelet-Les Halles : `clh_metro_m4` et `clh_metro_m4_les_halles` sont employées pour Châtelet et
  Les Halles. Une seule entité nouvelle est proposée : la station Arsenal.
- Aucune source inaccessible. Aucune modification de `pipeline/`, `viewer/`, `SOURCES.yaml`, des tests ou de `data/canonical/`.
  Aucun commit.
