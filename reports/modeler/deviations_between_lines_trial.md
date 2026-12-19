## Mécanisme (pipeline.inference.altitudes)

- `read_deviations` lit ce lot ; un écart n'est retenu qu'avec un verdict « accord » dans
  `reports/verification/ancrages_<lot>.json` (correction de valeur appliquée, sigma au plus grand). L'option
  `--trial-deviations` prend aussi les candidats sans verdict ; elle est inactive par défaut.
- `equations_deviations` pose chaque écart en équation souple z_A − z_B = d de poids 1/sigma² (tag `ecart_lignes`,
  `System.combination`) : « stations » (premier nœud des deux stations, plates), « croisement » (interpolation sur
  les deux segments à chaque croisement des deux lignes près de la station, sigma × racine(n)), « voisin » (station A
  et projection sur le segment le plus proche de la ligne B, 40 m au plus). Un écart non placé est listé, jamais forcé.
- Les appuis directs ne sont pas touchés : l'écart s'ajoute. Sans écart retenu, système et solution identiques au
  bit près (testé).
- Validation croisée : l'écart reste quand une station est retirée, sauf s'il vient du même document qu'un de ses
  appuis.
- Tests : `tests/test_line_offsets.py` (22) et `tests/test_deviations_batch.py` (14), écrits avant le code (21 échecs au
  premier passage du premier fichier, 14 erreurs de collecte du second).

## Appuis directs nouveaux

Aucun. La Défense RER E est déjà appui (ap_004, cn_031). Son défaut (modèle 27,6 contre 24,8) vient du côté de
Nanterre : la tête de tunnel OSM est posée vers 47,6 m sur le relief, à 550 m ; à 40 ‰, la station ne peut pas
descendre sous 26 m environ. L'étude d'impact écrit le point bas du site de Nanterre « environ 37 m NGF »
(projet) : piste de correction pour le Topologue ou le Modélisateur, non faite ici. Les autres altitudes NGF libres
sont des couloirs, des niveaux techniques ou des lignes absentes du modèle.

Place d'Italie (message du coordinateur) : la valeur de 2021-2024 n'est ni un appui ni une contradiction. Le couloir
CR 218 (+47,85 NGF) et le couloir où arrivent les escaliers de 5 m depuis les quais M6 ne sont pas reliés par un texte.
Si c'était le même, le quai M6 serait vers 52,85, soit un rail vers 52,0 : 0,3 m sous l'appui actuel (52,28). C'est
compatible, sans plus. L'appui de 1903 (gc42_a_017, gc42_a_018) n'est pas converti : `datum_altitude` vaut
« nivellement de l'époque (non converti) ». La cote est prise telle quelle, comme toutes les cotes du lot gc42
vérifiées par le Vérificateur, avec sigma 1,0. L'écart possible entre ce nivellement et le NGF actuel n'est donc pas
corrigé ; il entre dans le sigma. Cette valeur de 2021-2024, si un texte rattache les deux couloirs, serait un bon
contrôle de cet écart de repère.

République : rail M5 30,12 au croisement et rail M3 23,52 sur le même profil de 1903 (6,60 m). La cote M5 a reçu un
verdict « invérifiable », et le croisement est à « environ 40 m » de l'axe de la station M3. Ce n'est pas un écart
entre stations. Les escaliers de 1974 (4,16 et 5,12 m) n'ont pas de départ commun écrit. Rien retenu.

Nation (`nation_equipements_faits.jsonl`) : aucune hauteur chiffrée.

## Essai (un seul calcul complet, écarts pris par le paramètre d'essai explicite)

### Critère, écrit avant l'essai (D-024)

Écrit le 2026-12-14, au lancement du calcul, avant d'en connaître le résultat.

- Juge : la validation croisée complète de `pipeline.inference.altitudes` (station entière retirée), sur le même
  fichier d'appuis que le réglage actuel (`reports/cross_validation.json` : 174 appuis, empreinte
  `f67f9a3d69163f5a`, médiane 2,029 m).
- L'essai est gardé si (1) l'erreur médiane ajustée ne se dégrade pas de plus de 0,05 m (au plus 2,079 m) et (2)
  chaque écart est respecté à mieux que 2 sigmas, ou le rapport dit pourquoi non.
- Pour information seulement (non jugé) : moyenne, biais, facteur sigma, croisements retirés, contrôles durs.
- Commande : `uv run python -m pipeline.inference.altitudes --trial-deviations --output <dossier hors dépôt>`. Rien n'est
  écrit dans `data/interim/model/z_rail.parquet`, `data/interim/anchors.parquet`, `reports/cross_validation.json`
  ni `reports/verification/`.

### Résultat (calcul complet de 29 min, sorties hors dépôt)

Premier lancement arrêté au bout de 15 s par un défaut : dans `solve_with_withdrawals`, la variable des écarts de
croisement du solveur masquait les écarts entre lignes à la deuxième passe. Renommée ; test ajouté
(`test_resolution_with_withdrawals_and_deviations`). Aucun résultat n'avait été produit : le calcul relancé est le seul essai.

| Mesure | Réglage actuel | Essai (10 écarts) |
|---|---|---|
| Erreur médiane ajustée (m) | 2,0288 | 2,0288 (+0,0001) |
| Erreur moyenne ajustée (m) | 2,856 | 2,896 |
| Biais (m) | +0,015 | −0,028 |
| Facteur sigma | 1,417 | 1,425 |
| Croisements retirés | 4 | 4 (les mêmes) |
| Violation dure max (m) | 5e-8 | 1e-7 |

