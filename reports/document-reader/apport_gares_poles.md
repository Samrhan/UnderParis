# Lecteur de documents : lot apport_gares_poles (apports de l'utilisateur)

Lot de cinq documents (six fichiers) déposés par l'utilisateur dans `data/raw/apport_utilisateur/` (lecture seule,
D-020, D-022). Aucun téléchargement, aucune requête réseau. Consigne suivie : `data/interim/document_campaign/consigne_apports.md`.

## Sorties

- Faits : `data/interim/document-reader/apport_gares_poles.jsonl`. 65 faits : Gare de Lyon 14, Bipôle 19 + 1 (page
  éditeur), Haussmann-Saint-Lazare 18, Saint-Michel 4, Auber 9. Preuves : 49 `text`, 6 `elevation_on_plan`,
  10 `observation_image` (sans valeur).
- Entités proposées : `data/interim/document-reader/apport_gares_poles_entites.yaml`. 13 nouvelles, 9 reprises d'autres
  lots (eole_coupes, rer_a_gare_de_lyon_val_de_fontenay, histolab_rer_a_coupes). `ENTITIES.yaml` ne couvre que
  Châtelet-Les Halles : dans tous les faits, `entities` est vide et `proposed_entities` est renseigné.
- Images à 200 dpi : `data/interim/document-reader/apport_gares_poles/pages/<doc>_pNNN.png`, plus 5 agrandissements
  de figures (`bip_p002_zoom_*`, `hsl_p007_zoom_*`). Couches texte : `<doc>_texte.txt`. Scripts : `render.py`,
  `zoom.py`, `facts.py` (il produit le .jsonl), `verify.py`.
- Champs ajoutés au schéma, comme dans les lots voisins : `file`, `proposed_entities`, `station_id`, `line`,
  `measured_object`, `reference`, `quote_in_layer_text`, `republishable` (toujours « non » : licence inconnue ou
  CC BY-NC-ND).
