# Documentaliste : équipements des pôles Invalides et Stalingrad (2026-12-14)

Lot `invalides_stalingrad_equipements`, préfixe `ist_eq`. Deux pôles : `invalides` (M8, M13, RER C) et `stalingrad`
(M2 aérienne, M5, M7). Aucun commit, aucune écriture dans `data/canonical/` ni dans les tables documentées.

## Ce qui a été fait

1. **Inventaire du dépôt.** Faits déjà présents, non refaits, cités par leur identifiant :
   - Invalides : hl_089 (M8 plus bas que M14), hl_090 (escalier mécanique de 4,74 m), hl_091 à hl_093 (couloir vers
     la gare SNCF : 185 m, gaine de 7,75 m, trottoir de 168 m), rer_c_c_034 et rer_c_c_035 (Wikipédia, gare RER),
     chasseur_rer_a17 (altitude 28,0 m de la gare, objet non dit), l14n_030 à l14n_040 (traversée sous la Seine de la
     ligne 8, rayons), escaliers_osm_invalides_M8 et _M13.
   - Stalingrad : m2_067 à m2_071 (accès, Wikipédia), m2_080, m2_086, m2_090, m2_092 à m2_094 (stations en viaduc,
     1903), m2_119 (rénovation 2022), m01_m04_f086 (M2 en viaduc), v4_f_040 (M7 au-dessus du tunnel M5).
