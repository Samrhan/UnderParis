# Documentaliste, lot « poles » (2026-12-12)

## Ce qui a été fait

- Recherche web de documents publics sur Châtelet-Les Halles (priorité), les grands pôles et le réseau.
- 79 fichiers téléchargés dans `data/raw/docs/<id>/` (153 Mo), chacun avec `.sha256` et `.meta.json`, par
  `pipeline/adapters/download.py` (robots.txt contrôlé avant chaque hôte, agent générique du projet).
- 115 sources déclarées dans `data/interim/new_sources/documentaliste_poles.yaml` :
  79 ok, 18 introuvables, 11 inaccessibles, 4 bloquées, 3 repérées mais non téléchargées.
- 131 faits dans `data/interim/documentalist/poles_faits.jsonl` (94 existants, 37 projetés ; 124 preuves
  « texte », 2 « legende », 5 « observation_image »). 111 portent des entités `clh_`, 20 concernent d'autres pôles.
- Contrôle automatique à l'écriture : citation de 12 mots au plus, retrouvée mot pour mot dans le texte du
  fichier téléchargé (page HTML ou page du PDF), entités présentes dans `ENTITIES.yaml`, sigma au moins égal à
  la résolution plus 10 % pour l'état projeté. Les 7 faits tirés de l'image de la coupe schématique n'ont
  pas pu être contrôlés ainsi (pas de texte) : relus à l'œil une fois.
- Les fiches `useful_pages` du YAML viennent d'un repérage de mots-clés par page (coupe, NGF, niveau,
  profondeur...), pas d'une lecture. Seuls les passages cités dans les faits ont été lus.

## Trouvailles classées par valeur pour la maquette

### 1. Coupes (Châtelet-Les Halles)

| Source | Contenu | Remarque |
|---|---|---|
| `clh_lv_20071108_p3` à `p5` (SEURA, 8/11/2007) | Coupes architecturales existant et projet des portes Lescot, Rambuteau, Berger : volées d'escaliers mécaniques, « tube », salle d'échanges et salle des quais légendées | À l'échelle, sans cote lisible à 70 dpi. Meilleure source trouvée pour les liaisons verticales. Une seule page vérifiée à l'œil (p5, page 10). |
| `clh_lv_20071108_p1`, `p2`, `p6` | Plans par niveau de l'accès Marguerite de Navarre et de la porte Lescot | Images. |
| `igedd_ae_clh_2011` (avis Ae 2012) | Surface +35 NGF, salle des quais +12,50 NGF, six niveaux, paroi moulée, radiers | Seule source en NGF. Deux pages de figures (p.5-6) non lues. |
| `clh_polerer_coupe_schematique_generale` | Coupe schématique des cinq niveaux, quatre portes, ascenseurs | Pas à l'échelle ; topologie seulement. |
| `clh_patrimoine_2004_souterrain`, `_intro` | Coupes d'époque reproduites (p.3, 8, 18-19 ; p.13) et chiffres d'origine | Texte déjà exploité (17 faits) ; les coupes restent à lire. |
| `clh_ep2010_exposition` | Coupe p.1, plan de la salle d'échanges p.2, parcours Marguerite de Navarre p.3 | 6 panneaux. |

### 2. Profils en long (réseau)

| Source | Contenu |
|---|---|
| `jonroma_rgcf_1935_m11` | Ligne 11 à l'ouverture (RGCF 1935) : profil en long fig. 2 (p.4-5), coupe d'accès fig. 7, élévations des escaliers mécaniques. Concerne aussi Châtelet (terminus). La figure n'a pas été regardée, seul le texte. |
| `jonroma_rgcf_1938_sceaux` | Ligne de Sceaux (RER B sud) : profil en long p.5, non lu. |
| `archiveorg_soyer_profil_geol_m1` | Profil géologique de la ligne 1 vers Vincennes, non lu. |

Aucun profil en long des prolongements M4, M11, M12, M14 ni d'Eole n'a été obtenu : les pièces techniques
des dossiers d'enquête sont sur des hôtes fermés (voir plus bas). Les avis de l'Autorité environnementale
(`igedd_ae_*`, 11 fichiers) sont accessibles mais ne donnent que quelques profondeurs dans le texte.

### 3. Plans

- `clh_polerer_plan_salle_echanges_existant` (3325 px) : plan le plus détaillé de la salle d'échanges ; trois
  plans simplifiés à côté.
