# Documentaliste : équipements du pôle Gare du Nord - Magenta - La Chapelle (lot `gare_du_nord_equipements`)

Date de consultation : 2026-12-13. Pôle `gare_du_nord` (stations `gare_du_nord`, `paris_gare_du_nord`, `magenta`,
`la_chapelle` ; M2, M4, M5, RER B, D, E). Préfixe des faits : `gdn_eq`.

## Ce qui a été fait
- Inventaire : 152 faits déjà présents mentionnent le pôle (dont une cinquantaine portent vraiment sur ses espaces :
  `hl_096` à `hl_098`, `m2_053` à `m2_118`, `rer_b_c_029` et `_030`, `andd_gdn_001` à `_012`, `apport_divers_001` à `_028`,
  `apport_gares_poles_bip_*`, `eole_coupes_046` à `_054`, `rer_de_032` à `_038`, `gc06_m4_*`, `campagne_m4_051` à `_067`,
  `web_structurae_magenta_web_1` à `_4`). Aucun n'est refait.
- Recherche web, puis lecture de 14 documents. 75 faits nouveaux (`gdn_eq_001` à `gdn_eq_075`). Chaque citation est
  vérifiée par script contre la couche texte (12 mots au plus) ; 10 citations ne se retrouvent qu'après jonction d'une
  césure de l'OCR, ce que dit leur note.
- 11 fichiers obtenus dans `data/raw/` avec leur SHA-256 (8 PDF, 3 pages HTML). Les pages Wikipédia, déjà en cache, sont relues.

## Ce qui est écrit (principaux faits)
| Grandeur | Objet | Source, page | Fait |
|---|---|---|---|
| 74 m et 80 m | deux batteries de deux trottoirs mécaniques, paroi est de la mezzanine (projet) | bulletin RATP 1976, PDF p. 24 | gdn_eq_005, 006 |
| 12 EM + 7 EF par quai | mezzanine - quais RER B/D (projet) | bulletin RATP 1976, p. 24 | gdn_eq_007, 008 |
| 10 EM + 9 EF | mezzanine - quais de surface banlieue (projet) | bulletin RATP 1976, p. 24 | gdn_eq_009, 010 |
| 320 m x ~50 m, 4,10 m sous dalle | mezzanine | bulletin RATP 1976, p. 22 et 24 | gdn_eq_001 à 004 |
| cotes 49,10 / 45,46 / 51,50 / 51,51 | salle des billets, salle des échanges, dalle, quais de surface | bulletin RATP 1976, p. 22-25 | gdn_eq_011 à 014 |
| 17 m (ouest) et 14 m (est) | largeur des quais RER, attribuée à chaque quai | bulletin RATP 1976, p. 22 | gdn_eq_018, 019 |
| 77 m | couloir de l'accès ouest vers la rue de Maubeuge | bulletin RATP 1976, p. 25 | gdn_eq_020 |
| 70 m x 24 m | deux salles superposées des accès sud (M4, M5) | bulletins RATP 1981 p. 21 et 1982 p. 12 | gdn_eq_022, 023, 032 |
| 120 m, 6,25 m d'ouverture | partie souterraine du couloir vers La Chapelle | bulletin RATP 1981, p. 22 | gdn_eq_025, 026 |
| EM + 1 escalier fixe | débouché du couloir dans la salle des billets de La Chapelle | bulletin RATP 1981, p. 22 | gdn_eq_027 |
| 170 m, ouvert en 1981 | tunnel salle d'échanges - La Chapelle | bulletin RATP 1982, p. 12 | gdn_eq_033 |
| 13 m de profondeur ; 4 niveaux | gare souterraine RER ; empilement | bulletin RATP 1982, p. 11 | gdn_eq_029, 030 |
| 2 EM | La Chapelle, salle des billets - quais (1981) | bulletin RATP 1982 (juil.), p. 83 | gdn_eq_034 |
| niveaux -1/-2 (métro), -3 (RER), +1 | nomenclature des niveaux en 2019 | avis MRAe 2019, p. 9 | gdn_eq_041 à 043 |
| salle d'échanges RER au niveau -2 ; S01, S02, S03 | niveaux nommés | rapport d'enquête 2020, p. 81 et 217 | gdn_eq_044, 045 |
| 3 ascenseurs | passage couvert -> salle d'échange RER et Magenta | rapport d'enquête 2020, p. 46 | gdn_eq_046 |
| 4 m | escalier fixe N0 - S01 | rapport d'enquête 2020, p. 52 | gdn_eq_048 |
| 7, 9, 2, 3, 1 EM (22 au total) | EM existants par paire de niveaux N01, N00, S01, S02 | avis FNAUT 2019, p. 4-5 | gdn_eq_054 à 062 |
| 8 portes de contrôle | couloir de la ligne 2 (2019) | annexe 07 du rapport, p. 6 | gdn_eq_066 |
| 50 m | largeur de la gare Magenta (Structurae : 55 m) | Construction moderne 2000, PDF p. 4 | gdn_eq_040 |
| 9 niveaux de sous-sol | « bâtiment » de Magenta (sans référence) | Wikipédia FR | gdn_eq_039 |
| 56 m x 5,5 m, niveau -2 | tunnel Magenta - gare de l'Est (projet, mars 2027) | Ville de Paris 2026 | gdn_eq_071 à 073 |

