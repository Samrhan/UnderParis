# Apports lus par Claude (API) (troisième lot, D-031) : intégration aux pôles

Modeleur d'intérieurs, 2026-12-14.

Le lot est `data/interim/document-reader/apports_claude_retenus.jsonl` : 78 faits, absents du lot Antigravity, tous contrôlés un par un. Pour ce lot :

- aucune altitude n'a bougé ;
- rien n'a été fait sur le rail ;
- `pipeline/inference/` et `data/interim/model/` n'ont pas été touchés ;
- aucun commit et aucun accès réseau.

## Ce qui a été fait

- **Garde et provenance.** Dans `pipeline/export/hub_interiors.py`, le préfixe `cl_ap_` s'ajoute aux deux lots précédents (`BATCHES_CONTRIBUTIONS`). Un identifiant `cl_ap_` absent des faits retenus fait échouer la table qui le cite. La mention est « lu par Claude (API), vérifié ». Elle est reprise dans le suivi `contributions` (source, page, citation de 12 mots au plus).
- **Tri.** Nouveau module `pipeline/export/contributions_claude_sorting.py`, qui écrit `data/interim/interior-modeler/contributions_claude_sorting.json`. Il donne, pour chaque fait, la décision et le motif, avec `rail` à part. Il compare aussi l'ordre des voies de Châtelet-Les Halles.
- **Liaisons verticales.** 4 entrées ont été ajoutées au mécanisme `vertical_links_written.yaml`. Toutes sont **refusées, motif dit** : aucun fait du lot ne donne à la fois la position et les niveaux reliés.
- **Contrôles écrits.** Aucun n'est ajouté : le lot ne contient aucune dénivelée ni profondeur propre à un pôle (le Vérificateur l'avait déjà constaté).

## Résultat : 5 faits cités, 73 non intégrés avec motif

| liaison | faits | statut |
|---|---|---|
| smn_rer_c_ascenseur_ajoute (Saint-Michel, RER C) | cl_ap_0158, 0160 | refusée : niveaux et position non écrits ; OSM a déjà 2 ascenseurs au pôle (doublon possible) |
| smn_rer_c_escaliers_mecaniques_ajoutes | cl_ap_0158, 0159 | refusée : niveaux, dénivelée et position non écrits ; OSM a déjà 21 escaliers mécaniques au pôle |
| den_ascenseur_quai_sud (Denfert, quai RER B direction Robinson) | cl_ap_0204 | refusée : seul le bas est écrit ; « étage 0 » n'est pas un niveau absolu |
| mdl_ascenseur_m11 (Mairie des Lilas) | cl_ap_0327 | refusée : niveaux et position non écrits ; aucun ascenseur dans OSM, la liaison reste manquante |

« Cité » veut dire suivi dans `poles.json` avec sa provenance. Ces 4 liaisons sont refusées : rien n'a été dessiné, et la part de supposé ajoutée est nulle.

## Réponses aux pistes du Vérificateur

- **Châtelet-Les Halles** (cl_ap_0054, 0055) :
  - L'ordre écrit est 1A, 1B, 3, Z, 4, 2B, 2A.
  - Le modèle, sur une transversale au milieu des quais RER, donne 2A, 2B, 4, Z, 3, 1B, 1A, aux abscisses −36,6 / −16,3 / −12,0 / −0,5 / 11,0 / 15,3 / 34,8 m.
  - C'est la **même suite, lue dans l'autre sens** : l'ordre concorde. Les 4 quais concordent aussi.
  - Le pilote n'est pas modifié. Le schéma vient de Commons, sa licence est à vérifier, et c'est une lecture de dessin.
- **Saint-Michel, RER C** : la liaison est refusée, voir le tableau. Le quai côté Seine (0160) est une disposition sans objet nouveau.
- **Val de Fontenay** :
  - La sortie Ouest au 10, avenue du Val-de-Fontenay (0133 à 0135) et le passage Est sous le RER A (0138, 0149) sont des **projets**. Ils ne sont pas intégrés.
  - Le quai Sud direction Paris (0131) n'est pas intégré non plus : les quais appartiennent au modèle du rail, pas aux objets du pôle.
