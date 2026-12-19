# Documentaliste, lot « équipements » : pôle Place d'Italie (M5, M6, M7)

Date : 2026-12-13. Identifiant de station : `place_d_italie` (faits existants). Préfixe des faits : `pit_eq`.
Place d'Italie n'est pas un pôle de `data/interim/hubs/hubs.json` : `reports/hub_interiors.md` le range parmi les
pôles sans intérieur exporté (deux objets souterrains retenus).

## Ce qui a été fait

1. Inventaire du dépôt. 21 faits portent déjà sur le pôle : campagne_m5_021, campagne_m5_054 à 057 (Wikipédia,
   Génie civil 1906), m6_057 à 059 (Wikipédia), m6_093 à 097 (Hervieu 1908 : salle de distribution, passerelles,
   escaliers), m6_119 et m6_120 (Génie civil 1903 : quais). Il y a aussi deux cotes de rail du Génie civil 1903
   (gc42_a_017 et 018, rail 52,28 dans le nivellement de l'époque). Ils ne sont pas refaits.
2. Relecture des documents en cache. Hervieu (t. II, 1908) : les pages 68, 135 à 137 et 209-210 n'avaient pas été
   exploitées (boucle, deux stations, quai central, fosses, aération). Le Génie civil t. XLII : la fig. 16 (coupe cotée
   de la station) et la fig. 3 (plan) ; deux images de pages ont été téléchargées. Bulletins RATP d'Histolab : 1967
   (bilan 1966) et janvier 1976. Les Génie civil des lignes 5 (t. XLVIII) et 7 ne disent rien de plus sur les
   équipements de Place d'Italie.
3. Recherche web. Trois documents récents sur la mécanisation des accès (2021-2024) donnent des niveaux NGF et des
   dénivelées écrites : deux présentations RATP au comité des transports de Paris et la fiche de projet du bureau
   d'études aux Tekla BIM Awards.
4. Vérification des citations. Un script compare chaque citation au texte du document (PDF, OCR, HTML). 28 citations
   sur 36 sont retrouvées. Les 8 autres sont lues sur une image, faute de couche texte : les légendes du comité et
   les figures du Génie civil. Elles sont marquées `citation_verifiee: false`.
5. Relecture d'images. Hervieu p. 78 et 80 : l'image confirme « 5 mètres » (OCR « 3 ») pour l'escalier d'accès et
   pour la seconde passerelle, et une hauteur de salle de 2,35 m. Les faits m6_094 et m6_097 le notaient déjà.

## Ce qui est écrit

| grandeur | objet | source et page | fait |
|---|---|---|---|
| +56,77 m NGF | salle des billets SA 220 (« salle des billets L5 »), accès Blanqui | Tekla, paragraphe Blanqui | pit_eq_001 |
| +47,85 m NGF | couloir CR 218 (couloir de correspondance L7/L6, rapprochement) | Tekla | pit_eq_002 |
| +60,20 m NGF | voirie au débouché de l'accès Blanqui | Tekla | pit_eq_003 |
| 2 escaliers mécaniques montants | CR 218 -> SA 220 -> voirie (accès Blanqui) | Tekla ; comité 2023 p. 3 | pit_eq_004, 013, 015 |
| 1 escalier mécanique existant | CR 218 -> SA 220 | Tekla | pit_eq_005 |
| 9 m | dénivelée couloir de correspondance -> salle des billets L5 | comité 2023 p. 2, légende | pit_eq_014 |
| 4 m | dénivelée salle des billets L5 -> voirie (nouveau débouché) | comité 2023 p. 2, légende | pit_eq_016 |
| 2 escaliers mécaniques descendants | quai M6 direction Étoile, et quai M6 direction Nation -> couloir de correspondance | comité 2023 p. 3 ; Tekla | pit_eq_006, 007, 009, 011 |
| 5 m et 5 m | dénivelées de ces deux escaliers | comité 2023 p. 2, légendes | pit_eq_010, 012 |
| 2 puits sans émergence | approvisionnement des escaliers Auriol | Tekla | pit_eq_008 |
| début 2024 (prévu) | mise en service des quatre escaliers (fin 2023 selon le comité 2021) | comité 2023 p. 4 | pit_eq_018 |
| 25 novembre 1975 | escalier mécanique compact salle des billets -> extérieur, boulevard de la Gare (actuel Vincent-Auriol) | bulletin RATP 1976-01, PDF p. 31 | pit_eq_019 |
| 1975 | rénovation totale de la station M6 | bulletin RATP 1976-01, PDF p. 9 | pit_eq_020 |
| 1966 | remaniements importants d'accès et de couloirs de correspondance | bulletin RATP 1967-10, PDF p. 8 | pit_eq_021 |
| (relation) | station S à quais latéraux (M6) à l'entrée du boulevard de la Gare ; station S' à quai central (M5) au sommet de la boucle, entre rue Bobillot et avenue de Choisy | Hervieu p. 135 | pit_eq_022, 023 |
| (relation) | raccordement de service entre les deux branches de la boucle | Hervieu p. 135 | pit_eq_024 |
| 17 m et 78,60 m | couloirs de visite (fosses) des branches Est et Ouest de la boucle | Hervieu p. 136 | pit_eq_025, 026 |
| (relation) | fosses de part et d'autre du quai M5 ; resserres et ateliers sous le quai | Hervieu p. 136 | pit_eq_027 |
| 6,03 m | plate-forme du quai central M5 | Hervieu p. 137 | pit_eq_028 |
| (relation) | station M5 construite avec un souterrain accolé (piédroit commun) | Hervieu p. 209-210 ; Génie civil fig. 16 | pit_eq_029, 032 |
| (relation) | cheminée d'aération de la station M5, terre-plein entre rue Bobillot et avenue d'Italie | Hervieu p. 68 | pit_eq_030 |
| 12,50 m | largeur intérieure de la voûte de la station M5 (projet 1903) | Génie civil t. XLII p. 365, fig. 16, cote | pit_eq_031 |
| (observation) | implantation des deux stations de 1903 ; implantation actuelle des quais M5, M6, M7 | Génie civil fig. 3 ; comité 2023 p. 2 | pit_eq_033, 017 |
| accès 1, 2, 4 | Blanqui (escalier mécanique de sortie depuis 2023), Italie 2, Mairie du 13e | Wikipédia FR, Accès | pit_eq_034 à 036 |

Différences calculées (non écrites, données comme déduites) : salle SA 220 - couloir CR 218 = 8,92 m ; voirie - salle =
3,43 m ; voirie - couloir = 12,35 m. Quais M6 environ 5 m au-dessus du couloir, donc vers 52,85 NGF (déduction).
Aucune de ces valeurs n'est mêlée aux cotes de 1903, qui sont dans un autre nivellement.

## Ce qui se contredit (gardé, non tranché)

- Dénivelée couloir -> salle : 9 m (légende arrondie) contre 8,92 m (altitudes Tekla). Dénivelée salle -> voirie : 4 m
  contre 3,43 m. Ce sont des accords à l'arrondi près.
- Sens de l'escalier de 9 m : la légende parle d'un flux « entrant vers L6 et L7 », le texte dit « à la montée ».
- Mise en service de l'escalier haut de l'accès 1 : « depuis 2023 » (Wikipédia) contre « début 2024 » prévu (comité
  2023) et « fin 2023 » (comité 2021). OpenStreetMap a un « escalateur de sortie » à cet accès (way 1327071343).
- Largeur du quai central M5 : 6,03 m (Hervieu 1908) contre 6 m (Génie civil 1903, texte et fig. 16).
- OCR contre image chez Hervieu (3 m ou 5 m) : l'image dit 5 m. C'est déjà noté dans m6_094 et m6_097.

## Choix d'ambiguïté

- CR 218 (Tekla) est identifié au « couloir de correspondance L7/L6 » (comité). Les deux documents donnent les mêmes
  extrémités. Le rapprochement est noté comme supposé.
- Le cadre « 9 m » est rattaché à l'escalier inférieur de l'accès Blanqui, par sa position et par l'accord avec Tekla.
- Altitudes de Tekla : état « existant » (ce sont des niveaux d'espaces existants), avec un sigma de résolution. Les
  escaliers neufs sont « projete ».
- La salle des billets L5 n'est pas confondue avec la salle de distribution de 1906 : l'emplacement écrit en 1906 (côté
  avenue de Choisy) ne colle pas sûrement avec l'accès Blanqui.
- Aucune entité de `ENTITIES.yaml` ne couvre ce pôle : `entities` est vide et les noms sont dans `proposed_entities`.
  Noms proposés : pit_salle_billets_sa220, pit_couloir_correspondance_cr218, pit_em_blanqui_bas, pit_em_blanqui_haut,
  pit_em_blanqui_existant, pit_em_auriol_etoile, pit_em_auriol_nation, pit_puits_auriol, pit_quai_m5, pit_quais_m6,
  pit_quai_m6_etoile, pit_quai_m6_nation, pit_quais_m7, pit_boucle_m5, pit_couloirs_visite_boucle, pit_acces_1_blanqui,
  pit_acces_2_italie2, pit_acces_3_auriol, pit_acces_4_mairie.

## Ce qui reste introuvable

- La profondeur et le niveau des quais M7 (station de 1930), ainsi que les escaliers entre les quais M7 et le couloir
  de correspondance. OpenStreetMap met ces quais à layer -3 : c'est une indication, pas une valeur.
- La longueur et la largeur du couloir de correspondance. Aucun temps de parcours, aucun nombre de marches.
- Aucun ascenseur (Wikipédia : station non accessible). La seule mention de passerelle est celle de 1906 ; on ne sait
  pas si elle existe encore.
- La mise en service effective des quatre escaliers de 2024.
- Aucun accès direct au centre commercial Italie Deux n'est écrit : l'accès 2 débouche face au centre, sur le parvis.

## Documents non obtenus (aussi dans data/interim/document_campaign/a_telecharger_place_d_italie.jsonl)

- https://www.ratp.fr/decouvrir/patrimoine/histoire-station-place-d-italie : réponse 403 au client du projet. L'adresse
  est supposée, sur le modèle des pages Place Monge et Maison Blanche.
- https://www.bonjour-ratp.fr/stations-metro/place-d-italie/ : robots.txt en 403, hôte considéré fermé.
- Gallica (bulletins municipaux et Génie civil de 1930) : robots.txt en 403, hôte fermé ; pas de recherche faite.

## Sources téléchargées ce jour (data/raw, SHA-256 dans les fichiers .sha256)

- tekla_bim_awards_place_d_italie (page_fr.html, page_en.html) : fiche Tekla, licence inconnue.
- paris_pit_mecanisation_comite_2023 et paris_pit_mecanisation_comite_2021 (dossier paris_pit_doc_2022_01) :
  présentations RATP au comité des transports.
- paris_pit_ratp_etancheite_2023 : lettre travaux d'étanchéité (aucun chiffre).
- paris_pit_amenagement_place_2019 (dossier paris_pit_doc_2022_06), paris_doc_2022_11_2f0a75fc,
  paris_doc_2019_07_8bd0320b : sans apport, déclarés pour la traçabilité.
- archiveorg_geniecivil4219unse : vue430.jpg et vue441.jpg ajoutées.

Tous les téléchargements sont passés par `pipeline.adapters.download` : robots.txt lu, identifiant générique.
Aucun site qui refuse les robots n'a été lu, aucun formulaire, aucun compte, aucune prise de contact.

## Fichiers

- data/interim/documentalist/place_d_italie_equipements_faits.jsonl (36 faits, pit_eq_001 à 036)
- data/interim/new_sources/place_d_italie_equipements.yaml (8 entrées)
- data/interim/document_campaign/a_telecharger_place_d_italie.jsonl (2 documents)
- data/interim/hubs/propositions/place_d_italie.yaml (8 propositions)
- reports/documentalist/place_d_italie_equipements.md (ce rapport)