- `clh_gtt_20071004_p2` à `p5` (124 diapos), `clh_etude_2004_flux`, `clh_arret_projet_2009`,
  `clh_cp_20080710_p2`, `clh_voirie_20100622` : plans d'accès, de flux et de voirie souterraine.
- Commons : « Complexe souterrain Châtelet.svg » (GFDL / CC BY-SA) et « Gare de Chatelet Les Halles track
  map.svg » (domaine public). Seules les pages de description ont été obtenues ; les SVG sont bloqués.
  Ce seraient les deux seules sources republiables du lot avec Wikipédia.

### 4. Texte descriptif

- Châtelet-Les Halles : `web_archive_polerer_*` (site de projet RATP archivé : profondeurs 17,5 et 22,5 m,
  ascenseurs localisés, escaliers par porte), `clh_gtt_20090907_cr`, `clh_reunion_20110118_cr`,
  `clh_parisfr_484e`, `clh_ep2009_rapport_integral` (337 p.), SaDur, Wikipédia.
- Autres pôles : `igedd_ae_eole_defense_2015` et `pref_idf_eole_dp_tunnelier` (La Défense, Porte Maillot),
  `hal_craup_3334_rer_a` (Nation), Structurae (Magenta, Haussmann-Saint-Lazare), `pref_idf_gdn_rapport_ep`
  et deux avis MRAe (Gare du Nord).
- Rien de trouvé pour Gare de Lyon, Montparnasse-Bienvenüe, République ; Saint-Lazare et Gare du Nord
  n'ont que des dimensions générales.

## Ce qui mériterait un lecteur de documents dédié

1. `clh_lv_20071108_p1` à `p6` ensemble (77 diapos) avec `clh_parisfr_484e` comme texte d'accompagnement :
   coupes et plans des quatre accès. Calage possible sur la trame de 16 m x 11,31 m ou sur 17,5 / 22,5 m.