- Sigma : règle de la section 7 (+10 % de la valeur pour un état projeté). Le résultat est très large pour les altitudes
  NGF projetées (43,8 m donnerait 4,4 m), comme dans eole_coupes ; la note du fait le signale. Pour les comptes
  (nombre d'escaliers), sigma reste à la résolution.

## Contrôles faits

- Les 65 lignes se lisent comme du JSON (script `verify.py`).
- Toutes les citations font 12 mots au plus.
- 56 citations sont retrouvées mot pour mot dans la couche texte de la page indiquée. La comparaison ignore la casse,
  les espaces, les apostrophes typographiques et les coupures de fin de ligne (trait d'union conditionnel U+00AD, trait
  d'union suivi d'un saut de ligne). Les 9 autres sont des chiffres ou des étiquettes lus sur des figures en image
  (`citation_dans_couche_texte: false`) : je les ai relus à l'œil sur l'agrandissement, sans contrôle automatique.
- Aucun chemin absolu dans les fichiers écrits (recherche des préfixes de répertoire personnel et de dossier temporaire de la machine).
- Pas de `source_id` manquant : les six fichiers figurent dans `apport_utilisateur_journal.yaml`.
- Aucun texte des documents ne s'adresse à l'agent.

## Pages lues en image et pages lues seulement en texte

- Gare de Lyon (24 p.) : lues en image p. 6, 9, 13 et 23. Les p. 13 et 23 n'ont pas de couche texte : ce sont des
  croquis, des photos et une vue aérienne, sans fait. Les autres pages sont lues seulement en texte.
- Bipôle, PDF (8 p.) : lues en image p. 2 (avec agrandissements de la figure 2) et p. 4. Les autres pages sont lues
  seulement en texte (figures 3, 5 à 13 non ouvertes). Page HTML : texte seulement.
- Haussmann-Saint-Lazare (8 p.) : lues en image p. 3 et p. 7 (avec agrandissements de la figure 8). Les autres pages
  sont lues seulement en texte (figures 1, 4, 5, 6, 10 non ouvertes).
- Saint-Michel (4 p.) : texte seulement. C'est un communiqué sans figure, d'après sa couche texte.
- Auber - Opéra (6 p.) : lues en image p. 2 et 3. Les p. 1, 4, 5 et 6 sont lues seulement en texte.

## 1. Gare de Lyon côté Seine (apport_sncfgc_gdl_concertation_2023, 2023)

Document grand public. **Aucune cote, aucune profondeur, aucune dimension de couloir.**

- **Niveaux** (p. 6) : allée de Bercy sur la dalle ; niveau rue de Bercy (hall 3, galerie Diderot vers le hall 1) ;
  salle d'échange RATP au sous-sol, qui dessert la M14, le RER A et le RER D. L'axonométrie, sans échelle, ajoute
  « Métro, RER » au-dessous. Ces noms rejoignent les niveaux N38, N33 et N26 d'un autre lot. Ce rapprochement est le
  mien : le document ne donne pas de numéros.
- **Liaisons projetées** (2025-2028, p. 8, 9 et 12) : deux nouvelles circulations verticales entre la salle d'échange
  RATP et le niveau rue. La première est un escalier fixe côté galerie Diderot, la seconde des escalators montants près
  de « l'accès gare ». S'y ajoute un escalier fixe vers l'allée de Bercy. Côté RATP (p. 6) : trois séries d'escaliers
  ajoutées aux quais de la M14 et l'ascenseur remplacé par deux appareils.
- 8 200 m² repris sous la dalle ; façade de 400 m le long de la rue de Bercy.
- Recoupement avec `reports/hub_interiors.md` (RER A - M1, trottoir roulant de 75 m) : rien dans ce document.
  La M1 n'est pas citée parmi les lignes desservies par la salle d'échanges.

## 2. Bipôle Gare de l'Est - Gare du Nord (apport_10_1201_9781042001064_422_chapterpdf ; page apport_tf_bipole_gde_gdn_2025)

C'est le document le plus riche du lot. Licence CC BY-NC-ND écrite p. 1 ; registre « non republiable » gardé.

- **Passage souterrain projeté** (mise en service prévue en 2027, travaux en cours fin 2025). Il relie le niveau N-2
  de Magenta au rez-de-quai du bâtiment du 50 rue d'Alsace, à la gare de l'Est.
  - Longueur environ 45 m (p. 1, 2, 3), pente de 3,95 % qui descend vers Magenta.
  - Section : largeur intérieure 5,7 m et hauteur en clé 3,3 m (p. 1) ; gabarit accessible 4,98 m × 2,20 m (p. 3).
  - Couverture de 5 à 7 m sous la chaussée (p. 1), « approximately 6 m » et « < 6 m » (p. 3).
- **Cotes NGF écrites dans le texte** (p. 1) : N-2 de Magenta +43,83 NGF ; 50 rue d'Alsace +45,62 NGF.
  Contrôle : (45,62 - 43,83) / 45 = 3,98 %, cohérent avec la pente.
- **Cotes lues sur la figure 2** (raster flou) : HALL ALSACE RDQ 45,75 NGF ; fondation 41,65 NGF ; galeries haute et
  basse du puits Saint-Vincent 37,32 et 28,62 NGF ; fond du puits 22,13 NGF. L'échelle verticale écrite (45 à 60) place
  le sol de la rue La Fayette vers 54,8-55,0 NGF. Cette lecture n'est pas reprise comme valeur : elle reste dans une
  note.
- Le passage ne relie que Magenta au 50 rue d'Alsace. La figure 1 marque la suite vers la Gare du Nord comme des
  « Surface-level connections ».
- **Recoupements, valeur contre valeur** :
  - N-2 de Magenta : **confirme** eole_coupes_046 (43,83). Ici la valeur est écrite dans le texte ; le lot JNGG l'avait
    lue sur une figure.
  - Extrémité Alsace : 45,62 (texte p. 1) contre 45,75 (RDQ, figure 2 ici et dans JNGG) et 45,66 (fond brut, JNGG).
    Fourchette 45,62-45,75 ; les objets diffèrent peut-être (plancher fini ou dalle brute).
  - Longueur : 45 m (ce document) contre 50 m (JNGG, eole_coupes). **Désaccord** : garder les deux (médiane 47,5 m,
    écart 5 m).
  - Pente : 3,95 % contre 3,9 % (JNGG). Accord.
  - Puits Saint-Vincent : **confirme** eole_coupes_049 à 051.
  - `reports/hub_interiors.md` ne contient aucun passage Magenta - gare de l'Est : c'est une liaison projetée
    nouvelle. Rien ici sur La Chapelle - Gare du Nord (140 à 170 m retenus) ni sur M2 - RER B/D (155 m).
- Désaccord interne de section : 5,7 × 3,3 m contre 4,98 × 2,20 m. Mon choix : la première paire est l'intrados de
  l'ouvrage, la seconde le gabarit libre. C'est une interprétation, non écrite dans le document.

## 3. Haussmann-Saint-Lazare, entonnement ouest d'Eole (apport_10_1201_9781003559047_313_chapterpdf)

- **Gare HSL** : quatre voies, deux quais centraux (p. 1). Vers l'ouest, trois tunnels : un central à deux voies et deux
  latéraux à une voie.
- **Entonnement** : 173 m (p. 2) ou 180 m (résumé), désaccord interne de 7 m. Chambres de 6,8 à 20 m de large et de
  7,7 à 13,5 m de haut à l'excavation.
- **Profondeur** : « about 20 m below the natural ground level » (p. 2). L'objet n'est pas précisé (ni rail, ni voûte).
  Je l'ai noté avec un sigma de 5 m et ne l'ai pas présenté comme une cote de rail.
- **Écarts verticaux avec les lignes voisines** (p. 2) : M3 environ 12 m au-dessus, croisement à 45° environ ; M13
  presque parallèle, 8,3 m (est) à 4,5 m (ouest) au-dessus ; M14 croisée à angle droit, en contact immédiat
  au-dessus de la chambre sous ligne 14.
- **Nappe** : 20 à 22 m NGF à l'état naturel, rabattue à -2 m NGF pendant les travaux. Le fond de fouille des chambres
  est est donc au-dessus de -2 m NGF.
- **Figure 8** (image de 712 × 302 px) : ZTN +32,27 NGF lu à confiance 0,35. Les cotes de rail de la L13 et de la L14
  sont présentes mais **illisibles** : non reprises. Les articles AFTES 2017 et 2023 cités en références les donneraient.
- **Recoupements** :
  - Ancrage retenu HSL RER E : rail à 1,1 m NGF, 31,9 m sous le sol (Wikipédia). Les « 20 m » portent sur
    l'entonnement, à l'ouest, et sur un objet non précisé : ni confirmation ni contradiction établie. Le rabattement à
    -2 NGF est cohérent avec un rail vers +1 NGF.
  - Saint-Lazare M14 dans le modèle : 6,4 m NGF (sigma 6,9). Le document dit seulement que la M14 est au contact
    au-dessus de l'ouvrage du RER E, à l'ouest de la gare. C'est une contrainte d'ordre utilisable, sans cote.

## 4. Saint-Michel Notre-Dame (apport_garesetconnexions_cp_saint_michel_2022, 2022)

Communiqué sans valeur géométrique. Projet de la partie SNCF (RER C) : un ascenseur et deux escaliers mécaniques, mise
en service annoncée début 2023 ; 27 baies vitrées dont 6 ouvertes en partie haute ; baies anti-crues ; passerelles
vitrées. Emplacement et niveaux desservis non dits. État de 2026 non vérifié. Gare desservie par les RER B et C, les
M4 et M10 ; interconnexion avec le RER B en 1989.

## 5. Auber - Opéra (apport_transilien_fermeture_couloir_auber_opera_2019, 2019)

- **Quais du RER A** « à plus de 30 mètres sous la voirie » (p. 3) : **confirme** l'ancrage retenu (rail 2,4 m NGF,
  31,8 m sous le sol, donc quai vers 30,8 m).
