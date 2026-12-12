# Chasseur de profondeurs, lot « v4_rer_a » (RER A, vague 4), 2026-12-12

## Ce qui a été fait

- Lecture préalable du lot `rer` (rapport, `rer.jsonl`, `rer_faits.jsonl`) pour ne pas refaire ses requêtes.
- Nouvelles pages Wikipédia, toutes téléchargées par `pipeline/adapters/download.py` : DE (Étoile, La Défense,
  Saint-Germain-en-Laye, Val de Fontenay, RER A), FR (Saint-Germain-en-Laye, Le Vésinet-Centre, Chatou, Noisy-Champs,
  Bry-sur-Marne, article RER), EN (Saint-Germain-en-Laye, Le Vésinet ×2, Noisy-Champs, Gare de Lyon), ES, NL, CS, IT,
  JA, RU (Auber, Nation, RER A). Une quinzaine de titres n'existent pas (404, liste dans le cache).
- Versions anciennes de Wikipédia par la Wayback Machine (web.archive.org, robots.txt ouvert) : 24 instantanés FR/EN
  des gares RER A et de la ligne. C'est là que se trouvent les deux phrases nouvelles : Auber « 30-metre underneath »
  (EN, 2021) et Nation « à 25 m de profondeur » (FR, 2016), effacées depuis.
- Wikidata : aucune P4511 ; P2044 seulement pour Saint-Germain-en-Laye (82 m, même origine que Wikipédia).
- Structurae (7 fiches) : aucune donnée technique hors écartement des rails.
- Inventaire des tunnels ferroviaires de France : index des départements 77, 78, 93, 94 et 17 fiches nouvelles des
  ouvrages du RER A (Saint-Germain, Vincennes, Fontenay, Nogent, Val de Fontenay, Noisy, Saint-Maur, La Varenne, etc.).
- Documents : article de defense-92.fr (histoire du chantier Nanterre - Étoile), diaporama AFGC 2017 sur la gare Eole
  sous le CNIT (coupe p. 12), archive des Amis du Vieux Saint-Germain (1972) ; relecture ciblée de l'avis Ae Eole 2015,
  du diaporama IESF et de l'article HAL sur Nation.
- Une vingtaine de recherches web. Contrôle automatique à l'écriture (`data/interim/depth-hunter/v4_rer_a_construire.py`) :
  citation de 12 mots au plus, retrouvée mot pour mot dans le fichier en cache (page HTML ou page du PDF) : 0 erreur.

## Volumes

| Fichier | Lignes |
|---|---|
| `data/interim/depth-hunter/v4_rer_a.jsonl` | 10 ancrages |
| `data/interim/depth-hunter/v4_rer_a_faits.jsonl` | 27 faits |
| `data/interim/new_sources/chasseur_v4_rer_a.yaml` | 80 entrées (65 consultées, 15 inaccessibles ou introuvables) |

## Gares avec valeur (ancrages)

| Gare | Valeur | Objet | Sigma | Source |
|---|---|---|---|---|
| Auber | 30 m de profondeur | inconnu (cavité de 20 m de haut) | 5 m | Wikipédia EN, version 2021 |
| Nation | 25 m de profondeur | inconnu (« la gare ») | 2,5 m | Wikipédia FR, version 2016 |
| Nation | 26 m de la rue aux quais | quai | 1 m | Labrunye et Lescure 2020 (HAL), p. 11 |
| Saint-Maur - Créteil | 44,40 NGF | quai | 0,3 m | Wikipédia FR citant l'AVP SGP ligne 15 Sud |
| Saint-Germain-en-Laye | 82 m d'altitude | inconnu | 2,5 m | Wikipédia FR |
| Saint-Germain-en-Laye | 78 m (altitude moyenne) | inconnu | 5 m | Inventaire des tunnels, fiche 78551.6 |
| Vincennes | 43 m (altitude moyenne) | inconnu | 5 m | Inventaire, 94080.1 |
| Fontenay-sous-Bois | 55 m (altitude moyenne) | inconnu | 5 m | Inventaire, 94033.3 |
| Nogent-sur-Marne | 53 m (altitude moyenne) | inconnu | 5 m | Inventaire, 94052.1 |
| La Varenne - Chennevières | 41 m (altitude moyenne) | inconnu | 5 m | Inventaire, 94068.2 |

Comparées au sol IGN du modèle : Nation 25-26 m sous la place (sol 52,0) ; Auber 30 m (sol 34,2) ; Vincennes 11 m
sous le sol (54,2) ; Nogent 10,6 m (63,6) ; Fontenay 6 m (61,3) ; La Varenne au niveau du sol (41,4) ;
Saint-Maur - Créteil 5,9 m au-dessus du sol (38,5), ce que confirme la source (« + 5m80 par rapport au niveau RDC »).

## Gares sans valeur trouvée

