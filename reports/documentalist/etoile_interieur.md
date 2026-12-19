# Documentaliste, lot « etoile_interieur » (2026-12-13)

Objet : documents publics sur l'intérieur du pôle Charles de Gaulle - Étoile (M1, M2, M6, RER A) : salles, mezzanines,
couloirs de correspondance, accès, niveaux, profondeurs.

## Ce qui a été fait

- Relecture de ce que le projet avait déjà en cache : articles Wikipédia FR, EN, DE, NL (station et gare RER),
  Bienvenüe et Hervieu 1903 (deux tomes), Mémoires des Ingénieurs civils 1905, Génie civil t. XLVIII, article HAL
  de Labrunye et Lescure (2020). Plusieurs passages utiles n'avaient pas été exploités : les lots précédents ne
  cherchaient que des profondeurs.
- Recherche web : pages RATP, presse, blog RER A, données ouvertes (data.gouv.fr, transport.data.gouv.fr), Commons,
  archive.org, HAL.
- Nouveaux téléchargements (dans `data/raw/`, avec `.sha256` et `.meta.json`, robots.txt contrôlé par
  `pipeline/adapters/download.py`) : Le Génie civil t. XXXVII (1900, texte OCR et image de la page 204),
  deux pages de fichier Commons, deux catégories Commons, le blog RER A (2019), la page Balance Ton Ascenseur,
  l'article Sortiraparis (2026), les fiches data.gouv.fr de quatre jeux d'accessibilité, deux documents sans apport.
- 16 sources déclarées dans `data/interim/new_sources/documentaliste_etoile_interieur.yaml` : 10 lisibles,
  6 inaccessibles ou hors ligne. Les sources déjà au registre ne sont pas redéclarées.
- 54 faits dans `data/interim/documentalist/etoile_interieur_faits.jsonl` (51 sur l'existant, 3 sur du projeté ;
  19 espace, 14 liaison, 8 niveau, 7 accès, 4 dimension, 2 profondeur ; 53 preuves « texte », 1 « observation_image »).
- Contrôle à l'écriture : chaque citation compte au plus 12 mots et 90 caractères, et a été retrouvée mot pour mot
  dans le texte du fichier en cache (normalisation Unicode et des espaces ; pour les textes OCR, les mots coupés en fin
  de ligne sont recollés). Seul le fait tiré de la figure de 1900 a été relu à l'œil sur l'image.

## Choix et ambiguïtés

- **Entités.** `ENTITIES.yaml` ne contient que des entités `clh_`. Les faits portent donc `entites: []` et un champ
  `proposed_entities`, comme les lots du chasseur et du documentaliste précédents. Les entités proposées sont
  listées en fin de rapport.
- **Désaccords gardés tels quels.** Nombre d'accès : 9 (texte FR), 11 (infobox FR et article EN). Date de la
  création du second quai de la ligne 6 : 1906 (Wikipédia DE) ou 1967 (Wikipédia FR). Mise en service du RER :
  19 janvier ou 21 février 1970. Dans chaque cas un fait par source, avec une note.
- **Bornes déduites.** La convention de 1906 sur les ascenseurs nomme « Place de l'Étoile (ligne n° 2) ». On en
  déduit deux bornes inférieures : sol-quai de plus de 12 m, salle des billets-quai de plus de 8 m. Ces faits
  portent `borne: "min"` et sont présentés comme des déductions, pas comme des mesures.
- **Extraits de moteur de recherche.** La page RATP sur la rénovation d'Étoile refuse l'agent du projet (403).
  Les extraits que le moteur de recherche en donne sont recopiés plus bas, à titre d'indications. Aucun fait n'en
  est tiré : leur citation exacte n'a pas pu être vérifiée.
- **Copies archivées.** La consultation de web.archive.org pour les pages RATP a été refusée par le contrôle des
  permissions de la session. Elle n'a pas été tentée par un autre moyen.

## Documents trouvés

Légende de l'accès : ok = lu et en cache ; 403 = le serveur refuse l'agent ; robots = interdit par robots.txt.

