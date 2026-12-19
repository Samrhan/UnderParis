# Vérification : lot `saint_michel_1987` (sm_001 à sm_003) et écart `ec_011` (Gare de Lyon)

Vérificateur, contexte neuf, passage 1, 2026-12-14. Documents lus dans `data/raw/` (rendus à 200 dpi, zooms à 450-900
dpi, hors du dépôt). Rien n'est mesuré sur les dessins (D-015). Aucune cote d'ancien repère convertie.
`reports/modeler/` et `reports/documentalist/` non lus.

Décompte : 4 candidats, 4 accords, 0 désaccord, 0 invérifiable. Deux accords portent une correction de sigma
(sm_003 : 1,118 → 1,5 ; ec_011 : 0,52 → 0,66). Taux de désaccord : 0 %. Lot accepté.

## 1. Lecture à l'aveugle

Champs lus d'abord : id, source, page, figure, station, ligne. Pour ec_011, les champs `a` et `b` portaient déjà les
deux cotes : lecture moins aveugle, dite ici.

### Revue Études-Projets, 1er trimestre 1987 (`histolab_ratp_per003_198701`)

- **Repère.** Aucune figure n'écrit « NGF ». Le texte l'écrit plusieurs fois : « 26,50 NGF, niveau d'étiage »
  (PDF p. 22 et 24), 29,00 NGF (crue de travaux), 30,50 NGF (crue de 1982 et 1984), 20,00 NGF (toit des marnes),
  18,50 NGF (base du batardeau). Les fig. 4, 11, 12 et 13 portent « (26.50) » à l'étiage de la Seine (fig. 11 :
  « Etiage (26.50) »). Les cotes des figures sont donc dans le système que le texte appelle NGF. C'est un recoupement
  écrit. La fig. 46 partage (35.75) et (31.70) avec les fig. 4, 11 et 14. La fig. 42 se rattache par le texte :
  salle des échanges (21.50, fig. 12) + 6,70 m de dénivelée vers le quai C (texte 1987 p. 24, texte 1988 p. 9) = 28,20,
  contre « Quai (28.25) ».
- **Fig. 42** (PDF p. 38) : « Rail (27.85) », « Quai (28.25) » sous le train de la ligne C, gare Pont Saint-Michel ;
  salle des billets (32.70) ; sol du Petit Pont (35.73). Objet écrit : rail.
- **Fig. 11 et 12** (PDF p. 24) : « (8.90) » dans le couloir horizontal au pied des deux gaines, au-dessus de la gare B.
  « Quai » non écrit. Texte : les gaines débouchent « dans un couloir horizontal relié au niveau des quais par des
  pénétrations de 3,50 m ». Niveaux de quai B tirés de l'écrit seul :
  - centre : 21,50 − 12,50 (« gaines … de 12,50 m d'élévation relient les quais RATP à la salle d'échanges », 1988) =
    9,00 ;
  - sud : (29.60) fig. 14 − 9,10 − 11,40 (1988) = 9,10 (ou 9,30 avec les 9 m et 11,30 m de 1987) ;
  - nord : (13.40) fig. 11 − gaine « de 4,80 m de dénivelée … descendant sur le quai » (p. 25) = 8,60 ;
  - « Sa profondeur est de 26 m » (1988) sous (35.15) = 9,15 (référence non écrite).
  
  La cote 8.90 est donc au niveau des quais B, à quelques décimètres près.
- **Fig. 46** (PDF p. 40) : « (25.15) » centré sur le trait du niveau des voies, entre « Voie 2 » et « Voie 1 », dans le
  tunnel « Ligne n° 10 », sous la salle (31.70) et le sol (35.75). Texte : la salle est « au-dessus des ouvrages
  d'avant-gare de la station Cluny : les deux voies de la ligne 10 encadrent une voie de raccordement avec la ligne 4 »
  (PDF p. 26) ; « au-dessus de l'ouvrage à trois voies d'avant-gare (illustration 46) » (PDF p. 39). La cote est dans
  l'avant-gare de Cluny, pas entre les quais.

### Revue Études-Projets, 1er trimestre 1988 (`histolab_ratp_per003_198801`)

Gare inaugurée le 15 février 1988. Station Cluny rouverte sous le nom « Cluny/La Sorbonne » le 17 février 1988. Ce
numéro ne donne aucune cote. Il confirme les dénivelées : 12,50 m (salle d'échanges - quais B), 6,70 m (vers le quai
C), 9,10 m et 11,40 m (accès sud, contre 9 m et 11,30 m en 1987), salle d'échanges « à 13 m de profondeur environ »,
gare B « de 26 m » de profondeur, salle des billets de l'accès est « construite au-dessus des voies ».

### Bulletin RATP, septembre 1977 (`histolab_ratp_per001_197709`), PDF p. 18

Une seule figure, « Coupe de l'ouvrage \"Gare de Lyon\" ». Niveau « GARE SNCF » : « 21.10 », triangle de niveau sur le
dessus des deux quais, trains plus bas. Niveau « STATION RER » : « 14.90 », triangle sur le dessus du quai, trains
plus bas dans les tunnels latéraux. Les deux cotes désignent des quais. Différence : 6,20 m.

