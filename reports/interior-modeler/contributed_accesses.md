# Accès de la carte enrichis par les apports ouverts (IDFM, Plan de voirie de Paris)

Lot `contributed_accesses`, 2026-12-13. Modeleur d'intérieurs. Aucune requête réseau, aucun téléchargement ; lecture seule des
extraits des Éclaireurs (`data/interim/contributions/idfm/access.parquet`, `data/interim/contributions/paris/acces_metro.parquet`) et du
canonique. `data/canonical/` n'a pas été modifié ; `pipeline.export.canonical`, `pipeline.inference.altitudes` et les
captures n'ont pas été lancés.

## Ce qui a été fait

- Nouveau module `pipeline/export/contributed_accesses.py`, appelé par `pipeline/export/hub_interiors.py` (écriture) et par
  `pipeline/export/tiles.py` (lecture du fichier annexe). Les accès restent des objets de la partie réseau (OSM). Ce qui
  leur est ajouté (nom et sens IDFM, forme au sol) est dans `data/interim/hubs/access_contributions.parquet`, appliqué à
  l'export de la carte. Les accès ajoutés sont dans `data/interim/parts/features_access_idfm.parquet` et
  `z_access_idfm.parquet` : ils entreront au canonique à la prochaine exécution de `pipeline.export.canonical`. En
  attendant, la carte les prend dans le fichier annexe, sans doublon une fois qu'ils seront au canonique.
- Carte : la fiche d'un accès affiche « Nom déclaré par IDFM », « Accès : confirmé par IDFM · sortie seule »,
  « Source des attributs » (titre et licence) et « Forme au sol : emprise de l'escalier, Plan de voirie de la Ville de
  Paris (règle) ; altitude de l'accès inchangée ». Un accès ajouté porte « déclaré par IDFM, non relié aux espaces
  intérieurs — aucun escalier ni couloir dessiné ». La source du tracé d'un accès avec emprise devient
  `osm+apport_paris_plan-de-voirie-acces-pietons-metro-et-parkings`. Le pied du panneau et la légende portent
  l'attribution. Fichiers modifiés : `viewer/src/data.ts`, `viewer/src/main.ts`, `viewer/src/panel.ts`.
- Registre : les trois jeux sont déclarés dans `data/interim/new_sources/contributed_accesses.yaml`. Les champs (titre,
  licence, empreinte) sont recopiés du journal des apports, et `SOURCES.yaml` n'est pas touché. `tiles` les ajoute à son
  registre quand ils manquent au canonique.
- Licences relues dans les rapports des Éclaireurs et dans le journal :
  - `apport_idfm_acces` et `apport_idfm_relations-acces` : Licence Ouverte v2.0 (Etalab).
  - `apport_paris_plan-de-voirie-acces-pietons-metro-et-parkings` : ODbL.
  - Les trois sont `republiable: oui`. Aucun objet ne devient non republiable (carte : 0 non republiable par couche).
- Attribution écrite dans la carte (pied du panneau) et dans `reports/hub_interiors.md` (section « Accès : apports
  ouverts ») :
  - « Île-de-France Mobilités, référentiel des arrêts, jeux Accès et Relations accès, Licence Ouverte v2.0 » ;
  - « Ville de Paris, Plan de voirie, Accès piétons Métro et Parkings, ODbL ».
- Rien n'est tiré de `cheminements.parquet` ni de `connections.parquet` du GTFS : leurs longueurs sont calculées à
  vol d'oiseau (× 1,2). Aucune longueur de couloir n'est déduite d'un temps.

## Comptes par règle

**Règle 1, accès confirmés.** Un accès OSM est confirmé s'il est l'accès OSM le plus proche d'un accès IDFM, à 15 m au
plus.
- 1 468 accès IDFM, dont 1 292 sont à 15 m au plus d'un accès OSM. Les Éclaireurs en comptaient 1 293 : l'accès
  « Centre-ville » de Vincennes est à 15,04 m, arrondi à 15,0 par eux.
