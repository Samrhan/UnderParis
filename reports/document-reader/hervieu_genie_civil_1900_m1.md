# Lecteur de documents, lot « hervieu_genie_civil_1900_m1 »

Date : 2026-12-13. Documents : Bienvenüe et Hervieu 1903, t. I (`archiveorg_lechemindefermt01biengoog`, page PDF = page
imprimée + 19) et A. Dumas, « Le Métropolitain de Paris », *Le Génie civil* t. XXXVII, 1900 (`archiveorg_le-genie-civil-vol-37`).

Livrables :
- faits : `data/interim/document-reader/hervieu_genie_civil_1900_m1.jsonl` (85 faits) ;
- entités proposées : `data/interim/document-reader/hervieu_genie_civil_1900_m1_entites.yaml` (16) ;
- cache : `data/interim/new_sources/lecteur_hervieu_genie_civil_1900_m1.yaml` (aucune source nouvelle, 4 images de page ajoutées).

## Ce qui a été fait

- Hervieu : pages imprimées 32-51, 104, 173-174, 204 rendues à 200 dpi, tableau n° 2 (p. 33-34) à 300 dpi, planches IV, V, VI
  et XIX à 400 dpi (définition native du scan : environ 430 dpi). La couche texte du PDF est vide. Le texte vient du djvu.txt,
  puis chaque citation retenue a été relue sur l'image.
- Génie civil : seules les pages 203-204 étaient en cache (n275, n276). Les pages 205-208 (vues n277-n280) ont été téléchargées
  avec `pipeline.adapters.download` (robots.txt respecté, une requête à la fois, SHA-256 dans `data/raw/`). Le tableau
  de la p. 206 et la fig. 21 (p. 207) ont été lus sur l'image à pleine définition.
- Aucune image de page dans le dépôt : les rendus sont dans le dossier temporaire de la session.
- Pas refait : les 52 faits de `campagne_m1` tirés de ces deux documents, `relecture_hervieu` et `etoile_interieur_faits`
  (les accès d'Étoile et l'écart de 16 m), ni les faits `campagne_m2` (p. 173-183 et 203) et `m01_m04` (p. 36, 91, 166) qui
  étaient déjà relevés.

| type | nombre |
|---|---|
| espace (dont 36 types de station : 25 Hervieu, 11 Génie civil) | 41 |
| dimension | 24 |
| accès | 12 |
| niveau | 5 |
| liaison | 2 |
| profondeur | 1 |

## Corrections et confirmations sur l'image

- Les 14 types de station de `campagne_m1_001` à `_014` (lus par OCR) sont confirmés. Le tableau du Génie civil porte un
  tiret de répétition aux lignes Nation, Reuilly, Palais-Royal, Tuileries, Concorde, Champs-Élysées, Alma, Étoile, Obligado
  et Porte Maillot, ainsi qu'aux stations des embranchements après la première. Le tableau n° 2 de Hervieu écrit le type en
  toutes lettres sur chaque ligne, et les deux tableaux concordent ligne par ligne.