| Document | Éditeur, date | Licence | Accès | Contenu | Apport |
|---|---|---|---|---|---|
| Wikipédia FR, « Charles de Gaulle - Étoile (métro de Paris) » (`wikipedia_fr`) | Wikipédia, version du 2026-12-12 | CC BY-SA 4.0 | ok (cache) | Texte, photos | Disposition des quais (M1 et M6 accolés au nord de l'Arc ; M2 au niveau inférieur sous l'av. de Wagram). Longueurs 90, 75 et 75 m. Quai de montée M6 ouvert sur le quai M1 vers Vincennes. Coursive du quai de descente M6. Couloir venant du RER dans l'ancienne voie M6 (1967). Liste des accès. 16 faits |
| Wikipédia EN, « Charles de Gaulle–Étoile station » (`wikipedia_en`) | Wikipédia | CC BY-SA 4.0 | ok (cache) | Texte, tableau des niveaux | Niveaux : B1 mezzanine, B2 M1 et M6, B3 M2, B4 RER A. 11 entrées. 5 faits |
| Wikipédia FR, « Gare de Charles-de-Gaulle - Étoile » | Wikipédia | CC BY-SA 4.0 | ok (cache) | Texte | Gros œuvre de janvier 1964 à septembre 1965. Rénovation 2019-2024. 2 faits |
| Bienvenüe et Hervieu, *Le chemin de fer métropolitain municipal de Paris*, t. 1 (`archiveorg_lechemindefermt01biengoog`) | Béranger, 1903 (archive.org) | Domaine public probable, non déclaré : non republiable par prudence | ok (cache) | Texte OCR p. 28, 41-42, 49-50. Planche III coupée dans ce scan | Station double M1/M6 avec ouvertures entre quais. M2 au-dessous. Escaliers, couloirs et passerelles entre les trois stations. Salle des billets souterraine de 1900 sous l'accès Wagram-Mac-Mahon. Ascenseurs vers M2. 11 faits |
| Idem, t. 2 (`archiveorg_lechemindefermt00biengoog`) | vers 1906-1908 | idem | ok (cache) | Annexe E, convention sur les ascenseurs, p. 424 | Bornes M2 : sol-quai > 12 m, salle-quai > 8 m. 2 faits |
| A. Dumas, « Le Métropolitain de Paris », *Le Génie civil* t. XXXVII (`archiveorg_le-genie-civil-vol-37`) | 1900 (archive.org) | Domaine public probable, non déclaré | ok (nouveau) | Texte p. 203-205. **Plan à l'échelle fig. 13, p. 204** | 16 m de la chaussée au rail à la traversée M2. Position relative des trois stations, lue sur la figure. 3 faits |
| Commons, « Plan des voies et des stations sous la place de l'Étoile » (`commons_etoile_plan_voies`) | Wikimedia, figure de 1900 | **Domaine public (PDM 1.0)** | page ok, image refusée (429) | Plan des voies et des stations | Même figure que ci-dessus, avec une licence explicite |
| Commons, « Traversée de la Place de l'Étoile. Plan général » (`commons_etoile_plan_1903`) | Hervieu 1903, pl. III fig. 2 | **Domaine public (PDM 1.0)** | page ok, image refusée (429) | Plan des tunnels en 1903 | Non vu : l'image est refusée, et la planche est coupée dans le scan archive.org |
| *Mémoires de la Société des ingénieurs civils*, 1905 (`archiveorg_mmoires92frangoog`) | 1905 (archive.org) | Déjà au registre, `republiable: oui` | ok (cache) | Texte p. 404-409, fig. 39-46 (non vues) | Station M6 à un quai avec fosses. Boucle de 604 m. M2 sous l'av. de Wagram, juste avant la station double. Couloirs et escaliers intérieurs. Le tunnel M2 passe sous M1 et M6. 5 faits (le quai M2 à 13 m était déjà au lot m01_m04) |
| Labrunye et Lescure 2020, *Cahiers de la recherche architecturale* (`hal_craup_3334_rer_a`) | HAL / OpenEdition | **CC BY-NC-ND 3.0 FR** (indiqué dans le PDF) | ok (cache) | Texte, notes d'archives | « Salle des Billets Friedland-Champs Élysées » (archives Dufau, 1967). Gaine d'extraction sous la voûte des quais RER. Bibliographie non en ligne. 2 faits |
| Blog RER A, « Entre les lignes #14 » (`rera_leblog_entre_les_lignes_14`) | 5 août 2019 | non précisée | ok (nouveau) | Texte, photo du chantier | Salle des échanges Friedland → quai RER ouest (2 escaliers mécaniques). **Petit couloir salle Carnot → quai M1 direction La Défense.** 2 faits |
| Balance Ton Ascenseur (`balancetonascenseur_etoile`) | site tiers ; textes des données IDFM « état des ascenseurs » | non précisée | ok (nouveau) | Texte | Quatre ascenseurs situés en clair : milieu du quai RER ouest, avant du quai RER est, sortie 5 Carnot, salle d'échange entre les quais RER. 4 faits |
| Sortiraparis, article 340514 (`web_sortiraparis_etoile_340514`) | 27 janvier 2026 | non précisée (presse) | ok (nouveau) | Texte | Couloirs principaux du RER vers M1 et M6. Salle Friedland. « Couloir urbain ». 2 faits |
| Fiches data.gouv.fr de quatre jeux d'accessibilité (`datagouv_accessibilite_etoile`) | IDFM, SNCF | Licence Mobilités, non précisée, ODbL | fiches ok, **données inaccessibles** | Métadonnées | Voir la section suivante |
| Commons, catégories métro et gare RER (`commons_etoile_cat`) | Wikimedia | une licence par photo | listes ok, images 429 | Une quarantaine de photos de couloirs (2022, 2026) | Légendes sans tronçon : non exploitées |
| Structurae (fiche 20051392) ; affiche cdn.paris.fr des travaux 2021 de la ligne 6 | — | — | ok | — | Aucun apport |

