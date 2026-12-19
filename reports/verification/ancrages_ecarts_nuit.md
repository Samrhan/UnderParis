# Vérification des écarts ec_012 (Miromesnil) et ec_013 (Odéon), passage 1

Vérificateur, contexte neuf, sans réseau (documents en cache dans `data/raw/`). Pages rendues en image hors du dépôt.
Verdicts dans `reports/verification/ancrages_ecarts_nuit.json`.

**Limite de l'aveugle** : les champs `a` et `b` des candidats contiennent les cotes écrites (`written_elevation`). Je les
ai affichées en lisant le lieu et les lignes. La différence, le sens, le sigma et le calcul n'ont été lus qu'après
la lecture des documents. L'aveugle est donc partiel, comme pour `ec_011`.

## 1. Lecture des documents (avant comparaison)

### Miromesnil, bulletin RATP mai-juillet 1973, PDF p. 10 (planche) et p. 11 (texte)
- Une seule planche, « Station MIROMESNIL — lignes nos 13 et 9 — plan et coupes », avec un plan et les coupes AB, IJ et GH.
- Coupe IJ (sous la rue La Boétie, à travers la station de la ligne 9 allongée) : quai **(25.31)**, cote **(24.48)**
  sous le train (niveau de roulement), salle des billets (28.60), plafond (30.97), rue (32.35).
- Coupe GH (sous l'avenue Percier, à travers la station de la ligne 13) : quai **(19.35)**, écrit des deux côtés,
  **(18.50)** sous le train, sol des salles d'échanges (25.60), rue (32.85).
- Même planche, même repère. Le repère n'est pas nommé et rien n'est converti. Toutes ces valeurs sont des cotes
  écrites : rien n'est mesuré sur le dessin (D-015).
- État : existant (ouvrage mis en service, texte au passé).
- Ligne au-dessus : la ligne 9. Le texte de la p. 11 dit « perpendiculairement à la station de la ligne n° 9 et
  au-dessous d'elle ».
- Différence quai-quai : 25,31 − 19,35 = **5,96 m**. La hauteur du quai au-dessus du roulement est écrite des deux
  côtés (0,83 et 0,85) ; au roulement, la différence vaut 5,98 m.
- Recoupement indépendant dans le texte de la p. 11 : salles d'échanges au « niveau 25,60 » et escalier mécanique de
  « 6,25 m d'élévation » vers chaque quai de la ligne 13. On en tire un quai à 19,35, ce qui est exact.
- Désaccord : le texte place les quais de la ligne 9 « au niveau » des salles (25,60), la coupe IJ à 25,31, soit
  0,29 m. Le plan porte aussi (25.35) sur les quais de la ligne 9.
- Lieu : les deux stations se croisent en plan sous la rue La Boétie. La coupe IJ est au droit du croisement, la
  coupe GH à une quarantaine de mètres. Le quai de la ligne 13 est à 19,30-19,35 sur toute la coupe AB.

### Odéon, bulletin RATP juin-juillet 1972, PDF p. 15 (bulletin p. 13)
- Phrase entière : « A cet endroit la ligne n° 4 est assez profonde, puisque ses quais sont à 11,20 m sous le
  niveau du sol ; la ligne n° 10 est moins profonde, 6,37 m seulement séparent ses quais du sol. »
- Ce sont deux profondeurs de quais, dans la même phrase, sous un même « sol » qui n'est pas situé (le sol de la
  station).
- État : existant en 1972. La ligne 10 est au-dessus.
- Différence : 11,20 − 6,37 = **4,83 m**.
- Contexte, dans le même article :
  - un escalier mécanique de 5,44 m d'élévation part d'un palier qui est « de niveau » avec le quai Austerlitz de la
    ligne 10 ;
  - des escaliers de 22 et 27 marches vont de ce palier aux quais de la ligne 4 ;
  - avant 1972, les voyageurs de la ligne 4 montaient « deux volées successives de 22 marches ».
- Ces nombres ne se referment qu'à 0,5-1 m près :
  - le palier est à 5,44 m sous le débouché, alors que le quai de la ligne 10 est à 6,37 m sous le sol ;
  - avec des marches de 0,16 à 0,18 m, 22 à 27 marches font 3,5 à 4,9 m ;
  - ni la hauteur des marches ni la position exacte du palier ne sont écrites.
- Sens confirmé indépendamment : la ligne 10 franchit la ligne 4 par le dessus (`campagne_m4_075`) et le
  raccordement passe sous les quais de la ligne 10 (`dlc_eq_009`).