- Erreurs d'OCR corrigées : montée de la voûte 3,50 m (OCR Hervieu « 3,30 ») ; largeur des stations à plancher 13,50 m
  (« 13,30 ») ; largeur de la Gare de Lyon 23,90 m (« 2't,90 ») ; accès de Boissière au n° 57 (« 37 ») ; « stalion »
  dans `campagne_m1_015`.

## 1. Stations par type (1900)

Les sources sont Hervieu, tableau n° 2, p. 33-34, et Génie civil, tableau p. 206. Les deux concordent : 25 stations,
1 à ciel ouvert, 7 à plancher métallique et 17 voûtées (Étoile compte pour trois).

- **Plancher métallique (7)** : Gare de Lyon, Hôtel de Ville, Louvre (Louvre - Rivoli), Palais-Royal, Tuileries,
  Concorde, Champs-Élysées (Champs-Élysées - Clemenceau).
- **Voûtée (17)** :
  - ligne 1 : Porte de Vincennes (raquette), Nation, Reuilly (Reuilly - Diderot), Saint-Paul, **Châtelet**, Rue Marbeuf
    (Franklin D. Roosevelt), Avenue de l'Alma (George V), Étoile, Rue d'Obligado (Argentine), Porte Maillot (raquette) ;
  - embranchement Dauphine (ligne 2) : Étoile (station inférieure), Victor-Hugo, Porte Dauphine (raquette) ;
  - embranchement Trocadéro (ligne 6) : Étoile (un seul quai), Kléber, Boissière, Trocadéro.
- **À ciel ouvert (1)** : Bastille, au-dessus du canal Saint-Martin.

À noter : Châtelet est **voûtée** dans les deux tableaux, alors que les stations voisines à l'ouest sont à plancher.
Hervieu, p. 32, explique la règle : la voûte partout où la nappe permet de poser le rail assez bas (aux extrémités),
le plancher au centre « par défaut de hauteur ».

## 2. Cotes écrites des coupes types

Seules les cotes écrites dans le texte sont retenues. Les planches de Hervieu ne sont lisibles qu'en partie : voir § 5.

| grandeur | voûtée | plancher métallique | source |
|---|---|---|---|
| largeur intérieure | 14,14 m aux naissances, à 1,50 m au-dessus du rail | 13,50 m entre piédroits | H p. 36-37 ; GC p. 206 |
| hauteur | 5,70 m du radier à la clé, sur l'axe ; montée de la voûte 3,50 m | rail à 4,70 m sous les poutres | H p. 36 ; GC p. 206 |
| point bas du radier | 0,70 m sous le rail | 0,70 m sous le rail | H p. 36-37 ; GC p. 206 |
| épaisseurs | clé 0,70 m ; radier 0,50 m ; 2 m aux naissances | poutres de 1,02 m ; radier 0,50 m ; piédroits 1,50 m sur 3,50 m, puis 1,15 m au sommet | H ; GC |
| quais | 4 m × 75 m ; hauteur sur le rail 0,85 m (H) ou 0,95 m (GC) | idem | déjà relevés (m1_016-021, m01_m04_f019) |

**Épaisseur de chaussée et de remblai au-dessus des poutres ou de la voûte : aucune valeur écrite dans les pages lues.**

## 3. Profondeur du rail sous la chaussée par type

- **Plancher métallique.**
  - Écrit : le rail est à 4,70 m sous les poutres, qui ont 1,02 m de hauteur.
  - Déduit (addition) : le dessus des poutres est à environ 5,72 m au-dessus du rail, si « sous poutres » désigne leur face
    inférieure, ce que le document ne précise pas.
  - Conséquence : la profondeur du rail vaut 5,72 m plus la chaussée et les voûtelettes, dont l'épaisseur n'est pas écrite.
  - Repère écrit pour la ligne 2 (Hervieu, p. 166, déjà chez le Chasseur, m01_m04_f020-021) : la tranchée couverte à
    plancher est employée pour un rail entre 4,80 m et 6,15 m sous le sol ; au-delà de 6,15 m, le souterrain voûté.
  - Seule valeur propre à une station : la Gare de Lyon, avec 6,55 m (voir § 4).
- **Voûtée.**
  - Écrit : le radier est à 0,70 m sous le rail, la hauteur intérieure est de 5,70 m et la clé a 0,70 m d'épaisseur.
  - Déduit : l'intrados de la clé est à 5,00 m au-dessus du rail et l'extrados à 5,70 m.
  - Conséquence : la profondeur du rail vaut au moins 5,70 m plus la couverture, non écrite. Avec le seuil de 6,15 m de
    Hervieu (écrit pour le souterrain courant, dont l'extrados est plus bas d'environ 0,6 m), on obtient une borne basse
    d'environ 6,2 à 6,8 m. C'est un raisonnement, pas une valeur citée.
  - Seule cote propre parmi les voûtées : l'Étoile, avec 16 m (déjà relevée).
- **À ciel ouvert (Bastille).** Les voies franchissent le canal en viaduc, au-dessus de l'eau. Aucune profondeur n'est en
  jeu, et aucune cote du rail n'est écrite dans les pages lues.

## 4. Stations à cote propre écrite (candidates à un point d'appui)

- **Gare de Lyon (nouveau).** Hervieu, fig. 8, p. 40 (page sans folio, PDF 59), lue à 400 dpi, donne « Rails 28.25 » et
  « (34.80) » au-dessus de la chaussée du boulevard Diderot, sur la même coupe AB.
  - La fig. 21 du Génie civil (p. 207) porte « Rails 28.2? » (dernier chiffre masqué) et pas la cote de chaussée.
  - Profondeur calculée à partir de ces deux cotes écrites : 34,80 - 28,25 = **6,55 m** (fait `depth`, preuve
    `elevation_on_plan`, méthode étiquetée « différence de cotes écrites »).
  - Doutes : le sens des parenthèses n'est pas dit (cote du sol supposée), et le repère altimétrique non plus (même époque
    que les cotes du rail des comptes rendus : 25,40 rue Crozatier, 23,96 avenue Ledru-Rollin, cohérentes).
  - À noter : la station a été reprise ensuite (voies et quais modifiés dès 1903). L'infrastructure de 1900 « subsiste
    intégralement » selon Hervieu, p. 39.