## Données ouvertes d'accessibilité : ce qu'elles contiennent pour Étoile

- **IDFM « Accessibilité en gare »** (Licence Mobilités) : un niveau d'accessibilité par zone d'arrêt. Pas de
  géométrie intérieure.
- **IDFM « État des ascenseurs »** (licence non précisée) : un texte de localisation par appareil. Pour Étoile,
  4 ascenseurs côté RER (textes lus via Balance Ton Ascenseur).
- Les ressources de ces deux jeux sur data.gouv.fr ne sont **pas des miroirs**. Ce sont des liens vers
  `data.iledefrance-mobilites.fr/api/...`, fermé par robots.txt (D-005). Le GTFS IDFM listé sur data.gouv.fr
  redirige vers `eu.ftp.opendatasoft.com` (robots.txt : `Disallow: /`).
- **SNCF « Accessibilité des gares » (NeTEx), « Cheminements piétons - accessibilité des gares », « Équipements
  d'élévatique »** (ODbL) : hébergés sur `ressources.data.sncf.com/api` et `eu.ftp.opendatasoft.com`, tous deux
  interdits par robots.txt. Le lien `transport.data.gouv.fr/resources/83963/download` redirige vers
  `www.data.gouv.fr/api/1/datasets/r/...`, lui aussi interdit. Il s'agit de toute façon des gares SNCF : rien
  n'indique qu'Étoile, gare RATP, y figure.
- « Cheminements piétons dans Paris d'après OpenStreetMap » (Jungle Bus, ODbL) : dérivé d'OSM, sans information
  nouvelle.

## Apport par correspondance

Niveaux selon Wikipédia EN : B1 mezzanine, B2 M1 et M6, B3 M2, B4 RER A. Ce sont des rangs, pas des cotes.

