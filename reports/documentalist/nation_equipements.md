# Documentaliste : équipements du pôle Nation (lot nation_equipements, 2026-12-13)

Pôle `nation` : M1, M2, M6, M9, RER A. Préfixe des faits : `nat_eq_`.

## Ce qui a été fait

1. **Inventaire.** 42 faits du dépôt portent `station_id: nation` (bulletins RATP 1967-1977, Hervieu 1900, Wikipédia,
   campagne RER A), plus 4 faits de l'article Labrunye-Lescure (`hal_craup_3334_rer_a_p11_1`, `_p17_2`, `_p17_3`,
   `auber_c_030`). Ils ne sont pas refaits ; on les cite (hl_015 à hl_017, hl_056, hl_057, hlra_001 à hlra_012, hlra_065,
   etrer_063 à etrer_069, campagne_m1_002 à campagne_m1_112, campagne_rer_a_030 à 035).
2. **Bulletins RATP d'Histolab déjà en cache** (69 numéros) : texte extrait, recherche de « Nation ». Pages exploitées :
   déc. 1969 / janv.-févr. 1970 (ouverture du RER, caractéristiques de la station), brochure de nov. 1971, mars-avril 1968
   (quai du terminus M2), nov.-déc. 1969 (second couloir M9-M2), janv.-févr. 1973 (sortie M9), janv. et juill. 1975
   (escaliers compacts M9), 1966 et 1967 (édicule, projet). Les autres mentions sont des noms de ligne ou de direction.
3. **Article HAL Labrunye-Lescure (2020)**, déjà en cache, relu en entier : 6 faits nouveaux sur les salles et les circuits.
4. **Recherche web** : un document nouveau obtenu (Informes de la Construcción, 1972, robots.txt relu ce jour : autorisé),
   deux documents d'IDFM refusés aux automates, des notices d'archives Histolab sans fichier, une page d'architecte sans
   donnée. Génie civil (t. XLII et XLVIII, déjà en cache) et Wikipédia FR (en cache) : quelques faits de disposition.
5. **57 faits** écrits, toutes les citations vérifiées par script sur le texte du document (PyMuPDF pour les PDF, HTML
   nettoyé pour Wikipédia, OCR djvu pour le Génie civil). Script : `data/interim/documentalist/nation_equipements_construire.py`.

## Ce qui est écrit

| Grandeur | Objet | Source, page | Fait |
|---|---|---|---|
| deux salles de contrôle superposées (entrée, sortie) | salles RER | bulletin janv. 1970, p. 13 ; brochure nov. 1971, p. 14 ; HAL p. 11 | nat_eq_001, 010, 030, 031 |
| 36 x 43 m | les deux salles | bulletin janv. 1970, p. 13 ; brochure 1971, p. 14 | nat_eq_002, 003, 010 |
| « de forme carrée » | les deux salles | HAL p. 11 | nat_eq_030 |
| poste de surveillance visible de la salle d'entrée | salle d'entrée | bulletin janv. 1970, p. 15 (légende) | nat_eq_008 |
| poste de contrôle « de la salle supérieure » | salle supérieure | HAL p. 12 (légende fig. 5) | nat_eq_032 |
| salle de sortie = sortie et correspondances vers le métro | salle de sortie | 1970 p. 12 ; 1971 p. 13 (légendes) | nat_eq_009, 016 |
| 62 postes de contrôle (26 + 36) / (25 + 37) | lignes de contrôle | 1970 p. 13 ; 1971 p. 14 | nat_eq_004, 012 |
| 28 escaliers mécaniques | station RER | 1970 p. 13 ; 1971 p. 14 ; HAL p. 6 | nat_eq_006, 013, 034 |
| 2 900 m de couloirs (cumul) | accès et correspondances | 1970 p. 13 ; 1971 p. 14 | nat_eq_005, 011 |
| deux circuits séparés, escaliers mécaniques et couloirs distincts | entrée / sortie | HAL p. 11 | nat_eq_033 |
| cul-de-sac de manoeuvre 281 m / 286 m | arrière-gare RER | 1970 p. 13 ; 1971 p. 12 | nat_eq_007, 015 |
| quai M2 : 6 m à l'origine, +28 m, élargi de 2,50 à 3 m, 9 m | quai central M2 | bulletin mars 1968, p. 10-11 | nat_eq_017, 021, 022, 023 |
| 3 trémies de correspondance M1/M6/M9 au milieu du quai M2, 1,50 m, +1 m | escaliers M2 | mars 1968, p. 10-11 | nat_eq_018, 020, 024 |
| escalier de 3 m au milieu du quai M2 vers le RER | escalier M2 - RER | mars 1968, p. 11 | nat_eq_025 |
| accès au quai M2 par escaliers aux extrémités | quai M2 | mars 1968, p. 10 | nat_eq_019 |
| second couloir M9 -> M2 : 3 m, sens unique, escaliers d'extrémité | couloir de 1969 | bulletin nov. 1969, p. 11 | nat_eq_026 à 029 |
| 2 escaliers mécaniques de sortie M9 sous édicule (remplacés le 15/12/1972) | sortie M9 | bulletin janv. 1973, p. 12 | nat_eq_036 |
| débouchés RER : escaliers fixes + 1 escalier mécanique à l'air libre | accès RER | janv. 1973, p. 12 | nat_eq_037 |
| escaliers compacts M9 vers M1/M6 (1974) et M1/M2/M6 (1975) | quais M9 | bulletins janv. 1975 p. 47, juill. 1975 p. 39 | nat_eq_038, 039 |
| accès 1 à 6 (escaliers fixes, mécaniques, ascenseur RER) | accès | Wikipédia FR « Nation (métro) » | nat_eq_046 à 051 |
| M1 entre les boucles, M2 au SO de sa boucle et au niveau de M1, M6 non en courbe | stations | Wikipédia FR ; Génie civil t. XLII p. 345 | nat_eq_044, 052 à 055 |
| quai central M6 de 6 m (1906) | quai M6 | Génie civil t. XLVIII (en-tête OCR « 128 ») | nat_eq_045 |
| station de 225 m (projet 1967 ; légende 1972) | station RER | suppl. janv. 1967 p. 25 ; Informes 1972 p. 1 | nat_eq_041, 043 |
| RER sous deux lignes de métro en exploitation | station RER | suppl. janv. 1967 p. 25 | nat_eq_042 |

