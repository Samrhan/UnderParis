# Documentaliste : pôle Denfert-Rochereau (M4, M6, RER B), équipements et salles

Date : 2026-12-14. Lot `denfert_rochereau_equipements`, préfixe `den_eq`. Modèle Opus 5.5. Aucun commit, aucune demande,
aucun contact. Rien n'a été modifié dans `data/canonical/`, dans le code ni dans les tables de `data/interim/hubs/`.

## 1. Ce que le dépôt savait déjà (non refait)

- `m6_089` à `m6_092` (Hervieu 1908, p. 77-78) : salle des billets de 1906, 12,50 x 9,30 m, hauteur 2,20 m ; galerie de
  5 m, passerelle de 3,50 m sur la ligne 4, escalier de 3 m, passerelle de 4,50 m ; volées de l'escalier entre les
  passerelles (somme 7,20 m, déduite) ; couloir de 3 m d'intercommunication M4 - M6.
- `gc06_m4_047`, `_048`, `_058`, `_074` (Génie civil 1906, profil projeté de la ligne 4) : rail M4 55,60, terrain 62,89,
  rail 2 Sud croisé 48,50 (repère non écrit) ; la ligne 4 passe par-dessus la ligne 2 Sud.
- `campagne_m4_077` : la M4 passe au-dessus de la M6 avant Denfert.
- `rer_b_c_023` à `rer_b_c_025` : escalier de correspondance quai 1 - quai 3 ; quai 3 desservi par un seul escalier ;
  sortie rue Jean-Claude-Arnould.

## 2. Ce qui a été fait

