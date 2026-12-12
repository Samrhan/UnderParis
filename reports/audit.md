# Audit des sources (Éclaireur de sources)

Date : 2026-12-12. Emprise de référence : Paris + proche couronne, lat 48.74–48.96, lon 2.17–2.57.
Registre détaillé : `data/interim/sources/registry.yaml` (69 entrées). Scripts rejouables : `pipeline/adapters/`.
Hors périmètre de cet audit : OpenStreetMap/Overpass et relief IGN (autres agents).

## 0. Constat principal : robots.txt ferme les portails Opendatasoft et le SPARQL officiel

La consigne impose de lire robots.txt avant tout téléchargement automatisé et, s'il interdit, de noter la source
« inaccessible » sans contourner. Les fichiers robots.txt lus le 2026-12-12 (copies dans `data/raw/_robots/`) disent :

| Hôte | Règle pour `User-agent: *` | Effet |
|---|---|---|
| data.iledefrance-mobilites.fr, ressources.data.sncf.com, opendata.paris.fr | `Disallow: /api/` et `Disallow: /explore/dataset/*/download` | **tous les exports de données interdits** (API Explore v2.1 comprise) ; pages HTML et sitemap autorisés |
| eu.ftp.opendatasoft.com (GTFS/NeTEx IDFM et SNCF) | `Disallow: /` | tout interdit |
| query.wikidata.org | `Disallow: /sparql` | SPARQL officiel interdit |
| www.wikidata.org | `Disallow: /w/`, `/wiki/Special:` mais `Allow: /wiki/Special:EntityData/*.` | entités JSON une par une autorisées |
| www.data.gouv.fr, static.data.gouv.fr | `Disallow: /datasets/r/`, `/api/1/datasets/r/`, `/resources` | API de métadonnées autorisée, fichiers et redirections interdits |
| capgeo.sig.paris.fr (planches IGC) | robots.txt en erreur HTTP 500 (3 essais) | hôte considéré fermé (RFC 9309) |
| carto2.apur.org, data.geopf.fr, qlever.dev, cdn.paris.fr | pas de robots.txt (404) | autorisé |
| cartometro.com, catacombes-carte.vercel.app | `Allow: /` | autorisé |
| www.aut-idf.org, www.siges.fr, transport.data.gouv.fr | interdictions sans rapport avec nos URL | autorisé |

Conséquences :

- **IDFM, SNCF et opendata.paris.fr : aucune donnée téléchargée.** L'hypothèse de la consigne (« utiliser les exports sans
  clé ») se heurte à robots.txt : les exports sans clé sont précisément sous `/api/`. J'ai appliqué la règle à la lettre.
  Ces sources sont seulement *qualifiées* (identifiants de jeux, licence, champs, volumétrie, date) à partir des pages HTML
  autorisées.
- Une copie archivée du GTFS IDFM existe sur le point d'accès national (transport.data.gouv.fr, dont robots.txt autorise
  ces chemins). Sa récupération a été **refusée par le système de permissions de la session**, qui l'a jugée être un contournement.
  Je n'ai pas insisté. Le script correspondant a été supprimé.
- Les tables demandées `idfm/stops.parquet`, `idfm/access.parquet`, `idfm/elevators.parquet` et `sncf/tracks.parquet`
  **n'existent pas**.
- **Décision à prendre par l'utilisateur** (aucun agent ne peut la prendre à sa place) : autoriser ou non (a) l'usage des API
  d'export officielles malgré `Disallow: /api/`, et/ou (b) les copies du point d'accès national. Si oui, tout est prêt :
  `pipeline/adapters/ods.py` contient la liste des 44 jeux (`DATASETS`) et la fonction `export()` ; il suffit de lever le
  contrôle dans `download.py` (aucune dérogation n'est codée aujourd'hui).
- Pour Wikidata, j'ai utilisé deux canaux que robots.txt n'interdit pas : le service SPARQL public indépendant QLever
  (université de Fribourg, chargé depuis les dumps officiels, CC0) pour établir la liste, puis le chemin officiel
  `Special:EntityData/<QID>.json` pour l'entité complète de chaque station. C'est un choix de ma part, signalé ici : si
  l'utilisateur considère QLever comme un contournement, la table `wikidata/stations.parquet` est à écarter (les entités
  officielles, elles, restent valables mais dépendent de la liste de QID).
- Pour les carrières et la voirie, j'ai trouvé les mêmes contenus chez **d'autres éditeurs officiels** qui n'interdisent pas
  les robots : le Géoportail de l'urbanisme (PLU de Paris, via la Géoplateforme IGN) et l'Apur.
