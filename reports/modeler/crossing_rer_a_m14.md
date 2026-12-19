# Croisement RER A × ligne 14 près de Saint-Lazare (D-023.5) : dossier, mécanisme, critère d'essai

Modélisateur, 2026-12-14. Dossier préparé sans décider. Aucun calcul complet lancé. Chiffres tirés de
`data/interim/model/z_rail.parquet` et `crossings.parquet` (réglage actuel), de l'essai `ecarts_entre_lignes`
(hors dépôt, voir `ecarts_entre_lignes.md`) et de `data/interim/anchors.parquet`.

## (a) Où est le croisement dans le modèle

Quatre croisements en plan (les deux voies de chaque ligne sont dessinées), groupés à 5 m près autour de
x = 650 346, y = 6 864 021 (Lambert-93). C'est sous le quartier Saint-Augustin - boulevard Haussmann. Sol (relief IGN)
31,6 m.

| Croisement | Voie ligne 14 (layer) | Voie RER A (layer) | Ordre retenu | Source de l'ordre | Garde |
|---|---|---|---|---|---|
| 237 | osm:way:445446055 (−6) | osm:way:539777645 (−5) | RER A dessus | layer_osm | 5,75 m |
| 238 | osm:way:445446055 (−6) | osm:way:680119426 (−5) | RER A dessus | layer_osm | 5,75 m |
| 648 | osm:way:1229873148 (−6) | osm:way:680119426 (−5) | RER A dessus | layer_osm | 5,75 m |
| 649 | osm:way:1229873148 (−6) | osm:way:539777645 (−5) | RER A dessus | layer_osm | 5,75 m |

Entre quelles stations :
- **ligne 14** : entre Saint-Lazare (point de station à 166 m ; 126 à 131 m le long de la voie) et Madeleine (504 m ;
  512 à 520 m le long de la voie) ;
- **RER A** : entre Charles de Gaulle - Étoile (2,0 km) et Auber (450 m le long de la voie). Il passe sous la station
  Saint-Augustin de la ligne 9 (point de la station à 111 m).

Altitudes du rail au croisement (moyenne des quatre) :

| | Ligne 14 | RER A | Ligne 14 − RER A |
|---|---|---|---|
| Réglage actuel | 7,8 | 13,5 | −5,75 (garde active) |
| Essai `ecarts_entre_lignes` (10 écarts) | 5,2 | 11,0 | −5,75 (garde active) |

Stations voisines dans le modèle (actuel → essai) :
- Saint-Lazare M14 : 8,81 → 6,65, appui 13,82 ± 2,42 ;
- Madeleine M14 : 8,16 → 7,79, appui 8,05 ± 1,42 ;
- Auber RER A : 3,45 → 3,35, appui 2,36 ± 1,12.

La garde est active dans les deux cas : c'est elle qui tient l'écart à 5,75 m.

## (b) Faits du dépôt sur l'ordre vertical de la ligne 14 et du RER A

Pour la ligne 14 au-dessus (cotes) :
- **ap_006** (Saint-Lazare M14, appui vérifié). Étude d'impact d'Eole 2018, fig. 47 p. 25 : rail de la station
  Saint-Lazare de la ligne 14 « +12,66 env », terrain « +31,84 env » sur la même figure (faits
  `apport_eole_eia_2018_097` et `_096`). Profondeur 19,18 m, d'où un rail à 13,82 m. Repère non écrit, lecture
  floue, sigma 2,4.
- **cp_m10m14_055** (Madeleine M14, appui vérifié, source `web_pop_merimee_acr0000727`) : rail 8,05 ± 1,42.
- **cn_001 et v4_ra_001** (Auber RER A, appuis vérifiés) : rail 1,66 et 3,06, médiane 2,36 ± 1,12.
- **ec_004** (candidat, verdict attendu). Doc. 137 des notices RER 1965 et 1967, faits `etrer_034` / `etrer_033`,
  coupe « Sous la station Saint-Augustin » : rail de la ligne 9 à 23,00, rail du RER A à 6,40, soit 16,60 m
  d'écart. Avec l'appui de la ligne 9 (et_004, 23,40 ± 1,12), le RER A est vers 6,80 ± 1,63 sous Saint-Augustin,
  à 137 m du croisement.

Pour l'ordre relatif à d'autres lignes, sans cote du RER A :
- `apport_gares_poles_hsl_012` et `_017` (chapitre Puliti et Zampieri 2023) : la ligne 14 est posée sur la
  « chambre sous ligne 14 » du RER E, à l'ouest d'Haussmann - Saint-Lazare ;
