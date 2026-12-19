# Lecture Opus, lot « projets_correspondances » (D-031)

Lecteur : Opus (Lecteur de documents). Date : 2026-12-14. Sans réseau. Aucune image de page dans le dépôt : les rendus
sont restés dans le dossier temporaire de session.

Sortie : `data/interim/document-reader/apports_opus/projets_correspondances.jsonl`, soit **156 faits** (111 existant,
45 projet). 130 citations ont été retrouvées mot pour mot dans la couche texte (pymupdf). Les 26 autres sont des libellés
lus sur une figure en raster (`inside` = "image", `quote_check` = "lecture_image").

Pages : numéro de page du PDF (base 1). Pour la délibération 256, la page imprimée vaut la page PDF moins 4.

Le schéma est celui des faits d'Antigravity. J'ajoute un type **`altitude`** pour les cotes écrites, avec deux unités :
- `m NGF` quand le document écrit « NGF » ;
- `m (repère non écrit)` sinon. Ces cotes ne sont pas converties.

Les champs `from` et `to` sont remplis pour les liaisons quand c'est utile.

## Par document

### 1. STIF, DOCP « Liaison Gare du Nord - Gare de l'Est » (2015), `apport_idfm_docp_lgne_2015` : 31 faits
Pages lues : sommaire et recherche plein texte ; en texte, p. 21, 22, 25, 85, 88, 90, 92, 93, 126, 128, 136 ; en
image, p. 21, 23, 25, 89, 92, 127.
- **Gare du Nord** (p. 85) : niveau -1 de transition ; niveau -2 avec la salle d'échanges RER sous contrôle et l'accès
  aux quais M4 ; niveau -3 avec les quais RER B/D et M5 ; couloir du niveau -2 vers La Chapelle (M2).
- **Magenta** (p. 88-89) : quais RER E au niveau -4 (station de 4 niveaux). Le passage Sud-Ouest relie Magenta aux
  niveaux -1 et -2 de Gare du Nord ; le passage Demarquay la relie à la salle RER (niveau -2). Accès rue de l'Aqueduc
  avec ascenseur.
- **Magenta, cotes** (p. 128) : **niveau -1 = 48,00 ; niveau -2 = 43,50**. Le repère n'est pas écrit.
- **Gare de l'Est** (p. 90) : niveau -1 du pôle métro ; **quais M5 et M7 au niveau -2 ; quais M4 au niveau -3**.
  Souterrain Château-Landon en bout de quais, sur deux niveaux (fig. 80), à 230 m du quai transversal.
- **Cotes AREP-APUR 2008** (p. 25), repère non écrit :
  - souterrain Château-Landon : **41,50 dans le texte, mais 41.30 sur la figure 16**. J'ai gardé les deux ;
  - quais de la gare de l'Est : 45,60 ;
  - rue de Dunkerque / rue d'Alsace : 54,00 ;
  - légende « 39.00 / 43.50: RER » : l'ouvrage n'est pas précisé. Je fais l'hypothèse des quais et de la salle RER de
    Gare du Nord, avec une confiance de 0,4.
- Coupe de 2002 (p. 23) : cote 45.70 au droit des voies près du quai n°1, et tunnel M4 sous le 50 rue d'Alsace
  (observation). L'escalier de la rue d'Alsace compte 52 marches (p. 22).

### 2. STIF, délibération 256 : avant-projet RATP des adaptations de stations pour la L15 Sud, `apport_stif_256_l15s_del_avp_ratp` : 66 faits
Pages lues : sommaire p. 36, puis chaque fiche station (p. 37-49, 54-64, 69-71, 75-81, 85-87, 92-94). En image :
p. 38, 48, 60, 63, 70, 80, 86, 93.
- **La meilleure trouvaille : Créteil-L'Échat** (fig. 71, p. 80), coupe en NGF écrit :
  - quai existant à **+38,40 NGF** ;
  - salle des billets à **+32,91 NGF** ;
  - rue Albert Einstein à **+34,24 NGF** ;
  - rails d'environ 37,48 et 37,50, mais la lecture est floue (confiance 0,55).

  Les cotes relatives (+5,49 et +1,33) sont cohérentes avec les cotes NGF.
- Châtillon-Montrouge : salle des billets existante à ~79.21 (fig. 26, raster flou, repère non écrit).
- Fiche « état actuel » de chaque station : quais (longueur et largeur), dénivelé voirie/quai, niveau de la salle,
  ascenseurs et escaliers mécaniques, position par rapport aux voies.
  - Dénivelés : Pont de Sèvres 7 m, Châtillon 8,5 et 7 m, Arcueil-Cachan 7 et 1,5 m, Villejuif-Louis Aragon 8 m,
    Créteil-L'Échat 2,4 m, Saint-Maur-Créteil 6,5 m, Noisy-Champs 6 m.
- Bagneux M4 : profondeur moyenne des quais de 6 m, sans niveau intermédiaire. Le document la décrit comme future
  station ; elle a ouvert depuis, d'où l'état « existant », avec une note.
- Dénivelés de correspondance vers la L15 (projet, lus sur figures) : Pont de Sèvres 35 m (plus 200 m de couloir),
  Châtillon 40 m, Bagneux 30 m, Arcueil 32 m, Villejuif-Louis Aragon 20 m, Créteil 24 m, Saint-Maur 60 m,
  Noisy-Champs 8 m.

