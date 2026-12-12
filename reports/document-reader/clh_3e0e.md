# Lecteur de documents : lot clh_3e0e

Document : `data/raw/docs_clh/3e0e05fff58b2977137885f58dcc2f9d.pdf` (SHA-256 `d176b862…1b40`), présentation « Réaménagement du pôle RER Châtelet - Les Halles », Groupe de Travail Thématique Transport du 7 septembre 2009 (STIF, RATP, Ville de Paris ; partie architectes Berger et Anziutti), 38 pages. Source déjà inscrite dans `data/interim/sources/documents.json` : aucune source nouvelle à déclarer, aucune source inaccessible. Licence non indiquée : non republiable.

## Ce qui a été fait

- 38 pages converties en PNG à 200 dpi (2339 × 1653 px) et couche texte extraite page par page ; recadrages à 300-400 dpi des coupes et plans (pages 9, 10, 12, 20, 25, 26, 27, 30, 33, 35, 36). Images hors dépôt, dans `<dossier temporaire de session>/clh_3e0e/`.
- Chaque page lue deux fois : couche texte, puis image. Beaucoup d'étiquettes de plan ne sont que dans l'image (pages 9, 10, 12, 27, 30, 33, 35, 36).
- Sorties : `data/interim/document-reader/clh_3e0e.jsonl`, `data/interim/document-reader/clh_3e0e_entites.yaml`. `ENTITIES.yaml`, `SOURCES.yaml` et `data/canonical/` non modifiés. Aucun commit.

## Volumes

| | Nombre |
|---|---|
| Faits | 121, sur 21 pages (10 : 22 ; 27 : 11 ; 30 : 11 ; 35 : 9 ; 8, 9, 36 : 8 chacune) |
| État | 65 existants, 56 projetés |
| Type | 38 liaisons, 34 espaces, 27 accès, 18 niveaux, 2 dimensions, 2 profondeurs |
| Preuve | 54 légende, 41 texte, 17 observation_image, 9 cote_sur_plan, 0 mesure_image |
| Faits chiffrés | 34 (5 altitudes, 3 différences déduites, 1 hauteur, 8 flux et dates, 17 décomptes et numéros de niveau) |
| Entités proposées | 18, dont 7 nouvelles et 11 déjà proposées par un autre lot (identifiant repris) ; alias pour 14 entités existantes |