- **M1 ↔ M6.** Sûr. Le quai de montée M6 communique de plain-pied avec le quai M1 direction Château de Vincennes,
  par des ouvertures dans le piédroit commun. Cela existe depuis 1900 (Bienvenüe 1903, p. 41) et vaut encore
  aujourd'hui (Wikipédia FR). Longueur quasi nulle : épaisseur du piédroit, 2 m dans le type « station double »
  d'après le t. 2, p. 123, valeur établie pour Boulevard Raspail sur ce modèle. Le quai M1 direction La Défense et
  le quai de descente M6 passent par les escaliers et la mezzanine (B1), sans tracé connu. Le quai de descente M6
  donne sur une coursive latérale (1967).
- **M2 ↔ M1 et M6.** Existence et sens sûrs : des couloirs et escaliers intérieurs existent depuis 1900-1905 ; M2
  est au-dessous ; son tunnel passe sous la station double et sous la boucle M6. Position sûre : la station M2 est
  sous l'av. de Wagram, son extrémité sud au droit du côté nord de la station double (fig. 13 de 1900, domaine
  public ; Mémoires 1905, p. 408). Profondeurs : quais M2 à 13 m sous la chaussée (1905, déjà au registre), rail à
  16 m à la traversée de la place (1900), borne > 12 m (1906). Longueur et marches : aucune source. Une liaison
  courte entre le bout sud des quais M2 et la station double est plausible d'après le plan ; c'est une déduction,
  à étiqueter comme telle.
- **M1 et M6 ↔ RER A.** Sûr : les couloirs principaux du RER mènent vers M1 et M6 (Sortiraparis 2026). Un
  couloir venant du RER occupe l'ancienne seconde voie de la station M6 (Wikipédia FR, 1967). Les deux ascenseurs
  des quais RER (milieu du quai ouest ; avant, c'est-à-dire bout est, du quai est) sont « sur le chemin » de M1 et
  M6. Un petit couloir relie la salle Carnot au quai M1 direction La Défense (blog RER A, 2019). Dénivelé : gare
  RER « 30 m plus bas » que le métro (Wikipédia EN, déjà au registre, repère flou). Aucune longueur publiée.
- **M2 ↔ RER A.** Aucune source vérifiée. Seul indice : un extrait de moteur de recherche de la page RATP, non
  vérifiable, parle d'une correspondance « entre la ligne M2 et le quai direction Est et Ouest » liée à
  « l'espace Wagram » (voir plus bas).
- **Salles.** Salle d'échange entre les deux quais RER, avec un ascenseur (IDFM). Salle Friedland, appelée salle
  des billets « Friedland-Champs Élysées » dans les archives de 1967 ; elle dessert le quai RER ouest par deux
  escaliers mécaniques. Salle Carnot : correspondances métro et quais RER selon l'extrait RATP ; couloir vers M1
  ouest selon le blog. « Couloir urbain » : existence seulement. En 1900, une salle des billets souterraine sous
  l'accès du terre-plein Wagram-Mac-Mahon desservait les trois stations ; on ne sait pas ce qu'elle est devenue.
- **Accès.** Accès 5 Carnot : ascenseur au bout d'un couloir et escalier. Accès 2 Friedland : 2 escaliers
  mécaniques et 1 escalier fixe. 9 ou 11 accès selon la source. Liaison directe vers l'Arc de Triomphe (Wikipédia
  EN), hors station.

## Ce qui n'existe pas ou n'est pas accessible

- Aucun plan, aucune coupe ni aucune cote moderne des salles et des couloirs d'Étoile n'est publié sous licence
  ouverte. Aucune source ouverte ne donne le tracé réel des correspondances actuelles.
- Le seul tracé ouvert d'ouvrages réels est celui des **voies et des stations de 1900-1903** : Génie civil 1900,
  fig. 13, et Hervieu 1903, pl. III fig. 2, tous deux dans le domaine public. Les couloirs piétons n'y figurent
  pas.
- Inaccessibles : pages ratp.fr (rénovation, état des équipements : 403), bonjour-ratp.fr et gallica.bnf.fr
  (robots.txt), portail IDFM (D-005), API et fichiers SNCF sur Opendatasoft (robots.txt), images Commons sur
  upload.wikimedia.org (429), parisselectbook.com (403).
