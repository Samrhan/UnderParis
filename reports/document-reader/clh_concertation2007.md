# Lecteur de documents : lot clh_concertation2007

Document : `data/raw/docs_clh/Les_Halles_Panneaux_concertation.pdf` (5 panneaux A3 de la concertation préalable
"Réaménagement du pôle RER Châtelet-Les Halles", STIF, créés le 13/02/2007 ; SHA-256 `908e9272...575051`).
`source_id` des faits : `clh_concertation2007` (consigne de mission). Le registre `data/interim/sources/registry.yaml`
connaît la même source sous l'id `clh_aut` : à rapprocher lors de l'ingestion. Licence non précisée, donc non republiable.

## Ce qui a été fait

- Couche texte extraite des 5 pages (12 798 caractères), puis rendu de chaque page à 200 dpi, en 6 tuiles par page,
  et recadrages des 13 figures. Les images incrustées sont à 150 dpi : un rendu plus fin n'apporte rien, et les petits
  libellés des coupes de la page 3 restent illisibles.
- Images et scripts hors dépôt : `<dossier temporaire de session>/clh_concertation2007/pages/` et
  `<dossier temporaire de session>/scripts_clh2007/` (`facts.py` régénère le JSONL et contrôle le schéma).
- Sorties : `data/interim/document-reader/clh_concertation2007.jsonl` (107 faits),
  `data/interim/document-reader/clh_concertation2007_entites.yaml` (15 entités et 8 lots d'alias proposés).

## Volumes

| | Nombre |
|---|---|
| Faits | 107 (page 1 : 25, page 2 : 42, page 3 : 21, page 4 : 19, page 5 : 0) |
| État | existant 80, projeté 27 |
| Type | liaison 38, accès 27, espace 24, niveau 11, dimension 7 |
| Preuve | texte 41, observation_image 36, légende 24, mesure_image 6, cote_sur_plan 0 |
| Avec valeur chiffrée | 35 (aucune sur un fait observation_image) |
| Sans entité du socle | 1 (reconfiguration des parkings, p3_2) |

Contrôles automatiques passés : identifiants uniques, entités toutes présentes dans `ENTITIES.yaml`, citations de 12 mots
au plus, citations "texte" retrouvées mot pour mot dans la couche texte (espaces et ligatures normalisés), sigma au moins
égal à la résolution. Les citations "légende" lues sur les figures pixellisées n'ont pas de contrôle automatique.

## Ce que le document apporte à la maquette

- Empilement : Forum aux niveaux -1 à -3, Place Carrée et place basse au -3, salle d'échanges au -4, quais RER au -5,
  station Les Halles (M4) dessinée au -2. Sous la place Marguerite de Navarre : planchers -1, -2, -3bis, -3, -4.
- Accès en 2007 : aucun accès direct depuis la rue sauf l'ascenseur de la rue de la Ferronnerie ; entrée dans le pôle au
  niveau -3 par la Porte Lescot et la Place Carrée ; sept portes du Forum ne desservent que les niveaux -1 à -3.
- Liaisons : quatre ascenseurs salle vers quais ; couloir de plain-pied au -4 entre la salle et les stations Châtelet ;
  deux ouvrages à tapis roulants.
- Projet : nouvel accès place Marguerite de Navarre (à la place de la rampe des parkings Novotel et Berger), desservant
  le -3 (Châtelet M4, Forum en option) et le -4 (salle d'échanges, Châtelet M14) ; à l'étude : Berger et Rambuteau
  prolongés jusqu'au -4, Lescot réaménagé du -1 au -4.
- Flux : 750 000 voyageurs/jour dans le pôle, 515 000 dans la gare RER dont 423 000 par la salle, avec leur répartition
  en six parts (16, 7, 5, 26, 19, 27 %).

Le document ne donne aucune profondeur, aucune hauteur, aucune cote : zéro fait de type "profondeur".

## Mesures sur image

Une seule figure porte une échelle graphique : le plan d'ensemble de la page 1 (0-50-100-200). Six mesures en sont
tirées, toutes `measured_image`, sigma = résolution + 15 % :

| Fait | Objet | Valeur | Sigma |
|---|---|---|---|
| p1_15 | Longueur de l'emprise dessinée de la salle d'échanges | 185 m | 32,75 m |
| p1_17 | Longueur de la bande "tapis roulants" nord | 80 m | 14,5 m |
| p1_18 | Largeur de cette bande | 8 m | 2,2 m |
| p1_19 | Second tronçon de la bande, vers la ligne 1 | 20 m | 5,5 m |
| p1_21 | Couloir à tapis roulants sud, entre axes des lignes 1 et 11 | 90 m | 16 m |
| p1_22 | Même couloir, longueur totale dessinée | 120 m | 20,5 m |

Les coupes des pages 2 et 3, les plans de la place et le plan de la salle (page 4) n'ont pas d'échelle : rien n'y a été mesuré.

## Doutes

1. **L'échelle n'a pas d'unité imprimée.** Elle est supposée en mètres. Contrôle : elle donne environ 650 m à vol d'oiseau
   entre les stations Les Halles (M4) et Châtelet (M7), compatible avec les 800 m de cheminement du texte.
2. **Les mesures sont grossières.** Le plan fait 9 cm de large, soit 1,4 m par pixel natif. La bande nord est mesurée par
   segmentation de couleur (fiable) ; le couloir sud et la salle le sont par pointage d'extrémités peu nettes. Les 185 m de
   la salle incluent les amorces d'accès et dépassent les 160 m de l'état projeté 2011 : confiance 0,35.
3. **Deux totaux RER différents** : 493 000 voyageurs/jour "empruntant les RER" (page 1) et 515 000 "dans la gare RER"
   (page 2). Les deux sont gardés ; le document n'explique pas l'écart.
4. **Position verticale de la station Châtelet M4** : dessinée vers les niveaux -3bis / -3 sur une coupe sans échelle
   (p3_16, confiance 0,55). À ne pas convertir en altitude.
5. **Nature des liaisons** : les figures montrent des flèches et un zigzag, jamais le type d'appareil. Le champ `means`
   porte alors "non précisé".

## Choix d'ambiguïté

- **`clh_couloir_m4_m7`** : le plan désigne par "tapis roulants" deux ouvrages. Celui du nord (salle d'échanges vers
  Châtelet M4 et M1) est rattaché à cette entité ; celui du sud (M1 vers M11 et M7) n'a pas d'entité et
  `clh_couloir_tapis_m1_m7` est proposée. Si l'entité du socle désigne l'ouvrage sud, permuter les faits p1_16 à p1_22.
- **`clh_metro_m4`** désigne ici la station Châtelet de la ligne 4 ; `clh_metro_m4_chatelet` est proposée.
- **Lignes RER** : pas d'entité de ligne dans le socle. Les faits sont rattachés à la gare, aux quais 1 et 2 (A/B) ou
  aux quatre quais ; `clh_rer_a`, `clh_rer_b`, `clh_rer_d` sont proposées.
- **Entités proposées** : jamais citées dans `entities` ni dans `from` / `to` ; elles figurent dans la note
  ("Entité proposée : ..."). Quand `to` devrait viser une entité absente, il vise l'entité existante la plus proche.
- **Types** : le schéma n'a pas de type "flux". Les flux d'un espace sont typés `space`, les parts par accès `access`,
  les parts de correspondance `link`.
- **Niveaux** : valeur = numéro de niveau, unité "niveau", résolution 0,5, +10 % en état projeté (règle appliquée
  mécaniquement ; un numéro de niveau est en réalité exact ou faux).
- **Flux** : résolution 500 (lecture au millier), sigma porté à 5 % de la valeur par jugement, signalé dans chaque note.
- **Niveau lu par alignement** (Place Carrée, place basse, M4 sur les rangées de la coupe schématique) :
  `observation_image` sans valeur, le niveau figurant dans `entities` et dans la note.
- **Libellés groupés éclatés** : "M 1 7 11 14", "M 4 14", "Niveaux -1 -2 -3 (-4)", "Porte Berger, Porte Rambuteau",
  "Porte Lescot, Place Carrée", "parcs Novotel et Berger".
- **Redondances gardées** : le prolongement de Berger et Rambuteau jusqu'au -4 figure en légende (page 3) et en texte
  (page 4) ; le niveau -4 de la salle en légende pages 2 et 4. Non repris : les 423 000 voyageurs/jour répétés page 4,
  les vues aériennes des pages 3 et 4 quand elles répètent celle de la page 2.

## Non extrait

- Page 5 (financement, acteurs, calendrier, lieux d'exposition) : rien d'utile à la maquette.
- Carte régionale des lignes (page 1), photographies et photomontages (pages 3 et 4).
- Libellés des locaux sur les coupes de la page 3 : illisibles à la résolution du PDF.

## Sources inaccessibles

Aucune. Aucun téléchargement, aucune requête réseau.
