# Lot m1_val_de_fontenay : prolongement M1 Château de Vincennes - Val de Fontenay (Opus, D-031)

Sortie : `data/interim/document-reader/apports_opus/m1_val_de_fontenay.jsonl`, **22 faits** (14 existant, 8 projet).
Toutes les citations « texte » (13) sont retrouvées telles quelles dans le texte extrait de la page (contrôle pymupdf).
Les 9 valeurs « image » sont lues sur des figures : elles doivent passer par le Vérificateur.
Images de pages : dans le dossier temporaire de la session seulement, aucune dans le dépôt.

## Ce qui sert le plus
- **Arrière-gare de Château de Vincennes (existante, M1)** : 2 m entre la voûte des tunnels et la surface
  (annexe I p. 93 ; la concertation 2026 p. 46 dit « de 1 à 2 m sous le niveau du sol »). La profondeur est donnée
  à 8 m (pièce E p. 17, probablement le rail) et à 5 m (rapport de commission p. 181, objet non précis). J'ai gardé
  les trois valeurs : elles décrivent sans doute des objets différents.
  Disposition : un tronc à 3 voies, puis au nord un cul-de-sac à 3 voies et au sud un tunnel qui passe de 3 à 2 puis
  1 voie jusqu'à l'AMT de Fontenay, où il sort en surface. Le tunnel d'accès à l'AMT croise au-dessus de l'axe du
  tunnel nord : le raccordement projeté passe dessous, ce qui oblige à abaisser le radier nord existant sur 230 m.
- **Gare de Val de Fontenay (existante, RER A et RER E)**, schéma de principe 2019 p. 76, fig. 65 : quais RER E à
  **64,4 m**, quai 1 du RER A à **environ 57,9 m**, soit Dh 6,5 m. Le BV Ouest est à 63,6 m (Dh 5,7 m jusqu'au quai A1).
  La figure n'écrit pas « NGF » ; la figure 64 de la même page écrit « 23.60 ngf » pour le quai M1 que la fig. 65 met
  à 23,60 m, donc NGF très probable. Les quais du RER E sont aériens, au-dessus du RER A. Le souterrain nord-sud
  actuel sous le RER A sera remplacé puis fermé.
- **Stations projetées** (profondeur seulement) : Val de Fontenay M1, 31,1 m (pièce E p. 49, profil RATP : rail
  Z = 22.500, sol 53.61) ; quais à 23.60 NGF ; quais M15 environ 13 m au-dessus. Les Rigollots environ 26 m et Grands
  Pêchers environ 28 m (concertation 2026 ; la version 2019-2021 disait 27 et 29 m). Ouvrage d'entonnement : 26 m.
- **Aucune cote de rail existant au raccordement** dans ces documents. Le profil géologique du rapport (p. 72) n'a
  qu'une échelle d'altitudes, sans cote écrite sur la voie : je n'y ai pris aucune mesure (D-015), seulement deux PK
  flous (« Fin CDV » 0+414.178, « Tunnel AMT » 0+528.528, confiance 0,5 à 0,55).

## Par document
| Document | Pages lues (texte ciblé ; images) | Faits | Apport |
|---|---|---|---|
| Concertation 2026 (131 p.) | 45-56, 63-68 ; aucune image utile | 7 | disposition de l'arrière-gare CDV, souterrain RER A, profondeurs Rigollots et Grands Pêchers |
| Pièce I annexes t.1 (196 p.) | mots-clés, p. 93 | 1 | couverture de 2 m au-dessus de la voûte du terminus ; le reste est un bilan de concertation (avis, rien de coté) |
| Schéma de principe 2019 (143 p.) | 23, 56-58, 75-77, 85, 93 ; images 57, 58, 75, 76, 93 | 9 | **altimétrie de la gare de Val de Fontenay** (fig. 65), quai M1 23.60 NGF |
| Pièce E chap. 3 (72 p.) | 17-18, 49-50 ; images 17, 49 | 3 | arrière-gare CDV à 8 m, profil RATP de VDF ; sinon, doublon du schéma de principe |
| Rapport de commission 2022 (215 p.) | 60-61, 72, 176-192 ; image 72 | 3 | 5 m (arrière-gare), PK du profil géologique ; le reste, ce sont des avis du public (non retenus) |

## Doublons et choix
- Pièce E et schéma de principe ont en grande partie le même texte. Pour chaque fait, je n'ai gardé qu'une source,
  la plus précise : par exemple la pièce E p. 49 pour 31,1 m, contre « environ 30 m » ailleurs.
- Pour les stations projetées, j'ai gardé les valeurs de 2026 (dernier état) et mis celles de 2019-2021 en note.
- Les avis et contre-projets du public (tunnel à 35 ou 40 m, etc.) n'ont pas été relevés.
- Identifiants : `chateau_de_vincennes` ; `val_de_fontenay_rer_a` pour le RER A comme pour le RER E (le modèle a
  aussi un nœud `val_de_fontenay` pour le RER E seul : doublon à régler) ; aucun identifiant pour les stations M1 projetées.
- Aucune source inaccessible.
