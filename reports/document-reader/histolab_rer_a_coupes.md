# Lecteur de documents : coupes cotées du RER A dans le bulletin RATP (Histolab), lot `histolab_rer_a_coupes`

Date : 2026-12-13 (campagne D-021). Documents sous droits (portail ratp.histolab.fr, aucune licence affichée) : faits
et citations courtes seulement, `republiable: non` partout. Aucun plan recopié, aucune image de page dans le dépôt (rendus
dans un dossier temporaire hors dépôt), aucune requête réseau : les PDF étaient déjà dans `data/raw/`.

## Livrables
- `data/interim/document-reader/histolab_rer_a_coupes.jsonl` : 65 faits (`hlra_001` à `hlra_065`), schéma de la
  section 7 et champs du lot `genie_civil_1906_m4` (`station_id`, `line`, `measured_object`, `reference`,
  `datum_altimetric`, `verification_quote`).
- `data/interim/document-reader/histolab_rer_a_coupes_entites.yaml` : 12 entités proposées (couloirs et salles
  d'Auber, raccordements de Nation, niveaux de Gare de Lyon, etc.).

## Ce qui a été lu (pages en image à 300 dpi, recadrages de 400 à 800 dpi sur les cotes)
| document | pages PDF | contenu |
|---|---|---|
| brochure RER nov. 1971 (`..._197111_brochure`) | 11-13, 24-26 | coupe cotée de Nation (p. 12), coupe schématique d'Étoile (p. 25), coupe cotée d'Auber (p. 26) |
| bulletin nov.-déc. 1971 (`..._197111`) | 7-12 (8 et 10 en image) | même coupe d'Auber, coupe des accès, plan des accès et correspondances |
| numéro spécial RER 1977 (`..._197709`) | 14-23, 36-38, 47-50, 86-87 | coupe de Gare de Lyon p. 18, fig. 1 p. 87, tableau des appareils p. 49 |
| bulletin sept.-oct. 1972 (`..._197209`) | 30 | schéma des accès et correspondances d'Opéra (cotes de niveau) |

Non lus, faute de temps (priorité 4) : 197305 p. 10 (Miromesnil), 197501 p. 17 (Champs-Élysées - Clemenceau),
197106 p. 12 (Saint-Lazare ; p. 10 lue en texte seulement : rien de neuf), 197707 p. 31 (Invalides), 197609 p. 23 (Gare
du Nord), 198210 p. 24-25 (Saint-Michel). Les pages 19-23 de 197709 traitent de Luxembourg - Châtelet (RER B) : parcourues,
rien relevé. Les pages 36-38 n'ont pas de figure cotée (photos) : rien de neuf sur Châtelet - Les Halles.

## Corrections et confirmations des faits du Documentaliste
- Nation (hl_015) : « RAIL (24,09) » confirmé sur l'image (hlra_001) ; s'y ajoutent les quais (25,19), la place (49,38)
  env., la nappe (25,60) env., le rail de la ligne 2 (43,58) et les rails des raccordements 1-2 (43,05) et 2-9 (42,89).
- Gare de Lyon : la cote de la salle d'échanges de la fig. 1 est **(25,95)**, pas « 25,5 » (OCR « 125,51 »). Confirmé :
  rue de Bercy (33,63), niveau technique (30,05), radier (12,64), plancher SNCF (19,70). La coupe p. 18 donne une seconde
  série : 14,90 (quais RER), 21,10 (quais SNCF), 26,10, 30,20, 33,75, 19,70, 12,64 et 10,64 (dessous du radier).
  Les niveaux supérieurs y dépassent ceux de la fig. 1 de 0,15 à 0,20 (sol fini contre dalle, hypothèse) : les deux séries
  sont gardées.
- Auber, tableau des appareils (hl_050) : l'alignement 70 / 3 / 15 / 4 est confirmé sur l'image (hlra_061).
- **Désaccord à Auber** : la coupe met le plancher de la salle des échanges 5,20 m au-dessus des quais (8,00 contre 2,80).
  Le texte du bulletin 197111 dit quais à 31,40 m et salle à 22,20 m sous la rue, soit 9,20 m d'écart. Les 22,20 m
  correspondent mieux à la mezzanine (11,50, à 8,70 m au-dessus des quais). Les deux faits sont gardés et le désaccord
  est noté sur hlra_019. Le Modélisateur ne doit pas ancrer la salle des échanges sur 22,20 sans arbitrage.

## (a) Point d'appui ? par station et par ligne
« Cote écrite » : altitude écrite sur une coupe, avec son objet. « Repère » : référence du nombre.

| station | ligne | objet coté | valeur | repère | point d'appui ? | faits |
|---|---|---|---|---|---|---|
| Nation | RER A | rail ; quais | 24,09 ; 25,19 | non dit, compatible NGF (place 49,38 env.) | **oui** (rail coté, cohérent avec 25 m sous la voie publique) | hlra_001-003 |
| Nation | M2 | rail de la station | 43,58 | idem | **oui**, même figure | hlra_005 |
| Nation | M1, M6, M9 | aucun | — | — | non | — |
| Charles de Gaulle - Étoile | RER A | aucune altitude ; largeurs 30,13 et 20,87, hauteur 7,80 | — | — | non (seul le texte : rail à 25 m sous le sol, hl_018) | hlra_013-016 |
| Charles de Gaulle - Étoile | M1, M2, M6 | ordre vertical seulement (M1 et M6 en haut, M2 dessous, RER plus bas) | — | — | non | hlra_016 |
| Auber | RER A | rail ; quais ; salle ; mezzanine ; clé | 1,70 ; 2,80 ; 8,00 ; 11,50 ; 17,62-17,63 | **repère local** de la coupe, non dit | partiel : empilement relatif sûr ; altitude absolue seulement via le texte (quais à 31,40 m sous la rue, hl_001), d'où une rue à 34,20 dans ce repère (déduction) | hlra_017-028 |
| Opéra | M3 ; M7 ; M8 | quais (demi-cercles sur schéma) | 30 ; 25 (couloir, lecture incertaine) ; 20 | non dit | faible : schéma sans échelle, valeurs arrondies au mètre, repère non dit | hlra_039-042 |
| Opéra - Auber | couloirs | galeries des trottoirs | 12,50 et 8,50 | non dit | faible (cohérent avec les hauteurs d'escaliers 11,50 et 7,50) | hlra_037-038 |
| Gare de Lyon | RER A | radier ; quais ; salle d'échanges | 12,64 ; 14,90 ; 25,95 (26,10) | **NGF** (écrit dans le texte) | **oui** (radier et quai cotés ; rail non coté, vers 13,8 par analogie : déduction non écrite) | hlra_044-058 |
| Gare de Lyon | RER D (gare SNCF de banlieue) | quais SNCF ; dalle | 21,10 ; 19,70 | NGF (même ouvrage) | **oui** pour le niveau SNCF de 1977, qui est celui du RER D aujourd'hui (rattachement à vérifier) | hlra_052, hlra_056 |
| Gare de Lyon | M1, M14 | aucun | — | — | non | — |
| Châtelet - Les Halles | RER A/B | aucune cote d'altitude dans les pages lues | — | — | non (seulement les hauteurs et largeurs déjà relevées) | hlra_063 |

## (b) Couloirs de correspondance : ce qui est écrit, ce qui reste inconnu
| couloir | extrémités | niveau | longueur | largeur | changement de direction | reste inconnu |
|---|---|---|---|---|---|---|
| Auber - Opéra (lignes 3, 7, 8) | extrémité est de la salle des échanges d'Auber → place de l'Opéra (escaliers G vers L7 et L8, ascenseurs F) ; plan 197111 p. 10 | deux galeries superposées, 12,50 (vers RER) et 8,50 (du RER), repère non dit (197209 p. 30) | trottoirs de 77-78 m (hl_012, hl_047, hl_067), 70 m (brochure) ; longueur du couloir non écrite | non écrite | oui, coude à l'arrivée sur la place (plan, observation) | largeur, longueur totale, repère des niveaux |
| Auber - Opéra L3 | angle est de l'ouvrage d'Auber → quais L3 (ascenseurs D) | quais L3 au niveau 30 (schéma) | ascenseurs, pas de couloir long | — | — | dénivelée exacte |
| Auber - Havre-Caumartin (L3, L9) | extrémité ouest de la station → tunnel L3 dans le prolongement, et galerie oblique vers L9 sous le boulevard Haussmann | deux galeries superposées (texte) ; aucun niveau coté | non écrite | non écrite | oui, galerie oblique vers L9 (plan) | longueur, largeur, niveaux ; 12 ou 16 escaliers selon le document |
| Auber - Mathurins - salle Haussmann | flanc nord d'Auber → ouvrage Mathurins (7 sous-sols, ou 10 niveaux) → galerie oblique → salle Haussmann sous le boulevard, au-dessus du tunnel L9 | 3 escaliers de 14 m ; galerie de 40 m, 14 m de dénivelée (hl_008) | 40 m (galerie oblique) | non écrite | oui (plan) | niveaux absolus |
| Auber - Saint-Lazare | rien dans les pages lues | — | — | — | — | tout |
| Étoile RER - lignes 1, 2, 6 | salles Carnot (L1, L6), Wagram (L2), Friedland (texte, hl_020-022) ; la coupe ne dessine aucun couloir | aucun niveau coté | — | — | — | tout le tracé ; seul l'ordre vertical est connu |
| Nation RER - métro | la coupe ne montre ni couloir ni salle de correspondance | quais RER 25,19 ; rail M2 43,58 : environ 18 m de dénivelée (déduction) | — | — | — | tracé, longueur, largeur |
| Gare de Lyon RER - lignes 1 et 14 | salle d'échanges commune (25,95/26,10) ; « Accès Bercy » vers l'ouest sous la rue de Bercy (coupe p. 18) | salle d'échanges NGF | trottoirs prévus de 80 m environ (hl_049) ; galerie de 70 m (projet 1974, hl du Documentaliste) | non écrite | non dessiné | tracé vers la mezzanine des lignes 1 et 5 ; la ligne 14 n'existe pas en 1977 (une « ligne n° 8 bis projetée » est signalée côté rue de Bercy) |

## Doutes et choix d'ambiguïté
- Cotes entre parenthèses sans repère écrit (Nation, Auber, coupe p. 18 de Gare de Lyon) : unité « m (cote de
  nivellement) » ou « m (repère local) », jamais « m NGF ». Seule la fig. 1 de Gare de Lyon est en NGF par le texte.
- Auber : repère local (rail à 1,70). La concordance avec le schéma d'Opéra (galeries à 8,50 et 12,50 contre salle 8,00
  et mezzanine 11,50) suggère un repère commun aux deux figures, mais ce n'est écrit nulle part.
- Clé de voûte d'Auber : (17,63) dans la brochure, (17,62) dans le bulletin : deux faits, écart de 1 cm.
- Opéra : les nombres en demi-cercle sont lus comme des cotes de niveau, les nombres sans cadre comme des numéros
  d'appareils. Rattachement du « 25 » aux quais L7 incertain (confiance 0,35).
- Les observations de plan (tracés, empilements) sont `observation_image`, sans valeur. Aucune mesure n'a été faite
  sur les dessins, même là où une échelle graphique existe (plan d'Auber, D-015).
- État : `existing` pour les ouvrages ouverts ou construits à la date du document ; `projected` pour le tableau des
  appareils de 1977 (prévisions), avec sigma majoré de 10 %.
- Tableau p. 49 : il ne donne que des nombres d'appareils, aucune hauteur d'élévation ni longueur. Les hauteurs
  connues viennent d'autres textes (hl_013, hl_059 à hl_061, hl_066).

Durée : environ trois quarts d'heure. Pas de commit.