- Texte de tous les bulletins RATP d'Histolab en cache (78 PDF, dont 5 numéros d'« Études-Projets », PER003) extrait et
  fouillé pour « Denfert ». 31 numéros PER001 de plus téléchargés (1963, 1964, 1966, 1978, 1979, 1980/01 et 1980/04 ;
  robots.txt d'Histolab sans règle active, délai de 5 à 6 s, identifiant du projet). Deux d'entre eux portent des faits
  (1963/03, 1964/11).
- Textes du Génie civil, d'Hervieu (1908), de Biette (1906), des Mémoires des ingénieurs civils (1905), de la RGCF 1938 et
  de tous les PDF de `data/raw/docs/` fouillés.
- Wikipédia FR, DE et EN (pages déjà en cache) relues.
- Recherche web : peu de résultats utiles (pages d'état des équipements RATP derrière un défi anti-robot ; bonjour-ratp et
  Gallica fermés aux robots ; site du RER B disparu sans adresse d'article).
- 38 faits, citations vérifiées par script sur le texte (0 échec, 12 mots au plus).

## 3. Ce qui est écrit

| grandeur | objet | source et page | fait |
|---|---|---|---|
| largeur 10 m (avant : 5 m) | quai RER B direction banlieue, partie centrale | Bulletin RATP 1969/03, PDF p. 17 | den_eq_001 |
| longueur 102 m | partie élargie du même quai | idem | den_eq_002 |
| piliers à 5 m du bord | quai banlieue, tablier sous chaussée | idem | den_eq_003 |
| gare non couverte au centre | gare RER B | idem, PDF p. 16 | den_eq_004 |
| 4 couloirs (1 vers, 3 depuis le métro) | quai banlieue | idem, PDF p. 17 | den_eq_005 |
| 5 escaliers (1 depuis, 4 vers le métro) | quai direction Luxembourg | idem | den_eq_006 |
| 2 niveaux depuis 1956, un par sens | salle de contrôle de correspondance | idem | den_eq_007 |
| 12 postes de contrôle (1968) | couloirs de la salle vers Sceaux | idem | den_eq_008 |
| salle inférieure, 13 tourniquets | sortie Sceaux vers métro | Bulletin 1975/09, PDF p. 37 | den_eq_009 |
| salle supérieure, 19 tourniquets | métro vers Sceaux | idem | den_eq_010 |
| tourniquets dans le bâtiment | bâtiment de la gare | idem | den_eq_011 |
| débouché de 5 m (avril 1963) | nouveau couloir vers la tête du quai banlieue | Bulletin 1963/03, PDF p. 7 | den_eq_012 |
| 10 m sur une centaine de mètres (projet) | quai banlieue | idem | den_eq_013 |
| 3 couloirs | quai banlieue (bilan 1963) | Bulletin 1964/11, PDF p. 7 | den_eq_014 |
| 3/4 des quais en souterrain | gare RER B | Brochure 1971, PDF p. 39 | den_eq_015 |
| salle de recette dans un bâtiment | gare RER B | idem | den_eq_016 |
| tranchée ouverte et tranchée couverte | gare RER B | Bulletin 1976/04, PDF p. 31 | den_eq_017 |
| partie souterraine à prolonger (projet) | gare RER B | idem | den_eq_018 |
| quais de 225 m (projet 1976) | quais RER B | Bulletin 1976/06, PDF p. 35 | den_eq_019 |
| couloirs gare - lignes 4 et 5 (avant 1938) | correspondance RER B - métro | RGCF 1938, PDF p. 5-6 | den_eq_020 |
| escalier mécanique compact (1975) | sortie du quai M6 direction Étoile | Bulletin 1975/01, PDF p. 47 | den_eq_021 |
| escalier mécanique d'avant 1914, arrêté en 1962 | emplacement non écrit | Bulletin 1977/09, PDF p. 47 | den_eq_022 |
| galerie de 3 m de plain-pied | vers quai M6 direction Nation | Hervieu 1908, p. 77 | den_eq_023 |
| entrée au-dessus de la sortie | escalier entre passerelles | Hervieu, p. 78 | den_eq_024 |
| M6 sous M4 puis sous la gare de Sceaux | croisements | Hervieu, p. 9 | den_eq_025 |
| 43,50 m (courbe de 250 m) | croisement M6 sous la gare | Hervieu, p. 202 | den_eq_026 |
| tranchée couverte, tablier près du sol | gare de Sceaux (1906) | Hervieu, p. 202 | den_eq_027 |
| égout d'entrevoie au niveau de l'extrados M6 | gare / tunnel M6 | Hervieu, p. 203 | den_eq_028 |
| égout entre voûte M6 et radier de la gare | idem | Biette 1906, p. 54 | den_eq_029 |
| M4 par-dessus M6 | croisement | Ingénieurs civils 1905, p. 910 | den_eq_030 |
| sol - quai > 12 m (borne) | station 2 Sud (M6) | Génie civil t. XLVIII (page non relevée) | den_eq_031 |
| plancher salle des recettes - quai > 8 m (borne) | station 2 Sud (M6) | idem | den_eq_032 |
| quais M6 en partie sous la M4 | quais | Wikipédia FR | den_eq_033 |
| quais M4 de 90 m | quais M4 | Wikipédia FR | den_eq_034 |
| 5 accès, 7 bouches | accès | Wikipédia FR | den_eq_035 |
| M6 plus profonde que M4, passe sous le RER B | quais | Wikipédia DE | den_eq_036 |
| quais M6 de 75 m | quais M6 | Wikipédia DE | den_eq_037 |
| rue, mezzanine, quais M4, quais M6 | ordre des niveaux | Wikipédia EN | den_eq_038 |

Ordre vertical, écrit par plusieurs sources : rue et bâtiment de la gare ; gare RER B en tranchée (tablier près du sol) ;
station M4 ; station M6, la plus basse, sous la M4 et juste sous le radier de la gare RER B. Aucune cote NGF n'est écrite.
Aucune dénivelée d'escalier mécanique n'est écrite.

## 4. Ce qui se contredit (gardé, non tranché)

- Couloirs du quai banlieue : trois (bilan 1963, den_eq_014) contre quatre (1 + 3, bulletin 1969, den_eq_005).
- Passage métro - gare de Sceaux : construit avant 1938 selon la RGCF (den_eq_020) ; « depuis 1906 » selon Wikipédia DE
  (non repris en fait).
- Bouches : 7 dans le texte de Wikipédia FR, 3 dans son infobox (den_eq_035).

## 5. Ce qui reste introuvable

- Longueurs des couloirs de correspondance (M4 - M6 et métro - RER B) ; temps de parcours.
- Dénivelée de tout escalier mécanique ; nombre de marches ; ascenseurs (OSM en montre deux côté RER B, sans texte).
- Dimensions et niveau des deux salles de correspondance ; position de la mezzanine M4 - M6.
- Toute cote sur une coupe (aucune coupe du pôle trouvée ; les « Études-Projets » en cache ne parlent de Denfert que pour
  le PCC de la ligne B).
- État actuel des passerelles de 1906.

## 6. Documents non obtenus

Liste complète : `data/interim/document_campaign/a_telecharger_denfert_rochereau.jsonl`.
- https://www.ratp.fr/services/etat-equipement/rer/b (et /metro/4, /metro/6) : défi anti-robot Cloudflare.
- https://inventaire.iledefrance.fr/illustration/pdf/e5c30fc4-7859-4311-b6ea-5ffd6204270f/ivr1120157500222nuc4a.pdf :
  page anti-robot reçue au lieu du PDF ; fichier retiré de `data/raw/`.
- https://www.bulletin-officiel.developpement-durable.gouv.fr/documents/Bulletinofficiel-0027064/met_20130015_0100_0013.pdf :
  robots.txt injoignable (quai 3, 2013).
- https://www.bonjour-ratp.fr/stations-metro/denfert-rochereau/ et /gares/denfert-rochereau/ : robots.txt en 403.
- https://res.cloudinary.com/ratp-smart-systems/image/upload/v1692617322/bonjour-web/Site-RER-B-LivretParStationDb.pdf : 401.
- Schéma directeur du RER B Sud (STIF, avril 2013, p. 107) : aucune copie en ligne trouvée.
- Article du site du RER B sur le quai 3 (17/12/2014) : site disparu, adresse exacte non trouvée.

## 7. Choix et doutes

- Page : page du PDF pour les bulletins (page imprimée entre parenthèses) ; page imprimée pour les livres d'archive.org.
- den_eq_022 (escalier mécanique arrêté en 1962) : le schéma n'a pas d'état « supprimé » ; état laissé « existant » et
  suppression dite dans la note.
- den_eq_031 et den_eq_032 : bornes inférieures d'une prescription de 1906, pas des profondeurs ; citations prises telles
  quelles dans l'OCR (fautes comprises). Page du Génie civil non relevée.
- den_eq_030 : « par-de9sus » est une faute d'OCR citée telle quelle.
- Deux PDF de la Ville de Paris (concertation 2021-2022, réunion 2015) téléchargés : surface seulement, aucun fait.
- Entités : aucune n'existe dans `ENTITIES.yaml` pour ce pôle. Proposées (`proposed_entities`) : den_quai_m4,
  den_quai_m6_dir_etoile, den_quai_m6_dir_nation, den_quai_rerb_banlieue, den_quai_rerb_paris, den_gare_rerb,
  den_batiment_rerb, den_salle_billets_m6, den_salle_corresp_sup, den_salle_corresp_inf, den_passerelle_m4,
  den_passerelle_m6, den_couloir_rerb_metro, den_mezzanine_m4_m6.

## 8. Fichiers

- `data/interim/documentalist/denfert_rochereau_equipements_faits.jsonl` (38 faits)
- `data/interim/new_sources/denfert_rochereau_equipements.yaml` (43 sources : 31 bulletins Histolab, 2 PDF Ville de
  Paris, 3 pages Wikipédia, 7 inaccessibles ou introuvables)
- `data/interim/document_campaign/a_telecharger_denfert_rochereau.jsonl` (8 documents)
- `data/interim/hubs/propositions/denfert_rochereau.yaml` (9 propositions)
- `data/raw/histolab_ratp_per001_*` (31 nouveaux dossiers), `data/raw/paris_cdn_2022_06_f1062d26/`,
  `data/raw/paris_mairie14_reunion_2015_02_12/`
