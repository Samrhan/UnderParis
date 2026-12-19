# Catacombes de Paris : modèle du parcours public (couche `catacombs`)

Modeleur d'intérieurs, 2026-12-14. Périmètre : ossuaire municipal ouvert au public. Rien du réseau non ouvert au public
n'est lu ni dessiné : le module n'accepte que les trois objets OSM de la classe `route_public` (musée 493870538,
porte 6496084588, sortie 4816418121) et écarte tout objet à accès `private`/`no` (test `test_perimeter_public_only`).

Rejouer : `uv run python -m pipeline.export.catacombs`, puis `pipeline.export.canonical`, `pipeline.checks`,
`pipeline.export.tiles`. Module : `pipeline/export/catacombs.py`. Tests : `tests/test_catacombs.py` (14, écrits avant
le code). Bilan chiffré : `data/interim/catacombs/model.json`. Graphe du rôle : `data/interim/interior-modeler/catacombs.jsonl`.

## 1. Ce qui est dessiné (5 objets, 71 altitudes, 4 nœuds et 3 arcs piétons)

| Objet | Plan | Altitude | Étiquette |
|---|---|---|---|
| 2 accès (entrée 1 av. du Colonel-Henri-Rol-Tanguy, sortie 21 bis av. René-Coty) | OSM (ODbL) | sol MNT IGN : 62,55 et 57,50 m NGF | `cited`, sigma 0,5 |
| Puits de descente, 131 marches | vertical au droit de la porte OSM (forme supposée) | 62,55 → 42,55 m | dénivelée 20 m écrite, `cited`, sigma 2,06 |
| Puits de remontée, 112 marches | vertical au droit de la sortie OSM (forme supposée) | 57,50 → 37,50 m | idem |
| Galerie, tracé supposé, 585 m | plus court chemin sous l'axe des voies | sol − 20 m, de 42,85 à 37,50 m | `cited` (profondeur écrite), `assumed` = vrai, sigma 2,06 |

- Marches : descente 131 (site officiel, cat_006, cat_010) et 130 (paris.fr cat_008, Wikipédia cat_011), toutes gardées ;
  médiane 130,5, sigma 1 ; l'objet porte 131 (site officiel, parcours 2026). Remontée 112 (cat_007, cat_009).
- Hauteur de marche **déduite** (20 m / nombre de marches), dite telle dans l'objet : 0,153 m à la descente,
  0,179 m à la remontée ; les deux dans le gabarit 0,14 à 0,18 m. Contrôle croisé : une galerie horizontale donnerait
  14,95 m de remontée (le sol est 5,05 m plus bas à la sortie), soit 0,133 m par marche, hors gabarit : la règle
  « sol − 20 m à chaque bout » est la plus cohérente avec les nombres de marches.
- Section de la galerie : 1,5 × 1,9 m, gabarits approximatifs de galerie de carrière (pas une mesure).
- Sigma 2,06 = 2 m (valeur ronde « 20 mètres », objet mesuré non précisé) et 0,5 m (relief).

## 2. Tracé de la galerie : choix et raison

Tracé réel inconnu ; aucun plan copié ni décalqué (plan de visite sous droits, D-020). Choix : la règle du rôle
(« couloir inconnu : plus court chemin sous la voirie »), avec le seul point de passage écrit au début :
porte → axe de l'avenue du Colonel-Henri-Rol-Tanguy (raccord 18 m) → Rol-Tanguy 19 m → place Denfert-Rochereau 79 m
→ avenue René-Coty 453 m → porte de sortie (raccord 15 m). **585 m**, contre 1 500 m écrits (39 %) et 499 m en ligne
droite. Non rallongé : l'étiquette dit que le parcours réel fait environ 1,5 km et que son tracé n'est pas connu.

- « Les galeries suivent les rues » : **aucun texte en cache ne le dit en général** (recherche dans les 13 pages). Seuls
  sont écrits : « à 20 mètres sous l'avenue du Colonel Rol-Tanguy » (paris.fr) et une galerie à 18 m sous la rue
  Rémy-Dumoncel (Wikipédia). C'est donc une hypothèse de tracé, dite telle.
- Rue Rémy-Dumoncel : non suivie. Le texte la place dans la section sur la sortie d'avant 2017, sans position le long
  des 399 m de la rue ni état 2026. La forcer dans le plus court chemin ajoute 153 m par trois rues non citées
  (rues Hallé, d'Alembert, de la Tombe-Issoire) pour 66 m sous Dumoncel : détour inventé, écarté. Le fait (18 m) reste dans `facts`.
- Ossuaire (11 000 m²) : aucune position écrite, rien n'est dessiné (dit dans l'infobulle de la galerie).

## 3. Contrôles

