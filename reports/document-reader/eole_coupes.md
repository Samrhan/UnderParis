# Lecteur de documents, lot eole_coupes (campagne D-021, suite du Documentaliste RER D et E)

Lecture : 2026-12-13. Aucune requête réseau. Trois documents déjà dans `data/raw/` :

- `igedd_ae_eole_defense_2015` : avis Ae 2015 (fichier `data/raw/igedd_ae_eole_ladefense_2015/opinion.pdf`).
  Lu : p. 8 (fig. 4, dessin vectoriel incorporé à 3441 px, lu en entier), p. 10-11 (fig. 8 et 9), p. 16.
- `iesf_eole_2020` : présentation IESF, diapositives 6, 15, 21, 28, et en plus 18. Planche-contact des 39
  diapositives pour vérifier qu'il n'y avait pas d'autre coupe de la gare. Le scan est flou : lu à 600-1200 dpi.
- `jngg2026_paso_magenta` : JNGG 2026, p. 2, 3 et 8 (fig. 2 et 8, images natives de 1360 et 1573 px).

Les pages ont été converties en images dans le dossier de travail de la session (300 dpi, zooms jusqu'à 1200 dpi).
Aucune image n'est dans le dépôt et aucun dessin n'a été recopié : seuls des chiffres et de courts libellés sont repris.

## Volumes

- 54 faits dans `data/interim/document-reader/eole_coupes.jsonl` : 39 `elevation_on_plan`, 4 `text`
  (citations vérifiées dans la couche texte), 1 `legend`, 4 `measured_image`, 6 `observation_image`.
- 22 entités proposées dans `data/interim/document-reader/eole_coupes_entites.yaml`. `ENTITIES.yaml` ne couvre aucune
  de ces gares, il n'est pas modifié.
- Faits du Documentaliste repris : 7 confirmés (rer_de_001, 004, 005, 006, 022, 023, 036), 2 corrigés (rer_de_002,
  003). Aucun n'a été réécrit en double.

## Réponse : point d'appui ?

Un point d'appui, c'est une cote de quai ou de rail ÉCRITE en NGF, ou une profondeur dont l'altitude de référence est
écrite.

| Station | Ligne | Point d'appui ? | Valeur et objet | Source |
|---|---|---|---|---|
| La Défense - Grande Arche | RER E | **OUI** | quai (dessus de dalle, « Niveau L ») **+25,460** (coupe A) et **+25,401** (coupe B), avant-gare Est. NGF non écrit après le chiffre mais écrit sur la même coupe (« Eaux basses +26.2 NGF ») | IESF 2020, diapo 21 |
| La Défense - Grande Arche | RER E | non (bornes) | radier juste au-dessus de 20 m NGF (texte) ; base des embases de piliers à 20,8x NGF ; corps de gare à 36 m sous le parvis, quais à 37 m sous le parvis | Ae 2015 p. 11 et 16 ; IESF diapo 15 ; décision 2014 |
| La Défense - Grande Arche | parvis | **non trouvé** | aucune altitude du parvis dans ces trois documents ; la profondeur « -37 m sous le parvis » reste inutilisable seule. En sens inverse : quai 25,4 + 36 à 37 m donnerait un parvis vers 61,5-62,5 m, ce qui est une DÉDUCTION, pas une donnée | - |
| La Défense - Grande Arche | RER A, M1 | non | rien sur ces coupes (le Cœur transport n'est figuré que sur un schéma non coté) | Ae 2015 fig. 8 |
| Porte Maillot | RER E | **non** | aucune cote de quai ni de rail écrite. Mesure étalonnée sur les cotes de la coupe : quai vers 11,6, plancher des voies vers 10,2, extrados du radier vers 5,2 (D-015 : ce n'est pas une cote). Seules cotes écrites de l'ouvrage : sol 35,40, pied des parois moulées -12,50 | Ae 2015 fig. 4 |
| Porte Maillot | M1 | **oui, sous réserve** | **27.04 IGN 69** = niveau de la voie (trait entre les deux quais portés) dans un ouvrage à double voûte peu profond. L'ouvrage n'est pas nommé : l'attribution à la station M1 est une interprétation (confiance 0,55) | Ae 2015 fig. 4 |
| Porte Maillot | RER A | **non** | tunnel dessiné en cercle, sans cote. **13,9 NGF n'est pas le haut du tunnel** : c'est la limite calcaire grossier / sables de Cuise (corrige rer_de_003) | Ae 2015 fig. 4 |
| Neuilly - Porte Maillot | RER C | non | absent des coupes lues | - |
| Magenta | RER E | **non pour les quais** ; oui pour un niveau intérieur | plancher du **N-2 +43,83 NGF** (cote écrite, image floue, recoupée par le fond du passage +43,77 NGF et par l'échelle d'altitudes de la fig. 8). Voûte du RER E sans cote : extrados mesuré vers 36,6, intrados vers 33,0 (mesure, pas cote). Sol 55,00 NGF | JNGG 2026 fig. 2 et 8 |

## Ce que les coupes disent de l'intérieur

- **La Défense.** Quai au « Niveau L » (lettres des niveaux du CNIT ; l'Ae cite aussi A, C et F). Dans l'avant-gare Est :
  deux grandes voûtes, chacune avec une voie côté extérieur (V2 et V1) et une moitié de quai côté intérieur, séparées par
  une galerie centrale, haute à la coupe A (remontée des escaliers mécaniques). C'est la « culée centrale » de l'Ae.
  Bord de quai à 1,6525 m de l'axe de voie, vide de 2,30 m sous la dalle de quai. Corps principal (diapositive 6) :
  mezzanine continue au-dessus du quai, reliée par escaliers mécaniques et escaliers fixes ; un escalier mécanique monte
  de chaque avant-gare ; au-dessus, la dalle de transfert, puis trois niveaux de parking, « EXPOSITIONS » et « MAIL »
  du CNIT. Têtes de puits de piliers à 41,94 NGF, dessus de la dalle de transfert à 44,04 (lecture floue). Quai
  légèrement en pente vers l'est (0,06 m entre les coupes A et B). Nappe de calcul : eaux hautes +30,3, basses +26,2 NGF,
  au-dessus du quai : ouvrage étanche.
- **Porte Maillot.** De gauche à droite : parking du Palais des congrès (planchers N-1 à N-6 cotés de 34,95 à 22,57),
  hall Eole entre parois moulées (planchers intermédiaires, fond en voûte inversée, deux dalles de quai latérales),
  double voûte peu profonde (voie à 27,04 IGN 69), tunnel du RER A plus bas. L'axe du RER A est dessiné à peu près au
  niveau des quais Eole, sans cote. Colonne géologique et niveaux de nappe cotés (crue centennale 26,83, étiage 21,90).
- **Magenta.** Émergence voyageurs rue de l'Aqueduc, puis N-1, N-2 et N-3 empilés au-dessus de la voûte du RER E, sur
  son flanc nord ; le passage projeté part du N-2 (plancher 43,83, fond du passage 43,77, pente de 3,9 % vers l'ouest).
  Un escalier de secours est dessiné au N-1 avec l'inscription « 43.50 - 46.00 », objet non dit. Les cotes des planchers
  N-1 (vers 46-47) et N-3 (vers 40) sont dessinées mais illisibles.

## Doutes et choix

1. **Référence implicite.** Sur la coupe IESF, les cotes de quai n'ont pas de « NGF » collé au chiffre. Je les tiens pour
   NGF parce que la même coupe écrit trois niveaux d'eau en NGF avec des valeurs du même ordre. Même raisonnement pour
   35,40 et -12,50 (Ae fig. 4), contrôlé par la cohérence de l'échelle verticale (34,5 px/m, écart de 0,3 m au plus sur
   les autres cotes).
2. **25,401** : un caractère illisible suit le dernier chiffre, d'où `citation_verifiee: false` et une confiance de 0,6.
   **25,460** est net (confiance 0,75). Ces cotes sont dans l'avant-gare Est ; le quai est continu sur 225 m et la pente
   mesurée entre A et B est faible, donc le quai au centre de la gare ne devrait pas s'écarter de plus de quelques
   décimètres. Ce n'est pas écrit.
3. **État et sigma.** Les gares sont ouvertes depuis, mais les documents sont des documents de projet ou de chantier :
   j'ai mis `projected` pour les ouvrages Eole, comme le veut la règle, avec la majoration de 10 % (2,5 m sur 25,46). Cette
   majoration n'a pas de sens pour une altitude NGF : la note de chaque fait donne l'incertitude propre de la cote (de
   1 à 5 cm). Les ouvrages existants (sol, géologie, nappe, M1, Magenta, puits Saint-Vincent) sont en `existing`, sans
   majoration. Le Documentaliste avait mis 27,04 et 35,40 en `projected` : je les passe en `existing`.
4. **27.04 IGN 69** : le chiffre est sur le trait du plancher entre les quais portés, donc niveau de voie (rail ou
   plateforme), pas niveau de quai. L'ouvrage n'est pas nommé ; je l'attribue à la ligne 1 d'après sa position, avec une
   confiance de 0,55.
5. **Puits Saint-Vincent** : les cotes de la fig. 8 (22,13 ; 37,32 ; 28,62) et les profondeurs du texte (33,60 ; 16,70 ;
   26,32) ne se recoupent pas exactement (écarts de 0,8 et 1,7 m sur les galeries). Les deux versions sont gardées.
6. **Hors gare** : coupe 03 au PK 9+031, à environ 375 m à l'est de l'axe CNIT (PK 9+405,970) : sommet des tunnels à
   +21,19, sol à environ 52,1. Le tunnel y est donc environ 4 m sous le quai de la gare. C'est cohérent avec une ligne
   qui descend vers Paris.
7. **Non lu** : diapositives IESF 31, 35 et 36 (entonnement Ouest et dispositifs de suivi), qui portent quelques cotes
   de tunnel mais pas de cote de gare. Aucune source inaccessible.

## À retenir pour la suite

- La Défense dispose d'une cote de quai écrite : **+25,46 m NGF** (IESF 2020, diapositive 21). Elle est à faire
  contrôler par le Vérificateur avant d'en faire un ancrage (D-021, point 4).
- Pour Porte Maillot RER E, il faudrait l'étude d'impact Eole de 2018 ou le dossier loi sur l'eau, p. 122, en meilleure
  définition (déjà sur `reports/to_download_by_l_user.md` pour l'étude d'impact).
