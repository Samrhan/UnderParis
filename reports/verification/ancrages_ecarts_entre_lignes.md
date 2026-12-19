# Vérification du lot « ecarts_entre_lignes » (passage 1)

Lot : `data/interim/depth-hunter/ecarts_entre_lignes.jsonl`, 10 candidats de type « ecart » (ec_001 à ec_010).
Contrôle : 100 % des candidats, à l'aveugle (cotes relevées sur le document avant de lire valeur, sigma, calcul et citation).
Je n'ai pas lu `reports/modeler/` avant d'écrire les verdicts.

## Décompte

| verdict | nombre |
|---|---|
| accord | 10 |
| désaccord | 0 |
| invérifiable | 0 |

Taux de désaccord : 0 %. Lot accepté. Aucune correction de valeur ni de sigma.

Remarque principale, sans désaccord : ec_001, ec_002 et ec_005 font double emploi avec deux appuis déjà retenus. Ces appuis
viennent des mêmes cotes et du même sol écrit (et_001 + et_003, et_002 + et_003, cn_083 + cn_084). La règle du lot lui-même
(« écarts redondants avec deux appuis tirés des mêmes cotes : écartés », cas de Gare de Lyon) aurait dû les écarter. À trancher
par l'auteur du lot.

Règles contrôlées pour chaque candidat : les deux cotes sont écrites sur la même figure, rien n'est mesuré sur le dessin
(D-015), aucune cote d'ancien repère n'est convertie (seule la différence sert).

## Par candidat

### ec_001 : Étoile, M1 − RER A (stations) : accord
- À l'aveugle : PDF 1965 p. 13, Doc. 133, coupe transversale « STATION ÉTOILE ». Je lis « Rail [48 29] » dans la station
  « ligne n°1 », et « Rail [32 08] » dans la station RER. Même figure. 48,29 − 32,08 = 16,21.
- Comparaison : le candidat donne 16,205 (il prend 48,285, au milieu de 48,28 et 48,29), sigma 0,5. L'état « projeté » du rail
  RER est levé par la notice d'octobre 1966 (PDF 1967 suppl. 2 p. 10) : « le niveau du rail étant à la cote 32,08 ».
  Objet et lieu sont justes.
- Double compte : et_001 et et_003 (voir l'en-tête).

### ec_002 : Étoile, M6 − RER A (stations) : accord
- À l'aveugle : « Rail [48 2?] » dans la station « ligne n°6 ». Le dernier chiffre est masqué par le trait du piédroit (5, 7
  ou 9). Je lis donc entre 48,25 et 48,29. RER : 32,08.
- Comparaison : 48,27 − 32,08 = 16,19, sigma 0,5, qui couvre ± 0,02. La citation porte « 48 25 » alors que la valeur est
  48,27. C'est une incohérence d'écriture, sans effet sur la valeur.
- Double compte : et_002 et et_003.

### ec_003 : Étoile, M2 − RER A (croisement) : accord
- À l'aveugle : le caisson « ligne n°2 » ne porte pas la mention « station ». Il est posé sur la voûte RER, avec
  « Rail [41 78] ». RER : 32,08. Écart : 9,70.
- Comparaison : la valeur est identique. La fig. 38 de la notice d'octobre 1966 (PDF 1967 suppl. 2 p. 30) écrit
  « LIGNE n°2 NIVEAU DU RAIL (41,78) » pour la « zone du croisement », côté est de la station RER. Il s'agit donc bien du
  tunnel M2 au croisement, et le lieu « croisement » est juste. Sigma 0,61 (position ± 15 m × 40 ‰) : raisonnable.
- Double compte : aucun appui M2 tiré de cette figure.

### ec_004 : Saint-Augustin, M9 − RER A (voisin) : accord
- À l'aveugle : PDF 1965 p. 15, Doc. 137, « sous la station Saint-Augustin ». Station ligne 9 : « Rail (23,00) », écrit deux
  fois. Tunnel RER dessous : « Rail (6.40) ». La couche texte du PDF lit « 6.00 », mais l'image porte nettement 6.40.
  Écart : 16,60.
- Comparaison : la valeur est identique. La figure est la même en 1967 (suppl. 1 p. 21), où la section est dite « en cours
  d'exécution ». Le tunnel est à l'aplomb de la station M9 et il n'y a pas de gare RER : le lieu « voisin » est juste.
  Sigma 1,19 : suffisant (projet + 0,5, position, valeurs rondes).
- Double compte partiel : et_004 (M9, même cote 23,00).

### ec_005 : Nation, M2 − RER A (stations) : accord
- À l'aveugle : brochure 1971, PDF p. 12. Caisson à voûtains « Ligne n° 2 RAIL (43,58) » (la station M2), au-dessus de la
  station RER « RAIL (24,09) ». Quai (25,19), sol (49,38) ENV. Écart : 19,49. Ouvrages existants.