2. `clh_polerer_plan_salle_echanges_existant` et les trois plans simplifiés, avec `clh_ep2010_exposition`.
3. `igedd_ae_clh_2011` p.5-6 (figures) et `clh_patrimoine_2004_souterrain` / `_intro` (coupes d'époque).
4. `jonroma_rgcf_1935_m11` (profil en long de la ligne 11, stations profondes).
5. `clh_gtt_20071004_p2` à `p5` et `clh_arret_projet_2009` (plans d'accès et voirie souterraine).
6. `clh_ep2009_rapport_integral` et `clh_reunion_20110118_cr` (texte long, lecture ciblée par mots-clés).
7. `pref_idf_gdn_rapport_ep` (Gare du Nord, niveaux S01 à S03) ; `pref_idf_eole_dp_tunnelier` et
   `igedd_ae_eole_defense_2015` (figures de coupe Eole).

## Sources inaccessibles

| Source | Diagnostic |
|---|---|
| ratp.fr (état des ascenseurs, fiche de gare) | robots.txt autorise, mais HTTP 403 pour l'agent du projet et pour l'outil de lecture de pages. Non contourné. Substitut partiel : pages archivées du site de projet. |
| iledefrance-mobilites.fr (dossiers d'enquête M1, M4, M11, M14) | robots.txt en 403 : hôte fermé selon la règle du projet. |
| gallica.bnf.fr | robots.txt en 403. Hervieu, Biette, Génie civil, Travaux non consultés. |
| cpdp.debatpublic.fr (débat Eole, Arc Express) | Ne répond pas. |
| societedesgrandsprojets.fr, sncf-reseau.com, garesetconnexions.sncf, préfectures 92/93/94, pantin.fr, educnet-rec.enpc.fr, cabougedanslestransports.com | robots.txt en 403 ou connexion refusée. |
| api-site-cdn.paris.fr (18 documents de 2005-2007) | Hôte mort. Perte notable : diaporamas SEURA du 19/12/2006 sur les accès, diaporamas RATP de 2006, voirie souterraine 2005-2007. |
| upload.wikimedia.org (2 SVG) | HTTP 429 à trois reprises : état « bloque ». |
| web.archive.org (2 images : coupe des accès, coupe schématique Marguerite de Navarre) | Connexion refusée après une série de requêtes, trois essais : état « bloque », à retenter. |

Les statuts de robots.txt de ces hôtes sont en cache dans `data/raw/_robots/`. Ceux qui tiennent à une
erreur de connexion (préfectures, SGP, cpdp, ENPC, api-site-cdn) resteront « fermés » pour tout le projet
tant que le fichier `.status` correspondant n'est pas supprimé.

## Désaccords relevés (les deux valeurs sont gardées)

- Profondeur des quais RER : 22,5 m dans trois sources indépendantes en apparence (site RATP, diagnostic
  2004, avis Ae : 35 - 12,50 NGF). L'acquis de la consigne citait 22, 25 et 27,5 m. Le plan de référence
  (quai, rail, radier) n'est écrit nulle part : sigma 0,5 m.
- Salle d'échanges à 17,5 m (deux sources) ; le propos oral de l'architecte (35/37 m sous le dessus de la
  Canopée à 14,5 m) donnerait environ 21,5 m : ordre de grandeur, confiance basse.
- Largeur de la salle d'échanges : 70 m (niveau entier, 2004), 45 m (2009, oral), 55 m (2011, déjà connu) ;
  projetée 60, 63 puis 68 m.
- Emprise de la gare : 315 x 63 m et 6 ha (Wikipédia) ; 300 x 80 m (quais, 2004) ; 4,5 ha (RATP).
- « 3 niveaux de locaux techniques descendant jusqu'à 70 m » (site RATP) : jugé douteux, confiance 0,3.
- Accès Marguerite de Navarre : « 4 escaliers mécaniques » (exposition 2010) ou « 2 paires de 4 » (site
  RATP) ; vestibule de 8 m (2009) ou 7 m (2011).

## Choix d'ambiguïté

- robots.txt en 401/403 ou injoignable : hôte fermé (règle de `download.py`), aucun miroir cherché.
- ratp.fr : deux clients essayés, pas de navigateur ni de copie archivée (le site refuse les automates).
- Site de projet pôlerer-châteletleshalles.fr : domaine disparu, lu par web.archive.org. Ce n'est pas un
  contournement de robots.txt mais la décision est discutable ; à l'agent principal de la confirmer.
- Faits tirés de PDF : seulement ceux rencontrés pendant le repérage, avec la page ; la lecture complète
  reste au Lecteur.
- Faits des autres pôles : `entites: []` et entité proposée dans la note, faute d'entrée dans `ENTITIES.yaml`.
- Rang d'est en ouest des voies et quais : valeur tirée de l'ordre de la liste SaDur, la citation ne fait
  qu'identifier l'objet.
- Six URL de catégories Commons devinées ont répondu 404 et ne sont pas déclarées.
- L'identifiant `clh_gtt_20071004_cr` est trompeur : le fichier est le compte rendu de la présentation de
  la Canopée du 22/10/2007. Titre corrigé dans le YAML, dossier laissé tel quel (téléchargement non modifié).
- `web_wikipedia_fr_gare_clh` double la source `wikipedia_fr:Gare de Châtelet - Les Halles` du topologue.

## entites_proposees

- Châtelet-Les Halles : `clh_tube_lescot`, `clh_couloir_tapis_roulants` (correspondance RER - Châtelet),
  `clh_ascenseur_mdn_1`, `clh_ascenseur_mdn_2`, `clh_ascenseur_incline_place_carree`, `clh_ascenseur_quai_1`,
  `clh_galerie_laterale`, `clh_vestibule_mdn`, `clh_grande_galerie`, `clh_locaux_techniques_profonds`,
  `clh_radiers_drainants`, `clh_paroi_moulee`.
- Autres pôles : `gdn_gare_magenta`, `stl_gare_haussmann_saint_lazare`, `def_gare_eole_cnit`,
  `eole_gare_porte_maillot`, `eole_tunnel_ouest`, `nation_gare_rer_a`, `m11_pyrenees`, `m11_jourdain`,
  `m11_telegraphe`, `m11_place_des_fetes`.

## Pistes non suivies

- prefectures-regions.gouv.fr (accessible) : étude d'impact Gare du Nord 2024 (annexe 08), tome 3 de
  l'enquête ligne 14 sud. Déclarées « a-verifier ».
- cnum.cnam.fr (accessible) : rien d'utile dans les notices sorties par la recherche ; à reprendre.
- Revue Travaux n°441 (1971), n°459-460 (1973), n°714 et 728 ; AFTES 1996 (Magenta) : références relevées
  sur Structurae, aucune copie en ligne trouvée.
- rer-eole.fr et drieat.ile-de-france.developpement-durable.gouv.fr (accessibles) : non explorés.
