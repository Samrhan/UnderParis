# Documentaliste : équipements du pôle Gare de l'Est (M4, M5, M7, gare de Paris-Est)

Lot `gare_de_l_est_equipements`, 2026-12-14. Aucun commit. Rien d'écrit dans `data/canonical/` ni dans les tables
`documented_connections.yaml` et `documented_halls.yaml`.

## Ce qui a été fait

- Inventaire du dépôt : environ 25 faits sur le pôle. Ils ne sont pas refaits : hl_087, hl_088 ; campagne_m4_058 à 062 et
  078 ; gc06_m4_013 à 015, 055, 056, 068 à 072 ; apport_divers_051 ; apport_gares_poles_bip_003, 004, 012, 016, 017 ;
  m7_013, m7_016 (Château-Landon) ; gdn_eq_071 à 075 (tunnel vers Magenta).
- Texte intégral des 72 bulletins Histolab en cache (pymupdf). 36 citent Gare de l'Est ; 10 ont donné des faits. Le
  principal est l'article de janvier-mars 1975 (PDF p. 18 à 20). Textes OCR du Génie civil et d'autres revues en cache : le
  Génie civil t. XLVIII était déjà exploité. La Revue électrique vol. 14 donne deux phrases (gde_eq_050, gde_eq_051).
- Jeu SNCF ODbL des ascenseurs et escaliers mécaniques (lecture seule) : la gare Paris-Est a l'identifiant
  `5dd4fb9f-a6f3-4107-a7cf-e198e3d3b169` (16 appareils). Les libellés « cœur de gare », « Cours des messageries » et
  « Château Landon » permettent cette identification.
- Recherche web, puis téléchargement par l'outil du projet (robots.txt respecté, identifiant générique) : 3 pages
  Wikipédia, 9 pages de garelest.free.fr par web.archive.org (site disparu, D-010), 8 pages de presse ou d'institutions.
- 78 faits (`gde_eq_001` à `gde_eq_078`). Chaque citation a été vérifiée par script sur le texte du document (0 échec).

## Ce qui est écrit

| Grandeur | Objet | Source et page | Fait |
|---|---|---|---|
| 6 m | 2 escaliers mécaniques accolés, quai M4 Clignancourt -> couloir de sortie | bulletin 1975, PDF p. 18 | gde_eq_019 |
| 5,65 m | escalier mécanique, quai M4 Orléans -> couloir de sortie | idem | gde_eq_020 |
| 4,25 m | 2 escaliers mécaniques, couloir de sortie -> salle des pas perdus | idem | gde_eq_021 |
| 3,7 m | escaliers mécaniques, salle des pas perdus -> quais de banlieue | idem | gde_eq_017 |
| 4,50 m | 2 escaliers mécaniques, quais M7 Villette et M5 Pantin -> galerie SNCF | idem | gde_eq_015 |
| 4,55 m | les mêmes (projet 1970 ; mis en service le 29 janvier 1972) | bulletins 1970 p. 25, 1972 p. 11 | gde_eq_033, gde_eq_036 |
| 5,67 m | escalier mécanique, quais M4 -> sortie boulevard de Strasbourg (1953) | bulletin 1975, PDF p. 18 | gde_eq_014 |
| 17 marches | escaliers fixes, quais M7 Villette et M5 Pantin -> passage « métro » | bulletin 1972, PDF p. 11 | gde_eq_035 |
| 1,60 m | salle des billets RATP sous la salle des pas perdus | bulletin 1975, PDF p. 18 | gde_eq_011 |
| 18 m x 25 m | salle des billets RATP (vers 1930) ; 28 tourniquets | idem | gde_eq_009, 010, 016 |
| 6 m ; 8 m ; 4 m | largeurs : galerie RATP, galerie SNCF, couloir vers la M4 | idem | gde_eq_007, 013, 008 |
| 80 m | salle des billets du boulevard de Strasbourg -> façade de la gare | idem | gde_eq_005 |
| (31) (37) (40) (41) (45) | niveaux ronds : quais M4, quais M5/M7, salle des billets, pas perdus, quais SNCF | bulletin 1975, schéma PDF p. 20 | gde_eq_027 à 031 |
| deux niveaux (37) et (40) | couloir de sortie surmonté du couloir d'entrée vers la M4 | idem, PDF p. 18 et plan p. 19 | gde_eq_023, 032 |
| 2 + 1 + 2 + 1 | escaliers mécaniques mis en service en 1975 (avril, juin, septembre, octobre) | bulletins 1975-1976 | gde_eq_041 à 043 |
| 5 m ; 6,50 m | galerie nord des quinze quais : largeur ; profondeur sous le sol | bulletin 1976, PDF p. 37-38 | gde_eq_044, 045 |
| 5,30 m | escalier mécanique, salle d'échange de Château-Landon -> couloir au-dessus des voies | idem, p. 38 | gde_eq_046 |
| 3 quais, 4 voies | M5/M7, quai central commun | Wikipédia FR | gde_eq_052 |
| 150 m | vestibule de la gare de 1931, parallèle à la façade | garelest (archive), page 4 | gde_eq_063 |
| 2 étages | galeries des bagages sous le quai n° 10 (1931) | Wikipédia FR Château-Landon ; garelest | gde_eq_060, 061, 066 |
| 8 m ; 50 marches | escaliers mécaniques de la rue d'Alsace ; grand escalier | Le Parisien, 2 novembre 2023 | gde_eq_077, 078 |
| 5 + 1 + 1 + 1 | escaliers mécaniques « cœur de gare » : gare - métro ; niveau -1 - gare ; sortie M4 - trains ; sortie M4 - niveau 0 | jeu SNCF | gde_eq_069 à 072 |
| 2 + 1 + 2 | rue d'Alsace - trains : escaliers mécaniques, ascenseur ; ascenseurs CDGX vers métro / RER E | jeu SNCF | gde_eq_073 à 075 |