- L'accès OSM le plus proche est le même que celui des Éclaireurs dans 100 % des cas.
- 1 248 accès OSM sont confirmés. 65 portent plusieurs noms IDFM, joints par « / » (souvent deux fiches RATP et SNCF, ou
  deux zones d'arrêt).
- Sens : 115 « sortie seule » et 6 « entrée seule ». Le sens n'est donné que si tous les accès IDFM appariés à cet accès
  OSM ont le même.
- Un accès OSM sans nom reçoit le nom IDFM comme étiquette, sauf le nom générique « Entrée / Sortie ».

**Règle 2, forme au sol.** Une emprise est donnée si le point de l'accès tombe dans une seule emprise, sinon s'il n'y a
qu'une emprise à moins de 15 m. Une emprise revendiquée par plusieurs accès va au seul accès qu'elle contient, sinon à
personne.
- 715 accès reçoivent une emprise : 624 parce que leur point est dans l'emprise, 91 parce que c'est la seule emprise à
  moins de 15 m.
- Non attribuées :
  - 48 accès ont plusieurs emprises à moins de 15 m ;
  - 1 accès a son point dans deux emprises ;
  - 81 accès sont écartés d'une emprise déjà prise.
- 921 accès n'ont aucune emprise à 15 m (la couche ne couvre que Paris et n'est pas complète).
- Les Éclaireurs comptaient 783 couples par un appariement un pour un : la règle demandée ici, sans ambiguïté, est plus
  stricte.
- Les emprises non appariées ne sont pas ajoutées : métro et parkings y sont mêlés.
- L'altitude de l'accès ne change pas : le polygone est horizontal, à l'altitude du point (sol MNT au point).

**Règle 3, accès IDFM sans accès OSM à 15 m.** Il y en a 176, dans l'ordre de contrôle :

| Décision | Nombre | Ajouté ? |
|---|---|---|
| hors contrôle : station de surface du modèle (37 stations, pas de voie ni de quai souterrain, couvert ou en tranchée) | 62 | non |
| doublon d'un autre accès IDFM déjà apparié (même nom à moins de 50 m, ou tout accès à moins de 10 m) | 20 | non |
| doublon d'un accès OSM libre (sans accès IDFM ; un pour un : à 30 m au plus, ou à 50 m au plus s'il a le même nom ou la même emprise du Plan de voirie) | 64 | non |
| accès OSM de même nom à moins de 150 m, position en désaccord | 15 | non |
| accès d'une gare voisine | 1 | non |
| **vrai accès manquant** | **14** | **oui**, point au sol « déclaré par IDFM, non relié aux espaces intérieurs » |

- Les 114 accès des stations souterraines sont répartis sur 72 stations. Tout est dans
  `data/interim/interior-modeler/contributions_access_check.csv` : une ligne par accès, avec décision, motif, accès de
  référence et distance.
