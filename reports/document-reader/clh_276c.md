# Lecteur de documents : lot clh_276c

Document : `data/raw/docs_clh/276c81f06538fe44a6b4a3cb2e0dad75.pdf` (SHA-256 `1906c7f1…ca5d`), plaquette « Le journal des enquêtes publiques », STIF, décembre 2009. Deux pages de 1786 × 842 points. Source déjà connue (section 3 de la consigne) : aucune source nouvelle à déclarer, aucune source inaccessible.

## Ce qui a été fait

- Couche texte extraite (10 127 et 5 826 caractères), puis rendu à 200 dpi (4961 × 2339 px par page), huit tuiles par page et recadrages à 300-900 dpi des figures de la page 2. Images dans `<dossier temporaire de session>/clh_276c/`, hors dépôt.
- Figures lues sur l'image : plan de la salle d'échanges (niveau -4, projeté), coupe du Forum (état existant), plan du mail (niveau -3), coupe du parcours Marguerite de Navarre, vue aérienne, vues d'artiste.
- Sorties : `data/interim/document-reader/clh_276c.jsonl` et `data/interim/document-reader/clh_276c_entites.yaml`. `ENTITIES.yaml` et `data/canonical/` non modifiés. Aucun commit.

## Volumes

| | Nombre |
|---|---|
| Faits | 103 (page 1 : 16 ; page 2 : 87) |
| État | 70 projetés, 33 existants |
| Type | 47 liaisons, 27 accès, 14 niveaux, 14 espaces, 1 dimension, 0 profondeur |
| Preuve | 45 texte, 18 légende, 40 observation_image, 0 cote_sur_plan, 0 mesure_image |
| Faits chiffrés | 33 (décomptes d'appareils, numéros de niveau, un pourcentage) |
| Entités proposées | 6 (23 faits concernés) ; alias proposés pour 7 entités existantes |

Contrôle automatique passé sur les 103 faits : énumérations, citation de 12 mots au plus, citation retrouvée mot pour mot dans la couche texte de la page (90 faits), entités toutes présentes dans `ENTITIES.yaml`, aucun fait `observation_image` chiffré, sigma conforme à la règle.

## Ce que le document n'apporte pas

- Aucune profondeur, aucune altitude, aucune hauteur d'étage, aucune cote. Le seul chiffre dimensionnel est « plus de 50 % » d'espace de circulation en plus, sans surface de référence.
- Aucune échelle graphique sur aucune figure (flèche nord seulement sur le plan et la vue aérienne) : aucune mesure sur image n'a été faite. Les formes, positions et décomptes lus sur les dessins sont des `observation_image` sans valeur ; les nombres sont dans la note.
- Non extraits car sans usage pour la maquette : fréquentation (750 000, 520 000, 440 000 voyageurs par jour), coûts, calendrier des travaux (accès Marguerite de Navarre de mi-2011 à début 2014, salle d'échanges de fin 2011 à début 2015), dates historiques.

## Apports principaux

- Empilement confirmé par la coupe « état existant » : Forum aux niveaux -1 à -3, salle d'échanges au -4, quais RER au -5 directement dessous ; Place Carrée et place basse au -3.
- Liaisons verticales chiffrées par le texte : 4 ascenseurs salle-quais (existants, conservés), 1 ascenseur rue de la Ferronnerie (existant), accès Marguerite de Navarre à 4 escaliers mécaniques, 2 escaliers et 2 ascenseurs, prolongements Berger et Rambuteau du -3 au -4 à 2 escaliers mécaniques et 1 escalier chacun, 1 ascenseur à la Place Carrée, 1 ascenseur à la Porte Lescot.
- Plan projeté du niveau -4 : quatre rangées d'accès aux quais, position des quatre ascenseurs de quai, position de chaque accès autour de la salle, tracé de la nouvelle galerie, départ des couloirs vers Châtelet.

## Choix d'ambiguïté

1. **Sigma des valeurs ordinales.** La règle est appliquée mécaniquement aux numéros de niveau et aux décomptes (résolution 0,5, plus 10 % si projeté). Pour un niveau -4 projeté cela donne 0,9, ce qui n'a pas de sens physique : à ne pas convertir en mètres.
2. **Entités proposées.** Pour garder le schéma strict à 18 champs, elles ne figurent ni dans `entities` ni dans `from`/`to` ; la note du fait se termine par « Entité proposée : id. » et le fichier d'entités liste les faits à rattacher.
3. **« Chaque accès comprendra 2 escaliers mécaniques, 1 escalier »** (Berger, Rambuteau) : rattaché au tronçon prolongé -3 vers -4, non à l'accès entier.
4. **État des ouvrages dessinés en blanc sur le plan projeté** (trottoir roulant et couloir vers Châtelet) : état `projected` par défaut, avec la mention « existant conservé » en note.
5. **Citations des faits lus sur l'image.** Treize libellés du plan sont vectorisés et absents de la couche texte (« Trottoir roulant », « Nouvelle galerie de circulation », « Parking Berger niveau C »…) : la note le signale. Quand le dessin ne porte que des pictogrammes, la citation est le titre ou la légende de la figure.
6. **Césure.** Une citation recolle « ascen-seurs » (fait p1_6).
7. **Libellés groupés éclatés** : lignes de métro 1, 4, 7, 11, 14 ; « lignes 4 et 14 » ; « 1, 7, 11 » ; trois accès PMR ; Berger et Rambuteau.

## Doutes

- Affectation des rangées d'accès aux quais (deux rangées centrales pour le RER D, rangées de bord pour les quais A/B) : déduite des lettres portées par les ascenseurs voisins, confiance 0,6 à 0,7.
- Orientation du plan : nord vers la gauche d'après la flèche, grand axe de la salle à peu près nord-nord-ouest / sud-sud-est ; lecture qualitative.
- Pictogramme d'ascenseur isolé près du couloir Châtelet 4/14 (fait p2_67) : ascenseur de la rue de la Ferronnerie ou ascenseur du nouvel accès, non tranché (confiance 0,45).
- Répartition des 4 escaliers mécaniques de l'accès Marguerite de Navarre entre les volées surface/-3 et -3/-4 : non donnée ; le plan du -3 montre une batterie de quatre volées vers le RER.
- « Trottoir roulant » rattaché à `clh_couloir_m4_m7` par l'alias « tapis roulants de Châtelet » : identité à confirmer.
- « Patio » (plan du mail) et « place basse » (coupe) sont probablement le même espace : non fusionnés.
- Les coupes sont schématiques : l'ordre A, B, D, D, B, A des quais est fiable, pas le côté de chaque quai.
- Décomptes lus sur le plan (8 blocs par rangée centrale, 7 et 8 escaliers en bordure, volées des accès) : lisibles à 300-600 dpi, mais plan de communication simplifié.