2. **Bulletins RATP d'Histolab et numéros d'« Études-Projets » en cache** (107 fichiers, texte extrait dans le
   brouillon de session, rien d'écrit au dépôt) : recherche de « Invalides » et « Stalingrad » (et des anciens noms).
   Pages lues : 1968-11 p. 23 ; 1969-01 p. 13 ; 1970-01 p. 23 ; 1972-01 p. 14 ; 1975-07 p. 12-16 ; 1976-04 p. 31 ;
   1976-09 p. 8-16 ; 1976-11 p. 7-9 ; 1977-01 p. 39 ; 1977-07 p. 30-32, 43 ; 1977-09 p. 119 ; 1979-01 p. 25, 33 ;
   1979-04 p. 32 ; 1979-06 p. 39 ; 1979-09 p. 23 ; 1980-01 p. 20, 30 ; 1982-07 p. 25, 32, 36, 65 ; Études-Projets
   1985-04, 1987-01, 1988-01 p. 24. Tableaux d'escaliers mécaniques 1973-1977 : aucune ligne pour ces deux stations
   hormis la mention de 1976-04.
3. **Génie civil et ouvrages anciens en cache** : Génie civil 1898 (gare des Invalides : déclaration d'utilité
   publique, rien de coté sur la gare), 1900 et 1903 (rien d'utile) ; Hervieu 1903 t. II (stations en viaduc :
   hauteur minimale du viaduc, marches). L'ouvrage de 1931 en cache est un OCR inutilisable.
4. **Recherche web** (5 requêtes) : rien de nouveau et d'accessible. Pages RATP refusées (403), livrets
   d'accessibilité RATP fermés (401), articles de Chantiers de France (1975) introuvables en ligne.
5. **Faits** : 67 faits nouveaux (41 Invalides, 26 Stalingrad), chaque citation vérifiée par script sur le texte de la
   page (62 telles quelles, 5 après recollage des coupures de mots en fin de ligne : champ `quote_check`).

## Ce qui est écrit

### Invalides

| grandeur | objet | source et page | fait |
|---|---|---|---|
| 5,37 m d'élévation | escalier mécanique salle des billets - rue de Constantine (1975) | bulletin RATP 1975-07, p. 15 | ist_eq_011 |
| 4,74 m d'élévation | escalier mécanique quai M8 dir. Balard - quais M14/M13 | bulletin 1975-07, p. 15 | hl_090 (déjà) ; mise en service mars 1976 : ist_eq_015 |
| 7,75 m de dénivelée, 9 m de longueur | gaine inclinée de la correspondance RER C | bulletin 1977-07, p. 30 | hl_092 (déjà) |
| 3 escaliers mécaniques à 30°, escalier fixe de 2 m | gaine inclinée | bulletin 1977-07, p. 31 | ist_eq_027, ist_eq_028 |
| 185 m x 9,90 m, pente 1,8 % | galerie de correspondance | bulletin 1977-07, p. 30 | hl_091 (déjà) |
| 15 m x 4,50 m | couloir terminal vers la passerelle des quais M13 et M8 | bulletin 1977-07, p. 30 | ist_eq_022, ist_eq_023, ist_eq_024 |
| environ 350 m | distance gare SNCF - station métro | bulletin 1977-07, p. 30 | ist_eq_021 |
| voisine de 200 m, 1 trottoir roulant | couloir mis en service en sept. 1979 | bulletin 1980-01, p. 30 | ist_eq_034, ist_eq_035 |
| 3 x 174 m (prévu) ; 168 m (hl_093) | trottoirs roulants prévus | bulletin 1977-07, p. 31 | ist_eq_029 |
| 175 m | TRAX prévu, jamais installé (abandon 1988) | 1977-07 p. 31 ; 1979-06 p. 39 ; Études-Projets 1988-01 p. 24 | ist_eq_030, ist_eq_033, ist_eq_036 |
| 25,00 m NGF | nappe à l'étiage | bulletin 1977-07, p. 30 | ist_eq_026 |
| galerie sous le collecteur et sous les tunnels de garage, puis remontée vers les accès M8/M13 | ordre vertical | bulletin 1977-07, p. 30 | ist_eq_025 |
| 4,60 m (nord) à 1,20 m (sud) | sous-face des radiers de la gare SNCF au-dessus de la clé du tunnel M13 | bulletin 1976-09, p. 15 | ist_eq_017, ist_eq_018 |
| 129,22 m | culotte de raccordement (2 à 3 voies) au nord de la station | bulletin 1976-09, p. 10 | ist_eq_016 |
| 13,50 m | profondeur du puits de chantier « Invalides » (repère non écrit) | bulletin 1976-09, p. 16 | ist_eq_019 |
| 105 m | quais M13 allongés | bulletin 1975-07, p. 14 | ist_eq_006 |
| 75 m et 105 m | quais M8 en 1969 | bulletin 1969-01, p. 13 | ist_eq_001, ist_eq_002 |
| salle des billets nord M8 (1er avril 1975), construite à ciel ouvert sous l'esplanade | espace | bulletin 1975-07, p. 15 | ist_eq_010, ist_eq_013, ist_eq_014 |
| demi-stations M13 (sud : ancien quai terminal ; nord : ancienne demi-station morte) | espaces | bulletin 1975-07, p. 14 ; Wikipédia | ist_eq_004, ist_eq_005, ist_eq_038 |
| M8 la plus à l'est, « légèrement plus bas » que M13 | ordre vertical | Wikipédia | ist_eq_037 |

### Stalingrad

| grandeur | objet | source et page | fait |
|---|---|---|---|
| 5,30 m de dénivelée (projet) | escalier mécanique du couloir sous M7 vers le quai dir. Mairie d'Ivry | bulletin 1968-11, p. 23 | ist_eq_044 |
| 5,27 m d'élévation | même appareil (travaux 1970) | bulletin 1970-01, p. 23 | ist_eq_050 |
| 5,30 m d'élévation | même appareil, réalisé (8 février 1972), perpendiculaire à l'axe | bulletin 1972-01, p. 14 | ist_eq_054 |
| 60 m x 3 m | couloir neuf sous la ligne 7, sens unique vers le quai | bulletin 1972-01, p. 14 | ist_eq_052, ist_eq_053 |
| 50 m | même couloir, parallèle aux voies | Wikipédia | ist_eq_062, ist_eq_063 |
| 5,50 m de largeur, 3 portillons | couloir terminal vers le quai M7 | bulletin 1972-01, p. 14 | ist_eq_055 |
| 1,50 m de largeur | deux escaliers d'origine en trémie sur le quai M7 dir. Mairie d'Ivry (sortie) | bulletin 1972-01, p. 14 | ist_eq_051 |
| salle nord M7 (19 janvier 1970), 3 débouchés ; salle sud d'origine, 1 débouché | espaces | bulletin 1970-01, p. 23 ; 1968-11 p. 23 | ist_eq_045 à ist_eq_048 |
| environ 100 m | galerie contournant les quais M5 par le sud vers M7 | Wikipédia | ist_eq_058 |
| salle souterraine (1942) près de l'accès 1 et de l'ouest des quais M5 ; escaliers fixes et escalier mécanique montant vers M2 | espace, liaison | Wikipédia | ist_eq_056, ist_eq_057, ist_eq_066 |
| espace de vente sous le viaduc (entrée 3), passerelles suspendues sous le tablier | espaces | Wikipédia | ist_eq_059, ist_eq_061 |
| 6,36 m minimum | dessous du rail du viaduc au-dessus des voies charretières (règle générale) | Hervieu 1903, p. 168 | ist_eq_042 |
| 0,16 m | hauteur des marches des stations en viaduc (1903) | Hervieu 1903, p. 181 | ist_eq_043 |
| 75 m (conventionnelle) | quais des trois lignes | Wikipédia | ist_eq_064 |
| M5 « en profondeur » sous le boulevard de la Chapelle | ordre vertical | Wikipédia, Ligne 2 | ist_eq_067 |

## Ce qui se contredit (gardé, non tranché)

- Stalingrad, escalier mécanique vers le quai M7 dir. Mairie d'Ivry : 5,30 m (1968 et 1972) contre 5,27 m (1970).
  Médiane 5,30 m, écart 0,03 m.
- Stalingrad, couloir sous la ligne 7 : 60 m (1972) contre 50 m (Wikipédia). Médiane 55 m, sigma 10 m.
- Stalingrad, salle nord M7 : neuve en 1970 selon le bulletin ; ancienne salle des recettes de la station d'origine
  selon Wikipédia (le bulletin place la salle d'origine au sud).
- Invalides, trottoirs roulants : 3 x 174 m (1977, première version), 168 m (1977, prévision), un seul trottoir
  (1979) ; OpenStreetMap montre deux trottoirs d'environ 147 m (pas un texte).
- Invalides, gaine : « 9 m de longueur » pour 7,75 m de dénivelée avec des escaliers à 30° (il faudrait environ
  13,4 m en plan). La grandeur « 9 m » n'est peut-être pas une longueur en plan.
- Invalides, longueur du couloir : 185 + 9 + 15 = 209 m (1977) contre « voisine de 200 m » (1980) : cohérent.
- Invalides, écart M8 - M13 : les textes disent « légèrement plus bas » et un seul escalier mécanique de 4,74 m ; le
  modèle actuel place les quais à 9,1 m d'écart. C'est un écart du modèle, à examiner par le Modeleur.

## Ce qui reste introuvable

- Aucune profondeur ni cote écrite des quais M8, M13 (Invalides), M5, M7 (Stalingrad).
- Aucune hauteur relevée du viaduc M2 à Stalingrad (seulement la règle minimale de 1903).
- Aucun nombre de marches pour les deux pôles. Une seule hauteur de marche (1903, stations en viaduc).
- Aucune dénivelée pour les escaliers de la salle de Stalingrad vers M2, pour l'accès 1, pour les escaliers C201 à
  C210 de la gare RER C, ni pour la liaison de la gare RER C à sa salle de contrôle.
- Le croquis coté de janvier 1977 sur les correspondances (signalé par les lots précédents) ne concerne pas ces deux
  pôles : la page Invalides du numéro de janvier 1977 (p. 39) n'est qu'un compte rendu de conseil. Les figures de
  1975-07 (p. 13, 15) et 1977-07 (p. 31) n'ont pas de cote utilisable pour les espaces voyageurs (coupes : cotes de
  terrain seulement, repère non écrit), et aucune mesure n'en a été prise.

## Documents non obtenus (adresse exacte)

| document | adresse | raison |
|---|---|---|
| RATP, histoire de la station Stalingrad | https://www.ratp.fr/decouvrir/patrimoine/histoire-station-stalingrad | HTTP 403 au client du projet |
| RATP, « Un jour, une station : Stalingrad » | https://www.ratp.fr/decouvrir/coulisses/au-quotidien/un-jour-une-station-stalingrad | non tenté (même hôte, 403) |
| RATP, livret par station L5 | https://res.cloudinary.com/ratp-smart-systems/image/upload/v1692617310/bonjour-web/Site-L5-LivretParStationDb.pdf | HTTP 401, compte d'hébergement fermé (déjà listé) |
| RATP, livret par station L7 | https://res.cloudinary.com/ratp-smart-systems/image/upload/v1692617314/bonjour-web/Site-L7-LivretParStationDb.pdf | HTTP 401 (déjà listé) |
| RATP, livret par station L8 | https://res.cloudinary.com/ratp-smart-systems/image/upload/v1686302016/bonjour-web/L8-LivretParStationDb.pdf | HTTP 401 (registre), non retenté |
| Chantiers de France n° 78 et 80 (1975), jonction 13-14 et station Invalides | pas d'adresse | introuvable en ligne |

Écart de méthode : deux requêtes de contrôle ont été refaites sur les livrets L5 et L7, alors que l'hôte était déjà
noté fermé (deux refus antérieurs). Réponse 401, rien téléchargé, rien écrit dans `data/raw/`.

## Choix d'ambiguïté

- Les faits sans entité de `ENTITIES.yaml` (la table ne couvre que Châtelet-Les Halles) portent des
  `proposed_entities` préfixées `ist_inv_` et `ist_sta_`, reprises comme identifiants de la fiche de propositions.
- « Rue d'Aubervilliers » (1903) est la station M2 de Stalingrad ; « Rue d'Allemagne » est Jaurès (Wikipédia).
- Le schéma de la section 7 n'a pas d'état « supprimé » : les objets disparus ou abandonnés gardent leur état d'époque
  et portent un champ `status_object` (`supprimé`, `abandonné`).
- Faits d'une règle générale (viaduc 6,36 m, marches 0,16 m) rattachés à Stalingrad avec une confiance réduite et une
  note qui le dit.
- Citations OCR recopiées telles quelles (« ry 14 », « 175 ni ») ; la note donne la lecture.

## Fichiers

- `data/interim/documentalist/invalides_stalingrad_equipements_faits.jsonl` (67 faits, ist_eq_001 à ist_eq_067)
- `data/interim/documentalist/invalides_stalingrad_equipements_construire.py` (construit et vérifie les faits)
- `data/interim/new_sources/invalides_stalingrad_equipements.yaml` (3 sources, aucune obtenue ; pages utiles)
- `data/interim/document_campaign/a_telecharger_invalides_stalingrad.jsonl` (5 documents)
- `data/interim/hubs/propositions/invalides.yaml` (8 propositions)
- `data/interim/hubs/propositions/stalingrad.yaml` (9 propositions)