Pages sans fait : 1, 2, 4, 6, 7, 13, 14, 15, 16, 19, 21, 22, 23, 24, 28, 29, 38 (couverture, sommaires, plans de réseau, croquis et vues d'artiste sans information géométrique).

Contrôle automatique passé sur les 121 faits : 18 clés, énumérations, entités toutes présentes dans `ENTITIES.yaml` (y compris `from` et `to`), citation de 12 mots au plus, aucune observation chiffrée, sigma conforme à la règle. 60 citations retrouvées mot pour mot dans la couche texte de leur page ; les 61 autres sont des libellés lus sur l'image et n'ont pas pu être contrôlés par programme.

## Apports principaux

- **Altitudes des niveaux** (coupe de la page 27, répétée page 26) : R0 35,5 ; S1 31,1 ; S2 27,0 ; S3 21,5 ; S4 17,6. Seules cotes du document. Référentiel non écrit (NGF vraisemblable).
- **Valeurs déduites de ces cotes**, étiquetées comme telles (`…_deduit(e)`, calcul dans la note) : salle d'échanges 17,9 m sous la place Marguerite de Navarre, niveau -3 à 14,0 m, dénivelé -3 / -4 de 3,9 m.
- **Accès Marguerite de Navarre projeté** : une volée directe voirie / -3, palier, seconde volée -3 / -4 ; 2 escaliers mécaniques par sens, 2 escaliers fixes, 2 ascenseurs ; émergence à +9 m au-dessus du sol.
- **Accès Berger et Rambuteau projetés** : prolongement du -3 au -4, par accès 2 escaliers mécaniques et 1 escalier fixe, vente et contrôle.
- **État 2009** : 7 portes du Forum (voirie vers -1, -2, -3), 2 accès à la gare depuis le -3 (Lescot, Place Carrée), 1 accès PMR (ascenseur Ferronnerie) ; empilement -1 à -5, place basse au -3 au-dessus de la salle, ordre des lignes à quai A, B, D, D, B, A.
- **Salle d'échanges projetée** : galerie latérale, positions relatives des 5 accès et de la zone de correspondance, lignes de contrôle aux seuils, 4 ascenseurs salle / quais et 3 ascenseurs d'accès.
- **Flux** : 750 000 voyageurs par jour (pôle), 520 000 (gare RER), 440 000 (salle d'échanges), 2/3 de correspondants, plus de 1 500 RER par jour.

## Ce que le document n'apporte pas

- Aucune échelle graphique : zéro `measured_image`. Aucune longueur, largeur ni surface.
- Aucun temps de parcours, aucune hauteur sous plafond chiffrée (seulement « faible »), aucune cote pour le niveau des quais (-5), aucune altitude pour les stations de métro.
- Coût (117,8 M€ HT) non extrait ; calendrier repris en deux faits qualitatifs pour dater l'état « projeté ».

## Choix d'ambiguïté

1. **Altitudes en état « existant »** : R0 et S1 à S4 sont des planchers existants du Forum auxquels le projet se raccorde, donc pas de majoration de 10 %. Sigma fixé à 0,2 m (résolution 0,05 m, référentiel non déclaré, sol fini ou dalle non précisé). Si le modélisateur les veut « projeté », le sigma passerait à 2,0-3,8 m (10 % d'une altitude absolue), ce qui les rendrait inutilisables.
2. **« +9m »** : seul chiffre projeté de la coupe, sigma 0,5 + 0,9 = 1,4 m. La cote absolue 44,5 n'est pas un fait séparé. Le lot clh_8e95 (2011) donne 7,4 à 7,6 m pour le même ouvrage : le projet a changé, les deux valeurs sont à garder avec leur date.
3. **« Existant » = état 2009**, avant la Canopée. La place basse, le tube Lescot et les portes de l'ancien Forum ont été modifiés depuis : à ne pas prendre pour l'état actuel.
4. **Flux** : type « espace » faute de type « flux » dans le schéma ; sigma de 5 % de la valeur (chiffres de communication arrondis, méthode de comptage inconnue) ; 10 % pour « plus de 1 500 RER », qui est une borne inférieure.
5. **Accès Berger et accès Rambuteau** rattachés aux portes du socle du même nom (`clh_sortie_5_porte_berger`, `clh_porte_rambuteau`). Le document distingue la porte (voirie vers -3) de l'accès (-3 vers -4) sans dire qu'ils sont à la même verticale.
6. **Accès Marguerite de Navarre** = `clh_sortie_1_porte_saint_honore` (alias du socle).
7. **Trottoirs roulants** : « trottoir roulant Rivoli » rattaché à `clh_couloir_m4_m7`, « trottoir roulant Châtelet » à l'entité proposée `clh_couloir_tapis_m1_m7`, comme le lot clh_concertation2007.
8. **Libellés groupés éclatés** : « Berger et Rambuteau » (deux faits par énoncé), « Châtelet 1 7 11 », « M 1 4 7 11 14 ».
9. **Décomptes et numéros de niveau** : résolution 0,5 ; sigma 0,5 si existant, 0,5 + 10 % si projeté (convention des autres lots).

## Doutes

- **Orientation des plans de la salle** (pages 30, 34, 35, 36) : ni flèche nord ni échelle. Les positions sont données dans le sens de la planche ; les points cardinaux sont présumés par recoupement avec les pages 9 et 12 et signalés comme tels dans les notes.
- **Ascenseurs vers les quais** (page 36) : le plan donne les lignes (A B, D, D, A B), pas les numéros de quai. Le quai présumé est dans la note, pas dans `entities`.
- **Lignes de contrôle** (pages 20, 30, 33) : hachures jaunes et pointillés interprétés comme lignes de contrôle sans légende qui le dise. Confiance 0,5 à 0,55.
- **Décompte des édicules** (2 rangées de 8, une de 7, une de 4 à 5) : compté sur l'image, dans la note seulement. Le rapprochement « quatre rangées = quatre quais » est une hypothèse.
- **Station « M 4 » au niveau -2** (coupe de la page 10) : lecture d'un schéma ; confiance 0,6.
- **Parking Berger niveau -3** au-dessus du passage de niveau -4 (coupe de la page 33) : interprétation d'un cartouche ; confiance 0,75.
- **Croquis manuscrits** (pages 16 et 17) : lecture incertaine, un seul fait qualitatif retenu (page 17).
- **Doublons d'entités proposées entre lots** : `clh_galerie_laterale` (clh_8e95) et `clh_galerie_circulation` (clh_276c) désignent le même objet ; `clh_zone_correspondance_chatelet` (ce lot) recouvre probablement `clh_seuil_saint_honore` (clh_8e95) ; `clh_acces_place_carree` (ce lot) est traité en simple alias de `clh_place_carree` par clh_276c. À trancher à la fusion.
