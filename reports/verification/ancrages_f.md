# Vérification du lot gc42_m6_m5 (Génie civil t. XLII, 1903, pl. XXIII : cotes du rail des lignes 6, 5 et 8)

- Vérificateur : contexte neuf, sans réseau, aucune écriture hors de `reports/`.
- Lot contrôlé à 100 % : `data/interim/depth-hunter/gc42_m6_m5.jsonl`, 20 lignes.
- Verdicts : `reports/verification/ancrages_gc42_m6_m5.json`.

## Méthode

- **Sources.**
  - `data/raw/archiveorg_geniecivil4219unse/vue432.jpg` et `vue433.jpg` : lues, jamais modifiées.
  - Texte OCR du volume : p. 362-363, lignes 76500-76760 du djvu.
- **Découpes.** Je les ai refaites moi-même (rasterio, rééchantillonnage cubique, agrandissement x4 à x8 ; ordonnées
  pivotées de 90° pour les lire à l'horizontale). Elles sont dans
  `<dossier temporaire de session>/verif_gc42_a/`. Les découpes du lecteur n'ont pas servi.
- **Lecture.** J'ai relu toute la ligne rouge « Ordonnées du Projet (Cotes du rail) » de chaque bande, avant de comparer
  avec les valeurs du lot. J'ai aussi relu :
  - les pentes et paliers écrits (« ‰ / longueur ») ;
  - les K des axes de station dans la ligne des distances.
- **Rattachement à la station.** Pour chaque station, le palier doit contenir l'axe et les 75 m de la station. Je l'ai
  contrôlé en kilométrage (environ 109 px par hectomètre).
- **Pentes.** J'ai recalculé chaque pente écrite multipliée par sa longueur.
- **Situation.** Je l'ai contrôlée contre le texte : 6 stations en viaduc, 6 en souterrain et 3 « presque à fleur de
  sol » (Passy, Saint-Jacques, Corvisart).
- **Contrôle sur le dessin.** Pour Trocadéro, La Motte-Picquet (ligne 8) et Place d'Italie (ligne 6), j'ai placé le
  trait du rail par rapport au plan de comparaison 13,00.
- **Vraisemblance.** J'ai comparé chaque cote au sol IGN (`data/interim/terrain/dem.tif`) au point de la station dans le
  modèle (`data/interim/model/rail_stations.parquet`), et au terrain écrit sur la planche.

## Résultat

**Bilan : 20 accords sur 20, aucun désaccord, aucun invérifiable. Taux de désaccord : 0 %. Lot accepté.**

Tous les nombres ont été relus chiffre par chiffre, et tous sont bien des cotes du rail : chiffres rouges de la ligne
« Cotes du rail » ; pour la ligne 8, la légende « Rail (28.24) ». Chaque station est sur un palier, et aucune cote n'est
démentie par les pentes écrites (écarts de 0 à 0,06 m, dus aux pentes arrondies au ‰).

Corrections (verdict « accord » avec champ `correction`) :

| id | correction | motif |
|---|---|---|
| gc42_a_005 | `station_id` : `la_motte_picquet_grenelle` | « la_motte_picquet_grenelle_6 » n'existe pas dans le graphe : la valeur aurait été écartée (« station x ligne absente du graphe »). |
| gc42_a_006 | `station_id` : `la_motte_picquet_grenelle` ; `sigma` : 1,5 | Même défaut d'identifiant (« _8_10 »). La cote est écrite au croisement des deux lignes, environ 80 m à l'ouest de l'axe de la station de la ligne 6, et non à la station de la ligne 8. En 1903, la ligne Auteuil-Opéra n'était qu'un projet, construit une dizaine d'années plus tard. |
| gc42_a_001 | `sigma` : 1,0 | Trocadéro : 53.36 n'est écrit qu'à l'origine du projet, à 175 m de l'axe. Je l'ai étendu à la station par le dessin : l'ouvrage existant est horizontal et le trait du rail tombe à 53,4 à l'axe. Un autre lot (`agy_pr_006`, mesure graphique sur un autre profil) donne 52.19, soit 1,17 m d'écart. |

Les autres sigmas (0,52 à 0,58) sont honnêtes pour la lecture, mais pas pour l'écart entre le projet et l'ouvrage
réalisé. `pipeline/inference/anchors.py` les porte de toute façon à au moins 1,0 m pour l'état `projected`. Aucun sigma
n'est inférieur à la résolution (0,005).

## Points demandés

- **« Avenue de Suffren » = Sèvres-Lecourbe : juste.**
  - C'est la seule station entre Cambronne et « Rue de Vaugirard ».
  - Les inter-stations 528,45 et 482,30 m sont celles d'aujourd'hui.
  - Le texte la range parmi les stations en viaduc.
- **« Rue de Vaugirard » = Pasteur : juste.**
  - La station est au croisement du boulevard Pasteur et de la rue de Vaugirard.
  - Le texte dit que la ligne rentre en souterrain au boulevard Pasteur, « avant la rue de Vaugirard ».
  - Le palier 0/199 à 38.60 contient l'axe K.4.924,50.
- **Place d'Italie, ligne 6 (52.28) : juste.**
  - Contrôle de pente exact : 51.02 + 12 ‰ × 105.
  - Le palier se lit « 0/205 » sur ma découpe.
  - L'axe est visible avant la reliure, le rail est dessiné horizontal jusqu'à l'axe, et la voûte s'élargit au début de
    la station.
  - Erreur du rapport du lecteur, sans effet sur la valeur : la « boucle » est celle du terminus de la ligne 5 (texte,
    p. 362), pas la station de la ligne 6, qui est une station courante à deux quais latéraux.
- **Place d'Italie, ligne 5 (52.28) : juste.**
  - Cote écrite trois fois sur le palier 0/105 qui contient l'axe K.0.054,50.
  - Le texte décrit le terminus de la ligne 5, à quai central de 6 m.
- **Trocadéro : accord, avec sigma élargi** (voir le tableau des corrections).
- **Edgar-Quinet : juste.**
  - Pas de cote écrite à l'axe, mais l'axe est dans le palier « 0/740 ». Ce palier est écrit 47.54 à ses deux
    extrémités, sur deux bandes, et la pente 0 ‰ est écrite.
  - L'étiquette `elevation_on_plan` est donc fondée, et non tirée du dessin.
  - 47.54 se retrouve exactement : 44.30 + 15 ‰ × 216.
- **Dupleix : 40.64.**
  - Écrit net à x≈2982 (vue 432), au début du palier. Le dernier chiffre est un 4 ouvert, de même graphie que dans 44.24.
  - Le contrôle de pente donne 40.66 : l'écart de 0,02 vient d'une pente arrondie.
- **Glacière : 51.40.**
  - Écrit net en fin de palier.
  - La pente précédente « 30,1/6?.42 » donne 51.40 exactement avec 66.42 (51.43 avec 65.42).
  - La pente suivante (19,8 ‰ × 80.56 → 53.00) confirme 51.40.
  - Le début du palier, « 51.4? », a un dernier chiffre mal formé. L'écart de 2 à 3 cm au plus est sans effet.
- **« Rail (28.24) », ligne 8, à La Motte-Picquet : accord, avec correction** (voir le tableau). Le nombre est net, et
  le trait de rappel est à la cote calculée depuis le plan de comparaison, à 0,2 m près.

## Vraisemblance (sol IGN au point de la station du modèle)

- **Souterrains : rail sous le sol.**

  | Station | Profondeur du rail sous le sol IGN |
  |---|---|
  | Trocadéro | 6,7 m |
  | Pasteur | 7,5 m |
  | Montparnasse | 7,7 m |
  | Edgar-Quinet | 8,4 m |
  | Raspail | 7,1 m |
  | Denfert-Rochereau | 14,3 m |
  | Place d'Italie, ligne 6 | 7,3 m |
  | Place d'Italie, ligne 5 | 9,1 m |
  | Campo-Formio | 6,8 m |
  | Saint-Marcel | 6,9 m |
  | La Motte-Picquet, ligne 8 | 7,6 m |

  La profondeur de Denfert-Rochereau est aussi celle de la planche (terrain 61.4 à 61.9).
- **Viaducs : rail au-dessus du sol.**

  | Station | Hauteur du rail au-dessus du sol IGN |
  |---|---|
  | Bir-Hakeim | 9,8 m |
  | Dupleix | 7,9 m |
  | La Motte-Picquet, ligne 6 | 7,5 m |
  | Cambronne | 8,0 m |
  | Sèvres-Lecourbe | 8,7 m |
  | Glacière | 8,2 m |
- **Transitions (« presque à fleur de sol »)** :
  - Passy : rail 0,9 m au-dessus du sol (escarpement de 33,8 à 48,7 m à 40 m autour) ;
  - Saint-Jacques : rail 2,0 m sous le sol ;
  - Corvisart : rail 2,2 m au-dessus du sol.
- **Terrain de la planche contre sol IGN (écart de plus de 2 m) :**
  - **Bir-Hakeim** : terrain écrit 35.86 à 36.55 près de l'axe, contre 33,2 à l'IGN, soit 2,7 à 3,3 m. Ce sont
    probablement le quai haut et la rue, contre un point du MNT pris plus bas. La cote du rail, écrite, n'est pas en
    cause.
  - **Raspail** : la cote écrite la plus proche (56.76, à 55 m de l'axe) dépasse l'IGN de 2,2 m ; interpolé à l'axe,
    l'écart tombe à 1,4 m.
  - Ailleurs : écart de -0,3 à 1,8 m.

## Doutes et choix

- **État `projected` (gardé)** : toutes les cotes sont celles du projet de 1903. Le dépôt ne contient aucune raison
  documentée de penser qu'une station de ces lignes a été reconstruite à un autre niveau.
  - Le déplacement de la gare SNCF Montparnasse ne concerne pas le quai de la ligne 6.
  - L'échelle OSM du pôle Montparnasse (niveau -2 à 40,9 m, sigma 2,5) est une estimation heuristique, pas un
    document.
  - Pour Trocadéro, l'ouvrage existait déjà en 1903 : `projected` est prudent, je ne le change pas.
- **Valeurs étendues à la station sans cote à l'axe** : Trocadéro (par le dessin), Edgar-Quinet et Raspail (par le
  palier écrit), Place d'Italie ligne 6 (par le palier, dont la fin est dans la reliure). Je ne retiens pas de fausse
  étiquette : le nombre est écrit et le palier est écrit. Seul Trocadéro dépend du dessin, d'où son sigma élargi.
- **Notes du lecteur (sans effet sur les valeurs)** :
  - Glacière : sa note fait dire à la pente précédente 51.40, alors qu'elle donne 51.40 ou 51.43 selon la lecture de
    la longueur.
  - Place d'Italie : sa mention « station M6 actuelle (boucle) » est inexacte (voir plus haut).
  - Pasteur : sa note ne recalcule la pente 23/244 qu'à 38.63, alors que le palier 0/199 couvre bien la station.
- **Citations** : elles reprennent l'intitulé de la ligne du tableau, au singulier (« cote du rail » pour « Cotes du
  rail »), suivi du nombre. C'est acceptable.

## Tests

`pytest -q -p no:cacheprovider` : `38 passed, 2 warnings in 3.81s`.

Aucun test d'acceptation sauté, assoupli ni marqué `xfail`. Seule modification depuis leur création (commit a1b733f) :
`p.type` est devenu `p["type"]`, une écriture équivalente qui n'assouplit aucune assertion. Les `skip` de
`tests/test_terrain.py` et `tests/test_adapters_osm.py` sont conditionnels et hors acceptation.

## Recommandation

Lot utilisable : 0 % de désaccord, sous le seuil de 10 %. Les 3 corrections ci-dessus sont à appliquer, en particulier
les deux `station_id` de La Motte-Picquet, sans quoi deux ancrages sont perdus.