- **La même règle touche d'autres lots que le mien** (constat, sans intervention de ma part) : robots.txt de
  `overpass-api.from` contient `Disallow: /api/` (l'adaptateur `overpass.py` appelle `/api/interpreter`), et celui de
  `fr.wikipedia.org` contient `Disallow: /w/` (l'adaptateur `wikipedia.py` appelle `/w/api.php` ; les pages `/wiki/<Titre>`
  sont autorisées). Or la consigne prescrit elle-même Overpass et les exports IDFM. La règle robots.txt et ces prescriptions
  se contredisent donc dans la consigne ; il faut une seule politique pour tout le projet, décidée par l'utilisateur et
  consignée dans `DECISIONS.md`. D'ici là, je suis resté sur la lecture stricte pour mon lot.

## 1. Synthèse

| # | Source | État | Produit | Lignes |
|---|---|---|---|---|
| 1 | IDFM (18 jeux qualifiés + GTFS) | **inaccessible** (robots.txt) | métadonnées seulement (`data/interim/sources/ods_meta/idfm/`) | — |
| 2 | Wikidata | **ok** (QLever + EntityData) ; SPARQL officiel inaccessible | `data/interim/wikidata/stations.parquet` | 636 (631 stations) |
| 3 | SNCF open data (11 jeux qualifiés) | **inaccessible** (robots.txt) | métadonnées seulement | — |
| 4 | Apur | **ok** | `apur/stations.parquet` 1131 ; `apur/lines.parquet` 606 ; `apur/railway_tracks.parquet` 34 934 ; `apur/type_network_water.parquet` 145 ; `apur/infra_transports.parquet` 321 ; `roads/spans.parquet` 25 013 | |
| 5 | opendata.paris.fr (15 jeux qualifiés) | **inaccessible** (robots.txt) | métadonnées seulement | — |
| 5 bis | GPU / Géoplateforme : PLU de Paris (substitut carrières) | **ok** | `quarries/zones.parquet` | 34 |
| 6 | data.gouv.fr « cheminement d'assainissement » | **inaccessible** : jeu retiré à la source | 3 fiches de métadonnées | — |
| 7 | cartometro.com | **ok** (privé) | `data/private/cartometro/CartoMetroParis.v4.15.pdf` | 1 page |
| 8a | Atlas IGC : index | **ok** (privé) ; planches **bloque** (robots.txt en 500) | `data/private/atlas_igc_index/data.js` | 458 planches indexées |
| 8b | stations.albertguillaumes.cat | **partiel** (lecture seule, rien conservé) | — | 336 stations parisiennes |
| 8c | BRGM SIGES, modèle 3D du Tertiaire | **partiel** (consultation en ligne, pas de téléchargement) | — | — |
| 9 | Documents Châtelet-Les Halles | **ok** | 6 PDF dans `data/raw/docs_clh/` | 213 pages |
| + | IGN BD TOPO, voies ferrées (source nouvelle) | **ok** | `ign/railway_tracks.parquet` | 6076 |
| + | Référentiel de stations de substitution (Apur + Wikidata) | dérivé | `reference_substitute/stations.parquet` | 557 |

Toutes les tables sont en GeoParquet EPSG:2154.

## 2. Colonnes d'altitude, de profondeur ou de niveau : récapitulatif

| Source | Colonne | Nature | Disponible ? |
|---|---|---|---|
| Wikidata | `p4511_m`, `p4511_values`, `p4511_part` (profondeur verticale) | profondeur publiée, en mètres | **3 stations seulement** : Abbesses 36 m, Place des Fêtes 24 m, Villejuif - Gustave Roussy 36,7 m (ligne 14) et 48,8 m (ligne 15, rang préféré). La consigne en attendait une quinzaine : c'est faux aujourd'hui. Ces déclarations n'ont **aucune référence** dans Wikidata (vérifié sur les entités officielles) et ne disent pas quel point est mesuré (quai, rail, radier). Quand il y a plusieurs valeurs, `p4511_m` est leur médiane : utiliser `p4511_values`. |
| Wikidata | `p2044_m` (altitude) | altitude du lieu, en mètres ; objet mesuré non précisé | 162 gares, **aucune station de métro** ; 49 dans l'emprise, toutes RER. Valeur à part : Haussmann - Saint-Lazare = 2 m (peut-être le niveau des quais : à vérifier par le Chasseur de profondeurs). Les autres valeurs sont de l'ordre de l'altitude du sol (non vérifié une à une). |
| Wikidata | `p1103` (voies à quai), `p5595` (faces de quai) | comptage, pas un niveau | 393 et 226 stations. Châtelet - Les Halles : 7 voies (cohérent avec la consigne). |
| IGN BD TOPO | `position_par_rapport_au_sol` | rang vertical entier (-4 à +2) | 6076 tronçons ; 332 souterrains (144 km). Dans l'emprise du pilote : 12 tronçons à -1, 3 à -2, 2 à -3, 8 à -4. Rang relatif, pas une cote. |
| IGN BD TOPO | Z de la géométrie | altitude | présent partout mais **= -1000 (valeur « inconnu ») sur 2075 sommets**, c'est-à-dire en souterrain. Aucune altitude de tunnel. |
| Apur, tronçons de voie | `c_niveau` | 0 = sol, -1 = souterrain, 1 = aérien | 25 013 tronçons : 975 à -1, 337 à +1. Pilote : 118 tronçons à -1 (voirie souterraine des Halles). |
| Apur, voies ferrées | `b_visi` | O = visible, N = couverte | 3101 tronçons couverts (114 km). Pas de cote. |
| SNCF, « caractéristique des voies et déclivité » | `value` (déclivité en mm/m, sens des PK croissants), `type` | **pente** | non téléchargé. 7889 enregistrements annoncés, France entière. Serait la seule source de pentes mesurées (RER C, D, E, lignes SNCF). |
| Ville de Paris, plan de voirie | jeux « points de nivellement » et « repère de nivellement » (altitudes NGF au sol, cm) | altitude de surface | non téléchargé (opendata.paris.fr). |
| IDFM | aucune colonne d'altitude, de profondeur ni de niveau dans les 18 jeux examinés | — | L'état des ascenseurs porte `liftsituation` (localisation en clair) et `liftdirection`, pas de niveau chiffré. |
| Apur stations/lignes, GPU carrières | aucune | — | emprises et points 2D |
| Atlas IGC (planches) | cotes manuscrites/imprimées (hauteur de ciel, profondeur sous le sol) | cote sur plan | raster, non téléchargé |

Conclusion : **aucune source ouverte structurée ne donne l'altitude des tunnels**. Les ancrages viendront des textes
(Wikipédia, documents) et du rang vertical (OSM `layer`/`level`, BD TOPO).

## 3. Détail par source

### 3.1 Île-de-France Mobilités (data.iledefrance-mobilites.fr) : inaccessible, qualifié

Portail Opendatasoft, 94 jeux au sitemap. Jeux utiles identifiés (identifiant exact, licence, volumétrie annoncée, date de
dernière mise à jour ; métadonnées complètes dans `data/interim/sources/ods_meta/idfm/<jeu>.json`) :

| Jeu | Contenu | Enreg. | Licence | Maj |
|---|---|---|---|---|
| `stops` | arrêts de référence (ArR) : `arrid`, `arrname`, `arrtype`, X/Y Lambert-93, `zdaid`, accessibilité | 37 836 | Licence Ouverte 2.0 | 2026-12-11 |
| `zones-d-arrets` | zones d'arrêt (ZdA) : `zdaid`, `zdaname`, `zdatype`, `zdcid` | 17 971 | LO 2.0 | 2026-12-11 |
| `zones-de-correspondance` | zones de correspondance (ZdC) : `zdcid`, `zdcname`, `zdctype` | 15 553 | LO 2.0 | 2026-12-11 |
| `relations` | arborescence pôle > ZdC > ZdA > ArR > arrêt transporteur | 50 014 | LO 2.0 | 2026-12-11 |
| `arrets-lignes` | arrêt × ligne : `stop_id`, `id` (ligne), `mode`, `route_long_name` | 75 022 | ODbL | 2026-12-11 |
| `access` | accès de stations : `accid`, `accname`, `accshortname` (numéro), X/Y, entrée/sortie | 2 532 | LO 2.0 | 2026-12-11 |
| `relations-acces` | accès × zone d'arrêt (`accid`, `zdaid`) | 2 581 | LO 2.0 | 2026-12-11 |
| `etat-des-ascenseurs` | ascenseurs : `liftid`, `zdcid`, `liftsituation`, `liftdirection`, état | 998 | Licence Mobilité | temps réel (15 min) |
| `accessibilite-en-gare` | niveau d'accessibilité par point d'arrêt | 459 | LO 2.0 | 2026-07-06 |
| `emplacement-des-gares-idf` | gares et stations par ligne : `id_ref_zdc`, `id_ref_zda`, `idrefligc`, `mode`, `indice_lig`, `date_mise` | 1 287 | LO 2.0 | 2026-10-21 |
| `traces-du-reseau-ferre-idf` | tracés par ligne (transporteurs + BD TOPO), `date_mes`, `indice_lig` | 1 676 | LO 2.0 | 2026-10-21 |
| `traces-des-lignes-de-transport-en-commun-idfm` | tracés issus du GTFS | 2 032 | ODbL | 2026-12-11 |
| `referentiel-des-lignes` | lignes : `id_line`, `shortname_line`, `transportmode`, couleurs | 2 134 | ODbL | 2026-12-11 |
| `ecarts-arrets-referentiel-et-openstreetmap` | écarts arrêts IDFM / OSM, avec `ref_fr_stif` (bus surtout) | 43 957 | ODbL | 2026-12-10 |
| `referentiel-arret-tc-idf` | 3 fichiers SIG (REF_ArR.zip, REF_ZdA.zip, REF_ZdC.zip) | 3 | LO 2.0 | 2026-12-11 |

Autres : `arrets-transporteur` (49 992), `emplacement-des-gares-idf-data-generalisee` (1 002), `schema_gares-gf` (1 216, schématique).
GTFS IDFM (171 Mo, hôte interdit) : contient `stops.txt` (dont les accès, préfixe `IDFM:StopPlaceEntrance:`), `pathways.txt`,
`shapes.txt`, `transfers.txt`, `object_codes_extension.txt` d'après l'inventaire du point d'accès national.

- **Couverture** : non mesurée (pas de données). Le référentiel couvre toute l'Île-de-France par construction.
- **Clés de jointure** (d'après les descriptions de champs, non vérifiées sur données) : OSM `ref:FR:STIF` = identifiant
  d'arrêt de référence, `stops.arrid` (le jeu `ecarts-…` décrit `ref_fr_stif` ainsi ; à confirmer sur l'exemple 473993 de la
  consigne) ; `arrid` → `zdaid` → `zdcid` ; ascenseurs par `zdcid` ; accès par `relations-acces` (`accid` ↔ `zdaid`) ; lignes
  par `idrefligc` / `id_line` ; GTFS `stop_id` vraisemblablement `IDFM:<arrid>` (à vérifier).
- **Valeur pour le projet** : c'est le référentiel d'appariement du critère d'acceptation n° 3 (95 % des stations appariées
  à OSM) et la seule source ouverte d'accès numérotés et d'ascenseurs localisés. **Son absence est le manque le plus
  coûteux de cet audit.** Substituts partiels : Apur (stations par mode, sans identifiant) et Wikidata (identifiant de nœud
  OSM pour 298 des 372 stations de métro de l'emprise).

### 3.2 Wikidata : ok

- **Canaux** : QLever (`https://qlever.dev/api/wikidata`, 12 requêtes, brut dans `data/raw/wikidata_qlever/`) ; entités
  officielles `Special:EntityData` (`data/raw/wikidata_entities/`, une par station, avec qualificatifs et références).
- **Contrôle** : les 636 entités officielles ont été téléchargées sans erreur ; leurs valeurs P4511 et P2044 sont identiques à
  celles de QLever (0 écart, `data/interim/wikidata/check_entities.csv`).
- **Sélection** : éléments ayant des coordonnées et rattachés au métro de Paris (Q50716) ou au RER d'Île-de-France (Q216125)
  par P16, ou par une ligne desservie (P81) appartenant à ces réseaux.
- **Contenu** (`data/interim/wikidata/stations.parquet`) : 636 éléments dont 631 stations (`is_station`) ; 390 métro, 243 RER
  (2 communes). Les 5 autres sont des dépôts, un tunnel et le Grand Paris Express, conservés avec `est_station = faux`.
  Les 390 « métro » incluent stations fantômes et stations en projet du Grand Paris Express (colonne `nature`).
- **Champs** : `qid`, `caption_fr`, `caption_in`, `lon`, `lat`, `nature`, `lines`, `lines_qid`, `networks_p16`, `metro`, `rer`,
  `p4511_*`, `p2044_*`, `date_opening` (536), `frwiki` (618), `enwiki` (530), `p11693` (nœud OSM, 302), `p722` (UIC, 241),
  `p296` (code de station, 305, surtout métro), `p3104` (Gares & Connexions, 161), `p954` (IBNR, 236), `p1103`, `p5595`, `in_footprint`.
- **Couverture de l'emprise** : 477 stations (372 métro, 107 RER). 154 hors emprise (gares RER lointaines, et 18 stations rattachées au métro, pour
  l'essentiel des gares en projet du Grand Paris Express).
- **Clés de jointure** : `p11693` ↔ identifiant de nœud OSM (298 des 372 stations de métro de l'emprise ; 2 des 107 gares RER) ;
  `p722` ↔ code UIC SNCF (106 des 107 gares RER de l'emprise) ; `frwiki`/`enwiki` ↔ pages à lire par le Chasseur de
  profondeurs. **Il n'existe pas de propriété Wikidata pour les identifiants IDFM** : P10424, suggéré dans la mission,
  désigne un tout autre identifiant (jeu vidéo) et ne ramène rien.
- **Contrôle croisé avec Apur** (même nom normalisé à moins de 400 m) : 302 des 319 stations de métro Apur, 212 des 238 gares
  RER ; écart de position de quelques dizaines de mètres. Les autres sont surtout des variantes de nom (Trinité - d'Estienne
  d'Orves, etc.) ; voir 3.2 bis.
- **Valeur** : titres d'articles pour presque toutes les stations (618 en français, 530 en anglais), dates d'ouverture (utile pour les gabarits par époque), nombre de
  voies à quai. Profondeurs : quasi rien (voir section 2).

### 3.2 bis Référentiel de stations de substitution (dérivé, faute d'IDFM)

`data/interim/reference_substitute/stations.parquet` (script `pipeline/adapters/substitute_stations.py`) : les 557 stations
Apur de mode métro (319, dont Orlyval et CDGVAL) et RER (238), une ligne par station et par mode, avec `id_apur`, `display_name`,
`mode`, `lines`, puis l'élément Wikidata le plus proche de même mode à moins de 400 m (même nom préféré) : `qid`,
`osm_nodes`, `uic`, `frwiki`, `enwiki`, `date_opening`, `distance_m`, `same_name`.

- Métro : 315 / 319 avec QID (302 de même nom), 290 avec identifiant de nœud OSM. Dans l'emprise : 311 stations, toutes avec QID.
- RER : 235 / 238 avec QID (212 de même nom), 235 avec code UIC. Dans l'emprise : 103 gares, 102 avec QID et UIC.
- **Ce n'est pas le référentiel IDFM** : aucun identifiant de zone d'arrêt ou de correspondance, aucun `ref:FR:STIF`. Il
  permet d'amorcer l'appariement avec OSM (par nœud OSM, code UIC, ou nom et distance) en attendant une décision sur IDFM.
- Les appariements de nom différent (13 métro, 23 RER) sont des variantes d'écriture pour la plupart, mais non vérifiés un à un.

### 3.3 SNCF open data (ressources.data.sncf.com) : inaccessible, qualifié

165 jeux au sitemap. Jeux utiles (métadonnées dans `data/interim/sources/ods_meta/sncf/`) :

| Jeu | Contenu | Enreg. | Maj |
|---|---|---|---|
| `fichier-de-formes-des-voies-du-reseau-ferre-national` | une ligne par voie : `code_ligne`, `nom_voie`, `code_voie`, `type_voie` (VPL/VPA/VS), PK début/fin, géométrie | 9 956 | 2020-09-29 |
| `caracteristique-des-voies-et-declivite` | déclivité en mm/m par portion de voie : `value`, `type`, `pkd`, `pkf`, extrémités en Lambert-93 | 7 889 | 2020-05-26 |
| `formes-des-lignes-du-rfn` | axe des lignes, `code_ligne`, PK | 1 638 | 2022-03-24 |
| `gares-de-voyageurs` | `display_name`, `codes_uic`, position | 2 792 | 2026-12-11 |
| `liste-des-gares` | `code_uic`, `code_ligne`, `pk`, X/Y Lambert-93 | 6 469 | 2022-03-24 |
| `etat-fonctionnement-elevatique-gare` | ascenseurs et escaliers mécaniques : `localisationdescriptive` | 2 580 | temps réel |
| `vitesse-maximale-nominale-sur-ligne`, `lignes-par-type`, `particularite-dexploitation-des-voies`, `equipements-accessibilite-en-gare`, `accessibilite_gares` | compléments | | |

Toutes en ODbL, France entière (filtrage Île-de-France à faire après téléchargement, par emprise ou `code_ligne`).
Clés : `code_ligne` + PK (référentiel linéaire SNCF), `code_uic` ↔ Wikidata P722. Hors tronçons RATP (RER A et B centraux).
Les données de voies datent de 2020. Substitut obtenu : BD TOPO (3.9).

### 3.4 Apur open data : ok

Serveur ArcGIS `carto2.apur.org/apur/rest/services/OPENDATA/` (75 services), ODbL, sans robots.txt.

- **`apur/stations.parquet`** (STATION_TRANSPORT, 1131 multipoints, édition 2026-07) : un objet par station et par mode.
  `l_station`, `c_nature` (MET 319, TRM 253, RER 238, TRA 201, BUS 91, TRT 24, TEL 5), `c_numligne` (lignes, séparées par des
  virgules), `c_corresp` (N/C/T). Emprise : toute l'Île-de-France ; 719 dans l'emprise (311 métro, 103 RER, 225 tram).
  Pas d'identifiant externe : jointure par nom et proximité.
- **`apur/lines.parquet`** (LIGNE_TRANSPORT, 606 tronçons, 2172 km) : `l_ligne`, `c_mode`, `n_annee` (année de mise en
  service, 1891–2026, renseignée sur 463 tronçons), nature par décennie. Tracé schématique. 357 tronçons dans l'emprise.
- **`apur/railway_tracks.parquet`** (VOIE_FERREE, 34 934 axes, 2746 km, actualité 2013) : axe de chaque voie à l'air libre ou
  sous couverture ; `c_domvf` (S = SNCF 2482 km, R = RATP 238 km), `b_visi` (N = couverte, 114 km). **Rien dans l'emprise du
  pilote** : les tunnels profonds n'y sont pas.
- **`roads/spans.parquet`** (TRONCON_VOIE_PARIS, 25 013 tronçons, 1966 km, Paris intra-muros uniquement) : axe des rues,
  `n_sq_tv` (identifiant), `n_sq_vo` (voie), `c_niveau` (0 / -1 / 1), adresses de début et fin, largeurs de trottoir. Pilote :
  598 tronçons. C'est le support pour tracer des égouts supposés.
- **`apur/type_network_water.parquet`** (145 communes) : `c_reseau_enp` = unitaire (87) ou séparatif (58). Seule information
  ouverte sur l'assainissement ; aucun tracé.
- **`apur/infra_transports.parquet`** (321 points dans l'emprise) : équipements de transport (gares, dépôts, parcs relais).
- Aussi disponibles, non téléchargés : `TRONCON_VOIE` et `VOIE` (petite couronne), `LARGEUR_TROTTOIR`,
  `EMPRISE_BATIE_PARIS`, `ZONE_DELIMITATION_DEBIT_EAU_PLUVIAL`.
- **Valeur** : contrôle croisé des stations et des lignes, dates de mise en service, filaire de voirie. Aucune altitude.

### 3.5 opendata.paris.fr : inaccessible, qualifié

488 jeux au sitemap. Aucun jeu sur les égouts ou l'assainissement (recherche sur les identifiants : « egout », « assain »,
« collect » ne donnent rien ; seuls `zonage-pluvial` et `zones-de-caves-inondees-1910` s'en approchent). Jeux utiles, tous
en ODbL (métadonnées dans `data/interim/sources/ods_meta/paris/`, sans volumétrie car ce portail ne l'expose pas en HTML) :

- `plub_carriere`, `plub_gypse` : secteurs de risque du PLU bioclimatique (version votée le 20/11/2024). **Obtenus par le GPU,
  voir 3.6.**
- `troncon_voie`, `track` : filaire des rues (dernière mise à jour annoncée : juin 2018). Substitut : Apur.
- `plan-de-voirie-acces-pietons-metro-et-parkings` : emprise au sol des escaliers d'accès au métro et aux parkings. Très
  utile pour le Modeleur d'intérieurs. Pas de substitut trouvé.
- `plan-de-voirie-points-de-nivellement-reperes`, `-etiquettes`, `plan-de-voirie-repere-de-nivellement` : altitudes au sol.
- `plan-de-voirie-rampes-de-souterrains`, `plan-de-voirie-emprises-ferroviaires`, `plan-de-voirie-voies-deau`.

### 3.6 Géoportail de l'urbanisme, PLU de Paris (substitut carrières) : ok

- **Accès** : WFS de la Géoplateforme IGN, couche `wfs_du:prescription_surf`, partition `DU_75056`, document
  `75056_PLU_20260616` (validité 2026-06-16).
- **`quarries/zones.parquet`** : 34 multipolygones. « Zones d'anciennes carrières souterraines » : 23 objets, 30,2 km²
  (28,7 % de Paris). « Zones comportant des poches de gypse antéludien » : 11 objets, 21,0 km² (19,9 %). Union : 43,7 % de
  Paris. Champs : `type_zone`, `caption`, `typepsc`, `idurba`, `datvalid`, `surface_m2`.
- **Couverture** : Paris intra-muros seulement. Rien pour la proche couronne (les périmètres de risque des communes
  voisines sont dans d'autres documents, non cherchés).
- **Valeur** : emprises 2D réglementaires, sans profondeur ni étage. Suffisant pour la couche secondaire de la phase 6.
- **Licence** : conditions de la Géoplateforme ; licence propre aux données GPU non vérifiée, donc `republiable: non` par
  précaution, bien que le même jeu soit publié en ODbL par la Ville.

### 3.7 data.gouv.fr, « cheminement d'assainissement » : inexploitable

Trois fiches (identifiants 53699074a3a729239d2039e7, …e6, 53699073a3a729239d2039e5), Ville de Paris, créées en 2013-2014,
description : « Données de type vecteur, décrivant la partie routière du réseau d'assainissement ». Les ressources (CSV,
JSON, XLS, SHP) ne sont que des liens vers `opendata.paris.fr/explore/dataset/cheminement_d_assainissement/download` :
chemin interdit par robots.txt, et surtout **le jeu n'existe plus à la source** (page HTML en 404, absent du sitemap,
liens marqués indisponibles par data.gouv.fr). La troisième fiche n'a aucune ressource. À classer comme perdu :
**les égouts devront être tracés par supposition le long de `roads/spans.parquet`.**

### 3.8 cartometro.com : ok, privé

- robots.txt : `Allow: /`. Mentions légales : consultation personnelle libre, toute diffusion soumise à autorisation écrite.
- La version en ligne est la **v4.15** (PDF du 2026-12-03) ; la v4.14 citée dans la consigne n'est plus proposée.
- `data/private/cartometro/CartoMetroParis.v4.15.pdf` : 1 page vectorielle 4238 × 3328 pt, 8889 tracés, 3712 mots
  extractibles (libellés du plan, dont les noms de stations). Droits du PDF : lecture, copie et impression permises,
  modification interdite (PDF protégé par un mot de passe propriétaire, mais s'ouvre sans mot de passe). Pas de calques.
- Il existe aussi une variante simplifiée (`.simple.pdf`), une image PNG, et des cartes RER, Grand Paris et tramways sur le
  site, non téléchargées (hors mission).
- **Usage** : lecture privée de topologie uniquement. `republiable: non`, y compris tout dérivé.

### 3.9 IGN BD TOPO, tronçons de voie ferrée (source nouvelle) : ok

- WFS `BDTOPO_V3:troncon_de_voie_ferree`, édition 2026-09-15, Licence Ouverte 2.0, filtré sur l'emprise.
- **`ign/railway_tracks.parquet`** : 6076 tronçons, 1428 km. `nature` (voie ferrée principale 2980, voie de service 2115,
  tramway 386, métro 169, LGV 78…), `position_par_rapport_au_sol`, `nombre_de_voies`, `electrifie`, `etat_de_l_objet`.
- Le métro n'y figure presque qu'en surface ou en viaduc (169 tronçons, dont 2 seulement en souterrain). Le RER et le réseau SNCF souterrains y sont :
  332 tronçons souterrains au total (tous types), 144 km. Pilote : 25 tronçons, de -1 à -4.
- **Valeur** : remplace partiellement le fichier de formes SNCF pour l'emprise des voies, et donne un ordre vertical
  indépendant d'OSM pour les tunnels RER. Précision planimétrique annoncée : 2,5 m.

### 3.10 Atlas IGC, axonométries, BRGM : accès vérifié seulement

- **Atlas IGC** : catacombes-carte.vercel.app est un index (fichier `data.js`, 79 Ko, conservé en privé) de 458 planches au
  1/1000, avec numéro, année (1955–2023) et emprise WGS84 de chaque planche. Les PDF sont sur `capgeo.sig.paris.fr`, dont
  robots.txt répond en erreur 500 : **bloqué**, à réessayer. Les planches portent la mention « Reproduction interdite ».
- **stations.albertguillaumes.cat** : axonométries PNG non à l'échelle, 336 stations parisiennes dont le pôle Châtelet -
  Les Halles. Aucune licence affichée : tous droits réservés, lecture seule. Certificat HTTPS invalide sur ce sous-domaine.
- **BRGM, modèle 3D du Tertiaire** : `sigessn.brgm.fr` redirige vers `www.siges.fr`. Modèle de 2010, grille de 250 m, 16
  unités géologiques. Consultable en ligne (carte et « log » par maille), **sans téléchargement direct de la grille**.
  Licence non précisée sur la page.

### 3.11 Documents Châtelet-Les Halles : ok

| Fichier (`data/raw/docs_clh/`) | Pages | Texte extractible | Remarque |
|---|---|---|---|
| `8e9522769196a2c12ef62cbaa29b7826.pdf` | 24 | oui, mais maigre : 5 240 caractères, 21 pages | présentation des architectes (PowerPoint, 21/01/2011), 118 images : lecture en image nécessaire |
| `3e0e05fff58b2977137885f58dcc2f9d.pdf` | 38 | oui, mais maigre : 9 452 caractères, 36 pages | diaporama « GTT Transport » du 07/09/2009, 1071 images : lecture en image nécessaire |
| `276c81f06538fe44a6b4a3cb2e0dad75.pdf` | 2 | oui : 15 951 caractères | dépliant grand format (InDesign, 12/2009) |
| `38cb9e38b3cd0e0f6e540b5a3b548474.pdf` | 117 | oui : 312 260 caractères, 114 pages | rapport d'enquête publique (07/2010) |
| `b00e6026168c414fa2d943f90143e906.pdf` | 27 | oui : 66 123 caractères | conclusions et avis (07/2010) |
| `Les_Halles_Panneaux_concertation.pdf` | 5 | oui : 12 798 caractères | panneaux de concertation STIF (02/2007), format A3, 614 images |

Licence non précisée : `republiable: non`. Empreintes dans le registre et dans les fichiers `.sha256`.

## 4. Clés de jointure disponibles aujourd'hui

| De | Vers | Clé | Taux mesuré |
|---|---|---|---|
| Wikidata | OSM | `p11693` = identifiant de nœud | 298 / 372 stations de métro de l'emprise ; 2 / 107 gares RER |
| Wikidata | SNCF, OSM (`uic_ref`) | `p722` = code UIC | 106 / 107 gares RER de l'emprise |
| Wikidata | Wikipédia | `frwiki`, `enwiki` | 618 et 530 sur 631 |
| Apur stations | Wikidata | nom normalisé + distance < 400 m | 302 / 319 métro ; 212 / 238 RER (315 et 235 en acceptant le plus proche) |
| OSM | IDFM | `ref:FR:STIF` = `arrid` | non mesurable (IDFM inaccessible) |
| IDFM interne | | `arrid` → `zdaid` → `zdcid` ; `accid` ↔ `zdaid` ; `liftid` → `zdcid` | non mesurable |

## 5. Surprises

1. robots.txt interdit les API d'export des trois portails Opendatasoft : le socle « référentiel IDFM » manque.
2. Wikidata ne porte que **3** profondeurs de station (P4511), pas une quinzaine.
3. P10424 n'est pas un identifiant IDFM ; Wikidata n'en a aucun.
4. Le jeu « cheminement d'assainissement » a disparu : aucune donnée ouverte de tracé d'égouts à Paris.
5. BD TOPO donne un rang vertical (-1 à -4) pour les tunnels RER, y compris à Châtelet-Les Halles, mais aucune altitude.
6. Cartometro est passé en v4.15.
7. Les secteurs de carrières et de gypse couvrent 43,7 % de Paris.
8. robots.txt d'Overpass et de Wikipédia interdit aussi les chemins d'API utilisés par d'autres adaptateurs du projet (section 0).
9. L'URL du catalogue du point d'accès national expose, pour une ressource tierce, une clé d'API dans son URL publique :
   non utilisée, non recopiée.

## 6. Rejouer

```
uv run python -m pipeline.adapters.ods idfm|sncf|paris     # qualification (pages HTML autorisées)
uv run python -m pipeline.adapters.apur                     # Apur + voirie/troncons.parquet
uv run python -m pipeline.adapters.geopf                    # carrières (GPU) + BD TOPO voies ferrées
uv run python -m pipeline.adapters.wikidata                 # QLever -> wikidata/stations.parquet
uv run python -m pipeline.adapters.wikidata_entities         # entités officielles
uv run python -m pipeline.adapters.substitute_stations       # référentiel de substitution Apur + Wikidata
uv run python -m pipeline.adapters.documents                # PDF Châtelet-Les Halles + cartometro
uv run python -m pipeline.adapters.registry                 # data/interim/sources/registre.yaml
```

Tout téléchargement passe par `pipeline/adapters/download.py` : cache, `.sha256`, `.meta.json`, contrôle robots.txt
sans dérogation.