- `apport_eole_eia_2018_101` : le RER E passe « à très faible distance sous le radier de la ligne 14 ».
- Ces faits placent le RER E sous la ligne 14, pas le RER A.

Pour la ligne 14 au-dessous :
- **OSM** : `layer` −6 pour les deux voies de la ligne 14, −5 pour les deux voies du RER A, sur les quatre paires
  ci-dessus. Pas de `level`, pas de source de hauteur.
- **Wikipédia FR, « Ligne 14 du métro de Paris »** (copie dans `data/raw/wikipedia/fr/`) : « après avoir desservi
  cette station [Saint-Lazare], la ligne passe sous les lignes 3 et 13 puis se dirige en pente vers le sud, en
  tréfonds d'immeubles, sous les tunnels de la ligne A du RER et de la ligne 9 du métro ». La phrase parle bien de
  ce croisement : c'est le premier passage après Saint-Lazare vers le sud, avant Madeleine, et il est le seul
  croisement RER A × ligne 14 en plan de tout le modèle (les quatre lignes ci-dessus). Le même article dit plus loin que la ligne « remonte
  au-dessus du tunnel sud de la ligne A du RER ». Ce second passage est à l'autre bout, vers Gare de Lyon ; il ne
  concerne pas ce croisement. La phrase n'est relevée dans aucun fichier de faits. Aucune source n'est citée pour
  elle.

## (c) Ce que les cotes écrites impliquent au croisement

Méthode : interpolation linéaire le long de chaque ligne, entre l'appui le plus proche de chaque côté
(`crossing_orders.orders_contradicted`). Sigma = racine(somme des sigmas des appuis pondérés² + 0,5² + (1 % de la
distance au plus proche)²). Le dernier terme couvre un profil non linéaire.

| Hypothèse | Ligne 14 (m) | RER A (m) | Ligne 14 − RER A | Exigé par `layer` | Contradiction |
|---|---|---|---|---|---|
| Appuis vérifiés seuls | 12,7 ± 2,4 (Saint-Lazare 130 m, Madeleine 515 m) | 7,9 ± 4,6 (Auber 450 m, Étoile 1,98 km) | +4,8 ± 5,2 | ≤ −5,75 | 2,0 sigmas |
| Avec ec_004 (voies RER A reliées au point de Saint-Augustin) | 12,7 ± 2,4 | 5,75 ± 1,95 (Saint-Augustin 140 m, Auber 450 m) | +6,9 ± 3,1 | ≤ −5,75 | 4,1 sigmas |

Lecture :
- La ligne 14 au croisement est tenue par Saint-Lazare, à 130 m. À 40 ‰ (pente maximale du métro), la voie ne peut
  pas descendre de plus de 5,2 m sur cette distance. Avec la ligne 14 au-dessous, le rail serait à moins de 0 m
  environ (RER A 5,75 − 5,75). La station Saint-Lazare serait alors au plus vers 5,2 m, contre 13,82 ± 2,42 écrit :
  3,6 sigmas.
- Sans ec_004, la contradiction tient à Saint-Lazare et Auber seulement (2 sigmas). Elle reste du côté de la ligne
  14 au-dessus.
- Les deux faits contre sont un `layer` (ordre seulement) et une phrase non sourcée.
- Ni la levée ni l'inversion ne sont décidées ici.

## (d) Autres croisements `layer_osm` contredits de plus de deux sigmas

Recensement avec la même interpolation : 699 croisements à ordre `layer_osm` ou `layer_osm_contradictory` ; ceux où
les deux lignes ont un appui de chaque côté sont testés. Rien n'est changé.

| Croisements | Lieu (L93) | Lignes | Dessus selon OSM | z dessus (m) | z dessous (m) | Contradiction |
|---|---|---|---|---|---|---|
| 426, 427, 577, 703 | 650 665, 6 865 036 (place de Clichy) | M2 × M13 | M13 | 20,5 ± 9,6 (Saint-Lazare 940 m, Mairie de Clichy 2,7 km) | 52,2 ± 5,0 (Blanche 490 m, Étoile 2,6 km) | 3,4 à 3,5 sigmas |
| 237, 238, 648, 649 | 650 346, 6 864 021 (Saint-Augustin) | M14 × RER A | RER A | 7,9 ± 4,6 | 12,7 ± 2,4 | 2,0 sigmas |

