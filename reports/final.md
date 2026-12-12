# Paris souterrain en 3D, V0 : rapport final

## Résumé honnête

Cette carte est une **estimation réaliste**, pas un relevé. Les tracés en plan viennent d'OpenStreetMap ; les altitudes sous terre sont presque toutes calculées. Lecture des trois mots :

- **sourcé** : l'altitude vient d'une source (relief IGN pour ce qui est au sol, profondeur ou cote publiée) ;
- **déduit** : elle est calculée à partir d'une information sourcée (niveau OSM converti, interpolation entre deux profondeurs publiées sous contraintes de pente et de croisement) ;
- **supposé** : elle vient d'une valeur type (profondeur habituelle d'une famille d'ouvrage) ou l'objet lui-même est supposé (tracé non attesté).

| Périmètre | Sourcé | Déduit | Supposé |
|---|---|---|---|
| Voies métro + RER, toutes (par longueur, 971 km) | 34 % | 43 % | 24 % |
| **Voies souterraines seules** (594 km) | 3 % | 65 % | 31 % |
| Métro (4381 objets, par nombre) | 23 % | 50 % | 27 % |
| RER (3967 objets, par nombre) | 50 % | 28 % | 22 % |
| Espaces voyageurs (5518 objets, par nombre) | 34 % | 63 % | 3 % |
| Carrières (3915 objets, par nombre) | 0 % | 0 % | 100 % |
| Égouts (23565 objets, par nombre) | 0 % | 0 % | 100 % |