- Nouveau contrôle `catacombs_outside_structures` dans `pipeline.checks` : aucun recoupement en volume avec voies, quais,
  couloirs, salles (0 violation). Ordre vertical : le parcours est **sous** tout Denfert-Rochereau, sans qu'un texte
  le dise ; c'est la conséquence de la profondeur écrite et des altitudes du modèle :

  | Ouvrage | Plan | Écart vertical libre |
  |---|---|---|
  | RER B (voies au sud de la gare, rail ≈ 56,6 m) | recouvrement (2,2 m) | 10,9 m sous l'enveloppe |
  | Couloir `layer=-2` (way 32216217, 56,3 m) | recouvrement (1,5 m) | 11,5 m sous |
  | Couloirs `layer=-1` (ways 1446829547/8, 57,6 m) | 11 à 12 m | 13,5 m sous |
  | M4 (rail 55,3 m) | 12 à 14 m, pas de recouvrement | 9,8 m sous |
  | M6 (rail 49,5 m, le plus profond) | plus de 60 m | sans objet |

  Avec sigma 2 m (catacombes) et l'incertitude du rail, l'ordre ne s'inverse pas (marge ≥ 9,8 m). Le puits d'entrée
  traverse en hauteur les niveaux des couloirs −1 et −2 mais à 22,8 m en plan du plus proche : pas de recoupement.
- `pipeline.checks` : **0 violation, code de sortie 0**.

## 4. Intégration

- `schema.LAYERS` += `catacombs` (distincte de `quarries`). Les parties `data/interim/parts/*_catacombs.parquet`
  sont prises par le glob de `canonical` ; les 24 faits `data/interim/catacombs/facts.jsonl` y sont ajoutés
  (verdict `non_check` : le Vérificateur ne les a pas encore vus).
- `canonical` : une ligne de bilan sans `id` dans `reports/verification/agy_contributions.json` (écrite en parallèle par le
  Vérificateur) faisait planter l'assemblage (`KeyError: 'id'`) ; les lignes sans `id` sont maintenant ignorées
  (ce ne sont pas des verdicts). Fichier du Vérificateur non touché.
- `tiles` : rien à changer (boucle sur `schema.LAYERS`) ; `layers/catacombs.json` écrit, 3 objets.
- Attributions : accès et position des puits, OpenStreetMap (ODbL, `osm_catacombes_parcours`) ; niveaux, textes cités
  (ancrage `cat_001+cat_002+cat_003`) ; tracé, règle du projet sur la voirie de la Ville de Paris
  (`paris_troncon_voie`, `apport_paris_voie`).

## 5. Doutes et manques

- **SOURCES.yaml pas régénéré** (règle du rôle) : les 15 sources du Cartographe n'y sont pas. Effet : les 2 accès (non
  supposés, source `osm_catacombes_parcours` inconnue du registre) sont écartés de l'export par défaut
  (`écartés : non_republiable 2`). À faire par l'agent principal : `uv run python -m pipeline.export.sources`, puis
  `canonical` et `tiles`.
- **`test_c7` échoue** (`KeyError: 'catacombes'`) : `reports/viewer_check.json` ne compte pas encore la couche ; le test
  dit vrai (la carte ne la rend pas). Il repassera quand la carte chargera la couche et que les captures seront rejouées.
- Entités proposées (`cat_parcours_public`, `cat_escalier_descente`, `cat_escalier_remontee`, `cat_pavillon_entree`,
  `cat_pavillon_sortie`) absentes d'ENTITES.yaml.
- 131 ou 130 marches ; 20 m arrondi, référence (sol ou voûte) inconnue ; parcours modifié en avril 2026 (les chiffres
  de Wikipédia peuvent décrire l'ancien) ; forme des puits inconnue.

## 6. Ce qu'il faut à la carte (pour le Développeur de la carte, non codé ici)

Plus qu'une clé dans une liste, donc non fait :
1. `viewer/src/data.ts` : `LAYERS` += `'catacombes'` ; `CAPTION_LAYER.catacombes = 'Catacombes (parcours public)'` ;
   `COLOR_LAYER.catacombes = [226, 214, 186]` (ivoire, distinct du brun des carrières [196, 150, 92]).
2. `viewer/src/layers3d.ts` l. 76 (`stats`) et `viewer/src/state.ts` l. 66 (`layers`, allumée par défaut) : clé
   `catacombs`. Rendu : couleur de la couche pour tous ses objets (sinon la galerie prend le vert des « tunnels de
   liaison ») ; largeur minimale en pixels, la galerie fait 1,5 m ; style des objets supposés.
3. `viewer/scripts/captures.mjs` l. 23 : `LAYERS` += `'catacombes'`, puis rejouer les captures (`viewer_check.json`).
4. Légende (`panel.ts`, bloc « Types d'objets ») : « catacombes, parcours public : tracé supposé, niveau écrit ».
5. Infobulle (`main.ts` l. 717) : pour cette couche, intituler le champ `doc` « Ce qu'on sait » et non « Texte
   publié » (il mêle l'écrit et le supposé) ; `dp`, `ml` et l'ancrage s'affichent déjà.