Différences de cotes utilisables (même texte de 1976, repère non écrit) : quais -> mezzanine 5,00 m ; mezzanine -> salle
des billets 3,64 m ; salle des billets -> quais de surface 2,41 m ; mezzanine -> quais de surface 6,05 m. Elles sont données
dans la fiche de propositions, pas comme faits.

## Ce qui se contredit (gardé, non tranché)
- Couloir de La Chapelle : 170 m (1976, 1982) contre 140 m (2020, `m2_109`) ; 120 m pour la seule partie souterraine.
  Largeur : 3,50 m de passage (1976), 6,25 m d'ouverture (1981), 6 m (2020). Date d'ouverture : 1981 (bulletin 1982)
  contre « depuis 1993 » (`m2_055`) et « depuis les années 1990 » (Wikipédia).
- Accès nord des quais RER : absents selon la FNAUT (`gdn_eq_063`), existants mais sous-utilisés selon le maître d'ouvrage (`gdn_eq_065`).
- N00 - S02 : 10 EM et 9 EF (projet 1976) contre 9 EM et 12 EF (décompte 2019). Desserte de N01 : 4 EM, 4 EF, 4 ascenseurs
  (affirmation non confirmée, `gdn_eq_064`) contre 1 EM N00 - N01 au tableau.
- Le rapport d'enquête recopie mal la ligne S01 des escaliers fixes du tableau FNAUT (2 et 5 au lieu de 3 et 1 ; le total
  22 ne tombe juste qu'avec l'original). La contribution d'origine est retenue.
- Commerces de la mezzanine : 3 000 m² (2020), 3 500 m² (Wikipédia), 4 000 m² (`andd_gdn_007`).
- Magenta : largeur 50 m (Construction moderne) contre 55 m (Structurae).
- Tunnel Magenta - gare de l'Est : 45, 50, 56 m (et 65 m « à percer ») ; largeur 5,7 / 4,98 / 5,5 m.

## Ce qui reste introuvable
- Magenta - gare du Nord : longueur du couloir, nombre et dénivelée des escaliers mécaniques. Aucun texte trouvé.
  Seuls : correspondance directe hall Demarquay - mezzanine (`apport_divers_022`), 3 ascenseurs communs (`gdn_eq_046`).
- Aucune dénivelée d'escalier mécanique écrite sur ce pôle. Les seules dénivelées sont des différences de cotes de 1976
  et les 7 m / 3,5 m de La Chapelle (`m2_112`, `m2_113`).
- Existence actuelle des trottoirs mécaniques de la mezzanine (74 et 80 m) : non vérifiée ; OpenStreetMap n'en dessine aucun.
- Longueurs des couloirs vers les lignes 4 et 5.

## Documents non obtenus (adresses exactes dans `data/interim/document_campaign/a_telecharger_gare_du_nord.jsonl`)
- PDF de l'article de Travaux n° 744 (1998) sur Magenta, copie web.archive.org :
  http://web.archive.org/web/20200412071955/http://www.revue-travaux.fr/telechargement/eole--les-betons-architecturaux-de-la-gare-magenta/eole--les-betons-architecturaux-de-la-gare-magenta-608/
  Refusé par le contrôle des permissions de l'agent, pas par le site ; non retenté.