- **Déjà relevées ailleurs, non refaites** : Châtelet (rail 28,65, `rel_h_004`) ; Concorde (rail 27,38, `rel_h_006`) ;
  Étoile (16 m entre la chaussée et le rail de la station inférieure, `etoile_int_f036`).
- **Repères relatifs seulement** (rails du Métropolitain par rapport à ceux de la Ceinture, sens non dit) : Porte Maillot
  0,79 m (**nouveau**, GC p. 203, redit p. 208) ; Porte Dauphine 2,03 m (`m2_105`) ; Porte de Vincennes 12,50 m (`campagne_m1_029`).
- Aucune autre cote de rail, de quai ou de chaussée n'est écrite pour une station dans les pages demandées. Sur le profil
  en long (pl. IV), les cotes sont illisibles (D-015) : on ne lit que les chaînages et les noms. Aucune mesure n'a été faite
  sur ce profil.

## 5. Accès et salles de 1900

- Ajoutés (texte relu sur l'image) :
  - Gare de Lyon : accès unique au bout du trottoir-plateau ;
  - Châtelet : refuge rue des Lavandières-Sainte-Opportune ;
  - Porte Maillot : entrée côté XVIe, sortie côté XVIIe, chaque accès au-dessus d'une branche de la raquette ;
  - Victor-Hugo : accès unique ;
  - Porte Dauphine : un accès par demi-station, sur les pelouses ;
  - Kléber (n° 17) et Boissière (n° 57) : accès unique, côté impair de l'avenue Kléber ;
  - Trocadéro : deux accès autour du bassin ;
  - Porte de Vincennes : départ au nord, arrivée au sud (complète m1_035) ;
  - Champs-Élysées : seconde entrée pour l'Exposition de 1900.
- Couloir de la Rue Marbeuf : un couloir sous l'avenue des Champs-Élysées, reliant les deux accès, avait été demandé.
  Il n'a « reçu aucune suite » : état `projected`.
- Communication projetée avec la Ceinture à Porte Maillot et Porte Dauphine (une quinzaine de mètres en plan) : non réalisée.
- Disposition commune, déjà relevée (m1_025-026 et m1_034) : un escalier de 3 à 3,50 m mène à la salle souterraine des
  billets, puis un escalier de 2,65 à 3 m et une passerelle mènent aux quais. Ajouté : les escaliers débouchent sur les
  quais dans les murs pignons. De l'Hôtel de Ville à l'Alma, il n'y a pas d'édicule (escalier béant, garde-corps).

## Doutes, choix et limites

- **Planches de Hervieu** : les planches pliées n'ont été numérisées que sur un volet.
  - Pl. V (PDF 288) : on voit le souterrain à une voie (fig. 5) et des fragments des fig. 1, 8 et 12, sans cote de station
    lisible. Les coupes types des stations (fig. 8 et 10) sont coupées par le pli.
  - Pl. VI (PDF 290) : on voit l'accès type, coupe EF, avec la passerelle. Les cotes sont illisibles ou coupées.
  - Pl. XIX (PDF 316) : on voit l'évacuation des eaux du viaduc de la ligne 2 (puisards, chaînages). La fig. 1 (boucle de
    Nation), citée p. 204, n'est pas visible.
  - Ces trois planches ne donnent aucun fait.
- **Planche XIX du Génie civil** (coupes types cotées, fig. 1 à 12) : hors des pages 205-208 et non téléchargée. Elle
  contient probablement les cotes de chaussée et de couverture qui manquent ici. C'est la piste suivante : vue d'archive.org
  à repérer dans le volume (planches en fin de fascicule).
- Hauteur du quai au tablier à la Gare de Lyon : 4,12 (Hervieu) contre 4,18 (Génie civil). Les deux valeurs sont gardées,
  avec une médiane de 4,15 m et un sigma de 0,03 m ; l'objet est lu sur le dessin (confiance 0,55).
- « (34.80) » est interprété comme la cote de la chaussée (confiance 0,65). Le document ne le dit pas.
- Identifiants : Châtelet et Étoile sont absents de `state.json` (pôles pilotes). Les identifiants des lots voisins sont
  repris : `chatelet` et `charles_de_gaulle_etoile`.
- Licence : domaine public probable pour les deux documents. Le Génie civil reste traité comme « licence inconnue » au
  registre. Seules des valeurs sont reprises (D-016), aucun dessin.