- Les 14 accès ajoutés n'ont aucun nœud ni arc, et on ne leur dessine ni escalier ni couloir.
- Altitude des accès ajoutés : sol du MNT IGN au point (`cited`, σ 0,5 m, même règle que les accès OSM).
- `station` : celle du rattachement IDFM (zone d'arrêt).

## Stations contrôlées à la main

Les règles automatiques 1 et 2 laissaient 43 accès. Pour chacun, j'ai relu à la main les accès OSM et IDFM à moins de
90 m (nom, distance, appariement) et les emprises du Plan de voirie à moins de 30 m.

**Décisions manuelles** (table `MANUAL` du module, motif écrit dans le CSV) :
- Bagneux-Lucie Aubrac, « r. Claude Debussy » : doublon. OSM a un accès « Rue Claude Debussy », mais les positions IDFM et
  OSM sont en désaccord sur toute la station : 5 accès IDFM à 17-149 m (modifiés le 2026-12-04).
- Esplanade de La Défense, « quai Paul Doumer » : doublon de l'accès OSM sans nom à 31 m.
- Gabriel Péri, troisième « Entrée / Sortie » : doublon de l'accès OSM « Gabriel Péri » libre à 35 m.
- Invalides, « Entrée / Sortie » RATP : même trémie que la fiche SNCF voisine (17 m), dans la même emprise de 24 × 3 m.
- Magenta, « r. du Fbg Saint-Denis (côté Gare routière) » : doublon des six nœuds OSM libres à 33-48 m (une porte).
- Nanterre-Université, « bd des Provinces Françaises » (46 m) : doublon de l'accès OSM libre « Université Paris 10 » à
  49 m.
- Saint-Michel Notre-Dame, « Quai des Grands Augustins » : doublon des deux nœuds OSM libres « Pont Saint-Michel » à
  55-58 m.
- Viroflay Rive Gauche, « Entrée / Sortie » (25 m) : doublon de l'accès OSM libre « Rue Rieussec » à 35 m.
- Gare d'Austerlitz, « Hall Muséum (accès RER C) » : accès de la gare RER voisine (`paris_austerlitz_rer`), où OSM a un
  accès libre à 39 m.

**Accès ajoutés après relecture (14)** :
- Bobigny-Pablo Picasso, deux « Entrée / Sortie » (51 et 91 m de tout accès OSM ; IDFM 12 fiches, OSM 7 nœuds) ;
- Esplanade de La Défense, « quai De Dion-Bouton » (36 m ; le seul nœud OSM libre est déjà pris par l'autre quai) ;
- Gare de Lyon, « pl. H. Frenay » (156 m) ;
- Gare du Nord, « Cour des Taxis » (86 m) et « r. de Maubeuge » (224 m) : accès du bâtiment SNCF, rattachés par IDFM à
  la zone d'arrêt RER ;
- La Défense, « Coupole - Regnault » (37 m ; l'accès OSM voisin est apparié à « Courbevoie - Gambetta ») ;
- Nanterre-Université, « bd des Provinces Françaises » (167 m) et « … (coté Université) » (120 m) ;
- Saint-Lazare, « Galerie des Marchands » (62 m ; accès depuis la galerie de la gare SNCF ; une emprise non appariée du
  Plan de voirie à 18 m) ;
- Simplon, « Entrée / Sortie » (20 m ; une emprise du Plan de voirie non appariée à 7 m, sans accès OSM) ;
- Val de Fontenay (RER A), « quartier des Alouettes » (32 m ; l'accès OSM voisin est apparié à « r. du Bois Galon ») ;
- Villejuif-Louis Aragon, « av. Louis Aragon » (56 m) ;
- Viroflay Rive Gauche, « Entrée / Sortie » (81 m).

**Écartés par la règle du même nom, relus** (OSM a un accès de même nom, ailleurs) :
- Bagneux-Lucie Aubrac (r. de Verdun, av. de Stalingrad), Barbara (av. de Stalingrad), Bobigny (Palais de Justice) ;
- Boucicaut (r. de la Convention), La Motte-Picquet-Grenelle (bd de Grenelle, sortie seule, à 89 m), Liberté
  (av. du Gén. Chanzy) ;
- Maison Blanche (2e « r. du Tage »), Montparnasse-Bienvenüe (Tour Montparnasse), Olympiades (r. Baudricourt) ;
- Port-Royal (r. Henri Barbusse), Pyrénées (r. de l'Équerre), Saint-Denis Pleyel (bd Ornano, place des Étoiles),
  Vincennes (av. Aubert).

Pour La Motte-Picquet-Grenelle et Liberté, les noms OSM et IDFM paraissent croisés : l'accès OSM « Boulevard de
Grenelle » est apparié à l'accès IDFM « r. du Commerce ». C'est un écart de données à signaler, pas un accès à inventer.

## Ce qui reste supposé ou incertain

- Les 14 accès ajoutés sont des positions **déclarées** par IDFM, pas relevées. Ils ne sont reliés à rien : on ne sait
  pas par quelle salle ou quel couloir ils descendent.
- Les décisions « doublon » sont des choix prudents : ne pas ajouter. Une vraie bouche voisine non décrite par OSM a pu
  être écartée comme doublon, surtout entre 15 et 30 m et à Bobigny, La Défense, Gabriel Péri et Nanterre.
- Les noms IDFM sont des noms de rue courts (« r. », « bd »). 252 accès du jeu complet ne portent que « Entrée /
  Sortie ».
- Forme au sol : le grand axe de l'emprise donne l'orientation de l'escalier, pas son sens de descente. Le polygone est
  horizontal à l'altitude du point d'accès.
  - Médiane : 0,05 m au-dessus du MNT ; 95e centile : 0,24 m.
  - 7 emprises ont un sommet à plus de 0,5 m au-dessus du MNT (au plus 3,3 m), en rue en pente ou au bord d'un mur.
- `hors_controle` : les 62 accès des gares de surface n'ont pas été contrôlés, comme le demandait la mission. Les
  Éclaireurs signalent Villeneuve-le-Roi, Les Baconnets et Créteil-Pompadour.

## Ce que je n'ai pas vérifié

- Aucune vérification sur le terrain ni dans une autre source : aucune requête réseau, rien en dehors des extraits.
- Les 64 doublons OSM et les 20 doublons IDFM retenus automatiquement n'ont pas tous été relus. J'ai relu les 43 cas
  restants et les 14 ajouts.
- Je n'ai pas vérifié si une emprise attribuée est en fait celle d'un parking voisin. Le point OSM dans le polygone
  (87 % des cas) rend ce cas rare.
- Je n'ai pas relancé `pipeline.export.canonical` : `pipeline.checks` a donc tourné sur le canonique sans les 14 accès
  ajoutés.
- Pas de capture ni d'essai de la carte dans un navigateur : seulement `tsc --noEmit` et la lecture des fichiers JSON
  exportés.
- Deux exécutions sans les extraits m'ont donné une fois un arc (`u`) et une valeur `anchor` (NaN contre None)
  différents de la sortie écrite. Une troisième exécution est identique. C'est une variation de `hub_interiors`
  antérieure à ce lot, que je n'ai pas cherchée.

## Exécution sans les extraits

`data/interim/contributions/` est hors Git. Si les deux extraits manquent :
- `process` retire `features_access_idfm.parquet`, `z_access_idfm.parquet` et `access_contributions.parquet`, et n'écrit rien ;
- `tiles` exporte les accès tels quels ;
- le rapport le dit en une ligne (« Extraits des apports absents (…) : accès tirés d'OpenStreetMap seuls, comme
  avant »).

Si un seul extrait manque, seule la règle qui en dépend est sautée, et une ligne le dit.

Vérifié aussi en dehors des tests : `build(write=False)` sans extraits donne des objets, nœuds, arcs et altitudes
des pôles identiques aux parties écrites avec extraits (dernière comparaison : aucun écart).

## Contrôles et tests (résultats exacts)

- Nouveaux tests, `tests/test_contributed_accesses.py`, écrits avant le code ; aucun test existant n'a été modifié :
  - `test_pairing_footprint_without_ambiguity`, `test_confirmation_name_and_sens` ;
  - `test_export_identical_without_extracts` ;
  - `test_added_access_without_link_invented`, `test_real_exits_without_link`.
- `uv run python -m pipeline.export.hub_interiors` : « 193 pôles exportés, 204 sans intérieur » ; « pôles : 6174
  objets (couloir 3353, escalier 1365, escalier_mecanique 667, salle 544, ascenseur 245), 16508 altitudes, 9411 nœuds,
  13897 arcs ».
- `uv run python -m pipeline.export.tiles` :
  - pieton 8302 objets, non republiables 0 dans toutes les couches ; total 20,10 Mo en 11 fichiers ;
  - manifeste : `contributed_accesses` = 1248 confirmés, 715 emprises, 14 ajoutés.
- `uv run python -m pipeline.checks` : « 0 violations ».
- `uv run pytest tests -q` : « 67 passed, 2 warnings ».
- `npx tsc --noEmit` (viewer) : sans erreur.

## Fichiers

- Code :
  - `pipeline/export/contributed_accesses.py` (nouveau) ;
  - `pipeline/export/hub_interiors.py` (appel, section du rapport) ;
  - `pipeline/export/tiles.py` (enrichissement, registre, manifeste, fiche) ;
  - `viewer/src/data.ts`, `viewer/src/main.ts`, `viewer/src/panel.ts`.
- Tests : `tests/test_contributed_accesses.py`.
- Sorties :
  - `data/interim/hubs/access_contributions.parquet` ;
  - `data/interim/parts/features_access_idfm.parquet`, `data/interim/parts/z_access_idfm.parquet` ;
  - `data/interim/interior-modeler/contributions_access_check.csv` ;
  - `data/interim/new_sources/contributed_accesses.yaml` ;
  - `reports/hub_interiors.md` (régénéré).
- Avant tout push (D-022, point 3), à signaler à l'utilisateur : les parties et le fichier annexe contiennent des valeurs
  tirées des jeux IDFM et Ville de Paris (republiables, avec attribution).
