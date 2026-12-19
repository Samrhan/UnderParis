# Essais A et B : jugement contre le critère écrit avant, et critère du calcul d'ensemble

Je n'ai lancé aucun calcul d'altitudes. Le jugement repose sur les sorties suivantes :
- R0 : `reports/cross_validation.json` et `data/interim/model/` ;
- R1 : `scratchpad/essai_ecarts` ;
- A : `scratchpad/trials/A_ecarts_gardes` ;
- B : `scratchpad/trials/B_ecarts_gardes_levee`.

Les chiffres ont été relus dans les `cross_validation.json`. Les altitudes, pentes et séparations ont été
recalculées à partir des `z_rail.parquet` et `crossings.parquet` des essais. Les quatre calculs ont la même
empreinte d'appuis (f67f9a3d69163f5a, 174 appuis) et les mêmes 10 écarts, ec_001 à ec_010 : ec_011 n'y est pas.

## A. Jugement point par point (critère de `croisement_rer_a_m14.md`, ensemble E + G + L = calcul B)

| Mesure | R0 | R1 (E) | A (E + G) | B (E + G + L) |
|---|---|---|---|---|
| Erreur médiane ajustée (m) | 2,0288 | 2,0288 | 2,0678 | 2,0787 |
| Erreur moyenne (m) | 2,856 | 2,896 | 2,900 | 2,878 |
| Biais (m) | +0,015 | −0,028 | −0,031 | +0,049 |
| Facteur sigma | 1,417 | 1,425 | 1,423 | 1,415 |
| Croisements retirés | 4 | 4 | 4 | 4 |
| Violation dure max (m) | 5e−8 | 1e−7 | 1e−7 | 5e−8 |

1. **Médiane au plus 2,079 (R0 + 0,05 = 2,07876).** B = 2,07867 : passe, avec 0,0001 m de marge, soit à la
   précision près. A = 2,0678 passe.
2. **Moyenne au plus 2,906 ; biais sous 0,30 ; facteur au plus 1,72.** B passe (2,878 ; +0,049 ; 1,415). A passe
   aussi.
3. **Aucun contrôle de réalisme violé ; retraits au plus 4.** Les retraits sont à 4 : passe. Les contrôles de
   réalisme n'ont pas été joués : ce point n'est **pas établi**. Voici ce qu'on en sait sans la chaîne.
   - Les pentes, la garde sous le sol, les croisements, les escaliers et la garde sous l'eau sont des inégalités
     dures du solveur. Violation dure maximale dans B : 4,5e−8 m. Elles tiennent donc pour le rail.
   - Pente maximale recalculée sur les segments de plus de 5 m, à moins de 700 m du croisement levé :

     | Ligne | Pente admise | R0 | A | B |
     |---|---|---|---|---|
     | M14 | 5 % | 2,49 % | 2,64 % | 2,27 % |
     | RER A | 3 % | 3,00 % | 3,00 % | 1,36 % |

     Dans R0 et A, le RER A est **en butée à la pente maximale** près du croisement : la garde du `layer` le tient en
     haut. Dans B, il ne l'est plus.
   - Les contrôles qui dépendent de l'export (niveaux des pôles, quais) ne se jugent pas sans la chaîne.
4. **Au croisement levé, au moins 5,75 m entre les rails.** Dans B, moyenne des quatre croisements : M14 à 11,42 m,
   RER A à 4,49 m (3,81 à 5,17), soit **6,93 m, ligne 14 dessus**. Passe. Tu lisais 11,44 et 4,57, soit 6,87 m : la
   différence vient du mode d'interpolation, et la conclusion ne change pas. Dans A, la garde type est tenue juste,
   à −5,76 m (M14 à 5,2, RER A à 11,0).
5. **Gardes réduites tenues.** 21 croisements, écarts ec_003, 006, 008, 009 et 010. Le minimum de (séparation −
   garde réduite) vaut 0,000 dans A et dans B. Passe.
6. **Écarts à moins de 2 sigmas.** Passe dans A et dans B. Le plus fort est ec_006 à −1,72 dans les deux. ec_004 est
   à −1,52 dans A et à +0,07 dans B.
7. **Aucune station ne doit empirer de plus de 2 m par rapport à R0, sauf raison écrite.**
   - A : saint_lazare M14 empire de 2,57 m (−7,60 → −10,17) et haussmann_saint_lazare RER E de 2,39 m (−0,57 →
     −2,97). C'est le mécanisme du critère, qui devait disparaître avec L : **A échoue au point 7**.
   - B : ce mécanisme a disparu. saint_lazare M14 s'améliore de 3,44 m (→ −4,16) et haussmann_saint_lazare RER E
     passe à +2,05 (|e| +1,48, sous le seuil). Mais deux autres stations empirent de plus de 2 m :
     madeleine M14 de 2,09 m (+0,70 → +2,79) et charles_de_gaulle_etoile RER A de 2,07 m (−2,12 → −4,19).
     Le point 7 dépend donc de la « raison écrite ». Les éléments sont ci-dessous ; je ne conclus pas.

**Madeleine M14 (+2,79 dans B).** Appui publié : 8,05 ± 1,42 (cp_m10m14_055, source Mérimée).
- La validation croisée retire Madeleine. La ligne 14 n'y est plus tenue que par les autres contraintes :
  - au nord, l'appui de Saint-Lazare, ap_006 : 13,82 ± 2,42 (étude d'impact Eole 2018, profondeur 19,18, repère non
    écrit) ;
  - ec_008 (M14 − RER E = 9,23 m) ;
  - et, au-delà, la courbure a priori.
- Dans R0 et A, la garde du `layer` au croisement levé tirait la ligne 14 vers le bas : 5,2 m au croisement et 6,6 m
  au nœud de station de Saint-Lazare dans A. Cela rapprochait par accident la prévision de Madeleine (+0,70 dans R0,
  −1,79 dans A).
- Dans B, rien ne tire plus vers le bas. La prévision suit l'appui écrit de Saint-Lazare, puis descend vers le sud
  avec la courbure.
- Les deux cotes écrites (13,82 et 8,05, à 606 m l'une de l'autre) impliquent environ 0,95 % de pente, permis. Sans
  Madeleine, la forme a priori ne descend pas assez vite.
- En résumé, la montée repose sur des cotes écrites (ap_006, et ec_008 avec l'appui RER E d'Haussmann - Saint-Lazare,
  1,08 ± 2,5, tiré de Wikipédia). La forme du profil entre les deux stations ne repose sur aucun document.

**Étoile RER A (−4,19 dans B).** Appui publié : cote du supplément de 1965, histolab_ratp_per001_196505.
- La validation croisée retire toute la station Étoile (M1, M2, M6, RER A). ec_001 à ec_003 relient les lignes
  d'Étoile entre elles, mais ne donnent aucune altitude absolue.
- Le RER A d'Étoile est alors tenu à l'ouest par La Défense (ap_005), à l'est par Saint-Augustin (ec_004 avec l'appui
  M9 et_004) et par Auber (2,36 ± 1,12).
- Dans A, la garde du `layer` tenait le RER A au moins à 11 m au croisement, en butée à 3 % de pente : toute la
  partie est était relevée.
- Dans B, le RER A est vers 4,5 m au croisement, ec_004 est respecté (+0,07 sigma au lieu de −1,52), et
  l'extrapolation vers Étoile, à 2 km, descend d'environ 2 m.
- Le mécanisme repose sur un écart écrit vérifié (ec_004 : rails 23,00 et 6,40 sur la même coupe des notices RER de
  1965 et 1967, projet) et sur deux appuis écrits. Aucun élément sans document ne l'explique. C'est le résultat de A
  qui était aidé par la garde du `layer`, qui n'est pas un document.