- **Gare de l'Est** :
  - Les éléments du nouveau lien (0012 à 0020) sont des projets.
  - Le tunnel de Château-Landon (0153) n'est attesté que par son existence, entre deux pôles, et aucun objet OSM ne porte ce nom.
- **Pyramides** (0103) : le pôle n'est pas exporté. Le texte nomme 4 niveaux, sans ordre écrit.
- **Nation** (0120) : la gare du RER A est sous voûte. Aucun objet du pôle ne porte cette voûte.
- **Correspondances M14 nord** : à Porte de Clichy et Mairie de Saint-Ouen, la M13 et la M14 sont déjà dans la même composante du graphe du pôle. Pont Cardinet n'est attesté que par un plan de ligne. Saint-Denis Pleyel n'est pas exporté.
- **Ascenseurs de la M11** :
  - Mairie des Lilas : liaison refusée, voir le tableau.
  - Porte des Lilas : pôle non exporté.

## Motifs des faits non intégrés (73)

| nombre | motif |
|---|---|
| 19 | projet |
| 5 | variante non retenue |
| 2 | historique |
| 1 | hypothèse d'étude |
| 10 | rien sur le rail : 7 définitions des catégories rue-quai des livrets, 3 faits de la coupe type du RER C rive gauche |
| 10 | aucun objet OSM rapprochable avec sûreté |
| 6 | station sans intérieur exporté |
| 5 | sans station sûre |
| 3 | dimension d'ouvrage de ligne |
| 12 | motifs propres, listés dans le JSON : Châtelet-Les Halles, Nation, Val de Fontenay, M14 nord, Pyramides, Porte des Lilas… |

## Sorties exactes des commandes

- `uv run python -m pipeline.export.hub_interiors` → code 0 :
  - « 196 pôles exportés, 201 sans intérieur (40 s) » ;
  - « pôles : 6326 objets ({'couloir': 3424, 'escalier': 1403, 'escalier_mecanique': 685, 'salle': 566, 'ascenseur': 248}), 16791 altitudes, 9541 nœuds, 14026 arcs ».
  - C'est identique au lot Opus.
- `uv run python -m pipeline.export.contributions_claude_sorting` → code 0 :
  - « 78 faits : non intégré 73, intégré 5 » ;
  - « rail : 10 faits listés à part, non intégrés » ;
  - « Châtelet-Les Halles : écrit 1A 1B 3 Z 4 2B 2A ; modèle 2A 2B 4 Z 3 1B 1A : concorde (lu dans l'autre sens) ».
- Les deux tris précédents ne changent pas :
  - `contributions_opus_sorting` → « 506 faits : non intégré 464, intégré 42 » ;
  - `contributions_agy_sorting` → « 493 faits : non intégré 403, intégré 90 ».
- `uv run python -m pipeline.export.canonical` → code 0 : « canonique : 44602 objets, 116008 altitudes, 16601 nœuds, 21590 arcs, 1484 sources, 4556 faits ».
  - Les sources passent de 1356 à 1484. Ce changement ne vient pas de ce lot.
- `uv run python -m pipeline.checks` → code 0 : « 0 violations ».
- `uv run pytest -q` → code 0 : « 610 passed, 1 skipped, 72 warnings in 33.52s ».
  - Il y a 6 tests nouveaux à moi, dans `tests/test_contributions_claude_hubs.py`, écrits avant le code.
  - Les 19 autres tests ajoutés depuis le lot Opus ne sont pas de moi, probablement le travail parallèle.
  - Je n'ai modifié aucun test existant.

## Doutes et choix

- Une liaison refusée reste « citée » dans le tri, comme au lot Opus : elle est suivie avec sa provenance et son motif. Le rapport distingue « tracée » et « refusée ».
- Le mot « ajout » (Saint-Michel) peut désigner un équipement que OSM décrit déjà. Sans position écrite, rien n'est ajouté, pour ne pas créer de doublon.