- Non trouvés en ligne : livret RATP de 1996 (Kletsmen et Siano, « Charles de Gaulle - Étoile ») ;
  *Techniques et Architecture* n° 2, mai 1970 ; dossier de presse RATP du 20 février 1970 ; archives Dufau à la
  Cité de l'architecture (IFA 066). Les figures 39 à 46 des Mémoires de 1905 (plans des ouvrages de l'Étoile) n'ont
  pas été regardées : seul le texte OCR est en cache. C'est une suite possible : pages p. 404-409 du fichier
  archive.org, domaine public probable.

### Indications non vérifiées (extraits du moteur de recherche, page RATP en 403)

Aucun fait n'en est tiré. Ces extraits sont reformulés, sauf ceux entre guillemets, tels que le moteur les a
renvoyés :

- 2019-2024 : réaménagement des quais et des accès.
- 2025 : fermeture de l'accès de correspondance « entre la ligne M2 et le quai direction Est et Ouest », dans le
  cadre de la rénovation de « l'espace Wagram ».
- 2026-2029 : rénovation de correspondances métro depuis la salle Carnot et d'une partie des accès RER.
- 2027-2029 : fermeture des accès aux quais est et ouest depuis la salle d'échanges Carnot.
- 2029-2030 : salle Friedland et dernière partie du couloir urbain.

Si ces extraits sont exacts, il y a trois salles (Wagram, Carnot, Friedland) et la correspondance M2 ↔ RER passe
par l'espace Wagram.

## Doutes

- Les sorties 5 à 8 (Carnot, Grande-Armée, Presbourg, Foch dans la numérotation FR) sont du côté ouest. Or le
  texte IDFM les associe à l'ascenseur situé à l'avant du quai RER direction Boissy, donc au bout est. La
  numérotation IDFM n'est peut-être pas celle de Wikipédia FR. Non tranché.
- L'emplacement de la mesure de 16 m (rail M2) n'est pas précisé : sous la station double ou sous la boucle.
- La « salle souterraine » de 1900 et la « mezzanine » B1 actuelle ne sont pas forcément le même espace.

## Pour le lot Auber (autre agent)

Rien de nouveau. Une référence seulement : *Travaux* 1970, « Accès et intercommunications de la station Auber
(phase 1) ». Elle est remontée par la recherche et figure déjà sous `aftes_gare_souterraine_paris_nord_1977` dans
`chasseur_rer.yaml`. L'article HAL (Labrunye et Lescure) parle aussi d'Auber (démolition d'un immeuble, Alain
Richard).

## Entités proposées (à fusionner dans `ENTITIES.yaml`)

`etoile_pole`, `etoile_quais_m1`, `etoile_quai_m1_vers_vincennes`, `etoile_quai_m1_vers_defense`, `etoile_quais_m6`,
`etoile_quai_m6_montee`, `etoile_quai_m6_descente`, `etoile_coursive_m6`, `etoile_boucle_m6`, `etoile_quais_m2`,
`etoile_tunnel_m2_traversee`, `etoile_gare_rer_a` (déjà proposé par le chasseur), `etoile_quai_rer_a_est`,
`etoile_quai_rer_a_ouest`, `etoile_salle_echanges_rer`, `etoile_salle_friedland`, `etoile_salle_carnot`,
`etoile_couloir_urbain`, `etoile_mezzanine`, `etoile_couloirs_correspondance`, `etoile_couloirs_rer_m1_m6`,
`etoile_couloir_rer_m6`, `etoile_salle_billets_1900`, `etoile_acces_1900_wagram_macmahon`, `etoile_ascenseur_1900`,
`etoile_ascenseur_1900_hoche`, `etoile_ascenseur_carnot`, `etoile_ascenseur_rer_ouest_milieu`,
`etoile_ascenseur_rer_est_avant`, `etoile_ascenseur_salle_echanges`, `etoile_acces_carnot`, `etoile_acces_friedland`.
Une éventuelle `etoile_espace_wagram` attend une source vérifiée.