- L'erreur grandit donc parce que la courbure a priori sur 2 km ne reproduit pas la cote d'Étoile quand Étoile est
  retirée. Avec ses appuis, Étoile reste à 31,6 m dans A comme dans B.

**Attribution (pour mémoire).**
- Effet de E (R1 − R0) : médiane 0, moyenne +0,040. Il fait empirer saint_lazare M14 (−2,56) et haussmann RER E
  (−2,37).
- Effet de G (A − R1) : médiane +0,039, moyenne +0,004. C'est G qui porte l'essentiel de la hausse de la médiane.
- Effet de L (B − A) : médiane +0,011, moyenne −0,022, biais +0,080. saint_lazare M14 gagne 6,0 m. Madeleine M14 perd
  4,6 m par rapport à A, mais seulement 2,09 m en valeur absolue par rapport à R0. Étoile RER A perd 2,07 m.

**Bilan sans arranger.**
- B passe les points 1 (à 0,0001 m près), 2, 4, 5 et 6.
- Le point 3 n'est pas établi : il faut jouer les contrôles.
- Le point 7 dépend du jugement sur la « raison écrite » pour Madeleine M14 et Étoile RER A.
- A échoue au point 7.

## B. Critère du calcul d'ensemble, écrit avant qu'il tourne

Éléments :
- **S** : les nouveaux appuis. `pipeline.inference.anchors` est rejoué : sm_001 remplace cn_081 (Saint-Michel
  RER C), sm_002 ajoute Saint-Michel RER B, sm_003 ajoute Cluny M10. L'empreinte change.
- **E** : ec_001 à ec_011. ec_011 est nouveau dans un calcul.
- **G** : les gardes réduites, recalculées à partir de E. ec_011 peut réduire celles de Gare de Lyon.
- **O** : les 19 ordres écrits vérifiés, avec les candidats de la nuit qui auront un verdict « accord ».
- **L** : la levée M14 × RER A, si tu la retiens.

**Incompatibilité à trancher avant de lancer.** Si or_055 (RER A au-dessus de M14, phrase de Wikipédia) reçoit
« accord », les quatre croisements passent en source « texte », qui n'est pas levable (`SOURCES_LIFTABLE` : layer
seulement). `--lift-orders` n'y fera alors rien, en silence. or_055 « accord » et L s'excluent : il faut choisir l'un
ou l'autre.

**Ce qui est actif par défaut.** Dès qu'un verdict existe, E, G et O sont lus par défaut. Il n'existe aucune option
pour couper E ou O. Un calcul « nouveaux appuis sans les éléments nouveaux » est donc impossible sans modifier le
code : il faudrait une option `--sans-ecarts` ou `--sans-ordres-ecrits`, que je peux écrire avec ses tests si tu le
demandes. Sans elle, je propose la référence et l'attribution suivantes.

**Référence comparable.**
- On compare sur les stations communes à R0 et au calcul. Sont exclues saint_michel_notre_dame RER C (valeur
  changée), saint_michel_notre_dame RER B et cluny_la_sorbonne M10 (nouvelles).
- On recalcule la médiane, la moyenne et le biais de R0 et du calcul sur ce même ensemble, à partir du champ `detail`
  des deux `cross_validation.json`.
- Le facteur sigma et les retraits sont lus tels quels.
- L'effet de S sur les stations voisines (Saint-Michel, Châtelet, Luxembourg, Cluny, Odéon) est signalé à part.

**Seuils.** Le calcul est gardé si tout ce qui suit est vrai, par rapport à R0 sur les stations communes :
1. Médiane au plus médiane R0 + 0,05 m.
2. Moyenne au plus R0 + 0,05 m ; |biais| < 0,30 m ; facteur sigma au plus 1,72.
3. Retraits au plus 4, et aucun croisement d'un ordre écrit vérifié parmi eux (aucun « retire:texte » sur les
   croisements fixés par O). Contrôles de réalisme joués sur les sorties (au moins `pipeline.checks` après export),
   aucune violation.
4. Chaque écart à moins de 2 sigmas. ec_011 compris.
5. Chaque ordre écrit vérifié est tenu à ses croisements : séparation au moins égale à la garde, ou à la garde
   réduite. Avec L : au moins 5,75 m au croisement levé, dans un sens ou dans l'autre.
6. Aucune station commune n'empire de plus de 2 m, sauf mécanisme écrit et documenté comme au § A.
7. Pour information, non jugé :
   - les appuis de Saint-Michel respectés à moins de 2 sigmas dans le calcul complet ;
   - leur erreur en validation croisée ;
   - Strasbourg - Saint-Denis (M8 et M9 encore à la même altitude, faute de croisement) ;
   - place de Clichy (or_040) ;
   - Madeleine et Étoile.

**Calculs et attribution, en deux créneaux au plus (deux calculs simultanés par créneau).**

Étape 0, avant de rejouer `anchors`. Figer les appuis actuels (ceux de R0) :
```
mkdir -p <dossier de travail>/essais/appuis_R0
cp data/interim/anchors.parquet data/interim/anchors_points.parquet <dossier de travail>/essais/appuis_R0/
uv run python -m pipeline.inference.anchors
mkdir -p <dossier de travail>/essais/appuis_S
cp data/interim/anchors.parquet data/interim/anchors_points.parquet <dossier de travail>/essais/appuis_S/
```
Tous les verdicts doivent être écrits avant de lancer : ils sont lus au démarrage. Le rapport du calcul en garde la
trace (`n_deviations`, `reduced_guards`, `written_orders`, `lifted_orders`).

Créneau 1 :
```
uv run python -m pipeline.inference.altitudes --anchors <dossier de travail>/essais/appuis_S --output <dossier de travail>/essais/T_ensemble
uv run python -m pipeline.inference.altitudes --lift-orders --anchors <dossier de travail>/essais/appuis_S --output <dossier de travail>/essais/T_ensemble_levee
```
- Le second calcul ne sert que si L reste possible, c'est-à-dire si or_055 n'a pas « accord ». Sinon, mettre à sa
  place le calcul du créneau 2.
- Effet de L = T_ensemble_levee − T_ensemble, même fichier d'appuis.

Créneau 2, seulement si T_ensemble échoue, ou pour savoir qui de S ou du reste a produit un effet :
```
uv run python -m pipeline.inference.altitudes --anchors <dossier de travail>/essais/appuis_R0 --output <dossier de travail>/essais/T_appuis_R0
```
Attribution avec les calculs déjà connus :
- **effet de S** = T_ensemble − T_appuis_R0 (mêmes éléments, appuis différents) ;
- **effet de O + ec_011 + candidats de la nuit** = T_appuis_R0 − A (mêmes appuis ; A = E10 + G) ;
- **effet de L** = T_ensemble_levee − T_ensemble.

L'élément dont l'effet franchit seul un seuil est désigné ; sinon c'est leur somme, et le rapport le dit.

Séparer O de ec_011 demanderait l'option `--sans-ordres-ecrits` (non écrite) ou un troisième créneau avec une copie
des verdicts. Je ne le propose que si l'effet O + ec_011 franchit un seuil.

## B'. Mise à jour après D-028 : calcul principal et calcul d'attribution

Cette section remplace l'« incompatibilité à trancher » et les créneaux de la section B. Les seuils 1 à 7 sont
inchangés.

**Changements depuis la section B.**
- **Suspension (D-028.1).** `or_055` est suspendu par `crossing_orders.SUSPENDED_ORDERS`. Le garde-fou se recalcule
  au démarrage du calcul, avec les appuis du dossier `--anchors` et les écarts vérifiés : 4,15 sigmas aujourd'hui.
  Si un nouveau jeu d'appuis le faisait passer sous 2 sigmas, le calcul s'arrêterait avec un message.
