# Topologue des voies : pôle Châtelet - Les Halles (lot `clh`)

Date : 2026-12-12. Sortie : `data/interim/topologist/clh.json`. Sources déclarées : `data/interim/new_sources/topologue_clh.yaml`.
Rien n'a été écrit dans `data/canonical/` ni dans `data/interim/model/`. Aucun téléchargement, aucune requête Overpass.

## 1. Résultat en bref

- **RER : tout est attesté par OSM, rien n'est supposé.** Les 7 voies à quai, les 4 quais, 12 communications et 17 aiguillages sont dans OSM ; l'ordre est-ouest 1A, quai 1, 1B, 3, quai 3, Z, quai 4, 4, 2B, quai 2, 2A est vérifié par la géométrie.
- **Le RER B peut emprunter les voies du RER D dans les deux sens** avec les seules ways OSM : aucune communication B/D supposée n'est nécessaire.
- **Métro : OSM ne porte aucun appareil de voie.** 6 éléments supposés sont publiés (500 m, connus par Wikipédia).
- **Ordre vertical : 21 relations**, dont 16 appuyées sur un texte Wikipédia. Le `layer` OSM est indéterminé ou faux dans 4 cas, tous autour de la ligne 4.
- **Deux constats de l'audit OSM sont à corriger** : la ligne 11 a bien des quais dans OSM, et les deux tronçons M7 « isolés » sont la seconde voie principale.

## 2. RER

### Voies à quai (d'est en ouest)

| voie | way(s) le long du quai | point d'arrêt (ref OSM) | lignes | sens | écart à l'axe (m, est +) |
|---|---|---|---|---|---|
| 1A | 135681294 | 3190768000 (1A) | A | nord vers sud (vers Gare de Lyon) | +47,4 |
| 1B | 667743424, 540442123 | 3190767999 (1B) | B | nord vers sud (vers Saint-Michel) | +27,9 |
| 3 | 667743423, 330993925 | 3190767998 (3) | D ; B en situation perturbée | nord vers sud | +23,5 |
| Z | 540442121 | 3380425728 (3Z), 5895999713 (4Z) | D | réversible | +12,0 |
| 4 | 585900401 | 3190767997 (4) | D ; B en situation perturbée | sud vers nord | +0,4 |
| 2B | 432812204 | 3190767996 (2B) | B | sud vers nord (vers Gare du Nord) | -3,8 |
| 2A | 256833481 | 3190767995 (2A) | A | sud vers nord (vers Auber) | -24,1 |

Méthode : axe principal des quatre quais OSM (azimut -12,9°), cinq coupes perpendiculaires de -80 m à +80 m ; l'ordre est identique sur les cinq. Les quais 1 à 4 s'intercalent comme attendu. L'affectation voie / ligne / sens vient des relations de ligne OSM et de la section « Quais » de la page Wikipédia de la gare.

### Communications B / D

| id | côté | way | de | vers | nature |
|---|---|---|---|---|---|
| S1 | sud | 330993934 | voie B montante (depuis Saint-Michel) | voie 4 | `service=crossover`, 74 m |
| S2 | sud | 330993933 | voie 3 | voie B descendante (vers Saint-Michel) | `service=crossover`, 67 m |
| N1 | nord | 330993925 | tronc commun (depuis Gare du Nord) | voie 3 | branche de la bifurcation 3380233378 |
| N2 | nord | 541635239 | voie 4 | tronc commun (vers Gare du Nord) | branche de la convergence 3380233377 |

Côté nord, B et D partagent les deux voies du tunnel vers Gare du Nord : la liaison B/D est la bifurcation elle-même, sur des voies courantes de la ligne D, et non une way `service=crossover`. Côté sud, les tunnels sont distincts et la liaison passe par deux communications. Chemins contrôlés dans le graphe orienté : B montant par la voie 4 (256833480, 330993934, 585900401, 541635239, 330993923) et B descendant par la voie 3 (256833478, 330993925, 667743423, 1465286298, 330993933, 330993924).

Les 8 autres communications (voie Z côté sud S3, S4 ; voie Z côté nord N3, N4, N5 ; A/B côté nord N6, N7 ; N8 entre les deux voies du tronc commun, hors emprise) sont dans le JSON.

### Aiguillages

- 17 nœuds `railway=switch`, tous rattachés aux voies qu'ils relient (6 côté sud, 11 côté nord).
- 1 aiguillage déduit : le nœud 3380233350, commun à trois ways (1B, S2, tunnel B vers Saint-Michel), n'a pas le tag `railway=switch`.
- Les nœuds 3380425745 et 3380425758 (extrémités de la voie Z) portent chacun trois branches : un nœud OSM y vaut au moins deux appareils réels.
- Aucun aiguillage RER supposé.

## 3. Métro

