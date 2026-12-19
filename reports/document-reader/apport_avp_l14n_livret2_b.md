# Lot apport_avp_l14n_livret2_b : AVP 2017 lignes 14 Nord, 16, 17 Sud, livret 2, pages 195 à 388

- Fichier : `data/raw/apport_utilisateur/170616_AVP_du_maitre_d'ouvrage_Lignes_14_Nord__16__17_Sud_-_Livret_2-195-388.pdf` (194 pages ; lu sur place, rien n'a été modifié).
- `source_id` : `apport_170616_avp_du_maitre_d_ouvrage_lignes_14_ud_livret_2_195_388` (présent dans le journal des apports).
- Document sous droits (mention de propriété de la Société du Grand Paris en dernière page) : je n'ai relevé que des faits, avec des citations courtes. `republiable: non` sur chaque fait.
- Sorties : `data/interim/document-reader/apport_avp_l14n_livret2_b.jsonl` (48 faits), `data/interim/document-reader/apport_avp_l14n_livret2_b_entites.yaml` (28 entités proposées), dossier de travail `data/interim/document-reader/apport_avp_l14n_livret2_b/` (textes, images, scripts `extraire_texte.py`, `render.py`, `plate.py`, `facts.py`).
- Page du livret = page du fichier + 194. Chaque fait donne la page du fichier, et la page du livret dans sa note.

## Table des matières réelle (pages du fichier ; pages du livret entre parenthèses)

| Pages | Contenu | Dans le modèle ? |
|---|---|---|
| 1-14 (195-208) | 4.1.7 Gare d'Aulnay (L16) : flux, circulations, intermodalité, travaux (fin de la section) | Non. La gare GPE n'a pas de correspondance (« Correspondance avec réseau : SO », p. 5). La gare RER B aulnay_sous_bois est distincte. Pas de faits |
| 15-49 (209-243) | 4.1.8 Gare du Blanc-Mesnil (L16) | Non, pas de correspondance lourde. Pas de faits |
| 50-102 (244-296) | 4.1.9 Gare Le Bourget RER (L16/L17) : site, architecture, niveaux (p. 59-61), flux et circulations verticales (p. 62-75), correspondance (p. 74-76), intermodalité, travaux et tassements (p. 84-102) | Correspondance avec le RER B (`le_bourget`) : faits sur les niveaux et la correspondance |
| 103-138 (297-332) | 4.1.10 Gare de La Courneuve « Six Routes » (L16/L17) | Non, pas de correspondance métro ou RER. Pas de faits |
| 139-192 (333-386) | 4.1.11 Gare de Saint-Denis Pleyel (L14, L15, L16, L17) : site et topographie (p. 139-144), architecture (p. 145-152), niveaux (p. 153-154), flux et circulations (p. 155-163), passerelle de correspondance avec le RER D (p. 163-172), intermodalité (p. 173-180), exploitation (p. 181-183), génie civil et travaux (p. 184-192) | Oui : `saint_denis_pleyel` (et `stade_de_france_saint_denis` pour la correspondance) |
| 193 (387) | Glossaire | — |
| 194 | Mention de propriété | — |

La seconde moitié du livret 2 ne contient **ni Pont Cardinet, ni Porte de Clichy, ni Saint-Ouen, ni Mairie de Saint-Ouen, ni Carrefour Pleyel**. Elle ne contient pas non plus de profil en long du tunnel : je n'ai trouvé aucune cote de rail, aucun point bas, aucune pente de voie ni aucune cote de puits.

## Pages lues

- **Texte (couche texte)** : les 194 pages, toutes extraites (`text/pNNN.txt`, `text/toc.tsv`). Pour les sections hors modèle (Aulnay, Blanc-Mesnil, Six Routes), j'ai seulement repéré les titres et cherché les mots-clés NGF, profondeur et correspondance.
- **Image à 200 dpi, lues en entier** : 64, 154, 156, 167, 188.
- **Image, vues en planche réduite seulement** (contrôle des figures, aucune lecture de cote) : 61, 65-72, 149, 153, 157, 164, 165, 166, 168, 183.
- **Mises en image à 200 dpi mais pas regardées** : 17, 59, 60, 73, 105. Leurs valeurs viennent de la couche texte.
- **Non lues en image** : toutes les autres pages, notamment les plans de flux de Saint-Denis Pleyel (157-162, 170-172), ceux du Bourget (65-73) et les phases de travaux (186-190, sauf 188).

## Faits principaux

Saint-Denis Pleyel (repère écrit : NGF) :
- RDC +37,50 ; N-1 +29,50 ; N-2 +22,50 ; N-3 salle d'échanges +15,50 ; N-4 quais +9,50 (p. 153-154). La « profondeur relative » des quais est de -28,00 m sous le terrain naturel (p. 155), ce qui concorde avec 37,50 - 9,50.
- Sous-quais N-5 imprimé à **+13,20**, alors que la même page le dit « 2,30 mètres sous les quais », soit +7,20. J'ai vérifié sur l'image : c'est une coquille probable. Le fait est gardé avec confiance 0,3 et sigma de 6 m.
- Boîte de cinq niveaux, puits de circulations verticales ; volées de 6 à 8 m de dénivelé ; 50 escaliers mécaniques, 15 escaliers fixes, 14 ascenseurs ; 8 ascenseurs N-3 / quais, avec rupture de charge à N-3.
- Quatre quais à N-4, du nord au sud : 1 (terminus L16/17), A, B (L14 vers Paris), 2 (terminus L14). Le quai 2 mesure 3,2 à 4,5 m de large pour 530 m² (figure 16, image seulement). L'extrémité ouest des quais de la L14 passe en souterrain sous la parcelle à l'ouest de la rue Pleyel.
- Correspondance avec le RER D par une passerelle d'environ 220 m (tablier de 218,60 m), au niveau +47,00 côté gare (niveau +2), +48,24 côté RER D (plateforme de raccordement), point haut 50,60 (lu sur le profil, image). La passerelle nord existante du RER D est à 45,24 (lu sur le profil, et cohérent avec « +3 m » dans le texte). Il faut environ 10 min des quais GPE aux quais du RER D.
- Terrain projeté : rue Poulbot à 37,50 NGF, carrefour du franchissement urbain à 42,00 NGF.

Le Bourget RER (gare GPE, en correspondance avec le RER B ; repère NGF) :
- RDC haut +46,79 ; RDC bas +44,66 ; salle d'échange N-1 +36,75 ; mezzanine N-2 +29,07 ; quais N-3 +21,23 ; accès de correspondance TLN / RER +44,20. Terrain existant environ 44,00 NGF.
- Dénivelés du schéma (p. 64) : 7,45 / 7,68 / 7,84 m. Les cotes de niveau donnent 7,91 / 7,68 / 7,84 m, soit un écart de 0,46 m sur la volée du hall.
- Existant (RER B) : gare à environ 200 m à l'est, trois quais, passage souterrain à l'est et passerelle à l'ouest. Longueur de quai déduite : 225 m (2 × 112,5 m).
- Correspondance en surface : la cour anglaise mène à la salle d'échange N-1. Comptez 4 min 35 s à 5 min jusqu'au quai RER direction Paris.

## Recoupement avec `reports/anchors.md`

- **saint_denis_pleyel, M14** : l'ancrage retenu donne le rail à 9,2 m NGF, à 27,9 m sous le sol (sources : sortiraparis, Wikipédia). L'AVP donne le **niveau des quais à +9,50 NGF, soit 28,00 m sous le terrain naturel** (p. 154-155), et le RDC à +37,50. Le rail se trouve normalement sous le quai d'environ la hauteur de quai, que le document ne donne pas : il serait donc vers +8,4 à +8,5 NGF (déduit, non écrit). L'ancrage de 9,2 m est donc **un peu haut** si on l'interprète comme le rail : il ressemble plutôt au niveau du quai. La profondeur, elle, concorde (28,0 m au quai contre 27,9 m au rail). Il faut arbitrer l'objet mesuré : à mes yeux, la valeur de 9,2 correspond probablement au quai.
- **Pont Cardinet, Porte de Clichy, Saint-Ouen, Mairie de Saint-Ouen** : absentes de ce lot, donc ni confirmées ni contredites.
- RER D (`stade_de_france_saint_denis`) et RER B (`le_bourget`) : aucun ancrage de profondeur à comparer. Les faits sur les passerelles sont aériens (cotes NGF au-dessus du sol).

## Doutes et choix

- Je n'ai appliqué aucune conversion de repère : toutes les cotes portent NGF écrit sur la page (pour 45,24 et 50,60, lus sur le profil, le repère vient du texte de la même page). La couche texte écrit souvent « N GF » : les citations reproduisent la couche texte, l'image porte « NGF ».
- La règle de mon rôle donne un `sigma` = résolution + 10 % de la valeur pour un état projeté. Pour des altitudes NGF, cela donne des sigmas de 1 à 5 m qui n'ont pas de sens physique. Je les ai gardés pour respecter la règle ; `sigma_reading` (0,005 m pour une cote au centimètre, 0,05 m sur une image floue) porte l'incertitude propre de la lecture.
- Les citations marquées `citation_couche: image` (p. 64, 156, 167) n'existent pas dans la couche texte : je les ai vérifiées à l'œil sur l'image à 200 dpi.
- `entites: []` partout : ENTITES.yaml ne contient que Châtelet-Les Halles. Chaque fait porte `station_id` et `proposed_entities`.
- La gare GPE Le Bourget RER n'est pas dans le modèle. Ses faits sont rattachés à `le_bourget` (RER B) au titre de la correspondance, ce que dit chaque note.
- État : `projected` partout, sauf les ouvrages existants décrits (terrain du Bourget, quais, passage souterrain et passerelle du RER B, passerelle nord du RER D), notés `existing`.
- Aucun texte du document ne s'adresse à l'agent. Aucune source nouvelle (pas de fichier dans `new_sources/`).

## Ce que je n'ai pas vérifié

- Les plans de niveaux des deux gares (dimensions de boîte, longueur des quais de Saint-Denis Pleyel) : ils n'ont pas d'échelle graphique repérée, donc je n'ai fait aucune mesure à l'image.
- Le tableau des niveaux de nappe du Bourget (IGN69, p. 53) et la coupe géologique (p. 52) : non relevés, ils sont hors des priorités du modèle.
- Les cotes de site d'Aulnay (p. 17 : 48,80 NGF) et de Six Routes (p. 105 : 36-38 NGF, terrain naturel 37,0 NGF) : vues dans le texte, non relevées, ces gares sont hors modèle.