- **Levée (D-028.2).** La levée `rer_a_m14_saint_lazare` est active par défaut en production
  (`altitudes.LIFTED`, lu par `settings`). `--lift-orders` reste accepté. `--no-lifted` coupe la levée et
  `--no-suspension` coupe la suspension.
- **or_055 et la levée ne s'excluent plus.** Les croisements 237, 238, 648 et 649 reviennent à `layer_osm`, puis
  sont levés. C'est vérifié par un test sur le réseau réel.
- **or_062.** L'ordre est limité aux croisements 327 et 328 (voie de la boucle, `tracks`).
- **or_060.** La citation est corrigée.
- **or_016, or_023, or_053.** Ces ordres citent désormais leurs voies, sans changement de croisements.
- **Écarts nouveaux, candidats sans verdict.** ec_012 (Miromesnil) et ec_013 (Odéon, fichier
  `ecarts_profondeurs.jsonl`). Ils n'entrent que si le Vérificateur donne « accord » avant le lancement.

**Ce qui doit être prêt avant de lancer `pipeline.inference.anchors`.**
- Rien d'autre côté code : ordres, écarts, levée, suspension et appuis de Saint-Michel sont en place.
- Restent les verdicts que tu veux voir entrer, sur ec_012 et ec_013 et sur les ordres corrigés si tu en demandes
  un nouveau. Ils sont lus au démarrage de `altitudes` (pas de `anchors` pour les écarts et les ordres) : les écrire
  avant les créneaux suffit.
- Les sorties des pôles sont à rejouer après le calcul, pour les contrôles de réalisme (point 3).

**Commandes finales.**
```
mkdir -p <dossier de travail>/essais/appuis_R0
cp data/interim/anchors.parquet data/interim/anchors_points.parquet <dossier de travail>/essais/appuis_R0/
uv run python -m pipeline.inference.anchors
mkdir -p <dossier de travail>/essais/appuis_S
cp data/interim/anchors.parquet data/interim/anchors_points.parquet <dossier de travail>/essais/appuis_S/
```
Créneau 1 (deux calculs simultanés) :
```
uv run python -m pipeline.inference.altitudes --anchors <dossier de travail>/essais/appuis_S --output <dossier de travail>/essais/T_ensemble
uv run python -m pipeline.inference.altitudes --no-lifted --anchors <dossier de travail>/essais/appuis_S --output <dossier de travail>/essais/T_ensemble_sans_levee
```
- **T_ensemble** est le calcul principal : tout, avec levée et suspension. Il est jugé contre les seuils 1 à 7.
- **T_ensemble_sans_levee** sert à l'attribution. Effet de L = T_ensemble − T_ensemble_sans_levee.
- Dans T_ensemble_sans_levee, or_055 reste suspendu : les croisements gardent la garde `layer` (M14 sous le RER A),
  comme dans l'essai A.

Créneau 2, seulement si T_ensemble échoue (attribution de S contre le reste) :
```
uv run python -m pipeline.inference.altitudes --anchors <dossier de travail>/essais/appuis_R0 --output <dossier de travail>/essais/T_appuis_R0
```
- Effet de S = T_ensemble − T_appuis_R0.
- Effet de O + écarts nouveaux + suspension = T_appuis_R0 − B, à lire avec prudence : B n'avait ni O ni ec_011.

Vérifier dans chaque `cross_validation.json` que `lifted_orders` et `suspended_orders` sont présents comme
prévu, et dans `adjustment.md` la ligne « Ordres écrits suspendus ».

## C. Analyse du calcul d'ensemble T (partielle, 2026-12-14)

Point 1 seulement, sans nouveau calcul. Les points 2 à 4 sont à traiter par un agent neuf.

- Ce sont de vrais croisements. La voie OSM `982235400` est la ligne 13 elle-même, pas un raccordement : relation
  de ligne, aucun `service`, sans sens unique, `layer` « -1;-3 », 138 m. Les deux voies `677923104` et `677923266`
  sont les deux sens de la ligne 6 (`layer` -2, sens unique, aucun `service`).
- Le texte et OSM disent la même chose. La phrase de `or_007` (fait `v4_m13_f020`, Wikipédia) est citée dans
  l'inventaire : « ligne 6 passant au-dessus de celui de la ligne 13 », sans lieu plus précis que Montparnasse. Les
  `layer` d'OSM donnent aussi la ligne 6 au-dessus. Aucune cote écrite ne contredit cet ordre : pas de motif de
  suspension au sens de D-028.1.
- Les deux croisements sont intenables de peu (0,57 et 0,30 m). Ils sont retirés en passe 1. La solution finale ne
  porte donc plus la garde : ligne 6 vers 42,5 m, ligne 13 vers 42,0 m.
- Rien de documenté ne retient la ligne 13 à Montparnasse :
  - rail 41,66 m (interpolé) contre 35,3 m pour l'a priori (gabarit de profondeur type + rang de `layer`) ;
  - sol 48,2 m, soit 6,5 m de profondeur ;
  - aucun appui ;
  - voisines : Gaîté 46,6 m (heuristique, sol 60 m) au sud, Duroc 24,7 m au nord.
- La ligne 6 est tenue sous son appui. Station à 42,66 m contre 44,3 ± 1,0 (`gc42_a_010`), pente maximale 33,2 ‰.
  Voisines : Pasteur 40,64 (appui 38,6), Edgar Quinet 46,89 (appui 47,54).
- Une autre voie M13 à vérifier : `982027038` (`layer` -2, 427 m) passe à 3 m du point. Ce n'est pas le même tronçon.
- Non établi : quelle contrainte rend l'écart plus cher que la pénalité. Il faut résoudre ce sous-problème, ou lire
  les multiplicateurs.
- Remède envisagé, ni appliqué ni testé : ni faux croisement, ni ordre à limiter, ni suspension. Garder `or_007`.
  Chercher pourquoi la ligne 13 reste au-dessus de son a priori (lissage entre Gaîté et Duroc, ou un ordre voisin).

## D. Diagnostic du calcul T et correctifs (2026-12-14, suite de C)

Sous-problèmes résolus en mémoire avec les réglages de T (appuis `appuis_S`, multiplicité, levée, suspension,
13 écarts, gardes réduites). Aucun calcul complet. Scripts dans
`<dossier de travail>/diagD/`.

### D.1 Montparnasse : ce qui tient la ligne 13 vers 42 m

- **Cause : un défaut de topologie, pas un a priori ni le lissage.** La voie M13 `982027038` (un sens de la
  ligne 13, `layer` -2) partage dans OSM deux nœuds avec les deux voies de la ligne 6 : `10271553601` avec
  `677923104`, `10271553600` avec `677923266`. Le graphe en faisait une jonction. Un sens de la ligne 13 était donc
  cloué à l'altitude de la ligne 6, au croisement même.
- **Chaîne lue sur les multiplicateurs de la passe 1.** Les quatre croisements intenables sont à 5 000, la
  pénalité. La chaîne de pentes maximales M13 (50 ‰) qui part du nœud partagé est à 10 000 (deux croisements) :
  voies `982027038`, `969231815`, `683304845` et `982235400`. Rien d'autre ne porte d'effort notable : sol au plus
  30, eau au plus 6.
  - La séparation possible au croisement est plafonnée par des contraintes dures (pente plus nœud commun) à
    5,18 m et 5,45 m. Le plafond n'est pas une affaire de prix : retirer ou pénaliser plus fort n'y change rien.
  - D'où le retrait dès la passe 1, pour 0,57 et 0,30 m, avec la tolérance de 0,05 m.
  - Gaîté (46,6 m) et l'a priori (35,3 m) ne sont pas en cause : ils suivent.
