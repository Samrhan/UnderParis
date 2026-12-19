# Diagnostic : appuis que l'ajustement ne suit pas

Lot : `diagnostic_supports_non_tracked` (Modélisateur, 2026-12-13). Calculs sans validation croisée.

Méthode. Un ajustement complet (`solve_with_withdrawals`, comme `run`), puis lecture des multiplicateurs des
inégalités (variables duales d'OSQP) à moins de 1,5 km de réseau du nœud d'appui `k0`, et bilan des forces sur le
groupe de quai de la station : chaque famille de termes donne un gradient A^T W r, chaque inégalité G^T y. Ensuite on
retire une seule contrainte, ou on change un seul réglage, et on refait le calcul. Les scripts et les journaux sont
restés dans le dossier de travail de la session ; aucun n'est dans le dépôt.

## 0. La mesure de l'agent principal est-elle juste ?

Oui, à une exception près. La médiane des nœuds de la station est égale à la valeur au nœud d'appui `k0`, à 5 cm
près, pour 163 appuis sur 168 : le terme « quai horizontal » (sigma 3 mm) tient le groupe. La valeur à `k0` est le
résidu réel de l'ajustement, et elle est identique dans `z_rail.parquet`.

L'exception : cinq stations de la ligne 11 (Belleville, Goncourt, Place des Fêtes, Pyrénées, République). Leurs
nœuds forment deux groupes de `layer` OSM, et `groups_station` en fait deux quais séparés. L'écart entre la médiane et
`k0` y atteint 1,8 m. Les résidus à `k0` sont faibles : Belleville +0,33 m, Place des Fêtes −0,10 m. Ces deux stations
ne font donc pas partie des écarts, mais à Place des Fêtes le rail varie de 3,5 m d'un bout à l'autre de la station
(78,55 à 82,08) : défaut distinct, non corrigé ici (section 6).

Mesuré à `k0` avant correction : 45 appuis à plus de 2 m du modèle, 21 à plus de 2 sigma (168 appuis).

## 1. Les trois cas demandés

### Saint-Lazare, ligne 14 (appui 13,82 ± 2,42 ; modèle 7,66)

**Cause : l'ordre vertical du croisement avec le RER A, 116 m au sud de la station.** Contrainte : le rail du RER A
doit passer au moins 5,75 m au-dessus du rail de la ligne 14 (`GUARD["metro"]`, le tunnel du dessous). L'ordre
vient d'OSM (layer −5 pour le RER A, −6 pour la ligne 14). Un texte le confirme : article « Ligne 14 du métro de
Paris » de Wikipédia FR (copie dans `data/raw/wikipedia/fr/`) : après Saint-Lazare, la ligne passe « sous les tunnels
de la ligne A du RER et de la ligne 9 ».

- Multiplicateur 0,95 au croisement (lignes 648 et 649 de `crossings.parquet`) : le RER A est à 12,70 m, la ligne 14
  à 6,94 m, et la garde est tenue tout juste. La traction de l'appui vaut 1,06.
- Ce qui tient le RER A bas à cet endroit, 545 m à l'ouest du centre d'Auber : l'appui d'Auber (2,36 ± 1,12, `cited`),
  le quai horizontal d'Auber, l'a priori de profondeur du RER A (sigma 6) et le lissage.
- Contrôle : sans les 4 croisements RER A / ligne 14, Saint-Lazare ligne 14 monte à 11,63 m. Avec l'appui de
  Saint-Lazare rendu presque dur (sigma 0,2), il monte à 13,58 m, sans violer de contrainte dure. Le RER A passe
  alors au-dessus et Auber RER A monte de 4,09 à 5,02 m (appui 2,36).
- **Pas de contrainte fausse.** L'ordre est documenté ; la garde est une valeur type, et pour le tunnelier de la ligne
  14 elle est plutôt sous-estimée. La relâcher n'aurait pas de justification.
- **Appuis en désaccord, que je ne tranche pas.** D'un côté, Saint-Lazare ligne 14 : 13,82 ± 2,42. De l'autre, Auber
  RER A : 2,36 ± 1,12, avec un RER A qui doit remonter d'environ 15 m en moins de 550 m pour passer au-dessus de la
  ligne 14. La pente maximale du RER A est de 3 % (valeur type). Les deux tiennent ensemble, mais seulement en
  tendant le RER A. Avec le sigma actuel de l'appui de Saint-Lazare (2,42), le modèle choisit le compromis.

### La Défense, RER E (appui 24,76 ± 1,00 ; modèle 23,37)

**Cause : la borne tirée des escaliers, qui est fausse.** Contrainte : `escaliers_borne`, zmax = 23,37 =
50,7 − 27,37. Les 27,37 m sont la somme des escaliers OSM du niveau 0 au niveau −7, à 0,14 m la marche. Les 50,7 m
sont le MNT au droit de la station. Le multiplicateur est de 21,6 et la borne tient tout juste.

Le décompte part du niveau 0 d'OSM, et ce niveau est le parvis sur dalle. Sa cote est écrite, « Niv 0 > PLACE MALRAUX
+62.48 IGN 69 » (étude d'impact d'Eole 2018, fait `apport_eole_eia_2018_001`), soit 11,8 m au-dessus du MNT. Trois
recoupements :
- le quai écrit (25,92 et 25,43) se trouve 36,6 m sous le parvis, ce qui concorde avec « plus de 36 m sous le parvis »
  (avis de l'AE 2015, écarté comme appui pour la même raison de référence) ;
- compter 27,4 m d'escaliers au minimum depuis 50,7 m contredirait la cote écrite du quai de 2,1 à 2,6 m, alors que
  la borne ne peut que sous-estimer ;
- le Vérificateur a déjà noté le parvis à 62,48 pour le RER A (`reports/verification/ancrages_campagne_apports.md`).

**Correction faite** : `FLOOR_LEVEL_0_WRITTEN` dans `pipeline/inference/altitudes.py`. La borne se compte depuis la cote
écrite du niveau 0 quand elle existe (zmax 35,11 au lieu de 23,37). Sa référence est écrite dans une colonne
`reference`. La même table relève les bornes du RER A (36,77 → 48,55, alors qu'elle touchait presque l'appui de
36,91) et de la ligne 1 à La Défense.

**Effet : la station passe au-dessus de l'appui (28,07, soit +3,3 sigma).** Sans la borne, la station suit la
rampe qui monte vers Nanterre - La Folie. La courbure et la profondeur lente l'emportent alors sur l'appui
(sigma 1). La borne fausse masquait ce second défaut. Le réglage de la courbure le réduit (section 4) : 27,23 avec
0,012 et 26,69 avec 0,024.

### Haussmann - Saint-Lazare, RER E (appui 1,08 ± 2,50 ; modèle −0,16)

**Cause : la conséquence du premier cas.** Les croisements avec la ligne 14 (garde 8,5 m, ligne 14 au-dessus), à
273 et 483 m de la station, sont actifs (multiplicateurs 0,22 et 0,20). La ligne 14 étant tenue à 7,6 m, le RER E est
plafonné vers −0,9 m à cet endroit.

L'ordre est juste : ligne 14 au contact au-dessus (`hsl_012`), ligne 13 de 4,5 à 8,3 m au-dessus, ligne 3 environ
12 m au-dessus. La garde de 8,5 m est inférieure à l'écart rail à rail qu'impliquent les faits 092 à 096 et
l'appui de Saint-Lazare (environ 10 à 11 m). Quand on retire les croisements RER A / ligne 14, ou qu'on durcit l'appui
de Saint-Lazare, Haussmann - Saint-Lazare remonte à 1,59. **Pas de contrainte fausse ; même désaccord qu'au
premier cas.**

## 2. Répartition des causes des 21 écarts à plus de 2 sigma (avant correction)

| Station | Ligne | Appui ± sigma | Modèle | Écart / sigma | Cause dominante (chiffres) |
|---|---|---|---|---|---|
| Arts et Métiers | M11 | 22,50 ± 0,5 | 19,41 | −6,2 | Contrainte dure : empilement de croisements, M3 au-dessus du raccordement « M3;M11 » au-dessus de la M11, deux gardes de 5,75 soit 11,5 m exigés (multiplicateurs 12,8 et 12,1), alors que les deux cotes écrites ne sont qu'à 4,9 m l'une de l'autre. L'ordre ou le tracé OSM du raccordement est suspect ; aucun document lu ne le situe |
| Barbara | M4 | 58,76 ± 2,5 | 69,49 | +4,3 | A priori : profondeur type d'une ligne en tranchée sous voirie (modèle naïf 75,7) sur un prolongement profond de 2022, sans autre appui à moins de 1,9 km. Bloqué à 69,49 par sa borne d'escaliers. Insensible à la courbure |
| Bd de Sébastopol (point) | M1 | 22,52 ± 0,5 | 24,53 | +4,0 | Appui voisin en désaccord : Châtelet M1, 28,6 ± 0,1, à 160 m. S'y ajoute le croisement M1 au-dessus de la M11 à 243 m (multiplicateur 3,7), plus la courbure |
| Saint-Maur - Créteil | RER A | 43,30 ± 0,5 | 41,26 | −4,0 | A priori faux : voir la section 3 |
| Javel - André Citroën | M10 | 25,30 ± 1,0 | 21,58 | −3,7 | Contrainte dure : plafond sous la Seine à 179 m (15,79 ; multiplicateur 4,8), plus la pente maximale de 3,5 % (multiplicateur 3,8). Valeurs types (profondeur du lit, couverture, extrados) |
| Gare d'Austerlitz | M5 | 41,96 ± 1,4 | 36,71 | −3,7 | Lissage : courbure 3,7 contre appui 2,6 ; aucune contrainte active à la station |
| Glacière | M6 | 51,40 ± 1,0 | 47,73 | −3,7 | Pente maximale active sur le tronçon commun M5/M6 (somme des multiplicateurs 16,8), plus le lissage |
| Sèvres - Lecourbe | M6 | 44,24 ± 1,0 | 40,98 | −3,3 | Lissage, plus un a priori de MNT sur des voies portées par layer=1 (−2,0 sigma si on élargit cet a priori) |
| Gare de Lyon | RER D | 20,18 ± 1,0 | 23,30 | +3,1 | Pente maximale du RER D active à 230-290 m (somme 4,6) |
| Pasteur | M6 | 38,60 ± 1,0 | 41,42 | +2,8 | Lissage (profondeur lente 2,5) ; Montparnasse, à 663 m, est en écart de signe opposé |
| Arts et Métiers | M3 | 27,40 ± 1,0 | 30,07 | +2,7 | Même empilement qu'Arts et Métiers M11 |
| Saint-Lazare | M14 | 13,82 ± 2,4 | 7,66 | −2,5 | Croisement avec le RER A (section 1) |
| Quai de la Rapée | M5 | 35,71 ± 0,5 | 34,47 | −2,5 | Lissage (courbure 3,1) |
| Concorde (point à 60 m) | M12 | 22,53 ± 1,2 | 19,60 | −2,4 | Contrainte dure : plafond sous la Seine (multiplicateur 1,5) et croisements, plus la courbure |
| Canal Saint-Martin (point) | M3 | 17,18 ± 0,7 | 18,83 | +2,3 | Empilement d'Arts et Métiers transmis le long de la M3, plus les croisements M3/M5 |
| Montparnasse - Bienvenüe | M6 | 44,30 ± 1,0 | 41,97 | −2,3 | Lissage (courbure 1,6) |
| Saint-Marcel | M5 | 39,85 ± 1,0 | 42,08 | +2,2 | Lissage (profondeur lente 1,7) ; Austerlitz, à 584 m, est en écart de signe opposé |
| Porte d'Orléans | M4 | 62,52 ± 1,4 | 59,39 | −2,2 | Lissage (courbure 1,6) ; Barbara est tirée vers le haut par l'a priori |
| Villejuif - Gustave Roussy | M14 | 74,72 ± 4,45 | 84,49 | +2,2 | A priori de profondeur type (modèle naïf 94,7) contre un appui faible, sans voisin |
| Blanche | M2 | 54,18 ± 1,0 | 52,06 | −2,1 | Lissage, plus un croisement actif |
| Place d'Italie | M6 | 52,28 ± 1,0 | 54,40 | +2,1 | Pente maximale active sur le tronçon commun M5/M6, plus la profondeur lente |

Bilan par cause dominante :
- **Contrainte dure active : 9.** Empilement de croisements à Arts et Métiers, 3 cas. Croisement avec le RER A,
  1 cas. Plafond sous l'eau, 2 cas. Pente maximale, 3 cas.
- **Lissage (courbure et profondeur lente) contre le poids des appuis : 8.** Dont un appui voisin en désaccord net
  (Sébastopol contre Châtelet M1).
- **A priori : 4.** Profondeur type, 2 cas. MNT sous un tablier, 2 cas.
- **Escaliers :** une borne fausse (La Défense RER E). Elle était à −1,4 sigma, donc hors de la liste, et elle est
  corrigée.

Le terme de courbure est la force opposée à l'appui la plus fréquente, présente dans 14 bilans sur 21. Il pèse :
une variation de pente de 0,006 à 1 sigma entre deux segments consécutifs d'environ 17 m équivaut à un rayon
vertical d'environ 2 900 m.

## 3. Saint-Maur - Créteil, RER A (appui 43,30 ; modèle 41,26 ; quai écrit 44,40 confirmé)

**Cause : un a priori de « voie au sol » sur un tablier.** Les voies de la station sont `layer=1` sans tag
`bridge` (par exemple `osm:way:120478778`, `119719337`, `120530549`). `load` les classe donc « surface ». Pour
une voie au sol, `naive` prend l'altitude du MNT, avec la méthode `cited` et un sigma de 1 (2 m au nœud). Sous le
tablier, le MNT donne 38,2 à 38,5 : le sol, conforme au dallage écrit à 37,7 (`apport_avp_l15s_livret2_p69_4`), pas
le rail.

Bilan des forces à la station : a priori +10,3 vers le bas, contre l'appui −7,8 et la courbure −3,2. Aucune
inégalité n'est active et aucun appui voisin ne se trouve à moins de 4 km.

L'étiquette `cited` y est fausse : c'est une valeur déduite du MNT, pas une mesure du rail. Essai : élargir l'a priori
à 3 m, sans le traiter comme observation directe, pour les voies au sol portées par layer ≥ 1. Cela touche 1 065
nœuds. Saint-Maur passe alors à 42,52 (−1,5 sigma), Sèvres - Lecourbe à −2,0 sigma, Glacière à −3,2 sigma ; on a 21
écarts à plus de 2 sigma au lieu de 22. **Non appliqué** : la règle touche des remblais où le MNT est juste. Elle
demande une revue par le Cartographe (où `layer=1` sans `bridge` désigne un tablier) avant d'entrer dans le code.

## 4. Réglage de la courbure : proposition, non appliquée

Proposition : `S_CURVATURE` de 0,006 à 0,012, soit un rayon vertical d'environ 1 400 m à 1 sigma. Cela reste dans
l'ordre des rayons de raccordement vertical d'un métro ; la valeur est à faire confirmer par l'Estimateur. Effet
mesuré sans validation, avec la correction de La Défense déjà en place :

| Réglage | > 2 sigma | > 2 m | Médiane de l'écart absolu (m) | Moyenne quadratique de l'écart / sigma |
|---|---|---|---|---|
| 0,006 (actuel) | 22 | 46 | 1,13 | 1,43 |
| 0,012 | 17 | 37 | 0,95 | 1,24 |
| 0,024 | 13 | 34 | 0,92 | 1,16 |

Le gain s'aplatit au-delà de 0,012. Les écarts mesurés sur les appuis eux-mêmes baissent toujours quand on relâche
un terme de lissage : ce tableau ne prouve pas que le modèle prédit mieux. **La validation croisée devra montrer** :
1. une erreur médiane ajustée inférieure à 2,08 m ;
2. un écart type du score z (1,71 aujourd'hui) et un `factor_sigma` (1,72) qui ne montent pas ;
3. aucune violation dans `pipeline.checks` ;
4. aucun profil en dents de scie sur les captures de coupe.

Cas peu sensibles à la courbure : Barbara, Villejuif et Saint-Maur (a priori), Arts et Métiers (empilement de
croisements), Gare de Lyon RER D (pente maximale).

## 5. Altitudes avant et après la correction (calcul sans validation, médiane des nœuds de la station)

| Station | Ligne | Appui | Avant | Après |
|---|---|---|---|---|
| Saint-Lazare | M14 | 13,82 | 7,66 | 7,66 |
| Madeleine | M14 | 8,05 | 8,16 | 8,16 |
| Pont Cardinet | M14 | 16,0 | 13,34 | 13,34 |
| La Défense | RER E | 24,76 | 23,37 | 28,07 |
| Nanterre - La Folie | RER E | — | 47,62 | 47,90 |
| Porte Maillot | RER E | 10,85 | 10,84 | 10,84 |
| Haussmann - Saint-Lazare | RER E | 1,08 | −0,16 | −0,16 |
| Magenta | RER E | 26,01 | 26,69 | 26,69 |
| La Défense | RER A | 36,91 | 36,72 | 36,72 |

Ailleurs : 418 nœuds bougent de plus de 0,5 m, tous sur le RER E autour de La Défense ; écart maximal 4,7 m.

## 6. État laissé et ce qui n'est pas vérifié

État de `data/interim/model/` : **recalculé sans validation croisée avec la correction**, par
`uv run python -m pipeline.inference.altitudes --no-validation`. Fichiers réécrits : `z_rail.parquet` et
`crossings.parquet`, ainsi que `reports/adjustment.md` et `reports/crossings_removed.csv`. Ce dernier garde les
mêmes 4 retraits, aux derniers chiffres près.

`reports/cross_validation.json` est inchangé. Il a été repris tel quel parce que les ancrages sont les mêmes, mais il
date d'avant la correction : la validation croisée est à refaire. `data/canonical/` n'est pas régénéré.

Non vérifié :
- que le niveau 0 d'OSM à La Défense est bien la place Malraux pour chacun des escaliers comptés. L'argument est la
  cohérence des cotes, pas une lecture des 13 escaliers ;
- la position et l'ordre du raccordement « M3;M11 » à Arts et Métiers ;
- les plafonds sous la Seine à Javel et à Concorde, qui reposent sur des valeurs types ;
- les stations de la ligne 11 coupées en deux groupes de layer ;
- tout effet sur la validation croisée.

---

# Suite : réglages départagés par la validation croisée (décisions A à E de l'agent principal)

Les tests ont été écrits avant le code et lancés en échec : `tests/test_altitudes_settings.py`, 11 tests sur 11 en
échec avant le code (fonctions et paramètres absents), tous passent après. Aucun test existant n'a été modifié.

## 7. A. Courbure : choix par la validation croisée

**Réglage.** `S_CURVATURE` se règle sans changer sa valeur par défaut. Les options de ligne de commande sont
`--curvature X`, `--output DOSSIER` et `--anchors DOSSIER`, et les fonctions `options`, `paths`, `executer(...,
s_courbure, sortie, ancrages)` et `systeme(..., s_courbure)` les exposent. Avec `--output`, tout ce qu'écrit
`run` va dans ce dossier. `cross_validation.json` note maintenant `s_curvature`, et un calcul sans validation
ne reprend une validation précédente que si la courbure est la même.

**Essais.** Trois validations croisées complètes, lancées en parallèle dans le dossier temporaire de la session. Elles
portent sur une copie des appuis (`anchors.parquet` et `anchors_points.parquet` : empreintes SHA-256 identiques
avant et après les essais, le fichier n'a pas changé entre-temps). La correction `FLOOR_LEVEL_0_WRITTEN` et les règles B et C
étaient en place. Chaque essai a été contrôlé avec les contrôles de `pipeline.checks` qui lisent le modèle
(croisements, sol et eau), rejoués sur sa sortie.

Critère, fixé par l'agent principal avant les résultats : erreur médiane ajustée la plus basse ; à moins de 0,05 m
d'écart, la valeur la plus proche de l'actuelle. Rejet si le facteur sigma dépasse 1,72, si un contrôle est violé ou
si un croisement intenable s'ajoute.

| S_CURVATURE | Erreur médiane ajustée (m) | Erreur moyenne (m) | Biais (m) | Écart type du score z | Facteur sigma | Retraits | Violations |
|---|---|---|---|---|---|---|---|
| 0,006 | 2,091 | 2,899 | +0,06 | 1,67 | 1,67 | 4 | 0 |
| 0,012 | 2,049 | 2,828 | +0,47 | 1,49 | 1,49 | 4 | 0 |
| 0,024 | 2,216 | 2,859 | +0,65 | 1,40 | 1,40 | 4 | 0 |

**Valeur retenue : 0,006, inchangée.** 0,012 n'améliore l'erreur médiane que de 0,042 m, sous le seuil de 0,05 m, et
le critère garde alors la valeur la plus proche de l'actuelle. 0,024 est moins bon.

Remarque, sans effet sur le choix : relâcher la courbure abaisse le facteur sigma, ce qui veut dire des incertitudes
mieux calibrées, mais fait monter le biais de +0,06 à +0,47 m. Le modèle a alors tendance à rester au-dessus des
appuis qu'on lui retire. Les écarts aux appuis de la section 4 (17 puis 13 au-delà de 2 sigma) ne se retrouvent donc
pas en prédiction.

## 8. B. Voies portées par `layer` ≥ 1 sans `bridge`

Une voie classée « surface » parce qu'elle n'a pas de tag `bridge`, mais portée par `layer` ≥ 1, recevait l'altitude
du relief avec la méthode `cited` et un sigma de 1 m : étiquette de preuve fausse.

Correction dans `naive` et `system` :
- a priori au relief élargi à ± 3 m (`S_GATE`). L'Estimateur n'a écrit aucune valeur pour un remblai ;
  `data/interim/estimator/gauges.yaml` ne donne que des hauteurs de viaduc métallique, qui ne s'appliquent pas
  ici ;
- méthode `heuristic` (valeur prévue par le schéma), avec une règle écrite ;
- a priori non traité comme une observation directe du relief ;
- nouvelle borne dure « au-dessus du sol » (`porte_au_dessus_du_sol`, point bas du relief à ± 12 m) : 1 008
  inégalités, aucune violée.

La classe reste « surface », pour ne rien changer aux exports ni aux contrôles. Les voies sans `layer` ou à `layer`
0 ne changent pas.

Volumes : 1 003 segments et 1 008 nœuds. 965 nœuds passent de `cited` à `heuristic` ; les 43 autres sont des nœuds
de station à appui, qui portent la méthode de leur appui. 11 stations x ligne contiennent de ces nœuds :
- Malakoff - Rue Étienne Dolet (M13), Passy (M6), Corvisart (M6) ;
- Joinville-le-Pont, Nanterre-Ville, Rueil-Malmaison, Saint-Maur - Créteil, Houilles - Carrières-sur-Seine (RER A) ;
- Le Raincy - Villemomble - Montfermeil, Rosa Parks (RER E) ;
- Les Grésillons (RER C).

Effet à Saint-Maur - Créteil RER A : 41,26 → 42,52 m (appui 43,30 ; quai écrit 44,40).

## 9. C. Incertitude publiée là où le modèle ne suit pas un appui

Règle appliquée dans `sigma_supports_non_tracked`, après l'ajustement et après le facteur de la validation croisée.
Pour chaque appui, l'écart est mesuré au nœud d'appui. Le sigma publié des nœuds de la station passe à au moins cet
écart, et la colonne `rule` le dit : « incertitude portée à X m : le modèle est à X m de l'appui <id> (<valeur>) ».

**Touchés : 117 stations x ligne sur 168, soit 1 091 nœuds.** C'est beaucoup parce que le sigma a posteriori d'un
nœud ancré est petit : souvent moins que le sigma de l'appui, et il n'est pas multiplié par le facteur de calibration.
Il est donc souvent dépassé par l'écart, même faible.

Exemples :
- Saint-Lazare M14 : 7,66 ± 1,77 → ± 6,16 ;
- La Défense RER E : 28,07 ± 0,99 → ± 3,32 ;
- Arts et Métiers M11 : 19,41 ± 0,63 → ± 3,09.

## 10. D. Arts et Métiers : l'empilement des lignes 3 et 11, croisement par croisement

Rien n'est changé dans le code. Quatre croisements à moins de 40 m du centre de la station concernent le
raccordement entre les deux lignes, `osm:way:1385049685` (service=spur, layer −4), marqué « M3;M11 » :

| Croisement | Au-dessus | Au-dessous | Layer (dessus / dessous) | Source de l'ordre | Garde | Actif |
|---|---|---|---|---|---|---|
| 504 | M3 (`756780031`) | raccordement | −3 / −4 | étage OSM seul | 5,75 (tunnel + voûte) | oui, multiplicateur 12,8 |
| 519 | M3 (`756780032`) | raccordement | −3 / −4 | étage OSM seul | 4,7 (ouvrage commun) | non |
| 496 | raccordement | M11 (`756780027`) | −4 / −7 | étage OSM seul | 5,75 (tunnel + voûte) | oui, multiplicateur 12,1 |
| 695 | raccordement | M11 (`1449404794`) | −4 / −3 | OSM disait l'inverse ; inversé par deux appuis (`anchors`) | 4,7 | non |

- Les deux croisements qui font l'empilement (504 et 496) viennent d'étages OSM qu'aucun texte lu ne confirme. Ni
  l'article Wikipédia de la station ni les fichiers du Topologue ne parlent du raccordement.
- OSM se contredit lui-même : les deux voies de la M11 portent `layer` −7 et −3, et le raccordement (−4) passe
  au-dessus de l'une et sous l'autre.
- Pour 504 et 496, la distance par le réseau est infinie (pas de liaison à moins de 600 m dans le graphe). Ils
  reçoivent donc la garde pleine de 5,75 m au lieu de celle d'un ouvrage commun (4,7 m), alors que ce raccordement
  relie justement les deux lignes.
- Somme exigée entre M3 et M11 : 11,5 m. Écart entre les deux cotes écrites : 4,9 m (27,40 et 22,50).

## 11. E. Saint-Lazare ligne 14 contre Auber RER A

Rien de changé : question ouverte (section 1). Après la règle C : 7,66 ± 6,16 m.

## 12. État laissé

`data/interim/model/` est **recalculé avec S_CURVATURE = 0,006, les règles B et C et la correction `FLOOR_LEVEL_0_WRITTEN`,
validation croisée comprise**. Les fichiers `z_rail.parquet`, `crossings.parquet`, `reports/cross_validation.json`,
`reports/adjustment.md` et `reports/crossings_removed.csv` (4 retraits, inchangés) sont ceux de l'essai 0,006. Cet
essai a tourné avec le code actuel sur des appuis d'empreinte identique au fichier du pipeline : je les ai copiés tels
quels plutôt que de refaire les 45 minutes.

Ni `data/canonical/` ni la chaîne d'export n'ont été relancés.

Altitudes de station (médiane, avec le sigma publié médian), avant le diagnostic puis maintenant :

| Station | Ligne | Avant | Maintenant |
|---|---|---|---|
| Saint-Lazare | M14 | 7,66 ± 1,77 | 7,66 ± 6,16 |
| Madeleine | M14 | 8,16 ± 1,21 | 8,16 ± 1,21 |
| Pont Cardinet | M14 | 13,34 ± 2,01 | 13,34 ± 2,64 |
| La Défense | RER E | 23,37 ± 0,99 | 28,07 ± 3,32 |
| Nanterre - La Folie | RER E | 47,62 | 47,90 |
| Porte Maillot | RER E | 10,84 | 10,84 |
| Haussmann - Saint-Lazare | RER E | −0,16 ± 2,46 | −0,16 ± 2,46 |
| Magenta | RER E | 26,69 | 26,69 |
| Saint-Maur - Créteil | RER A | 41,26 ± 0,50 | 42,52 ± 0,78 |
| Arts et Métiers | M11 | 19,41 ± 0,63 | 19,41 ± 3,09 |

Validation croisée finale : erreur médiane ajustée 2,091 m, contre 2,085 avant B. Facteur sigma 1,67, contre 1,72.