## 2. Comparaison avec les candidats

| id | candidat | relu | verdict |
|---|---|---|---|
| sm_001 | RER C, rail 27.85, sigma 0,707, objet écrit | Rail (27.85), fig. 42 | accord |
| sm_002 | RER B, quai 8.90, sigma 1,118, objet déduit | (8.90), niveau des quais B par l'écrit (8,60 à 9,30) | accord |
| sm_003 | M10 Cluny, rail 25.15, sigma 1,118 | (25.15), voies de l'avant-gare à trois voies | accord, sigma → 1,5 |
| ec_011 | RER D − RER A, 6,38 m au rail, sigma 0,52 | 21.10 et 14.90, quais, même coupe | accord, sigma → 0,66 |

- **sm_001.** Valeur, objet, page et figure conformes. Repère établi par l'écrit (chaînage ci-dessus). L'étiquette
  ajoute « sols écrits à moins de 0,7 m du relief IGN » : une comparaison au relief n'est pas un recoupement écrit, à
  retirer (le chaînage écrit suffit). Le remplacement de **cn_081** est justifié : même station, même ligne. cn_081 vient
  d'un profil de projet du Génie civil sans repère écrit (« Rails (28.17) / (33.85) », profondeur 5,68 m, sigma 4,7).
  sm_001 est un rail écrit, sur un ouvrage existant, au repère établi par l'écrit. Pas de coexistence.
- **sm_002.** La cote est écrite. Son objet (le niveau des quais) est déduit du texte, comme le candidat le dit, et
  quatre recoupements écrits indépendants le confirment. L'étiquette doit dire « objet déduit du texte » et retirer le
  relief IGN. Le passage du quai au rail, fait plus loin, doit ajouter son propre terme : la hauteur du quai n'est pas
  écrite.
- **sm_003.** Station et ligne justes. Le candidat dit « sous la salle Cluny » sans dire « avant-gare ». La cote est
  dans l'ouvrage d'avant-gare à trois voies et elle peut porter sur la voie centrale de raccordement. Terme de position
  ajouté au sigma : sqrt(1,118² + 1,0²) = 1,5.
- **ec_011.** Même figure, quais des deux lignes annoncées, à Gare de Lyon. Le passage au rail est dit dans `computation`,
  avec 0,92 m (RER D) et 1,10 m (RER A). Ces hauteurs ne sont pas écrites dans le document. La hauteur des quais SNCF,
  encore en projet en 1977, n'est pas sûre : sigma 0,66 (0,3 m par hauteur). Le double emploi avec cn_030 et cn_032 est
  admis par D-027.1.

Double compte : aucun appui retenu sur `cluny_la_sorbonne` ni sur `saint_michel_notre_dame` RER B. cn_081 (RER C) est
remplacé par sm_001. À Gare de Lyon, cn_030 et cn_032 viennent des mêmes cotes que ec_011 (règle D-027.1).

Remarque sur le repère : en 1987, « NGF » peut désigner l'ancien système orthométrique et non l'IGN 69. Le terme de
repère de 0,5 m porté par les trois appuis couvre cet écart.

## 3. Tests

Commande : `uv run pytest tests/test_saint_michel_anchors.py tests/test_guards_deviations.py tests/test_lifted_orders.py -q`

```
......................................                                   [100%]
(16 avertissements osqp : DeprecationWarning « polish », PendingDeprecationWarning « raise_error »)
38 passed, 16 warnings in 0.89s
```

- Les trois fichiers ne sont pas suivis par Git (`??`). Leur historique ne peut pas être contrôlé et aucun
  affaiblissement depuis leur création ne peut être exclu. `tests/acceptance/` n'est pas modifié. Aucun `skip`, aucun
  `xfail`.
- Aucun test vide ni écrit pour passer à coup sûr. Trois points faibles :
  - `test_no_path_of_machine` passe sans rien vérifier si le fichier de sortie n'existe pas ;
  - `test_facts_of_table_existent` saute les faits `deviation:`, et ne vérifie les faits `support:` que si
    `anchors_detail.parquet` existe ;
  - `test_written_elevation_such_as_is` et `test_inferred_object_sigma_wide_plus` comparent le lot aux faits produits par
    la même chaîne : ils vérifient la cohérence, pas la lecture du document. Seul `test_rer_c_written_rail` fixe une
    valeur du document (27.85).
- Aucun test ne couvre la position « avant-gare » de sm_003. Aucun test ne vérifie que l'étiquette de preuve ne
  s'appuie pas sur le relief. `test_gardes_ecarts.py` et `test_ordres_leves.py` sont synthétiques et ne lisent pas
  ec_011.

## 4. Non vérifié

- La hauteur réelle des quais (RER A, RER D à Gare de Lyon, RER B à Saint-Michel) : rien d'écrit dans ces documents.
- La distance entre la coupe de la fig. 46 et les quais de Cluny - La Sorbonne : non écrite.
- Le système exact désigné par « NGF » en 1987 (ancien système ou IGN 69).