- **Même défaut ailleurs : 34 nœuds.**
  - M1 × M9 à Franklin D. Roosevelt : 2 nœuds.
  - M4 × M12 à Marcadet - Poissonniers : 1 nœud.
  - M6 × M13 à Montparnasse : 2 nœuds.
  - M8 × M9 sous les Grands Boulevards (Bonne Nouvelle, Grands Boulevards, Strasbourg - Saint-Denis) : 29 nœuds.
    Ce sont deux voies superposées, dessinées sur des nœuds communs. C'est l'explication de « M8 et M9 encore à la
    même altitude » (B.7).
- **Remède 1, général : le graphe dédouble ces nœuds.** Code : `rail_graph.split_crossed_nodes`, tests
  `tests/test_graph_crossed_nodes.py`.
  - Critères, tous requis : lignes disjointes, chacune traverse le nœud (deux arêtes), aucune voie de service. Un
    raccordement, une voie de service ou un tronc commun (`RER B;RER D`) restent des jonctions.
  - Les identifiants neufs sont alloués après la densification. Rejoué hors dépôt, le graphe est identique au bit
    près, à ceci près :
    - 34 nœuds ajoutés ;
    - 67 segments réaccrochés ;
    - 4 zones de quai où un nœud partagé est remplacé par son double : Bonne Nouvelle M9, Grands Boulevards M9,
      Strasbourg - Saint-Denis M9, Marcadet M4.
  - Les points d'arrêt posés sur un nœud dédoublé suivent leur ligne.
- **Remède 1 bis : les croisements sur deux nœuds confondus sont détectés.** Code : `altitudes.merged_crossed`,
  appelé par `crossings()`. Il faut un angle d'au moins 20°, donc rien entre deux voies superposées
  parallèles.
  - Ces croisements sont ajoutés en fin de table : les numéros 0 à 799 ne bougent pas (`LIFTED_ORDERS`, rapports).
  - 8 croisements nouveaux : 800 et 801 (M1 au-dessus de M9, FDR), 802 (M4 au-dessus de M12, Marcadet), 806 et 807
    (M6 au-dessus de M13, `or_007`, texte).
  - S'y ajoutent 803 et 804 (M13 au-dessus de M14) et 805 (M2 au-dessus de M14), près de Saint-Lazare et d'Europe.
    Ce sont deux nœuds OSM distincts au même point, que `crosses` ne voyait pas. Leur ordre est donné par `layer`.
- **Remède 2 : un ordre écrit n'est plus jamais retiré.** Code dans `solve_with_withdrawals`, tests
  `tests/test_written_orders_non_removed.py`.
  - Un croisement de source « texte » (ordre écrit vérifié ou ordre du Topologue) reste élastique, à pénalité
    exacte, dans toutes les passes.
  - S'il n'est pas tenu à la passe finale, il est listé dans `info["ordres_ecrits_non_tenus"]` et dans
    `cross_validation.json` (clé `written_orders_non_held`).
  - Il est aussi annoncé par la ligne « !!! ORDRE ÉCRIT NON TENU » et en gras dans `adjustment.md`. Il n'est pas
    compté dans `withdrawals`.
  - Les ordres `layer` intenables sont retirés comme avant.
- **Risques.**
  - Pas d'infaisabilité : l'ordre reste élastique.
  - Un ordre écrit faux mais tenu de force tire ses voisines avec une force de 5 000. C'est voulu : il est affiché,
    à corriger dans le document ou dans l'ordre, pas dans le contrôle.
  - Le dédoublement change le graphe, ce qui demande de rejouer `rail_graph`. Tant que `altitudes` n'a pas tourné,
    `z_rail.parquet` (60 251 lignes) ne correspond plus à `rail_nodes` (60 285).
- **Effet, solution complète en mémoire (nouveau graphe, réglages de T).**
  - Passe 1 : 2 croisements intenables, 222 et 410 (M13 × M13 à La Fourche, déjà retirés dans R0). Aucun ordre
    écrit non tenu. Il reste donc 2 retraits.
  - Écarts : tous sous 2 sigmas. Le plus fort est ec_010 à −1,50.

  | Station | T | Nouveau calcul |
  |---|---|---|
  | Montparnasse M13 | 41,66 | 33,23 |
  | Montparnasse M6 (appui 44,3 ± 1,0) | 42,66 | 44,43 |
  | Gaîté M13 | 46,4 | 40,44 |
  | FDR M9 | 25,62 | 21,01 |
  | Marcadet M12 | 44,48 | 38,36 |
  | Grands Boulevards M8 / M9 | 23,36 / 23,36 | 26,52 / 21,95 |

  - En validation croisée, Montparnasse M6 passe de −4,61 (R0 et T) à +0,57.

### D.2 Point 6 : les trois stations qui empirent

Attribution par validation croisée en mémoire, avec les réglages de T, en rendant aux croisements en cause leur
ordre de R0 :

| Station | R0 | T | T sans l'ordre | Nouveau graphe |
|---|---|---|---|---|
| Oberkampf M5 | −2,76 | +4,84 | −2,75 (sans `or_032`) | +4,87 |
| Richelieu - Drouot M9 | −2,96 | −5,15 | −3,10 (sans `or_021` et `or_022`) | −5,23 |
| Point M12 à 600 m d'Assemblée nationale | −5,37 | −8,24 | −5,34 (sans `or_001`) | −8,23 |

Chaque déplacement vient d'un seul ordre écrit nouveau. Le dédoublement n'y change rien. Les trois ordres
s'appliquent aux croisements que leur phrase décrit : **aucune erreur d'application, rien n'est corrigé.**

- **`or_032`** (M5 au-dessus de M9, Wikipédia, ligne 9). La phrase relue en cache dit que la ligne passe
  au-dessus des lignes 3 et 11, puis sous la ligne 5 « dont le tracé est parallèle ».
  - Les croisements 523, 524, 525 et 527 sont à 236–256 m de République, vers Oberkampf. Ce sont ceux de la
    phrase. OSM les donnait en `layer_osm_contradictory`, dans l'autre sens.
  - Mécanisme : M3 à République (appui 23,52) ; M9 au-dessus de M3 (`or_027`, garde 5,75) ; puis M5 au-dessus de
    M9 (`or_032`, garde 5,75) à 240 m ; pente de M9 bornée. Résultat : M5 porté à 30,8 au croisement.
  - Même dans le calcul complet, Oberkampf M5 reste à +2,55 de son appui (1,4 sigma).
  - Doute : la garde type de 5,75 m entre deux tunnels « parallèles » qui se croisent sous un angle faible. Aucun
    écart écrit ne permet de la réduire.
- **`or_021` et `or_022`** (M4 au-dessus de M8 et de M9 à Strasbourg - Saint-Denis, Wikipédia : les lignes 8 et 9
  « franchissent la ligne 4 perpendiculairement et par en dessous »).
  - Croisements à 20–26 m du lieu : ce sont ceux de la phrase.
  - M8 et M9 y passent de 31,27 à 22,97. L'abaissement se propage vers l'ouest le long des Grands Boulevards.
  - Richelieu - Drouot M9 reste sous son appui même avec ses appuis (−3,76 dans T, −3,98 avec le nouveau graphe ;
    sigma 2,24).
- **`or_001`** (M8 au-dessus de M12 à Madeleine, 4 sources dont deux bulletins RATP : la ligne 12 « passe sous la
  ligne n° 8 »). Il s'applique au croisement 125, à 70 m.
  - Chaîne : M1 à Concorde (appui 27,38 ± 0,15) ; M1 au-dessus de M8 (`layer`) ; M8 au plus 21,6 ; M12 au plus
    15,25 à Madeleine.
  - Le point à 600 m (20,57) est plus haut que ses deux voisins : Concorde M12 à 17,9 et le point sous la Seine à
    13,5. Sans lui, le modèle ne peut pas le retrouver.