Liaison relue par l'écart des quais : la chaîne écrite quai M4 -> couloir (6 m ou 5,65 m) recoupe l'écart M4 - M5/M7 du
Génie civil de 1906 (6,00 m, différence de deux cotes de la même figure). Elle recoupe aussi l'échelle OSM du pôle
(6,3 m entre levels -3 et -2).

## Ce qui se contredit (gardé, non tranché)

- Escaliers mécaniques M5 Pantin / M7 Villette : 4,50 m (1975) contre 4,55 m (1970, 1972). Date : 1970 (article et
  schéma de 1975) contre le 29 janvier 1972 (bulletin de 1972).
- Écart salle des billets - pas perdus : 1,60 m dans le texte, 1 m entre les étiquettes rondes du schéma.
- Escalier compact du boulevard de Strasbourg : « côté pair » (projet) contre « terre-plein » (mise en service).
- Revue électrique 1910 : la M7 passerait sous les lignes 5 et « 9 » (gde_eq_051, confiance 0,2). Toutes les autres
  sources disent M5 et M7 au même niveau.
- Longueur du tunnel vers Magenta : 45, 50, 56 m, ou 50 à 80 m à percer (faits d'autres lots, rappelés dans la fiche).

## Ce qui reste introuvable

- La hauteur de tout appareil d'aujourd'hui : le jeu SNCF n'a ni hauteur ni niveau chiffré. Les appareils de 1975 ne
  sont pas rapprochés de façon sûre de ceux du jeu SNCF (rapprochements notés « supposé »).
- Les longueurs des galeries RATP et SNCF au-dessus des lignes 5 et 7, du couloir vers la M4, de la galerie nord.
- Les nombres de marches des escaliers fixes d'aujourd'hui (OSM donne seulement des step_count de 3 à 26).
- Les ascenseurs du métro : aucun (station non accessible selon Wikipédia). Aucun texte sur les ascenseurs de la gare,
  hors jeu SNCF.
- La phase 2 des travaux (approuvée en mai 1973, bulletin 197305 p. 8) : rien de chiffré.

## Choix d'ambiguïté

- Les étiquettes « (Niveaux) » du schéma de 1975 sont prises comme des cotes rondes au repère non écrit (preuve
  `legend`). Elles ne sont jamais converties ; seules leurs différences servent. L'étiquette « (31) » est rattachée aux
  quais M4 par sa place sur le schéma (lecture de l'image, dite dans la note).
- Le total « 6 escaliers mécaniques en 1975 » est une somme de quatre lignes de tableau, faite par le Documentaliste.
- Les faits sur Château-Landon (gde_eq_045 à 048, 076) portent `station_id: chateau_landon`. La galerie nord de la gare
  porte `gare_de_l_est`.
- Pour le jeu SNCF, le sens de marche déduit de l'ordre « A / B » des libellés est une lecture supposée.
- Les entités sont des propositions (`gde_*`, `cl_*` ; `magenta_passage_gde` reprend le lot de la gare du Nord) : aucune
  n'existe dans ENTITES.yaml.

## Sources inaccessibles (adresse exacte)

- https://www.iledefrance-mobilites.fr/medias/portail-idfm-projets/7e4068d5-cf50-4386-975a-d673cd41cf08_DOCP-LGNE-STIF-2015.pdf (robots.txt en 403)
- https://gallica.bnf.fr/ark:/12148/bpt6k5759348q (plaquette de 1931 ; Gallica fermé aux robots)
- https://actu.fr/ile-de-france/paris_75056/a-paris-le-tunnel-pour-relier-en-quelques-minutes-a-pied-les-gares-de-l-est-et-du-nord-avance-bon-train_63585667.html (robots.txt en 403)
- https://www.garesetconnexions.sncf/fr/gares-services/paris-est/etat-equipements (fermé aux robots)
- http://www.sncf.com/ressources/cp_balcon_vert_26-01-15.pdf (non tenté)

## Fichiers

- `data/interim/documentalist/gare_de_l_est_equipements_faits.jsonl` (78 faits)
- `data/interim/new_sources/gare_de_l_est_equipements.yaml` (16 sources : 13 obtenues, 3 inaccessibles)
- `data/interim/document_campaign/a_telecharger_gare_de_l_est.jsonl` (5 documents)
- `data/interim/hubs/propositions/gare_de_l_est.yaml` (10 propositions)
- Téléchargements : `data/raw/archive_garelest_free_fr/`, `data/raw/docs/{batiweb_tunnel_gde_gdn, leparisien_escalators_alsace_2023,
  leparisien_tunnel_gde_gdn_2026, pariszigzag_tunnel_gde_gdn_50m, pariszigzag_tunnel_gde_gdn_2026, acceslibre_gare_de_l_est,
  technoscience_chateau_landon, mairie10_balcon_vert}/`, `data/raw/wikipedia/fr/` (Gare de Paris-Est ; Liaison Gare du
  Nord – Gare de l'Est), `data/raw/wikipedia/en/Gare de l'Est.html`. Chaque fichier a son `.sha256`.