Place de Clichy : la ligne 2 y est proche du sol (aérienne plus à l'est). La ligne 13 est plus profonde selon tous
ses appuis. Les sigmas sont larges : appuis lointains sur la ligne 13. À instruire comme le cas présent, pas plus.

## Mécanisme de levée (inactif par défaut)

- `pipeline/inference/crossing_orders.py`, table versionnée `LIFTED_ORDERS`, sur le modèle de `REPLACEMENTS`
  dans `anchors.py`. Une entrée nomme :
  - les deux lignes ;
  - les paires de voies OSM ;
  - les faits qui contredisent l'ordre (appuis, écarts, faits de Lecteur) et ceux qui le soutiennent ;
  - les stations citées de chaque côté ;
  - la décision qui l'autorise.
  Une entrée existe : `rer_a_m14_saint_lazare`.
- `lift_orders` lève l'ordre des croisements cités. Seuls les ordres de source `layer_osm` ou
  `layer_osm_contradictory` sont levés, jamais un ordre écrit. Il n'y a pas d'inversion : `above` devient vide,
  donc aucune garde n'est imposée ni contrôlée. L'ordre d'OSM est gardé (`lifted_above`) et la source devient
  `lifted:layer_osm`.
- Validation croisée : quand la station retirée est la seule station citée d'un côté, l'ordre d'OSM revient pour ce
  calcul (`restore`). L'entrée cite deux stations par côté : retirer une seule station garde la levée.
- `pipeline.inference.altitudes --lift-orders` active la levée. Le rapport d'ajustement liste les ordres levés et
  `cross_validation.json` porte `lifted_orders`. Sans l'option, système et solution sont identiques au bit près
  (testé).

## Gardes réduites par un écart écrit vérifié (D-023.6, décidé par le coordinateur)

Règle mise en œuvre dans `pipeline/inference/altitudes.py` (`guards_by_deviations`, `_with_guard`,
`text_reduced_guards`), active par défaut :
- **Où.** Un écart retenu par verdict « accord » réduit la garde de chaque croisement des deux mêmes lignes situé à
  moins de `radius_m` (sinon 300 m) du point de la station de référence de l'écart.
- **Valeur.** Garde = min(garde type, max(0, |écart| − 2 sigmas)). Elle n'est jamais négative.
- **Ordre.** L'ordre reste imposé : un croisement à garde nulle garde son inégalité.
- **Écarts sans verdict.** Un écart pris avec `--trial-deviations` ne réduit rien.
- **Validation croisée.** La garde type revient quand la station retirée a un appui du même document que l'écart.
- **Rapport.** Le rapport d'ajustement liste chaque garde réduite et l'écart qui la réduit ; `cross_validation.json`
  porte `reduced_guards`.
- **Sans écart vérifié**, croisements, système et solution sont identiques (testé).

Effet prévu avec les dix verdicts actuels (calcul sur les croisements enregistrés, sans résolution) : 21 croisements.

| Lieu | Croisements | Garde type | Garde réduite | Écart |
|---|---|---|---|---|
| Étoile, M2 × RER A | 429, 430, 704, 705 | 8,50 | 8,48 | ec_003 (9,70 ± 0,61) |
| Réaumur - Sébastopol, M3 × M4 | 502, 503, 520, 521 | 5,75 | 2,40 | ec_006 (4,50 ± 1,05) |
| Saint-Lazare, M14 × RER E | 240, 241, 650, 651 | 8,50 | 6,17 | ec_008 (9,23 ± 1,53) |
| Gare de l'Est, M4 × M5 et M4 × M7 | 300 à 304, 348, 349, 402, 403 | 5,75 | 3,99 | ec_009, ec_010 (6,00 ± 1,00) |

Deux limites :
- **Gare de Lyon** : la garde de 8,5 m n'est réduite que si ec_011 (6,38 ± 0,52, candidat ajouté aujourd'hui) reçoit
  un verdict « accord ». La garde serait alors de 5,34 m.
- **Opéra n'est pas débloqué par cette règle.** L'écart écrit, ec_007, porte sur M3 − M8 (10,0 m, au-dessus de la
  garde). Le conflit d'Opéra est la garde M7 au-dessus de M8 (croisements 249 et 259, `layer_osm`), et aucun écart
  écrit ne porte sur ces deux lignes.

## Critère de l'essai unique, écrit avant tout essai