- **Charles-de-Gaulle - Étoile RER A** : connu (D-028), effet de la levée.

### D.3 Biais : de +0,03 à +0,20 m

Sur les 173 stations communes, la somme des changements (T − R0) vaut +29,6 m, soit +0,171 m de biais.

Par élément :
- levée (T − T_sans_levée) : +0,080 ;
- B − R0 (écarts, gardes, levée) : +0,034 ;
- T − B (S, 26 ordres, ec_011 à ec_013, suspension) : +0,137.

Plus gros contributeurs (changement, puis part du biais) :

| Station | Changement (m) | Part du biais | Cause |
|---|---|---|---|
| Oberkampf M5 | +7,60 | +0,044 | `or_032` |
| Blanche M2 | +4,69 | +0,027 | |
| Saint-Lazare M14 | +3,43 | +0,020 | levée |
| Haussmann - Saint-Lazare RER E | +2,60 | +0,015 | levée |
| République M3 | +2,40 | +0,014 | `or_027` |
| Mabillon M10 | +2,26 | | |
| Château d'Eau M4 | +2,14 | | `or_021` et `or_022` |

En sens inverse :

| Station | Changement (m) |
|---|---|
| Point M12 Concorde | −2,87 |
| Richelieu - Drouot M8 | −2,34 |
| Richelieu - Drouot M9 | −2,20 |
| Étoile RER A | −2,07 |

Le biais vient surtout d'**Oberkampf (`or_032`) et de la levée**. Il reste sous le seuil de 0,30.

### D.4 Calcul complet à lancer

```
cp -R data/interim/model <dossier de travail>/essais/modele_avant_D
uv run python -m pipeline.inference.rail_graph
uv run pytest tests/test_graph_crossed_nodes.py -q
uv run python -m pipeline.inference.altitudes --anchors <dossier de travail>/essais/appuis_S --output <dossier de travail>/essais/U_ensemble
```

- `rail_graph` réécrit `data/interim/model/rail_*` et `reports/rail_graph.md`. Le journal doit lister
  34 nœuds dédoublés.
- Le dernier test de `test_graphe_noeuds_croises.py` ne passe qu'après cette étape.
- Le `z_rail.parquet` du dépôt reste celui de R0 (60 251 nœuds) tant que le calcul de production n'a pas tourné :
  ne pas lancer `pipeline.checks` entre-temps.

**À vérifier dans U, critère inchangé (B, B').**
- Le journal ne contient aucune ligne « !!! ORDRE ÉCRIT NON TENU ».
- `cross_validation.json` : `withdrawals` = 2 (222 et 410) et `written_orders_non_held` = [] (point 3).
- Dans `crossings.parquet` :
  - les croisements 412, 413, 806 et 807 sont `text` / `or_007`, tenus à 5,75 m au moins (point 5) ;
  - les croisements 800 à 805 sont présents.
- Écarts sous 2 sigmas (point 4).
- Médiane, moyenne, biais et facteur sigma sur les stations communes (points 1 et 2).
  - Montparnasse M6 doit gagner environ 4 m.
  - FDR M1, Marcadet, Bonne Nouvelle, Grands Boulevards, Strasbourg - Saint-Denis et Saint-Lazare M13/M14
    peuvent bouger : à lister.
- Point 6 : Oberkampf, Richelieu - Drouot M9 et le point M12 resteront au-delà de 2 m. Ce sont des mécanismes
  écrits et documentés (D.2), à accepter comme tels ou à faire trancher. Ce n'est pas un défaut de code.
- `adjustment.md` : la ligne « un ordre écrit n'est jamais retiré » est présente, sans ligne « ORDRES ÉCRITS NON
  TENUS ».

## E. Calcul U : ligne 11, Lamarck, Franklin D. Roosevelt, point 5 (2026-12-14)

### E.1 Ligne 11 : effet de bord, corrigé dans le code, graphe à reconstruire

**Ce qui n'a pas changé sur la ligne 11 entre T et U.**
- Graphe : aucun segment de la ligne 11 n'est réaccroché. Les 67 segments réaccrochés sont 61 de M9, 4 de M6 et
  2 de M4.
- Croisements : aucun croisement de la ligne 11 ne change d'ordre, de source ou de garde.
- Code : `merged_crossed`, ordres écrits élastiques et passes ne touchent pas la ligne 11. Passe 1 : 2
  intenables, pas d'ordre écrit en cause.

**Ce qui a changé : le nœud d'appui `k0` de deux stations.**
- L'appui d'une station est posé sur un seul nœud, `k0`, le premier de sa liste `nodes`.
- Cette liste suit l'ordre des réponses d'un arbre de recherche, construit sur toute la table des nœuds. Ajouter les
  34 doubles change l'arbre, donc l'ordre des réponses.
- Dans U, 262 stations ont changé de `k0`, dont 91 avec appui.

**Pourquoi seule la ligne 11 bouge.** Sur 168 stations avec appui, 7 seulement ont des voies à des altitudes
différentes dans T (étendue de plus de 0,5 m) :
- Rambuteau 6,17 m ;
- Jourdain 4,66 m ;
- Place des Fêtes 3,26 m ;
- Goncourt 2,57 m ;
- Belleville et Pyrénées 1,32 m ;
- Saint-Lazare M13 1,06 m.

La cause : OSM donne aux deux sens de la ligne 11 des `layer` différents (Goncourt : -3 pour `996904314`, -4 pour
`1449404787` et `1449404788`). `groups_station` en fait deux niveaux de quais séparés. Seul le groupe de `k0`
porte l'appui ; l'autre voie est libre.

**Ce qui s'est passé dans U.** À Goncourt et Place des Fêtes, `k0` est passé d'une voie à l'autre (écarts de
+2,57 et −3,26 m dans T). L'appui a changé de voie, ce qui explique U − T de −1,4 à −2,8 m vers Goncourt et de
+1,8 à +2,7 m vers Jourdain. Dans T, Goncourt était tenu à 30,73 m sur une voie, l'autre étant à 33,30 m ; dans U,
c'est l'inverse (30,43 et 35,17). Les autres stations dont `k0` a changé ont leurs voies au même niveau : sans
effet.

**Belleville (croisements 142 et 147).** Les lignes 2 et 11 n'y sont pas soudées : aucun nœud commun, aucune
contrainte. 39,5 et 39,3 sont les altitudes a priori (`zp`, `zq`), pas la solution. Dans U, la ligne 2 est à 48,5
et la ligne 11 à 46,7 au croisement ; dans T, à 48,6 et 44,2. Reste un défaut ancien : croisement
« indetermine », donc sans garde, alors que 1,8 m de séparation est physiquement impossible. Il faudrait un ordre
écrit.

**Correctif, code seulement, graphe non reconstruit.** Dans `rail_graph` :
- les doubles sont rangés en fin de table, dans l'ordre d'avant le dédoublement ;
- les arbres de recherche (zones de quai, communications) ne portent que sur les nœuds d'avant ;
- chaque nœud trouvé est suivi de ses doubles.

Rejoué hors dépôt, avec ce correctif :
- les 60 251 premiers nœuds sont identiques à l'ancien graphe, dans le même ordre ;
- les listes de nœuds des stations sont identiques, sauf 4 : Bonne Nouvelle M9, Grands Boulevards M9, Strasbourg -
  Saint-Denis M9, Marcadet M4. Dans ces 4 stations, un nœud est remplacé par son double, à la même place ;
- aucun `k0` ne change ;
- les segments sont identiques à ceux de U.

Test ajouté : `test_real_network_split_nodes_in_end_of_table`. Il échoue tant que le graphe n'est pas
reconstruit.