- **Couloir Auber - Opéra (M7, M8)** fermé d'avril 2019 à avril 2021 pour rénovation. C'est un couloir existant ; sa
  réouverture n'est pas écrite dans ce document. La ligne 3 se rejoint par Havre-Caumartin.
- Correspondances restées ouvertes : Havre-Caumartin (M3, M9) et Haussmann-Saint-Lazare (RER E).
- 14 accès aux quais avec escaliers mécaniques ; salle d'échanges sous voûte ; accès rue Auber et rue des Mathurins.
- Les numéros de ligne sont des pictogrammes, codés « #@H », « #@J », etc. dans la couche texte. Je les ai identifiés
  sur l'image et par les terminus (M7 La Courneuve / Mairie d'Ivry, M8 Balard / Créteil, M3 Pont de Levallois /
  Gallieni, M9 Pont de Sèvres / Mairie de Montreuil).
- Recoupement avec `reports/hub_interiors.md` (RER A - M7/M8, trottoirs roulants de 77 m) : une photo p. 3 montre un
  long couloir rouge à trottoir roulant. Rouge est la couleur des couloirs de correspondance (p. 5). Sans légende, la
  photo n'est pas attribuée : noté `observation_image`, sans valeur. La longueur de 77 m n'est ni confirmée ni
  contredite.

## Doutes, choix, ce que je n'ai pas vérifié

- Les chiffres lus sur les figures en image (Bipôle figure 2, HSL figure 8) viennent de rasters basse définition.
  Confiance 0,35 à 0,6 ; aucune n'est une mesure à la règle (pas de `measured_image`).
- Les noms de la Gare de Lyon (allée, niveau rue, salle d'échange) sont rapprochés des N38, N33 et N26 du lot voisin par
  le seul sens des mots.
- Non vérifié : l'état actuel (2026) des travaux à Gare de Lyon et à Saint-Michel, la réouverture du couloir Auber -
  Opéra, et les figures non ouvertes listées plus haut (Bipôle figure 3 et suivantes ; HSL figures 1, 4, 5, 6 et 10).
- Rien n'a été écrit dans `data/canonical/`, `ENTITIES.yaml`, `SOURCES.yaml`, ni dans le dépôt d'apports.
