# Lecteur de documents — lot clh_8e95

Document : `data/raw/docs_clh/8e9522769196a2c12ef62cbaa29b7826.pdf` (réunion d'information publique du 18/01/2011,
planches « Patrick Berger et Jacques Anziutti architectes / RATP », 24 pages, SHA-256 `cb32742f…819b60`, identique au
registre `data/interim/sources/documents.json`). Aucune source nouvelle, aucun téléchargement. Licence non indiquée
dans le document : à traiter comme non republiable.

## Ce qui a été fait

- 24 pages converties en PNG à 200 dpi (PyMuPDF), dans le dossier temporaire demandé, hors dépôt. Couche texte lue
  d'abord, puis l'image de chaque page ; agrandissements à 300–600 dpi pour les plans, coupes, cotes et signalétique
  des pages 3, 4, 5, 6, 8, 9, 15, 16, 17, 18.
- Sortie : `data/interim/document-reader/clh_8e95.jsonl`, 89 faits ; propositions d'entités et d'alias dans
  `data/interim/document-reader/clh_8e95_entites.yaml`.
- Contrôles passés par script avant écriture : énumérations du schéma, existence de chaque entité dans
  `ENTITIES.yaml`, citation de 12 mots au plus, citation retrouvée dans la couche texte pour toute preuve « texte »,
  aucune valeur sur un fait « observation_image », sigma au moins égal à la résolution, majoration de 10 % pour le
  projeté, identifiants uniques.

## Volumes

| Type | Faits | | Preuve | Faits |
|---|---|---|---|---|
| dimension | 29 | | legende | 33 |
| liaison | 27 | | cote_sur_plan | 22 |
| espace | 16 | | observation_image | 21 |
| acces | 12 | | texte | 13 |
| niveau | 5 | | mesure_image | 0 |
| profondeur | 0 | | | |

État : 65 projetés, 24 existants. 33 faits chiffrés. 4 faits sans entité (hauteurs d'immeubles riverains, hors socle).
Pages utiles : 3 à 13 et 15 à 18. Pages 1, 2, 12, 14 : rien d'extractible. Pages 19 à 24 (charte chantier) : aucun
fait de géométrie.

Faits les plus utiles à la maquette :

- Salle d'échanges : 160 m de long, largeur portée de 55 m (existant) à 68 m (projet) ; seuil Saint-Honoré élargi de
  20 à 63 m ; hall de 7 m sous plafond ; hauteur totale « d'une quarantaine de mètres » (page 5 et 6).
- Voûte Saint-Honoré : 28 m × 14,8 m, hauteur 7,4 m (page 8) ou 7,6 m (page 9), six distances cotées aux façades,
  aux ascenseurs et à la trémie de voirie ; place de 67,6 à 68 m dans un sens, 68,4 à 72 m dans l'autre.
- Accès Saint-Honoré : S4 vers S3 par une volée courte, S3 vers la surface par une grande volée (4 escaliers
  mécaniques et 2 escaliers fixes lus sur le plan et sur deux perspectives), ascenseurs entre S3 et la place.
- Salle : 16 lunules en deux rangées de 8, une rangée sud de 7 blocs d'escaliers, galerie latérale côté Berger,
  seuils Rambuteau, Lescot, Berger, Saint-Honoré ; sorties numérotées 1 (Porte Saint Honoré) et 5 (Porte Berger).

## Sources inaccessibles

Aucune.

## Doutes

- Le document ne donne aucune profondeur ni altitude. La hauteur totale de 40 m n'a pas de bornes écrites ; aucune
  profondeur des quais n'en a été déduite.
- « Hall en double hauteur de 7 mètres » : le texte dit « dans la gare » sans le localiser. Rattaché à la salle
  d'échanges (alias « hall RER »), confiance 0,6 ; il peut ne concerner qu'une zone.
- Désaccords internes gardés tels quels : hauteur de voûte 7,4 m contre 7,6 m ; largeur de place 68,4 m contre 72 m
  (sigma élargi à l'écart, 3,6 m) ; 67,6 m contre 68 m (cohérent).
- Comptages lus sur des dessins de petite taille (lunules, escaliers mécaniques, trémies des quais) : placés en note,
  sans valeur chiffrée, confiance 0,55 à 0,7. La volée S4–S3 est la moins sûre.
- Le « 7 min » vers les lignes 1, 7, 11, 14 vient d'un panneau dessiné dans une perspective d'ambiance, en petits
  caractères : confiance 0,35.
- Les listes de sorties visibles sur les totems des pages 15 et 18 sont illisibles au-delà de « Porte Saint Honoré »
  et « Porte Berger » : non extraites.
- Annotations manuscrites du croquis de la page 3 : lecture incertaine, placées en note seulement.
- Aucun plan ne porte de flèche nord. Les positions sont données par rapport aux libellés (Lescot en haut, Place
  Carrée en bas à gauche), et les orientations cardinales des notes en découlent.
- La couche texte de la page 8 contient une mention de travail invisible à l'image (« Attente slides RATP (environ
  10) => envoi pour lundi 17/01 ») : résidu de mise en page, sans fait.

## Choix d'ambiguïté

- Aucune mesure sur image : aucun plan n'a d'échelle graphique. Les cotes des pages 8 et 9 permettraient de calibrer
  ces deux planches si le pilote l'autorise ; ce n'est pas fait ici.
- Sigma : résolution + 10 % de la valeur pour le projeté (règle). Pour l'existant, où la règle ne fixe qu'un
  minimum : résolution + 5 % pour les valeurs rondes du texte, résolution + 2 % pour les cotes sur plan, et
  élargissement à l'écart en cas de désaccord. « Quarantaine » : résolution de 5 m.
- Les largeurs de place et hauteurs d'immeubles sont classées « existant » (bâti inchangé par le projet) ; les
  dimensions et dégagements de la voûte « projeté ».
- Libellés groupés (« Lignes 1 7 11 », « Lignes 4 14 », « M 1 7 11 14 ») : un fait par ligne, pour que `to` reste
  une entité unique. Cela représente 14 faits de liaison.
- « Saint Honoré », « accès Saint Honoré », l'édicule et la place Marguerite de Navarre sont rattachés à
  `clh_sortie_1_porte_saint_honore` ; « Berger » à `clh_sortie_5_porte_berger` ; « voirie Forum » à
  `clh_voirie_souterraine`.
- Les entités proposées ne sont jamais dans `entities` : elles sont signalées en note par
  « entite_proposee=<id> », le fait restant rattaché à une entité existante.
- Preuve « legende » pour les libellés de plans, les titres de planches qui désignent un objet et la signalétique
  dessinée ; « texte » pour les phrases de la couche texte ; « observation_image » dès que le fait vient du dessin,
  avec pour citation le libellé ou la légende de la planche (qui ne prouve que le contexte : c'est dit en note quand
  c'est le cas).
- Les couloirs à bandes parallèles vers les lignes 1, 7, 11 sont rattachés à `clh_couloir_m4_m7` par l'alias
  « tapis roulants de Châtelet » : à confirmer par le socle.

## Entités proposées

`clh_edicule_saint_honore`, `clh_seuil_saint_honore`, `clh_galerie_laterale`, `clh_lunules`,
`clh_ascenseurs_saint_honore`, `clh_puits_pompiers_saint_honore`, plus des alias pour sept entités existantes
(détail et justification dans le fichier YAML).