**Défaut de fond, à décider.** Un appui de station ne tient qu'une voie quand OSM donne deux `layer` aux deux sens
d'une même station (toute la ligne 11). Deux remèdes possibles, que je n'ai pas appliqués :
- appliquer l'appui à chaque groupe ;
- ignorer, pour grouper les nœuds d'un quai, un écart de `layer` entre les deux sens d'une même ligne.

Le résultat dépend de ce choix : à trancher par une décision.

### E.2 Lamarck - Caulaincourt M12 et Franklin D. Roosevelt M1

Le `k0` des deux stations est inchangé.
- **Lamarck M12, −8,28 : modèle trop bas sans son appui.** C'est le dédoublement de Marcadet : M12, libérée de M4,
  passe de 44,48 à 38,36 et se retrouve sous M4 (croisement 802, garde 5,75). La baisse se propage à Jules Joffrin
  (46,56 → 41,64) et à Lamarck.
- **Franklin D. Roosevelt M1, +2,43 : modèle trop haut sans son appui.** C'est le dédoublement de FDR : M9, libérée,
  passe de 25,62 à 21,01, et M1 doit rester au moins 5,75 m au-dessus (croisements 800 et 801, ordre `layer`).
- Place des Fêtes M11 et Jourdain M11 sont l'effet de bord de E.1. Abbesses M12 aussi : son `k0` a changé, mais ses
  voies sont au même niveau. Son recul de −0,8 à −1,5 vient plutôt de Marcadet.
- Champs-Élysées - Clemenceau M13 (−3,04 dans U, −2,63 dans T) : son `k0` a changé, mais ses voies sont au même
  niveau. Le recul de −1,02 à −2,63 date de T.

### E.3 Point 5 dans U

- Les 127 croisements de source « texte » (27 ordres, Topologue compris) sont tous tenus à leur garde : manque
  maximal 0,00 m.
- Aucun autre ordre ne manque sa garde de plus de 5 cm.
- Croisements levés (M14 au-dessus du RER A) : séparation de 7,56 m (237), 6,28 m (238), 6,31 m (648) et 7,58 m
  (649), soit au moins 5,75 m.

### E.4 Suite

À rejouer avec le correctif :
```
uv run python -m pipeline.inference.rail_graph
uv run pytest tests/test_graph_crossed_nodes.py -q
uv run python -m pipeline.inference.altitudes --anchors <dossier de travail>/essais/appuis_S --output <dossier de travail>/essais/U2_ensemble
```

À vérifier dans U2 :
- U2 − T est nul sur la ligne 11, à quelques centimètres près, sauf effet réel des croisements voisins.
- Goncourt et Place des Fêtes reviennent à leurs valeurs de T.
- Lamarck, FDR et Montparnasse restent comme dans U.

## F. Deux sens d'une même ligne dans une station : liaison (2026-12-14)

Aucun calcul complet, graphe non reconstruit, aucun export. Résolutions en mémoire avec les réglages de U (appuis
`appuis_S`, multiplicité, levée, suspension, 13 écarts) sur le graphe du dépôt rejoué à 08:57 (correctif E.1).
Scripts et sorties : `<dossier de travail>/voies/` (`extent.py`, `memory.py`,
`after.py`, `memory.log`, `z_libre.parquet`, `z_lie.parquet`, `links.csv`).

### F.1 Étendue du défaut

Écart d'altitude entre les voies d'une même station × ligne (nœuds de la zone de quai), toutes stations, avec ou
sans appui : **16 stations × ligne au-delà de 0,5 m**, dans le `z_rail` du dépôt (R0) comme dans U. 7 seulement
ont un appui.

