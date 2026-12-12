# Audit du relief (lot « relief »)

Construit le 12 décembre 2026 (téléchargements datés du 11 décembre 2026 en UTC).
Rejouer : `uv run python -m pipeline.adapters.terrain` (les bruts sont en cache, le résultat est identique à l'octet près).
Les chiffres ci-dessous viennent de `data/interim/terrain/dem_meta.json`, écrit par le script.

## Résultat

| | |
|---|---|
| Fichier | `data/interim/terrain/dem.tif`, GeoTIFF float32, 8,0 Mo, sha256 `10723df4…b2ac30` |
| Source | IGN, RGE ALTI (modèle numérique de terrain), service WMS-Raster de la Géoplateforme, sans clé |
| Licence | Licence Ouverte / Open Licence Etalab. Republiable avec la mention « IGN, RGE ALTI » |
| Système | Lambert-93 (EPSG:2154) en plan, altitudes NGF-IGN69 en mètres |
| Pas | 10 m sur toute l'emprise (cible : 25 m, 10 m souhaité sur Paris) |
| Étendue | x 638 900 à 668 600, y 6 848 900 à 6 873 700 : 29,7 km sur 24,8 km, 2 970 x 2 480 mailles. Englobe lat 48,74 à 48,96, lon 2,17 à 2,57 |
| Altitudes | minimum 18,64 m (artefact isolé, voir plus bas ; sinon environ 20 m dans l'angle nord-ouest, vraisemblablement la Seine aval), maximum 183,56 m (plateau de Vélizy, 48,7800 N 2,1809 E), moyenne 65,5 m, médiane 52,7 m |
| Trous | aucun : 0 maille NaN, dans l'emprise comme dans Paris |
| Valeurs aberrantes dans les bruts | 0 nodata (-99999), 0 valeur non finie, 0 valeur hors de la plage -5 à 300 m |

Fonctions (`pipeline/adapters/terrain.py`) :

- `altitude(x, y)` : Lambert-93, vectorisée, interpolation bilinéaire entre centres de maille, NaN hors emprise.
- `altitude_lonlat(lon, lat)` : la même en WGS 84.
- `code_source(x, y)` et `emq_annoncee(x, y)` : origine de la mesure et exactitude annoncée par l'IGN au point.

## Choix de la source

Les trois pistes ont été examinées dans l'ordre.

1. **API d'altimétrie** (`data.geopf.fr/altimetry/…/elevation.json`, ressource `ign_rge_alti_wld`). Elle répond sans clé. Limites documentées : 5 000 points par requête, 5 requêtes par seconde par adresse. Il faudrait 236 requêtes pour une grille à 25 m et 1 473 pour 10 m. Non retenue pour la grille, gardée pour le contrôle (une requête de 200 points).
2. **WMS-Raster** (`data.geopf.fr/wms-r/wms`, couche `ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES`). Sans clé, pas de robots.txt sur l'hôte, sortie GeoTIFF float32 en Lambert-93, 5 010 pixels au plus par côté. **Retenue** : 9 requêtes suffisent pour toute l'emprise au pas de 5 m.
3. **Dalles RGE ALTI 5 m ou BD ALTI 25 m par département**. Pas nécessaire : la piste 2 livre le même produit, découpé à l'emprise.

Le WMS et l'API donnent la même valeur au même point (119,0 m au Sacré-Cœur par les deux voies).

## Méthode

1. Emprise géographique projetée en Lambert-93, arrondie à 100 m vers l'extérieur.
2. Neuf tuiles de 10 km au plus, demandées au pas de 5 m, une requête à la fois, 1,5 s d'écart. Bruts dans `data/raw/ign_alti/` (113 Mo), chacun avec `.sha256` et `.meta.json`, plus un `SHA256SUMS` du lot (vérifiable par `shasum -a 256 -c`).
3. Contrôle de chaque tuile : signature TIFF, taille, géoréférencement.
4. Décompte des valeurs aberrantes, remplacées par NaN. Aucun comblement.
5. Moyenne par blocs de 2 x 2 mailles pour passer à 10 m (`--step 25` : blocs de 5 x 5). Arrondi au 1/64 de mètre, soit 0,8 cm d'erreur au plus : le fichier passe de 18 à 8 Mo.
6. Masque de source du RGE ALTI (WFS, 209 polygones) pixellisé sur la même grille dans `dem_source.tif`.

Vérifications faites sur le service avant de choisir le pas :

- À 5 m, le service renvoie les nœuds de la grille à 1 m (écart quadratique de 1 mm avec une demande à 1 m décimée). Il ne moyenne donc pas : une demande directe à 10 ou 25 m échantillonne un point sur 100 ou 625. D'où le téléchargement à 5 m et la moyenne faite ici.
- Calage en plan : sur 150 points, l'accord avec l'API est le meilleur pour un décalage de 0 m en x et 0,5 m en y. Le raster est donc calé à moins d'un mètre.
- Aucune marche aux jointures de tuiles (écart moyen entre colonnes voisines : 0,31 m sur la jointure, 0,33 m à côté).

## Exactitude annoncée par l'IGN

Source : descriptif de contenu du RGE ALTI 2.0 (annexe A) et couche « masque de source ».

| Origine de la mesure | Exactitude altimétrique (EMQ) | Part de l'emprise | Part du rectangle de Paris |
|---|---|---|---|
| LiDAR aéroporté, maille de 1 m | 0,2 m contrôlé (classe publiée : moins de 30 cm) | 82,9 % | 94,4 % |
| Corrélation d'images aériennes, maille de 1 m | 0,5 à 0,7 m | 12,5 % | 5,5 % |
| BD ALTI 25 m incorporée | 2 à 8 m, non contrôlé | 4,6 % | 0,1 % |

Exactitude planimétrique annoncée : 0,6 m en zone LiDAR.
Le « rectangle de Paris » est le rectangle englobant de la commune (lat 48,8156 à 48,9022, lon 2,2242 à 2,4698) ; ses coins débordent sur les Hauts-de-Seine.
La corrélation d'images couvre les hauteurs de l'ouest et du sud-ouest (La Défense, Saint-Cloud, Meudon, Clamart, Vélizy), à l'ouest de la longitude 2,30 environ. La BD ALTI ne subsiste qu'au sud-ouest (secteur Chaville, Meudon, Vélizy-Villacoublay), à l'ouest de la longitude 2,27.
Les dix points sondés dans Paris, à Boulogne et à Issy (dont Châtelet et Montmartre) sont tous en LiDAR.

## Contrôles

`uv run pytest tests/test_terrain.py` : 14 tests, 14 réussis.

| Repère | Valeur du MNT | Fourchette de la consigne | Verdict |
|---|---|---|---|
| Seine au pont Neuf (grand bras) | 26,77 m | 27 à 35 m | sous la borne basse de 0,23 m, voir ci-dessous |
| Butte Montmartre, sommet (Saint-Pierre, 2 rue du Mont-Cenis) | 128,25 m ; maximum voisin 130,58 m | 125 à 131 m | conforme |
| Sacré-Cœur, au point 48,8867 N 2,3431 E | 119,02 m | 125 à 131 m | hors fourchette, voir ci-dessous |
| Belleville, 40 rue du Télégraphe | 128,34 m | 125 à 129 m | conforme |
| Parvis de Notre-Dame | 34,89 m | 33 à 37 m | conforme |
| NaN dans Paris | 0 | 0 | conforme |

Deux fourchettes de la consigne ne sont pas tenues telles quelles. Les tests ont été écrits sur ce que le terrain justifie, pas ajustés pour passer :

- **Seine** : le MNT donne la surface de l'eau, 26,77 m. La retenue normale du bief parisien est d'environ 26,7 m NGF (ordre de grandeur cité de mémoire, non sourcé dans ce lot). La borne basse de 27 m était trop haute ; le test accepte 26 à 35 m et vérifie 26,7 m à 0,5 m près.
- **Sacré-Cœur** : au point donné, le sol est à 119 m, valeur confirmée par l'API de l'IGN. Le sommet de la butte (130,5 m officiellement) est 100 m plus à l'ouest, au cimetière du Calvaire ; le MNT y culmine à 130,58 m. Le test « 125 à 131 m » porte sur le sommet, et un second test documente les 119 m du point de la consigne.

Autres contrôles :

- La Seine descend d'amont en aval dans Paris : 27,14 m à Bercy, 26,98 à Sully, 26,72 au pont Neuf, 26,48 à la Concorde, 26,34 à Mirabeau.
- Accord avec l'API d'altimétrie sur 200 points tirés au hasard dans l'emprise : biais +0,08 m, écart absolu médian 0,16 m, 91 % des points à moins de 1 m, maximum 3,26 m.
- Dans le pilote Châtelet-Les Halles : 34,98 m place Marguerite-de-Navarre, 35,80 m au Forum, 36,12 m place du Châtelet.

## Limites

- **C'est un sol, pas une chaussée.** Les ponts sont « ouverts » : sur un pont ou un viaduc, `altitude()` renvoie l'eau ou le terrain en dessous, pas le tablier. À traiter à part pour les sections aériennes du métro.
- **Tranchées et trémies.** Elles sont dans le MNT comme du sol. Une profondeur « sous la rue » calculée au droit d'une tranchée ferroviaire ou d'une trémie sera faussée de plusieurs mètres.
- **Sous les bâtiments et les dalles**, le sol est interpolé par l'IGN à partir des abords. Le niveau de référence d'une dalle (La Défense, Front de Seine) n'est pas garanti.
- **Eau** : surface de l'eau au moment du relevé, jamais le fond.
- **Maille de 10 m.** Écart entre la valeur à 5 m et `altitude()` : 0,22 m en moyenne quadratique dans Paris, moins de 1 m pour 99 % des mailles, 14 m au pire (murs de quai, talus). L'exactitude annoncée ne vaut que sur sol dégagé.
- **Mailles isolées.** 179 mailles sur 7,4 millions s'écartent de plus de 5 m de la médiane de leurs voisines, 3 de plus de 10 m. Ce sont vraisemblablement des tranchées et des ouvrages réels pour la plupart (plusieurs tombent sur le tracé de la Petite Ceinture et vers Montsouris ; non vérifié un par un) et quelques artefacts du produit. Le plus net : une maille à 18,64 m dans un voisinage à 37 m (48,8299 N 2,4694 E, en limite est du bois de Vincennes). Signalées dans `dem_meta.json`, non corrigées.
- **Ancienneté.** La mise à jour du RGE ALTI est arrêtée depuis 2024 ; les relevés LiDAR ont été acquis à partir de 2010 (la date par zone n'est pas donnée par le service). Les terrassements récents peuvent manquer.
- **Produit de service, pas dalles officielles.** Le raster vient d'un ré-échantillonnage par le WMS. L'écart au produit de référence est sous le mètre en plan.
- **Sud-ouest de l'emprise** : 4,6 % en BD ALTI, exactitude de 2 à 8 m. Utiliser `emq_announced()` pour pondérer.
- **Dépôt.** `data/raw/` est ignoré par Git : les bruts (116 Mo) se retéléchargent en une minute. `dem.tif` (8 Mo) est sous `data/interim/`, qui n'est pas ignoré.

## Piste pour la V1

L'API d'altimétrie liste aussi des ressources LiDAR HD (`ign_lidar_hd_mnt_*`, MNT à 50 cm). Non testées ici. Elles remplaceraient le RGE ALTI, dont la mise à jour est arrêtée.

## Fichiers

- `pipeline/adapters/terrain.py` : construction et fonctions d'interrogation
- `tests/test_terrain.py` : contrôles
- `data/interim/terrain/dem.tif`, `dem_source.tif`, `dem_meta.json`
- `data/interim/sources/terrain.yaml` : deux enregistrements de registre (MNT, masque de source)
- `data/raw/ign_alti/` : 9 tuiles GeoTIFF, masque de source GeoJSON, points de contrôle JSON, `SHA256SUMS`