### 3. AVP L15 Sud, livret 4 (SGP, 2015-2016), `apport_627c6201_…_livret_4` : 29 faits
Pages lues : sommaire ; tracé p. 9-16 et 23-27 ; interconnexions RATP p. 133-135 ; interconnexions SNCF p. 147-160 et
165-167.
- Deux tableaux donnent la **profondeur des rails L15 sous le terrain naturel** (p. 9 et 23). J'ai retenu les 13 gares
  qui ont une station existante en correspondance :
  - Noisy-Champs 22, Saint-Maur-Créteil 53, Créteil-L'Échat 22, Vert de Maisons 38, Les Ardoines 30 ;
  - Pont de Sèvres 29, Issy 22, Fort d'Issy-Vanves-Clamart 27, Châtillon 32, Bagneux 39, Arcueil 26,
    Villejuif IGR 50, Villejuif-Louis Aragon 30.

  Dans ces faits, `station_id` est laissé vide, car ce sont des valeurs de la L15 et non de la ligne existante.
  L'identifiant de la station en correspondance est donné dans la note.
- Rail L15 à Villejuif-Louis Aragon : **69,10 NGF** (p. 11).
- Ordre vertical (projet) : la L15 passe sous la station M4 de Bagneux, sous la L8 aérienne, sous les voies du RER B à
  Arcueil, et entre les culées du viaduc du RER C à Issy. Couverture de 28 m sous les voies SNCF à Vert de Maisons.
- Gares SNCF :
  - existant : 2 passages souterrains au Vert de Maisons ; passage de 3,50 m à Clamart ; à Issy, quais sur viaduc et
    passage souterrain ;
  - projet : passage de 10,1 × 18,86 × 3,25 m au Vert de Maisons ; couloir de 120 m et environ 40 m de dénivelé à Issy.

### 4. Informes de la Construcción n° 237 (1972), RER A, `apport_informesdelaconstruccion_csic_3284` : 12 faits
Lu en entier (8 pages, en espagnol). Image de la p. 5 : la coupe d'Auber n'est pas cotée.
- **Auber** : excavation de 39 × 19 × 230 m, **profondeur de 36 m sous la chaussée**, sous la ligne 3.
- Nation : 225 m de long. Stations du RER A : 225 m de long, quais de 7 m de large, galeries de 8,70 m.
- « Nanterre-La Folie » (1972) : voie à 20 m sous la surface, station de 228 × 28 m. Je l'ai identifiée à
  Nanterre-Préfecture, avec une confiance de 0,6 ; à ne pas confondre avec la gare RER E de 2024.

### 5. Dossier de presse M14 Saint-Lazare - Mairie de Saint-Ouen (2020), `apport_zp5f5b5…` : 18 faits
Pages 3-8 lues. Image de la p. 7, qui porte deux fiches : il fallait savoir quels chiffres vont avec quelle station.
- **Profondeur de quai** :

  | Station | Profondeur de quai | Dimensions |
  |---|---|---|
  | Pont Cardinet | 20 m | 120,5 × 20,65 m, 3 niveaux |
  | Porte de Clichy | 26 m | 120,5 × 20,65 m, 7 niveaux |
  | Saint-Ouen | 18,3 m | 160 × 15,7 m |
  | Mairie de Saint-Ouen | 21 m | 120,5 × 20,65 m, 5 niveaux |

- Liaisons : correspondance directe avec la L13 à Porte de Clichy ; accès principal de Saint-Ouen dans la gare RER C.

### 6. GPSEA, fiche « Créteil Échat » (2019), `apport_gpsea_fiches_echat` : 0 fait
Deux pages lues en texte et en image. C'est une plaquette immobilière : rien sur la station.

### 7. Rapport d'enquête T8 Sud (2024), `apport_zx9yuk8jqartz32u_…` : 0 fait
Recherche plein texte sur les 475 pages : profondeur, NGF, métro, souterrain, escaliers, trémies. Seule mention d'une
station : un accès au RER E Rosa Parks, étudié puis écarté, sans cote. Le document n'apporte rien.

## Doutes et choix
- **État de la L15 Sud** : tout ce qui touche la L15 et les travaux RATP ou SNCF qui l'accompagnent est noté
  « projet », avec une note. Le document la décrit comme un projet et je ne peux pas confirmer son ouverture.
- **Repères** : seules les cotes de Créteil-L'Échat (fig. 71) et de la L15 (p. 11) sont écrites NGF. Les niveaux du
  DOCP (48,00, 43,50, 41,50, 45,60, 54,00) et la cote de Châtillon (79.21) sont relevés sans repère.
- **Dénivelés sur figure** : ce sont des libellés écrits sur des coupes de projet. Ils donnent l'écart entre le quai
  existant et le quai L15 prévu ; ce ne sont pas des mesures.
- Les dénivelés « voirie/quai » des stations aériennes vont du sol vers le haut. Le sens est indiqué en note.
- Stations absentes du modèle : Noisy-Champs, Clamart, gares SNCF de l'Est et du Nord (surface). `station_id` est vide
  pour elles.