| Station × ligne | `layer` OSM | Appui | Dépôt | U | En mémoire, sans liaison | Avec liaison | Texte |
|---|---|---|---|---|---|---|---|
| Nanterre-Préfecture RER A | -3 / -2 | non | 8,54 | 8,54 | 8,54 | 8,54 | **superposées** (`chasseur_rer_f21`, `f22`) |
| Rambuteau M11 | -7 / -3 | oui | 6,16 | 6,13 | 6,17 | 0,00 | aucun |
| Jourdain M11 | -4 / -3 | oui | 4,66 | 2,80 | 4,66 | 0,01 | aucun |
| Place des Fêtes M11 | -3 / -2 | oui | 3,26 | 0,09 | 3,26 | 0,00 | aucun (`cp_m10m14_f081` : appareils d'accès) |
| Goncourt M11 | -4 / -3 | oui | 1,93 | 4,74 | 2,52 | 0,00 | aucun |
| Pernety M13 | -2 / -1 | non | 1,06 | 2,09 | 2,09 | 0,00 | aucun |
| Gaîté M13 | -3 / -2 | non | 0,38 | 1,45 | 1,45 | 0,00 | aucun |
| Plaisance M13 | -2 / -1 | non | 0,72 | 1,41 | 1,41 | 0,00 | aucun |
| Pyrénées M11 | -4 / -3 | oui | 1,32 | 2,94 | 1,32 | 0,00 | aucun |
| Belleville M11 | -4 / -3 | oui | 1,33 | 4,00 | 1,32 | 0,01 | `m2_048` : quais M11 « en palier » (horizontaux) |
| Saint-Lazare M13 | -3 / -1 | oui | 0,05 | 1,24 | 1,24 | 0,00 | aucun |
| Reuilly - Diderot M1 | -2 / -1 | non | 0,91 | 0,90 | 0,90 | 0,00 | aucun |
| Notre-Dame-des-Champs M12 | -3 / -1 | non | 0,56 | 0,83 | 0,83 | 0,00 | aucun |
| Avron M2 | -3 / -2 | non | 0,67 | 0,80 | 0,80 | 0,00 | aucun |
| Liège M13 | -2 / -1 | non | 1,13 | 0,71 | 0,71 | 0,00 | décalage **en plan** (`v4_m13_f007`, `cm1213_041`) |
| Brochant M13 | -3 / -2 | non | 0,72 | 0,51 | 0,51 | 0,00 | tunnels séparés **après** la station (`cm1213_025`) |
| République M11 | -7 / -4 | oui | 0,71 | 0,59 | 0,13 | 0,01 | `rep_eq_039` : demi-stations M8/M9 côte à côte |
| Sèvres - Babylone M12 | -3 / -1 | non | 1,35 | 0,00 | 0,00 | 0,00 | aucun |

(« Dépôt » : `z_rail` de R0, ancien ordre des nœuds ; « U » : `U_ensemble`, `k0` déplacés ; « sans liaison » :
graphe corrigé, équivalent de T.)
- Dans le graphe, 75 stations × ligne ont des nœuds de quai à plusieurs `layer`, toutes classes confondues.
- 55 sont liées par le remède (F.2) : en souterrain ou en tranchée, hors exception et hors voies de service seules.
- Parmi elles, 40 sortaient déjà à moins de 0,5 m sans liaison, tenues par un aiguillage, une jonction ou des appuis
  voisins.

**Textes.** Recherche dans tous les `*.jsonl` de `data/interim` (superposé, deux niveaux, décalé, demi-station,
tunnels séparés, chaque sens…) autour du nom de chacune des 16 stations et de La Motte-Picquet :
- **voies réellement à deux niveaux** : Nanterre-Préfecture RER A (« au niveau -2, deux quais latéraux et deux
  voies », « au niveau -3, un quai central encadrant deux voies ») ; La Motte-Picquet - Grenelle M8 (`v4_f021`,
  `v4_f022`, `dlc_eq_019`, `m6_035` : quai direction Balard au niveau inférieur).
- **décalage en plan seulement** : Liège (« décalage en plan (chaussée étroite), pas en niveau »), Brochant,
  République. Pas d'exception.
- Rien pour les 11 autres : seul un `layer` OSM sépare les deux sens.

### F.2 Remède retenu : (b), avec ou sans appui ; (a) n'est pas ajouté, (c) écarté

- **(b) liaison**, dans `altitudes.system` (étape 3 bis), terme `voies_meme_ligne` : dans chaque station × ligne,
  chaque groupe de `layer` qui a au moins un nœud de voie principale est lié au nœud `k0` par
  `z[k] - z[k0] = 0 ± 0,05 m` (`SIGMA_TIE`).
  - Vaut avec ou sans appui : 9 des 16 cas n'ont pas d'appui.
  - 0,05 m et non 0,003 m (quai horizontal) : forte pénalité, pas une égalité ; laisse quelques centimètres à
    deux demi-stations décalées en plan.
  - Voies de service seules (`service` renseigné, communications comprises) : jamais liées.
  - Table versionnée `TRACKS_SUPERPOSED` (`pipeline/inference/station_tracks.py`), avec ses faits : Nanterre-
    Préfecture RER A et La Motte-Picquet M8 ne sont pas liées. La Motte-Picquet M8 n'a qu'une voie à quai dans le
    graphe (un groupe) : l'entrée est sans effet aujourd'hui ; elle évite une liaison fausse si OSM y dessine les deux
    niveaux.
  - **Validation croisée** : la liaison est une règle du modèle, pas un appui. Retirer une station retire tous ses
    appuis (inchangé, `no=`) et garde sa liaison. Il n'y a donc aucune fuite. C'est aussi ce qui rend l'erreur
    indépendante du hasard de `k0`.
- **(a) appui sur chaque groupe : pas ajouté.** Avec (b), le groupe de `k0` tient tous les autres : (a) n'ajouterait
  rien. Dans une exception, (a) forcerait les deux niveaux à la même altitude, ce qui contredit le texte. Garde-fou
  (test) : aucune exception à plusieurs groupes ne porte d'appui. Si un appui y arrive, il faudra décider à quel
  niveau il s'applique.
- **(c) ne plus séparer sur `layer` : écarté.** Le résultat serait le même que (b) pour les stations, mais (c)
  change le graphe ou `groups_station` pour tous les usages. Surtout, il effacerait sans texte les vraies stations
  à deux niveaux (Nanterre) ; (b) garde l'exception écrite et ne touche pas au graphe.
- **Graphe inchangé** : aucune reconstruction nécessaire.
- Au passage : l'étiquette `method` de l'appui (`cited`, `elevation_document`) était déjà posée sur tous les nœuds de la
  station, y compris la voie libre. Une valeur libre passait donc pour une valeur citée. Avec la liaison, ces nœuds
  sont bien tenus par l'appui.

**Code.**
- `pipeline/inference/station_tracks.py` (nouveau) : `TRACKS_SUPERPOSED`, `main_nodes`, `links`,
  `deviations_solution`, `text_report`.
- `pipeline/inference/altitudes.py` :
  - `links_tracks` ;
  - paramètre `link_tracks` (défaut vrai) dans `system`, `solve_with_withdrawals` et `run`, transmis aussi à
    la validation croisée ;
  - réglage de production `LIAISON = True`, option `--no-link` pour un calcul d'attribution ;
  - clé `linked_tracks` dans `cross_validation.json`, ajoutée aussi au critère de reprise sans validation ;
  - ligne « Voies d'une même ligne dans une station… : N stations x ligne, M liaisons. Exceptions écrites… » dans
    `adjustment.md`.
- Tests écrits avant le code : `tests/test_same_tracks_line.py`, 13 tests.
  - Synthétiques : liaison entre groupes de `layer`, un seul groupe, voie de service, exception, solution liée
    contre libre, liaison gardée en validation croisée, option, texte du rapport.
  - Réseau réel : les stations de la ligne 11, Saint-Lazare M13, pas Nanterre ; `k0` égal au nœud de l'appui ;
    garde-fou des exceptions avec appui.
  - Solution fournie par `UNDERPARIS_Z_RAIL` : aucune station × ligne non exceptée au-delà de 0,5 m. Vérifié sur
    les deux solutions en mémoire : passe sur `z_lie.parquet`, échoue sur `z_libre.parquet`. Ignoré sans la
    variable.
  - Écart à mon premier jet : le garde-fou disait « aucune exception ne porte d'appui ». La Motte-Picquet M8 en a
    un (`gc42_a_006`) sur sa voie unique. Le test a été précisé avant tout passage : « aucune exception **à
    plusieurs groupes** ».
- **Pas de contrôle ajouté à `pipeline/checks`.** `test_c4_realism` relit le `z_rail` du dépôt (R0, 16 cas) : il
  serait rouge jusqu'au calcul de production. Le contrôle est à brancher après ce calcul, en une ligne :
  `deviations_solution` sur `MOD/z_rail.parquet`, violation au-delà de 0,5 m hors exception.

### F.3 Effet en mémoire (graphe du dépôt, réglages de U)

- **55 stations × ligne liées, 59 liaisons.**
- Retraits identiques : 222 et 410. Aucun ordre écrit non tenu ; violation dure maximale 0,000 m.
- Passe 1 sans liaison : 7 950 itérations, comme U. Avec liaison : 6 975.
- Stations × ligne au-delà de 0,5 m : 16 → **1** (Nanterre, exception écrite).
- 556 nœuds bougent de plus de 0,5 m (au plus 5,91 m, la voie libre de Rambuteau).
- Au nœud d'appui, le plus fort déplacement est à Télégraphe M11 : +1,22 m, résidu −2,44 → −1,22. Le résidu
  médian aux appuis passe de 0,738 à 0,741 m.

| Station M11 | Appui | Sans liaison : voies (min–max) | Avec liaison |
|---|---|---|---|
| Rambuteau | 25,85 | 19,59–25,77 | 25,50 |
| Goncourt | 30,04 | 30,73–33,24 | 30,78 |
| Jourdain | 76,22 | 70,92–75,58 | 74,88 |
| Place des Fêtes | 82,18 | 78,88–82,14 | 82,08 |

**Validation croisée rejouée en mémoire** (station retirée, réajustement complet) : erreur au nœud d'appui, avec
entre parenthèses la moyenne des voies sans liaison.

| Station × ligne | Sans liaison | Avec liaison |
|---|---|---|
| Rambuteau M11 | −1,68 (−3,78) | −3,91 |
| Goncourt M11 | +4,84 (+4,03) | +3,69 |
| Jourdain M11 | −3,55 (−4,36) | −3,26 |
| Place des Fêtes M11 | −0,81 (−2,11) | −1,02 |
| Pyrénées M11 | −2,43 (−0,85) | −0,26 |
| Belleville M11 / M2 | +1,39 / +2,23 | +1,29 / +2,13 |
| République M11 / M3 | −1,05 / −0,61 | −1,24 / −0,74 |
| Saint-Lazare M13 | +1,67 (+0,62) | +0,30 |
| Saint-Lazare M14 / M3 | −4,19 / +1,82 | −4,19 / +1,82 |

- Sur les 10 lignes qui changent, la médiane passe de 1,68 à **1,27 m** et la somme de 20,3 à 17,8 m.
- **Rambuteau empire au nœud `k0` (−1,68 → −3,91).** Sans liaison, `k0` était sur la voie la plus favorable, et
  la moyenne des voies était déjà à −3,78. L'erreur publiée cesse de dépendre du nœud tiré.

### F.4 Belleville, croisements 142 et 147 (point 5)

- **Pourquoi « indetermine ».** M2 (`334709718`, `334709720`) et le sens M11 `996904314` ont le même `layer`
  (-3) et la même classe (souterrain). Leurs profondeurs types diffèrent de moins de 3 m (39,5 et 39,3). Aucune des
  trois règles de `crossings()` ne tranche.
- **Ordre disponible.**
  - L'autre sens M11 (`1449404787`, `layer` -4) croise les mêmes voies M2 à 7–8 m de là (143 et 146). Leur ordre
    vient de `layer` : **M2 au-dessus de M11**.
  - Aucun ordre écrit : rien sur Belleville dans `written_orders.jsonl`. Dans les faits, `m2_048` dit seulement les
    quais M11 « en palier ». Les appuis disent M2 47,48 au-dessus de M11 42,50.
- **Effet de la liaison.** Les deux sens M11 étant liés, l'ordre de 143 et 146 s'applique de fait à 142 et 147.
  - Séparation en mémoire, sans liaison : 4,46 et 4,48 m. Avec liaison : **5,77 et 5,79 m**, au moins la garde de
    5,75.
  - Les 1,8 m de U venaient du `k0` déplacé.
  - Aucun correctif ajouté : la propagation d'un ordre `layer` d'un sens à l'autre serait une règle nouvelle, et la
    liaison suffit ici.

### F.5 Calcul complet à lancer

```
uv run pytest tests -q
uv run python -m pipeline.inference.altitudes --anchors <dossier de travail>/essais/appuis_S --output <dossier de travail>/essais/V_ensemble
UNDERPARIS_Z_RAIL=<dossier de travail>/essais/V_ensemble/z_rail.parquet uv run pytest tests/test_same_tracks_line.py -q
```

(Pour l'attribution, le même calcul avec `--no-link` doit redonner U2.)

**À vérifier dans V.**
- `adjustment.md` : la ligne « … liées à la même altitude … : 55 stations x ligne, 59 liaisons. Exceptions
  écrites (voies superposées, non liées) : nanterre_prefecture RER A (…) ; la_motte_picquet_grenelle M8 (…) ».
- `cross_validation.json` :
  - `linked_tracks` = 55 ;
  - `withdrawals` = 2 (222 et 410) ;
  - `written_orders_non_held` = [].
- Le test `test_real_network_solution_provided` passe : aucune station × ligne non exceptée au-delà de 0,5 m.
- Rambuteau, Goncourt, Jourdain et Place des Fêtes M11 à environ 25,5, 30,8, 74,9 et 82,1 m, chacun sur toutes ses
  voies.
- Belleville 142 et 147 : séparation d'au moins 5,75 m.
- Validation croisée :
  - les stations de F.3 comme ci-dessus, à quelques centimètres près ;
  - médiane, biais et facteur sigma comparés à U2. Écart attendu faible : sur 176 appuis, seules les stations liées
    bougent.
  - Rambuteau M11 vers −3,9 : c'est l'erreur honnête, plus le hasard de `k0`.

## G. Deux tests du lot `written_orders` après le calcul de production D-030 (2026-12-14)

**Échecs.** `test_or_062_loop_only` et `test_or_060_quote_gate_l_order` : `porte_de_clichy_m13_m14` et
`porte_maillot_rer_c_m1` absents du lot construit par `written_orders.build`.

**Cause : le lot s'effaçait lui-même. Le dédoublement des nœuds n'y est pour rien.**
- `build` juge chaque ordre sur l'état lu dans `crossings.parquet`.
- Le calcul de production D-030 est le premier à écrire ce fichier avec les ordres vérifiés appliqués :
  source « texte », colonne `written_order`.
- Un ordre appliqué se lisait donc comme un « accord fondé sur un texte » et n'était plus candidat.
- 26 des 27 ordres jugés « accord » sortaient ainsi du lot (36 au lieu de 62). Seul `or_055` restait, parce qu'il
  est suspendu (source `lifted:layer_osm`).
- Les deux tests en échec ne sont que les deux qui cherchent une clé précise.
- Risque : relancer `python -m pipeline.inference.written_orders` aurait réécrit `written_orders.jsonl` sans ces 26
  ordres. Le calcul suivant n'en aurait appliqué aucun (`read_orders` lit ce fichier).
- Ce n'est pas arrivé : le fichier compte toujours 62 lignes.

**Correctif (tests écrits avant, rouges puis verts).**
- `altitudes.written_orders_verified` garde l'état remplacé : `order_source_before` et `above_before`. Ce sont deux
  colonnes d'information, sans effet sur le calcul.
- `written_orders.before_orders_of_batch` : un croisement où un ordre du lot est en vigueur (« texte » +
  `written_order`) reprend son état d'avant, cherché dans cet ordre :
  1. les colonnes `*_avant` ;
  2. à défaut, l'état écrit au lot pour ce numéro de croisement ;
  3. sinon, « indetermine ».
- Les textes du Topologue et les ordres suspendus ou levés ne changent pas.
- `build` juge sur ce modèle sans les ordres du lot.
- Trois tests ajoutés à `tests/test_written_orders.py` :
  - `test_written_order_guard_l_state_of_before` ;
  - `test_batch_ne_s_cleared_step_same_it` ;
  - `test_orders_judged_remain_at_batch` : tout ordre jugé « accord » reste au lot sous son identifiant, avec au moins
    ses croisements d'origine.
- Aucun test existant modifié.

**Lot reconstruit : 62 candidats, mêmes identifiants, aucune sortie.** Deux changements d'état, attendus :
- `or_007` : croisements 412, 413, 806 et 807.
  - 806 et 807 sont les deux croisements Montparnasse M6 × M13 qui apparaissent avec le dédoublement des nœuds
    (`merged_crossed`).
  - Leur état d'avant n'est écrit nulle part dans le fichier actuel : ils sont donc donnés « indetermine ».
  - Le prochain calcul fournira cet état par les colonnes `*_avant`.
- `or_055` passe d'« accord » à « contradiction ». Il est suspendu (D-028.1), et la levée M14 × RER A met le modèle
  dans l'ordre contraire. C'est l'état réel.

**Numérotation des croisements 0 à 799 : stable.** Comparaison avec la version du dépôt (800 croisements) :
- `p`, `q`, `fid_p`, `fid_q`, `line_p`, `line_q` identiques ;
- écart de position 0,0 m, écart de `tp` et `tq` nul ;
- croisements 800 à 807 ajoutés en fin de table.

**Ordres vérifiés appliqués en production.**
- 27 ordres ont le verdict « accord » (`ancrages_ordres_ecrits*.json`). 26 sont appliqués : 77 croisements portent
  `written_order`. Avec les 50 textes du Topologue, cela fait 127 croisements « texte ».
- À chacun des croisements qu'il a au lot, chacun des 26 ordres appliqués met le dessus du bon côté.
- `or_062` n'est appliqué qu'aux croisements 327 et 328, sur la voie 550499889 (boucle de la ligne 13), en M13 au-dessus
  de M14.
- `or_060` est appliqué aux croisements 277, 278, 431 et 432.
- Écarts avec les croisements écrits au lot :
  - `or_007` : également appliqué à 806 et 807, les deux doubles des mêmes voies à Montparnasse. Les croisements ont
    changé, et c'est voulu (D-030.1).
  - `or_055` : appliqué nulle part. Il est suspendu (D-028.1, D-030), et ses croisements 237, 238, 648 et 649 sont
    `lifted:layer_osm`. C'est voulu.
  - Aucun autre ordre vérifié n'a perdu son application ou vu changer ses croisements.

**Pas de nouveau calcul complet à prévoir.**
- Le correctif ne change ni les croisements contraints ni leur sens : seules les deux colonnes `*_avant` s'ajoutent
  au prochain calcul.
- `written_orders.jsonl` n'est pas réécrit. Il reste l'état jugé par le Vérificateur ; la réécriture ne changerait
  que l'état du modèle noté pour `or_007` et `or_055`.

**Suite des tests.** `uv run pytest tests -q` : 2 failed, 543 passed, 1 skipped. Les deux échecs sont ceux de
`test_madeleine_documente.py`, confiés au Modeleur d'intérieurs.