Respect des écarts dans la solution complète :

| Id | Écrit (m) | Avant (m) | Essai (m) | Écart / sigma |
|---|---|---|---|---|
| ec_001 Étoile M1 − RER A | 16,21 | 14,74 | 15,88 | −0,65 |
| ec_002 Étoile M6 − RER A | 16,19 | 16,09 | 16,28 | +0,19 |
| ec_003 Étoile M2 − RER A (croisement) | 9,70 | 9,07 | 9,94 | +0,40 |
| ec_004 Saint-Augustin M9 − RER A | 16,60 | 8,67 | 14,78 | −1,53 |
| ec_005 Nation M2 − RER A | 19,49 | 18,41 | 19,42 | −0,14 |
| ec_006 Réaumur M4 − M3 (croisement) | 4,50 | 5,76 | 5,76 | +1,20 |
| ec_007 Opéra M3 − M8 | 10,00 | 11,64 | 11,46 | +1,44 |
| ec_008 Saint-Lazare M14 − RER E (croisement) | 9,23 | 8,51 | 8,51 | −0,47 |
| ec_009 Gare de l'Est M5 − M4 | 6,00 | 6,79 | 6,48 | +0,48 |
| ec_010 Gare de l'Est M7 − M4 | 6,00 | 5,93 | 5,93 | −0,07 |

Verdict au regard du critère : **critère tenu** (médiane +0,0001 m ; dix écarts à moins de 2 sigmas, le pire à 1,53).
Aucun verdict n'est écrit ici (Vérificateur).

Effet sur les stations (validation croisée, erreur ajustée de la station retirée) : 16 stations pires de plus de
0,05 m, 14 meilleures. Les écarts tirés du même document qu'un appui sont bien retirés avec lui : Étoile, Nation,
Saint-Augustin, Réaumur, Gare de l'Est gardent leur erreur. Trois dégradations nettes, toutes au même endroit :

| Station | Avant (m) | Essai (m) |
|---|---|---|
| saint_lazare M14 | −7,6 | −10,2 |
| haussmann_saint_lazare RER E | −0,6 | −2,9 |
| madeleine M14 | +0,7 | −1,8 |

Cause : ec_004. Pour approcher 16,60 m, le RER A descend d'environ 1 m sous Saint-Augustin (min 7,07 → 6,83, max
15,32 → 14,29 dans un rayon de 400 m) et la station M9 monte (23,05 → 24,20, appui 23,40). La ligne 14 passe sous le
RER A tout près (garde 5,75 m, ordre `layer_osm`) : elle est poussée vers le bas (7,3 à 9,7 → 4,9 à 7,6), et le RER E,
sous la ligne 14, la suit (0,1 à 5,2 → −2,4 à 3,5). Dans la solution complète, la station Saint-Lazare M14 passe de
8,81 à 6,65 m contre un appui à 13,82. C'est le conflit déjà noté en D-023.5 : l'ordre et la garde de ce croisement
RER A × M14 ne tiennent pas avec un RER A à 6,4 m écrit. ec_008 n'y est pour rien (retiré avec l'appui
Saint-Lazare, même document).

Effet ailleurs dans la solution complète : Étoile M1 46,94 → 47,49 (appui 47,95), M6 48,29 → 47,89 (48,15),
RER A 32,20 → 31,61 (32,36) ; Nation M2 43,86 → 44,39 (45,19), RER A 25,45 → 24,97 (25,91). Réaumur et Opéra ne
bougent presque pas : les gardes de croisement (inégalités dures) l'emportent sur un écart souple. 1235 nœuds
bougent de plus de 0,5 m, au plus 5,8 m (autour de Saint-Lazare).

Avis du Modélisateur (pour le Vérificateur, non contraignant) : le critère écrit est tenu, mais ec_004 dégrade
Saint-Lazare par un effet de chaîne. Garder ec_004 suppose de trancher d'abord le croisement RER A × M14 (D-023.5).
Les neuf autres écarts n'ont pas d'effet négatif visible.

## Après les verdicts (2026-12-14)

- Verdicts du Vérificateur : 10 accords sur 10 (`reports/verification/ancrages_ecarts_entre_lignes.json`). Valeurs et
  sigmas des dix candidats jugés inchangés (testé).
- Règle de double emploi, décidée par le coordinateur et appliquée partout : un écart entre deux cotes d'une même figure
  est proposé même si chaque cote sert aussi d'appui. Les deux appuis portent l'incertitude du sol ou du repère,
  commune aux deux ; l'écart ne la porte pas et exprime cette corrélation. ec_001, ec_002 (Étoile) et ec_005 (Nation)
  restent donc retenus. Gare de Lyon, écarté auparavant pour ce motif, devient le candidat **ec_011** (RER D − RER A,
  6,38 m au rail, 6,20 m de quai à quai, sigma 0,52). Sans verdict, il n'est pas retenu.
- Détails corrigés : la citation de ec_002 porte la lecture « 48,25 à 48,29, dernier chiffre masqué » ; chaque écart
  porte le chemin du fichier lu (`file`), pour ec_008 `data/raw/apport_utilisateur/EOLE-EIA-Chapitre2.pdf`.
- Tests modifiés à la suite de cette décision (dans mon propre fichier `tests/test_deviations_batch.py`) : Gare de Lyon
  n'est plus attendu parmi les écartés mais parmi les candidats ; `test_kept_nothing_without_verdict` porte maintenant
  sur le lot en mémoire écrit dans un fichier temporaire, avec des verdicts vides, pour rester actif quand les vrais
  verdicts existent.