Charles de Gaulle - Étoile (seulement « 30 m deeper » que le métro, voûte de 21 m), La Défense (gare RATP haute de
27 m sur cinq niveaux, quais au plus bas, mais aucune cote ni profondeur sous la dalle), Gare de Lyon (quais RER A au
plus bas des cinq niveaux, sans mètres), Nanterre-Préfecture, Nanterre-Université, Nanterre-Ville, Rueil-Malmaison,
Val de Fontenay (seulement : quais RER E à 62 m d'altitude, RER A un étage plus bas ; tunnel voisin à 55 m en fait),
Noisy-le-Grand - Mont d'Est (tunnel et gare à 80 m d'altitude moyenne, gardé en fait), Noisy-Champs (piste fermée,
voir plus bas), Le Vésinet, Chatou (surface). Tunnels : ni la traversée de la Seine à Neuilly (sept caissons foncés
jusqu'au toit des sables du Cuisien, sans cote), ni le point bas Étoile - Auber - Châtelet n'ont de cote publiée trouvée.

## Sources inaccessibles

| Source | Diagnostic |
|---|---|
| AVP SGP ligne 15 Sud, livret 2 (iledefrance-mobilites.fr) | robots.txt en 403. Selon un extrait de moteur de recherche (non retenu), quais RER A de Noisy-Champs vers +91,40 NGF. Meilleure piste restante pour l'est. |
| AVP SGP lignes 14 N/16/17 S, livret 2 (même hôte) | Idem. |
| Informes de la Construcción (CSIC), article 3284 | robots.txt illisible (erreur SSL) : hôte fermé pour le module, non contourné. Contenu inconnu. |
| ratp.fr (Étoile, Auber) | 403 aux automates. |
| Miroirs de Wikipédia (ipfs.aleph.im 418, ipfs.ssi SSL, wiki2.org 403, explained.today 403, kiwix 404) | Remplacés par la Wayback Machine. |
| Gallica, Persée | robots.txt fermés. |
| cpdp.debatpublic.fr | Délai dépassé (statut en cache du lot rer). |
| Revue Travaux 1970-1973 (Auber), AFTES 1977 (gare de Lyon), Gérondeau « La saga du RER » | Aucune copie en ligne trouvée. |

## Doutes

- Auber : la phrase porte sur une cavité de 20 m de haut ; « 30 m sous le centre-ville » peut désigner le fond, la
  clé ou les voies. Sigma 5 m. La phrase a été retirée de Wikipédia EN (sans qu'on sache pourquoi) ; elle cite Gérondeau.
- Nation : 25 m (gare, Wikipédia 2016) et 26 m (rue - quais, article HAL) concordent ; deux lignes, pas de moyenne.
  Le 26 m était déjà un fait du documentaliste ; il est promu en ancrage parce que l'objet et le repère sont dits.
- Inventaire des tunnels : « altitude moyenne » arrondie, objet non dit, site d'amateurs. Le lot `rer` y a trouvé
  deux écarts d'environ 10 m avec Wikipédia. Ici les valeurs sont cohérentes avec le sol (gares en tranchée couverte
  de 0 à 11 m), d'où le choix de les garder en ancrages pour les gares elles-mêmes, avec sigma 5 m et confiance 0,4.
  Les fiches d'ouvrages qui ne sont pas une gare restent en faits (confiance 0,3).
- Saint-Germain-en-Laye : 82 m (Wikipédia) contre 78 m (inventaire) : deux lignes. Gare hors du modèle (pas de
  `station_id`).
- Saint-Maur - Créteil : valeur de seconde main (note de Wikipédia), document original fermé aux automates.
- La Défense : puits de chantier de 24 m (defense-92) contre 23 m (Wikipédia) ; un « puits de trente mètres » dans le
  récit de la visite de 1965 : trois faits, aucun ancrage.

## Choix d'ambiguïté

- Les instantanés Wayback de Wikipédia sont cités avec leur URL datée ; deux noms de fichiers en cache sont trompeurs
  (`fr_nation_2012.html` est l'instantané de 2016) : la date réelle est dans le `.meta.json` et dans le registre.
- `entity` est nul (ENTITES.yaml ne couvre pas le RER A) ; l'entité proposée est notée.
- L'infobox « Quai : 44 m » de Saint-Maur - Créteil n'est pas une seconde ligne : même origine que les 44,40 NGF.

## entites_proposees

`auber_gare_rer_a`, `nation_gare_rer_a` (déjà proposée par le lot rer), `etoile_gare_rer_a` (idem), `def_gare_rer_a`,
`def_puits_chantier_rer_a` (idem), `gdl_gare_souterraine_rer`, `saint_maur_creteil_quais_rer_a`,
`saint_germain_en_laye_gare_rer_a`, `vincennes_gare_rer_a`, `fontenay_sous_bois_gare_rer_a`,
`nogent_sur_marne_gare_rer_a`, `la_varenne_chennevieres_gare_rer_a`, `rer_a_traversee_seine_neuilly`.