- Profondeur de la ligne 4 recoupée par le profil de 1906 : rail à 12,48 m sous le sol (état projet), soit un quai
  vers 11,6 m. L'écart avec 11,20 est de 0,4 m.
- Lieu : les deux stations sont côte à côte, parallèles, sous le boulevard Saint-Germain. Les points d'arrêt du
  modèle sont à environ 17 m l'un de l'autre. Le croisement des voies n'est pas au droit des quais.

## 2. Comparaison aux candidats

| id | candidat | relu | verdict |
|---|---|---|---|
| ec_012 | M9 − M13 = +5,96 ± 0,595, lieu « stations » | +5,96 (quais), +5,98 (roulement) | accord |
| ec_013 | M10 − M4 = +4,83 ± 0,59, lieu « stations » | +4,83 | accord, sigma relevé à 0,8 |

### ec_012
- La valeur, le sens et les faits cités (`dla_eq_039`, `dla_eq_036`) sont justes.
- Passer du quai au rail est légitime : les hauteurs de quai écrites sont égales à 0,02 m près.
- Le sigma de 0,595 couvre le désaccord coupe/texte, 0,29 m (0,5 sigma).
- Aucune source contraire dans les lots.
- Points d'application : les nœuds d'appui des deux stations sont à 56 m l'un de l'autre. Les deux quais sont plats
  au droit du croisement : ces points se correspondent.

### ec_013
- La valeur, le sens et les faits cités (`dlc_eq_002`, `dlc_eq_001`) sont justes.
- Passer du quai au rail par une hauteur type commune est acceptable à 0,1 m près : ligne 4 sur pneus depuis 1967,
  ligne 10 sur fer. Le rehaussement des quais de la ligne 4 en 2019 ne touche pas l'état de 1972.
- La tension interne de l'article (escalier mécanique, nombres de marches) et l'écart de 0,4 m avec le profil de
  1906 ne contredisent pas la phrase. Ils montrent seulement que 0,59 est trop serré. **Correction : sigma 0,8.**
- Le lieu « stations » convient, puisque les stations sont côte à côte.

## 3. Lecture par le calcul
- `pipeline.inference.altitudes.read_deviations()` lit le fichier de verdicts (motif `ancrages_*.json`). Il retient
  ec_012 (5,96 ± 0,595) et ec_013 (4,83 ± 0,8, correction appliquée), ec_013 compris, alors qu'il vient de
  `ecarts_profondeurs.jsonl`. Au total, 13 écarts sont retenus.
- `equations_deviations` place les deux écarts, sans écart non placé.

## 4. Tests
`uv run pytest tests/test_deviation_miromesnil.py tests/test_deviations_batch.py tests/test_suspended_orders.py tests/test_platforms_layers.py -q` :

```
..............................................                           [100%]
46 passed in 2.91s
```

Les quatre fichiers ne sont pas suivis par Git : je n'ai aucun historique pour repérer un assouplissement. Aucun
`xfail`. Les `skip` sont conditionnels (modèle absent, or_055 sans accord) et aucun n'a joué ici.
- `test_ecart_miromesnil.py` : il compare les champs des candidats à des constantes écrites à la main (25,31,
  19,35, 11,20, 6,37, plancher du sigma). Il protège donc les données contre une régression, mais ne relit pas le
  document. `test_read_deviations_lit_two_files` ne fait qu'inspecter le code source : c'est un test faible.
- `test_ecarts_lot.py` : il recalcule les valeurs depuis les faits, vérifie qu'un écart sans verdict n'est pas
  retenu et que le lot se place dans le modèle. Ce sont des comportements réels. Le placement ne porte que sur le
  lot `ecarts_entre_lignes`, pas sur ec_013 (vérifié à part ci-dessus).
- `test_ordres_suspendus.py` : il éprouve la suspension et la levée des ordres sur de petits cas construits (refus
  sous deux sigmas, table vide) et sur le modèle réel. Il vérifie un comportement.
- `test_platforms_layers.py` : il teste le rattachement des quais par les couches sur des cas synthétiques et sur le
  modèle canonique. Il vérifie un comportement.

## 5. Non vérifié
- La hauteur réelle des quais au-dessus du rail à Odéon en 1972 (non écrite).
- La position exacte du palier et la hauteur des marches à Odéon.
- Je n'ai consulté aucune source en ligne (pas de réseau).