- Comparaison : valeur identique, sigma 0,5 suffisant. Je n'ai pas relu la notice de 1967 citée en confirmation.
- Double compte : cn_083 et cn_084, mêmes cotes, même sol (voir l'en-tête).

### ec_006 : Réaumur - Sébastopol, M4 − M3 (croisement) : accord
- À l'aveugle : Génie civil t. XLII p. 382 (vue 462), fig. 16 à 18, « Traversée de la ligne n° 4 ».
  - Fig. 18 : « Rail (28,78) » (ligne 4) et « rail (24,28) » (ligne 3), cotes verticales 2,07 + 2,43 = 4,50.
  - Fig. 17 : rail M3 douteux (« 24,08 »), cote 4,50.
  - Texte : « la ligne n° 3 passe par dessous ».
- Comparaison : 4,50, identique. Projet de 1903 : le plancher de la ligne 3 fixe le niveau de passage de la ligne 4.
  Sigma 1,05 : suffisant. Repère ancien : seule la différence sert, ce qui est conforme.
- Double compte partiel : cn_087 (M4, même figure) et gc42_b_008 (M3, 24,28).

### ec_007 : Opéra, M3 − M8 (stations) : accord
- À l'aveugle : article de septembre 1972, PDF p. 30, « schéma simplifié des accès ». Niveaux écrits dans des demi-cercles :
  « 30 » au bout du trait de quai de la ligne 3, « 20 » au bout du trait de quai de la ligne 8. Écart : 10. Cohérence avec le
  texte : les escaliers de 8,30 et 8,60 m qui partent des quais de la ligne 8 arrivent au niveau 29.
- Comparaison : la hauteur de quai s'annule entre les deux lignes. Sigma 1,01 couvre l'arrondi au mètre des deux niveaux
  (juste suffisant).
- Double compte : aucun.

### ec_008 : Saint-Lazare, M14 − RER E (croisement) : accord
- Le document n'est pas sous `data/raw/apport_eole_eia_2018_chap2/` (ce dossier n'existe pas). Je l'ai trouvé sous
  `data/raw/apport_utilisateur/EOLE-EIA-Chapitre2.pdf`.
- À l'aveugle : PDF p. 25, fig. 47, coupe « Chambre sous ligne 14 ».
  - Ligne 14 : « +12,66env » sur le trait tireté des voies de la station, avec « Quai +13,62env » (0,96 plus haut, ce qui
    est cohérent avec un rail).
  - RER E dessous : « +3,426 ».
  - Écart : 9,234. Les rails RER E des autres coupes sont cohérents (2,48 à 3,72).
- Comparaison : valeur identique. La cote M14 est écrite dans la station, et la chambre est à 7,48 m du mur de la station,
  sous le tunnel « vers Madeleine ». Le lieu « croisement » est acceptable. Sigma 1,53 suffisant.
- Double compte partiel : ap_006 (M14, même cote 12,66).

### ec_009 : Gare de l'Est, M5 − M4 (stations) : accord
- À l'aveugle : Génie civil t. XLVIII p. 417 (fichier local page_n496.jpg), fig. 14, coupe ABCD.
  - Lignes 5 et 7 : « Quai (37,85) », « Rail (37,00) », hauteur 0,85 écrite entre les deux.
  - Ligne 4 : « Quai (31,85 », avec la parenthèse coupée par le bord du dessin. Pas de rail M4 écrit.
  - Écart au rail : 37,00 − (31,85 − 0,85) = 6,00.
- Comparaison : valeur identique. La correction de quai est dite. Elle reprend la hauteur écrite sur la même figure pour les
  lignes 5 et 7 : raisonnable. Projet de 1906, + 0,5 appliqué, sigma 1,005 suffisant.
- Double compte partiel : cn_044 (rail M4 31,00).

### ec_010 : Gare de l'Est, M7 − M4 (stations) : accord
- Même figure. Fig. 15 : « Rail (37,00) » pour la ligne 7 et pour la ligne 5, côte à côte. Même calcul : 6,00.
- Deux écarts pour trois objets (M5, M7, M4) : pas de triangle redondant.
- Double compte partiel : cn_044.

## Tests rejoués

`uv run pytest tests/test_line_offsets.py tests/test_deviations_batch.py -q`, avant d'écrire ce fichier de verdicts :
`36 passed, 14 warnings in 0.72s`. Les avertissements sont des dépréciations d'osqp. Aucun test sauté à ce moment.

Ces deux fichiers ne sont pas suivis par Git (`??`). Il n'y a donc pas d'historique pour y chercher un test assoupli.

Faiblesses relevées :
- `test_kept_nothing_without_verdict` se saute dès que `reports/verification/ancrages_ecarts_entre_lignes.json` existe. Ce
  fichier de verdicts le rend donc vide.
- `test_value_recomputed` recalcule la valeur avec les mêmes fonctions que le module (`read_value`, `_hq`). Il garantit la
  cohérence interne, pas la lecture du document.
- Les tests du lot portent sur `build(write=False)`, pas sur le fichier écrit. J'ai vérifié à part que le fichier sur
  disque est identique au lot construit (10 lignes).
- `test_tunnel_never_station` ne contrôle que le mot « tunnel » ou « croisement » dans le champ `quantity`.
- `test_read_verdicts_as_supports` et `test_module_n_written_none_verdict` cherchent des chaînes dans le code source.
  Ce sont des contrôles fragiles.
- `test_expected_candidates` vérifie que les paires existent, pas leurs valeurs.
- La règle « écarts redondants écartés » n'est testée que pour Gare de Lyon. Elle ne détecte pas Étoile ni Nation (voir
  l'en-tête).