| ligne | station | dans l'emprise pilote | ways des voies à quai | quais OSM | level quais / voies | layer voies |
|---|---|---|---|---|---|---|
| M1 | Châtelet | oui | 525012821 (nord), 531018896 (sud) | 394652572, 591790618 (surfaces) ; 330978942, 330978943 (bords) | -2 / -2 | -2 |
| M4 | Châtelet | oui | 605581742, 576319285 (ouest) ; 576319355, 1445819586, 576319354 (est) | 330978940, 330978941 | -3.5 / -3.5 ou absent | -3, -2, -4 |
| M4 | Les Halles | oui | 605581740, 605581742 (ouest) ; 1445819584, 1445819585, 576317671 (est) | 331602720, 331602721 | -2 / -2 | -3 |
| M7 | Châtelet | **non** | 49993490 (une way pour deux voies) | 330993920, 330993922 | -1 / absent | -3 |
| M11 | Châtelet | **non** | 1244037168, 1449404795, 1244037169, tiroir 321058969, raccords 1244037171, 1244037172 | 566440014, 566440015 | -2 / absent | -3, -2 |
| M14 | Châtelet | oui | 445446055, 1229873148 | 567437776, 567437777 | -5 / -5 | -6 |

Points à retenir :

- **Les stations M7 et M11 de Châtelet sont au sud de l'emprise pilote** (132 m et 40 à 50 m sous sa limite sud). L'audit OSM en concluait « M11 sans quai » : les quais existent (ways 566440014 et 566440015, `level=-2`), ils sont seulement hors de la découpe.
- Les quais M7 de Châtelet (330993920, 330993922) sont attribués à tort à « M4;M7 / Cité » dans `network_platforms` (attribution par proximité).
- Aucun nœud `railway=switch` de métro dans le pôle. Trois jonctions du terminus M11 sont déduites de la topologie (nœuds 11563929744, 11563929745, 11563929678).
- Aucun raccordement entre les cinq lignes de métro : Wikipédia le dit, OSM ne montre aucun nœud commun.
- Manques par rapport aux textes : voie de garage centrale M7 entre Pont Neuf et Châtelet ; au terminus M11, 5 voies de garage sur les 6 décrites (un seul tiroir tracé sur trois, ouvrage d'avant-gare à trois voies absent).
- Trois ways M4 à Les Halles portent une note OSM « voie à déplacer » (tracé de la station d'avant 1977), alors que les quais OSM les longent à 1,4 m.

## 4. Ordre vertical

Du haut vers le bas, secteur Rivoli : M1, M4, M14. Secteur Seine : M7 et M11 (terminus et garages), M4, M14, RER B.

| dessus | dessous | preuve | layer OSM | confiance |
|---|---|---|---|---|
| M1 | M14 | Wikipédia (Châtelet, Ligne 14) | -2 / -6, d'accord | 0,95 |
| M1 | M4 | Wikipédia (Ligne 4, Ligne 1) | -2 / -2, indéterminé | 0,9 |
| M4 | M14 | Wikipédia (Ligne 14) | -2 / -6, d'accord | 0,9 |
| M11 (tiroir, garages) | M4 | Wikipédia (Châtelet) | -2 / -2, indéterminé | 0,9 |
| M11 | M14 | Wikipédia (Ligne 14) | -3 / -4, d'accord | 0,95 |
| M7 | M4 | Wikipédia (Ligne 4) | -3 / -2, **contraire** | 0,8 |
| M7 | M14 | Wikipédia (Ligne 14, Ligne 7) | pas de croisement en plan dans le pôle | 0,85 |
| M14 | RER B (deux tunnels) | Wikipédia (Ligne 14) | -4 / -5 et -6, d'accord | 0,9 |
| M1 | RER A, B, D | Wikipédia (Ligne 1) | -2 / -4 à -6, d'accord | 0,95 |
| M1 | M7 (vers Louvre) | Wikipédia (Ligne 7) | -2 / -3, d'accord | 0,9 |
| M4 (Les Halles) | RER (tête nord) | layer et level OSM seuls | -3 / -5, 18 croisements | 0,8 |
| M11, M7 | RER au sud de la gare | layer OSM, transitivité des textes | d'accord | 0,7 à 0,85 |
| RER A voie 2A | RER B | layer OSM seul | -4 / -5 et -6 | 0,6 |
| RER D | RER B descendant | layer OSM seul | -4 et -5 / -6 | 0,6 |
| RER B+D (tronc) | RER A voie 1 (nord) | layer OSM seul | -5 / -6 | 0,6 |
| Seine | M4, RER B | Wikipédia + tunnel OSM sous le polygone du fleuve | sans objet | 0,99 |
| Forum, salle d'échanges (-4) | quais et voies RER (-5) | Wikipédia + level OSM | d'accord | 0,95 |

Désaccord M7 / M4 : OSM donne la ligne 4 au-dessus de la ligne 7. Les deux valeurs sont gardées dans le JSON ; le texte est retenu (la ligne 4 passe sous trois lignes puis sous le fleuve, à 24 m de la rive). **Le `layer` OSM de la ligne 4 au sud de Châtelet ne doit pas servir à ordonner les ouvrages.**

## 5. Les deux tronçons M7 isolés (576298636, 576298610)

Ce sont deux morceaux consécutifs (334 m + 369 m, nœud commun 5527702544) de la **seconde voie principale de la ligne 7**, côté Seine, tracée en doublon de part et d'autre de Pont Neuf. Dans ce secteur OSM représente les deux voies par une seule way (49993490, 576298604, 576298615, membres de la relation) ; le doublon n'a jamais été raccordé ni ajouté à la relation.

Indices : écart constant de 4 à 7 m à la way principale sur 703 m ; point d'arrêt « Pont Neuf » (5527702556) posé dessus ; elle longe le quai sud de Pont Neuf quand la way principale longe le quai nord ; mêmes tags que la ligne, sans `service`. Ce n'est ni un raccordement, ni la voie de garage centrale (qui est un troisième objet, absent d'OSM). Le modèle les a déjà rattachés par un lien supposé de 4,8 m (D-008) ; l'extrémité est reste en impasse 88 m avant Châtelet. Confiance 0,85.

## 6. Part de supposé

| ligne | longueur OSM (m) | éléments supposés | longueur supposée (m) | part | source du supposé |
|---|---|---|---|---|---|
| RER A, B, D | 6 501 (emprise pilote) | 0 | 0 | 0 % | sans objet |
| M1 | 1 980 | 0 | 0 | 0 % | sans objet |
| M4 | 2 605 | 0 | 0 | 0 % | sans objet |
| M7 | 1 748 | 1 voie de garage, 2 aiguillages | 100 | 5,4 % | Wikipédia (ordre de grandeur du texte) |
| M11 | 1 194 | 5 voies de garage, aiguillages non dénombrés | 400 | 25 % | Wikipédia ; 80 m par voie par heuristique |
| M14 | 2 223 | 0 | 0 | 0 % | sans objet |
| **pôle** | **16 251** | **6** | **500** | **3,1 %** | Wikipédia |

Longueurs métro mesurées sur le pôle étendu au sud (jusqu'à y = 6 862 000). la voie de garage M7 et les voies de garage M11 ne sont pas placées.

## 7. Lecture privée (retirée de la version publiée)

Un plan de voies sous droits a été consulté en lecture seule pour ce pôle. Ce qui en avait été déduit a été retiré de la version publiée du dépôt, avec le détail de cette lecture (décision D-018). Aucun tracé, aucune coordonnée, aucune image n'en avait été repris.

## 8. Sources inaccessibles

Aucune. Les dix pages Wikipédia utilisées étaient déjà en cache (pages `/wiki/`). Overpass n'a pas été interrogé.

## 9. Doutes

1. (point retiré de la version publiée : il portait sur la lecture privée)
2. (point retiré de la version publiée : il portait sur la lecture privée)
3. Trois relations RER / RER et la relation M4 / RER à Les Halles ne reposent que sur le `layer` OSM, dont on a vu qu'il est faux ailleurs.
4. Le tracé M4 à Les Halles est signalé douteux par OSM lui-même (quelques dizaines de mètres).
5. « Trois lignes de métro » sous la ligne 1 et au-dessus de la ligne 4 : les pages ne les nomment pas ; j'ai retenu 4, 14, 11 pour la première et 1, 11, 7 pour la seconde, par recoupement avec la page de la ligne 14.
6. Azimut de la gare : 13° à l'ouest du nord selon OSM, « environ cinq degrés » selon Wikipédia.
7. La voie 4 porte un second point d'arrêt sans `ref` (11576177957).
8. Longueur des voies de garage M11 : inconnue, 80 m par voie est une valeur type.

## 10. Choix d'ambiguïté

- Côté nord, les branches de bifurcation N1 et N2 sont comptées comme liaisons B/D bien qu'elles ne soient pas taguées `service=crossover`.
- La voie Z est affectée à la ligne D (usage décrit), bien qu'un train B puisse physiquement y accéder par le nord.
- Désaccord M7 / M4 : texte retenu, valeur OSM conservée et signalée.
- La voie de garage M7 est marquée republiable (son existence vient de Wikipédia).
- Le pôle est pris plus large que l'emprise pilote, vers le sud, pour inclure Châtelet M7 et M11.

## 11. Suites proposées

- Étendre l'emprise pilote au sud jusqu'à la Seine (latitude 48,8563 environ) pour y faire entrer Châtelet M7 et M11.
- Corriger l'attribution des quais 330993920 et 330993922 (M7 Châtelet).
- Traiter 576298636 et 576298610 comme voie principale parallèle de la ligne 7.
- Ne pas convertir en altitude le `layer` OSM des lignes 4, 7 et 11 dans le pôle ; utiliser les relations « au-dessus de » du JSON comme contraintes.