- IDFM, fiche projet 2018 « Pôle Gare du Nord - Gare de l'Est » :
  https://www.iledefrance-mobilites.fr/medias/portail-idfm/f8b37e18-319d-47e6-ab43-3e7170466a3d_FP-2018_Pole-GDN-GDE_MEL.pdf
  et la note « correspondance en moins de 6 minutes » :
  https://www.iledefrance-mobilites.fr/medias/portail-idfm/6478990d-ae12-4a2a-9caf-63067dc9c76f_%C3%8Ele-de-France-Mobilit%C3%A9s-gare-de-LEst-gare-du-Nord-une-correspondance-en-moins-de-6-minutes-et-100-accessible.pdf
  (domaine fermé aux automates).
- SNCF Gares & Connexions : https://www.garesetconnexions.sncf/fr/gares-services/magenta/etat-equipements et
  https://www.garesetconnexions.sncf/sites/default/files/2026-02/2026_ARP_W_PN_CAR_PRO_PQ_IND-FINAL.pdf (test anti-robot, 403).
- Étude d'impact du projet Gare du Nord 2024 (2019, et pièce B2 actualisée de 2021) : la page de la préfecture
  https://www.prefectures-regions.gouv.fr/ile-de-france/Documents-publications/Consultations/Enquetes-publiques/Transformation-de-la-Gare-du-Nord
  est bloquée aux automates ; l'adresse du PDF B2 n'a pas été trouvée. C'est la meilleure piste restante (diagnostic des
  escaliers par comptage, partie 1 p. 76-89).
- AFTES 1977 (projet de la gare souterraine) et Travaux 1995-1997 (Magenta) : références seulement, pas de copie en ligne.

## Doutes et choix
- Les cotes de 1976 (dalle, salles, quais de surface) sont classées « existant », comme `hl_096` et `hl_097` pour les quais
  et la mezzanine du même texte ; les équipements de 1976 (trottoirs, nombres d'escaliers) restent « projeté ».
- « 12 escaliers mécaniques et 7 escaliers fixes » est lu PAR quai (« chacun des quais »).
- Les tableaux FNAUT n'ont pas de phrase : la citation est l'en-tête du tableau, la cellule est dite dans la note.
- Le projet Gare du Nord 2024 a été abandonné en septembre 2021 (Wikipédia) : seuls les faits sur l'état existant décrit
  par son dossier sont « existant » ; ses équipements projetés sont « projeté », à ne pas tracer.
- Écart : les deux notices Histolab de 1981-1982 (pages HTML) ont été lues une fois avec un agent de forme « Mozilla/5.0
  (compatible; generic-reader) ». Les PDF ont été pris avec l'agent générique du projet. Rien d'autre n'a été obtenu par cette voie.
- Le fait Magenta « neuf niveaux de sous-sol » vient de Wikipédia sans référence ; « bâtiment » n'est pas défini.

## Fichiers
- `data/interim/documentalist/gare_du_nord_equipements_faits.jsonl` (75 faits)
- `data/interim/new_sources/gare_du_nord_equipements.yaml` (13 entrées : 11 obtenues, 2 inaccessibles)
- `data/interim/document_campaign/a_telecharger_gare_du_nord.jsonl` (7 documents)
- `data/interim/hubs/propositions/gare_du_nord.yaml` (11 propositions)
- `data/raw/` : `histolab_ratp_per001_198107`, `histolab_ratp_per001_198201`, `mrae_avis_gdn_2019`, `mrae_avis_gdn_2021`,
  `pref_ce_rapport_gdn_2020`, `pref_gdn_fnaut_contribution_3084`, `pref_gdn_annexe07_fnaut`, `arep_lhyp_fref_paris_nord_2022`,
  `web_paris_tunnel_pieton_gde_gdn_2027`, `web_france3_tunnel_gde_gdn_2025`, `wayback_revue_travaux_eole_betons_magenta`