Déduction (dite comme telle, pas un fait) : salle d'entrée = salle supérieure, salle de sortie = salle inférieure
(nat_eq_008 + nat_eq_032 ; concorde avec campagne_rer_a_035).

## Ce qui se contredit (gardé, non tranché)

- Postes de contrôle : 26 entrée / 36 sortie (1970) contre 25 / 37 (1971). Même total 62.
- Cul-de-sac : 281 m (1970) contre 286 m (1971 ; et « sur 286m » dans le supplément de 1967).
- Longueur de la station : 225 m (projet 1967, légende espagnole 1972) contre 228 m (1970, 1971, Wikipédia : hl_016,
  campagne_rer_a_034). 225 m est aussi la norme de quai RER.
- Escaliers mécaniques : 28 (1969, 1971, 2020) contre 27 « intérieur » + 1 « air libre » (1977, hlra_065) : sans doute le
  même parc.
- Salles « carrées » (HAL) contre 36 x 43 m (RATP).
- Caméras (non relevées comme faits, sans intérêt géométrique) : 46 caméras (1970) contre 45 (1971).

## Ce qui reste introuvable

- Aucune cote, profondeur ou hauteur écrite des deux salles du RER : leur niveau reste supposé (entre le level -2 des
  quais M1/M2/M6 et le level -7 des quais RER dans OSM).
- Aucune dénivelée d'escalier mécanique à Nation, aucun nombre de marches, aucun trottoir roulant écrit (le tableau de
  1977 n'en porte aucun pour Nation, ce qu'on ne transforme pas en fait).
- Aucune longueur de couloir individuel (sauf le couloir primitif M9 : « une centaine de mètres », hl_057).
- Position en plan des salles et orientation des côtés de 36 et 43 m : non écrites.
- Revue Travaux n° 459-460 (1973) « La section Auber-Nation » et L'Œil n° 82 (1970) : cités, aucune copie en ligne.
- Dossiers d'archives RATP 6D54 et 6D56 (Histolab) : papier, non numérisés.

## Documents non obtenus

| Adresse | Raison |
|---|---|
| https://www.iledefrance-mobilites.fr/medias/portail-idfm/oLqjOGrfhkiKiXrC_CRComit%C3%A9travauxAEetPdu18052026.pdf | Cloudflare refuse les automates dès robots.txt |
| https://www.iledefrance-mobilites.fr/medias/portail-idfm/ylVObRSILSTmNsMQ_RERA_Comit%C3%A9travauxdu180526_IDFM_v2-1.pdf | même refus |
| https://ratp.histolab.fr/index.php/section-auber-nation | notice seulement, aucun fichier |

## Choix et doutes

- Pages des bulletins : numéro de page du PDF (le folio imprimé diffère, par ex. PDF 13 = p. 11 du bulletin de 1970).
- Génie civil : texte OCR (accents perdus) ; la page du t. XLVIII est lue dans un en-tête OCR incertain (« 128 »).
- « Quai 1 » de la M9 (1975) non identifié ; probablement direction Pont de Sèvres (l'autre quai ayant reçu son appareil
  en 1974).
- Wikipédia : licence CC BY-SA, faits d'accès datés de l'état actuel (pas de date écrite par fait).
- Informes de la Construcción : l'entrée du registre le disait inaccessible (robots.txt illisible) ; relu ce jour, il est
  autorisé : obtenu. À reporter au registre (ce lot ne modifie pas SOURCES.yaml).
- Entités : aucune entité Nation dans ENTITES.yaml. Proposées (`proposed_entities`) : nat_salle_entree_rer,
  nat_salle_sortie_rer, nat_poste_surveillance, nat_couloirs_rer, nat_cul_de_sac_rer, nat_quai_m1, nat_quai_m2,
  nat_quai_m6, nat_quai_m9, nat_couloir_m9_m2_bis, nat_sortie_m9, nat_acces_rer, nat_acces_1 à nat_acces_6.

## Fichiers

- data/interim/documentalist/nation_equipements_faits.jsonl (57 faits, nat_eq_001 à nat_eq_057)
- data/interim/documentalist/nation_equipements_construire.py (construction et vérification des citations)
- data/interim/new_sources/nation_equipements.yaml (5 entrées)
- data/interim/document_campaign/a_telecharger_nation.jsonl (2 documents)
- data/interim/hubs/propositions/nation.yaml (9 propositions)
- data/raw/informesdelaconstruccion_csic_3284/ (PDF, .sha256, .meta.json)