L'essai réunit trois éléments :
- **E** : écarts retenus par verdict (ec_001 à ec_010 ; ec_011 seulement s'il a un verdict « accord ») ;
- **G** : gardes réduites par écart vérifié (D-023.6) ;
- **L** : ordre RER A × ligne 14 levé.

L est inclus parce que le dossier montre une contradiction de plus de deux sigmas : 2,0 sigmas avec les seuls appuis
vérifiés, 4,1 sigmas avec ec_004, désormais vérifié. Les appuis de Saint-Michel (sm_001 à sm_003) entrent seulement
s'ils ont un verdict au moment du calcul. Dans ce cas, `pipeline.inference.anchors` est rejoué d'abord, et les deux
calculs ci-dessous utilisent le même fichier d'appuis (même `hash_anchors`).

Juge : celui de D-023 (choix 2), la validation croisée complète, station entière retirée.

Références :
- **R0, réglage actuel** (`reports/cross_validation.json`) : médiane 2,0288 m, moyenne 2,856, biais +0,015,
  facteur sigma 1,417, 4 croisements retirés.
- **R1, E seul** : déjà calculé, c'est l'essai `ecarts_entre_lignes` (mêmes dix écarts, sans réduction de garde car
  pris sans verdict) : médiane 2,0288, moyenne 2,896, biais −0,028, facteur sigma 1,425, 4 retirés.
- Valable seulement si les appuis n'ont pas changé. Sinon R0 et R1 sont à refaire sur le nouveau fichier d'appuis.

L'ensemble E + G + L est gardé si tout ce qui suit est vrai, par rapport à R0 :
1. Erreur médiane ajustée au plus 2,079 m (R0 + 0,05).
2. Erreur moyenne au plus 2,906 m (R0 + 0,05) ; biais sous 0,30 m en valeur absolue ; facteur sigma au plus 1,72
   (seuils de D-024).
3. Aucun contrôle de réalisme violé ; pas plus de croisements retirés comme intenables que R0 (4).
4. Au croisement levé, les deux rails sont séparés d'au moins 5,75 m, dans un sens ou dans l'autre (moyenne des
   quatre croisements). Lever n'autorise pas deux tunnels à se traverser. Sinon il faudrait un ordre écrit
   (inversion par un texte), pas une levée.
5. Aux croisements à garde réduite, la séparation des rails est au moins la garde réduite (contrôle de l'inégalité,
   déjà assuré par le solveur ; vérifié au rapport).
6. Chaque écart retenu est respecté à moins de 2 sigmas, ou le rapport dit pourquoi.
7. En validation croisée, aucune station n'empire de plus de 2 m par rapport à R0, sauf raison écrite. L'essai E
   avait fait empirer saint_lazare M14 de 2,6 m. Avec L, ce mécanisme doit disparaître ; s'il reste, c'est un échec.

Rejet de l'ensemble si un seul point échoue.

Attribution si le critère échoue. Deux calculs sont prévus : E + G (calcul A) et E + G + L (calcul B). Avec R0 et R1
déjà connus :
- **effet de E** = R1 − R0 ;
- **effet de G** = A − R1 ;
- **effet de L** = B − A.

Chaque effet est lu sur les mêmes mesures (médiane, moyenne, biais, facteur sigma, retraits) et sur les stations qui
changent de plus de 0,5 m. L'élément dont l'effet franchit seul un seuil est désigné. Si aucun ne le franchit seul,
c'est leur somme, et le rapport le dit. Le calcul A n'est pas un essai de plus : c'est le calcul de production
qu'appellent les verdicts (G et E sont actifs par défaut dès qu'un verdict existe). Il sert de base à L.

Pour information, non jugé : Saint-Lazare M14 à plus ou moins de 2 sigmas de son appui ; la place de Clichy (d) ;
Gare de Lyon (dépend du verdict de ec_011).

## Commandes (à lancer par le coordinateur ; non lancées)

Dossiers de sortie séparés, hors des sorties du pipeline, non suivis par Git :

```
uv run python -m pipeline.inference.altitudes --output data/interim/trials/A_deviations_guards
uv run python -m pipeline.inference.altitudes --lift-orders --output data/interim/trials/B_deviations_lifted_guards
```

Il n'y a pas de `--trial-deviations` : les écarts sont pris d'après les verdicts, donc G s'applique. `--multiplicity` est
le réglage par défaut. Environ 30 min par calcul. Ils peuvent tourner l'un après l'autre (pas en même temps : la
mémoire du solveur). `data/interim/trials/` n'existe pas encore et `--output` le crée. Ajouter
`data/interim/trials/` à `.gitignore` si ces sorties ne doivent pas être suivies (non fait ici).