- Le « sourcé » des voies est presque entièrement fait des sections **à l'air libre**, dont l'altitude est celle du relief IGN. Sous terre, la part sourcée est de 3 %.
- Objets dont le tracé même est supposé : 27672 sur 41346 (67 %) ; hors carrières et égouts : 192 sur 13866.
- Incertitude annoncée (un écart-type) sur l'altitude du rail en souterrain : médiane 3.1 m, 9e décile 5.8 m.
- Validation croisée sur 129 profondeurs publiées (une station retirée à la fois) : erreur médiane **2.3 m** après ajustement contre 3.3 m pour l'estimation naïve (moyennes 3.0 m et 4.8 m). Facteur d'élargissement appliqué aux incertitudes : 1.80.
- Les **égouts** sont entièrement supposés (un égout type sous l'axe de chaque rue de Paris, aucun tracé public). Les **carrières** sont des périmètres réglementaires du PLU extrudés à une profondeur type : ils disent où des vides peuvent exister, pas où ils sont.

## Lancer la carte

```bash
cd viewer && npm install && npm run dev
```

Puis ouvrir l'adresse affichée (http://localhost:5173 par défaut). Modes : `?mode=overview`, `?mode=station`, `?mode=tracks`. Pour tout régénérer depuis les caches : voir « Rejouer » en fin de rapport.

## Ce que contient le modèle

| Couche | Type | Objets | dont supposés |
|---|---|---|---|
| Carrières | zone | 3915 | 3915 |
| Égouts | tunnel | 23565 | 23565 |
| Métro | aiguillage | 305 | 0 |
| Métro | quai | 400 | 0 |
| Métro | voie | 3676 | 3 |
| Espaces voyageurs | acces | 1766 | 0 |
| Espaces voyageurs | ascenseur | 131 | 0 |
| Espaces voyageurs | couloir | 1942 | 36 |
| Espaces voyageurs | escalier | 697 | 109 |
| Espaces voyageurs | escalier_mecanique | 527 | 44 |
| Espaces voyageurs | salle | 455 | 0 |
| RER | aiguillage | 588 | 0 |
| RER | quai | 278 | 0 |
| RER | voie | 3101 | 0 |

- Altitudes enregistrées : 108076 ; par méthode : {'heuristique': 43469, 'cite': 26935, 'interpole': 21767, 'niveau_converti': 14964, 'cote_document': 941}.
- Graphe ferroviaire : 6433 nœuds, 6777 arcs ; graphe piéton : 5766 nœuds, 9849 arcs.
- Stations du référentiel appariées à OSM : 413 sur 414 (100 %). Le référentiel est celui de l'Apur complété par Wikidata, celui d'Île-de-France Mobilités étant fermé aux robots.

## Profondeurs publiées (ancrages)

- 121 ancrages station x ligne (105 stations), tirés de 235 valeurs relevées dont 151 retenues après vérification à 100 % contre la source.
- Par ligne : {'M1': 7, 'M10': 1, 'M11': 16, 'M12': 6, 'M14': 11, 'M2': 7, 'M3': 15, 'M3bis': 4, 'M4': 4, 'M5': 6, 'M6': 18, 'M7': 2, 'M7bis': 1, 'M8': 2, 'RER A': 4, 'RER B': 1, 'RER C': 11, 'RER D': 1, 'RER E': 4}.
- Détail : `reports/anchors.md`. Une profondeur publiée dit rarement ce qu'elle mesure (quai, rail, voûte) ni depuis quel point du sol : l'incertitude d'un ancrage est rarement sous 1 m.
- 8 ancrages ponctuels en pleine voie (cote du rail donnée par un texte au droit d'une rue, d'un canal ou de la Seine), placés par l'intersection du tracé avec cet axe.
- Dont 13 altitudes **mesurées sur un profil en long à l'échelle** (ouvrage de 1903, chiffres illisibles mais dessin exploitable) : ce ne sont pas des cotes écrites, leur incertitude est d'au moins 1 m (`reports/profils_mesures.md`).
- Escaliers : le décompte des marches entre la rue et le quai (OpenStreetMap, 78 stations) ne donne qu'une **borne** (le quai est au moins à cette profondeur), parce que les relevés sont incomplets. Elle est imposée comme inégalité, jamais comme mesure (`reports/stairs.md`).
- Quand deux lignes qui se croisent ont chacune une profondeur publiée à proximité, ces profondeurs priment sur l'ordre vertical tiré des `layer` d'OpenStreetMap.

## Lectures faites par un agent tiers (Antigravity)

- 97 appels à l'agent Antigravity (modèle Gemini), tous journalisés dans `data/interim/agy/journal.jsonl` avec l'empreinte des images envoyées. Il n'a reçu que des pages de documents publics déjà en cache et des captures de la carte ; rien de `data/private/` (D-014).
- Son rôle : trier les planches de trois ouvrages numérisés (950 vues), lire les cotes écrites sur les figures, repérer stations et traits sur les profils en long, relire les captures de la carte.
- Aucune de ses lectures n'entre dans le modèle sans contrôle : chaque valeur est relue contre l'image par le Vérificateur, et seules les lignes en accord sont utilisées.

## Pilote Châtelet-Les Halles

- 422 objets ; supposés : 6 (1 %). Par type : {'escalier': 112, 'escalier_mecanique': 93, 'salle': 89, 'couloir': 43, 'voie': 36, 'acces': 19, 'quai': 18, 'ascenseur': 11, 'aiguillage': 1}.
- Méthodes des altitudes : {'niveau_converti': 232, 'cote_document': 76, 'cite': 63, 'interpole': 40, 'heuristique': 11}.
- Voies à quai du RER : 1A, 1B, 3, Z, 4, 2B, 2A et quatre quais, tirés d'OpenStreetMap ; communications entre les voies B et D attestées par OSM au nord et au sud. Niveaux : cotes d'une coupe de 2011 (35,5 / 31,1 / 27,0 / 21,5 / 17,6 m, référentiel NGF probable mais non écrit) et quais à +12,50 NGF (avis de l'Autorité environnementale, 2012).
- Détail des espaces voyageurs, de ce qui est attesté et de ce qui est supposé : `reports/interior-modeler/clh.md`.

## Grands pôles (intérieurs hors pilote)

Douze autres pôles ont leurs espaces voyageurs en 3D (3404 objets), par un modeleur générique (`pipeline/export/hub_interiors.py`). Ce ne sont PAS des cotes mesurées : la géométrie vient des intérieurs d'OpenStreetMap, et l'altitude de chaque étage est interpolée entre le sol IGN et les quais du modèle (`floor_level_converted` ou `heuristic`, incertitude de plusieurs mètres).

| Pôle | Lignes | Objets | Liaisons supposées | Qualité |
|---|---|---|---|---|
| Gare de Lyon | M1, M14, RER A, RER D | 230 | 2 | complet |
| Gare du Nord - Magenta - La Chapelle | M2, M4, M5, RER B, RER D, RER E | 647 | 2 | complet |
| Saint-Lazare - Haussmann - Auber - Opéra | M3, M7, M8, M9, M12, M13, M14, RER A, RER E | 762 | 5 | complet |
| Montparnasse-Bienvenüe | M4, M6, M12, M13 | 195 | 1 | complet |
| Gare de l'Est | M4, M5, M7 | 188 | 1 | complet |
| La Défense | M1, RER A, RER E | 575 | 0 | complet |
| Nation | M1, M2, M6, M9, RER A | 23 | 7 | accès et liaisons seulement |
| République | M3, M5, M8, M9, M11 | 106 | 2 | complet |
| Charles de Gaulle - Étoile | M1, M2, M6, RER A | 18 | 7 | accès et liaisons seulement |
| Saint-Michel - Notre-Dame | M4, M10, RER B, RER C | 181 | 2 | accès et liaisons seulement |
| Bibliothèque François-Mitterrand | M14, RER C | 373 | 1 | complet |
| Invalides | M8, M13, RER C | 106 | 0 | complet |

- Quand deux lignes superposées partagent un même étage dans OpenStreetMap, l'étage est dédoublé d'après les quais du modèle (Gare de Lyon : RER A sous RER D, ordre confirmé par l'utilisateur ; ailleurs, non confirmé).
- Les correspondances absentes d'OpenStreetMap mais attestées (même station, référentiel Apur, Wikipédia) sont rétablies par des couloirs et escaliers SUPPOSÉS : leur existence est établie, leur tracé ne l'est pas.
- Les espaces sans rapport avec le transport (parkings, passages de voirie) sont écartés. Détail par pôle : `reports/hub_interiors.md`.

## Réalisme

Contrôles de la section 11 (`uv run python -m pipeline.checks`, détail dans `reports/realism.md`) :

| Contrôle | Règle | Violations |
|---|---|---|
| pentes | Pente de chaque segment de voie <= pente maximale de la ligne. | 0 |
| quais_horizontaux | Quais horizontaux ; voies le long d'un quai horizontales (10 cm de tolérance par tronçon). | 0 |
| croisements | Ordre vertical aux croisements conforme à la source retenue, avec la garde exigée. | 0 |
| sol_et_eau | Aérien au-dessus du sol, souterrain sous le sol, tunnels sous le lit de l'eau. | 0 |
| rien_au_dessus_du_relief | Aucun objet souterrain (toutes couches) au-dessus du relief. | 0 |
| profondeurs | Profondeur du rail dans la fourchette sourcée de la famille d'ouvrage, élargie de 20 %. | 0 |
| niveaux_ordonnes | Dans un pôle, les niveaux se superposent dans l'ordre : un niveau plus bas a une altitude plus basse. | 0 |
| couloirs_et_temps | Longueurs de cheminement compatibles avec les temps de correspondance publiés (0,4 à 1,8 m/s). | 0 |
| dimensions | Dimensions des objets dans les fourchettes des gabarits. | 0 |
| etiquettes | Aucune valeur déduite ne passe pour une mesure : toute altitude a une méthode, un sigma, une source ou règle. | 0 |

- Exceptions déclarées : 4 ordres verticaux donnés par OSM n'ont pas pu être tenus avec les pentes maximales et les quais horizontaux (lignes ['M13', 'M6']) ; ils sont listés dans `reports/crossings_removed.csv` et ne sont plus imposés.
- La règle « profondeur dans la fourchette sourcée + 20 % » est contrôlée dans les zones de quai seulement (D-011) : en pleine voie, un tunnel sous une butte est plus profond sans être irréaliste.

## Sources

- 492 sources au registre (`SOURCES.yaml`) ; état d'accès : {'ok': 361, 'inaccessible': 92, 'introuvable': 27, 'bloque': 6, 'partiel': 2, 'a-verifier': 2, 'non-telecharge': 1, 'ok (lecture privée)': 1}.
- **Inaccessibles sans contournement** (robots.txt fermé, compte ou clé exigés) : portail open data et référentiel d'Île-de-France Mobilités, open data SNCF, opendata.paris.fr, Gallica, plusieurs sites de maîtres d'ouvrage. Rien n'a été contourné ; les contenus équivalents ont été pris chez d'autres éditeurs publics quand ils existaient.

## Choix faits sans vous consulter, à connaître

- **D-005** : lecture littérale des robots.txt, sauf l'API Overpass (service fait pour les requêtes, une à la fois, avec cache). Conséquence : pas de référentiel IDFM ni de GTFS.
- **D-009** : dans le test d'acceptation, `features.type` (qui renvoie le type de géométrie) a été remplacé par `features["type"]` (la colonne) ; aucune exigence n'a changé.
- **D-010** : un site de projet disparu a été lu par web.archive.org ; ces documents restent non republiables en tant que tels.
- **D-011** : portée de la règle de profondeur (voir Réalisme).
- **D-012** : les sous-agents travaillent sur Opus 5.5, à votre demande.
- **D-013** : le seuil de 10 % de désaccord d'un lot compte les erreurs de lecture, pas les doublons, bornes et fourchettes écartés par règle ; seules les valeurs en accord avec leur source servent d'ancrage.
- **D-016** : un objet n'est « non republiable » que si son tracé vient d'une source à licence restrictive ou inconnue, ou d'une lecture privée ; une cote reprise comme simple valeur d'un document cité ne suffit pas.
- **D-014** : emploi d'Antigravity comme lecteur de première main, sous les garde-fous décrits plus haut.
- **D-018** : la version publiée du dépôt ne contient aucun objet non publiable. Un plan de voies sous droits n'avait servi qu'à une lecture privée de topologie ; ce qui en dérivait est retiré, aucun tracé n'avait été copié. Les documents téléchargés ne sont pas redistribués. Contrôle : `uv run python -m pipeline.publication verifier`.

## Limites principales

- Sous terre, une altitude sans ancrage proche est une valeur type corrigée par des contraintes : elle peut être fausse de plusieurs mètres, et l'incertitude affichée le dit.
- Les `layer` et `level` d'OpenStreetMap ne sont pas des altitudes ; ils se contredisent par endroits.
- Les volumes (tunnels, quais, salles) sont des gabarits types par famille d'ouvrage, pas des relevés.
- Hors du pilote et des douze grands pôles, aucun intérieur de station n'est modélisé : seulement voies, quais et accès de surface. Dans les grands pôles, les étages sont déduits, pas mesurés, et Nation et Étoile sont presque vides.
- Aucune donnée n'a été demandée à qui que ce soit : ce sera l'objet de la V1 (`V1_BACKLOG.md`).

## Rejouer

```bash
uv run python -m pipeline.inference.rail_graph     # graphe ferroviaire depuis le cache OSM
uv run python -m pipeline.inference.anchors        # profondeurs publiées -> altitude du rail
uv run python -m pipeline.inference.altitudes       # estimation naïve, ajustement, validation croisée
uv run python -m pipeline.export.network && uv run python -m pipeline.export.secondary
uv run python -m pipeline.export.pilot_interior && uv run python -m pipeline.export.hub_interiors && uv run python -m pipeline.export.canonical
uv run python -m pipeline.checks && uv run python -m pipeline.export.tiles
uv run pytest tests -q
cd viewer && npm run build && npm run captures
```
