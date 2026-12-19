# Lecteur de documents : lot apport_avp_l15s_livret2

Document : `data/raw/apport_utilisateur/160412_AVP_MOA_L15S_CH_4_1_2_a_4_1_9_Livret_2.pdf` (source_id
`apport_160412_avp_moa_l15s_ch_4_1_2_a_4_1_9_livret_2`, présent dans le journal des apports ; SHA-256 recalculé
`0d32c72e…2b46b5`, identique au journal). Société du Grand Paris, ligne 15 Sud, avant-projet du maître d'ouvrage,
livret 2 sur 5, chapitres 4.1.2 à 4.1.9, 151 pages, mention « Confidentialité C1 » et « propriété de la Société du
Grand Paris » : faits cités seulement, aucun plan recopié, rien publié, `republiable: non` sur chaque fait.
Aucun téléchargement, aucune requête réseau. Aucun texte du document ne s'adresse à l'agent.

## Ce qui a été fait

- Couche texte des 151 pages extraite (PyMuPDF) ; toutes les pages ont du texte. Table des matières réelle établie.
- Pages utiles rendues à 200 dpi, puis zooms à 400-600 dpi sur les figures cotées (dossier hors Git
  `data/interim/document-reader/apport_avp_l15s_livret2/pages/`).
- Sorties : `data/interim/document-reader/apport_avp_l15s_livret2.jsonl` (70 faits) et
  `data/interim/document-reader/apport_avp_l15s_livret2_entites.yaml` (8 entités, toutes reprises du livret 1 : aucun
  nouveau nom). Scripts : `extraire_texte.py`, `show.py`, `render.py`, `zoom.py`, `facts.py` dans le dossier du lot.
- Contrôles réels : chaque ligne est du JSON valide ; chaque citation fait 12 mots au plus ; les 64 citations
  `text` sont retrouvées mot pour mot (espaces normalisés) dans la couche texte de leur page, par script ; les 6
  citations `elevation_on_plan` sont des étiquettes relues sur l'image zoomée ; aucun chemin absolu dans les fichiers écrits.

## Table des matières réelle

| Chapitre | Gare | Pages | Correspondance avec une station du modèle | Traitement |
|---|---|---|---|---|
| 4.1.2 | Noisy-Champs | 3-22 | RER A, mais **noisy_champs absente du modèle** (vérifié dans `stations_modele.txt` et `features.parquet`) | une ligne, sans faits |
| 4.1.3 | Bry-Villiers-Champigny | 23-39 | RER E / Transilien P : gare SNCF à créer en 2016 ; `villiers_champigny_bry` n'a dans le modèle que 2 accès OSM, sans ligne | une ligne, sans faits |
| 4.1.4 | Champigny Centre | 40-55 | aucune (pas de mode lourd) | une ligne, sans faits |
| 4.1.5 | Saint-Maur Créteil | 56-78 | RER A `saint_maur_creteil` | 23 faits |
| 4.1.6 | Créteil l'Échat | 79-98 (et début p. 99) | M8 `creteil_l_echat` | 13 faits |
| 4.1.7 | Le Vert de Maisons | 99-120 | RER D `le_vert_de_maisons` | 18 faits |
| 4.1.8 | Les Ardoines | 121-138 | RER C `les_ardoines` | 16 faits |
| 4.1.9 | Vitry Centre | 139-151 | aucune (« ne comporte pas de correspondance avec un mode lourd », T9 seulement) | une ligne, sans faits |

**Les gares de l'ouest de la ligne (Pont de Sèvres à Villejuif Louis Aragon, dont Villejuif - Gustave Roussy) ne
sont pas dans ce livret** : elles sont dans les livrets 3 et suivants. Rien ici sur la ligne 14 à Villejuif.

Gares sans faits, une ligne chacune (cotes notées pour mémoire, non versées) :
- Noisy-Champs (p. 3-22) : quais RER A existants à +91,40 NGF, voirie +97,10, quais L15 +83,90, rail L15 +82,80, quais L16 +76,15 (p. 8-12).
- Bry-Villiers-Champigny (p. 23-39) : quais L15 62,18 NGF, sous-quais 59,78 (p. 28-30) ; couloir vers une gare RER E future.
- Champigny Centre (p. 40-55) : quais 18,70 NGF IGN69, TN 38,20 à 39,20 (p. 46-47).
- Vitry Centre (p. 139-151) : mezzanine +33,64 NGF ; pas de mode lourd.

## Cotes qui peuvent changer le modèle

| Station | Ligne | Objet | Valeur | Repère | Page | État |
|---|---|---|---|---|---|---|
| saint_maur_creteil | RER A | quai | 44,40 | NGF | 64, 62, 76 | existant |
| saint_maur_creteil | RER A | quai au-dessus du RDC (38,60) | +5,80 m | | 62 | existant |
| saint_maur_creteil | RER A | assise des semelles du viaduc | 36,4 | NGF IGN 69 | 69 | existant |
| saint_maur_creteil | RER A | sol sous le tablier (objet interprété) | 37,7 | NGF | 69 (fig. 99) | existant |
| saint_maur_creteil | L15 | rail / quai | −14,10 / −13,00 (51,7 m sous TN) | NGF IGN69 / NGF | 59, 62 | projeté |
| saint_maur_creteil | L15 sous RER A | voûte à ≈ 42 m sous les fondations du RER A | 42 m | | 70 | projeté |
| creteil_l_echat | M8 | talus portant la ligne aérienne | 1 à 2 m | | 80 | existant |
| creteil_l_echat | L15 | rail / quai / parvis | 13,12 / 14,12 / 35,50 | non écrit (NGF IGN69 probable) | 90 | projeté |
| le_vert_de_maisons | RER D | talus des voies | ≈ 5 m sur TN 33,80 | NGF | 99, 101 | existant |
| le_vert_de_maisons | RER D | couloir sous les voies : 8,40 m sous le quai existant | 8,40 m | quai RER D | 111 | projeté |
| le_vert_de_maisons | L15 | couloir / rail / quai | 28,45 / −5,29 / −4,19 | NGF | 105, 111, 106 | projeté |
| les_ardoines | RER C | voies (rail présumé) | +34,89 et +34,12 | non écrit | 133 (fig. 213) | existant |
| les_ardoines | RER C | voies 1,60 m au-dessus du terrain (33,70) | 1,60 m | NGF | 123 | existant |
| les_ardoines | L15 → RER C | dénivelé mezzanine 2 (28,32) → quais RER C | 7,28 m | NGF | 127, 134 | projeté |

Déductions (dans les notes, jamais en valeur de fait) : quai RER C des Ardoines ≈ 28,32 + 7,28 = 35,60 NGF,
cohérent avec les voies à +34,1/+34,9 ; quai RER D du Vert de Maisons ≈ 28,45 + 8,40 ≈ 36,85 NGF si les 8,40 m
se comptent depuis le sol du couloir, cohérent avec TN 33,80 + talus ≈ 5 m.

## Recoupement avec `reports/anchors.md`

- **saint_maur_creteil RER A : confirmé.** Ancrage retenu : rail 43,3 NGF, profondeur −4,8 m (rail au-dessus de la
  rue), source Wikipédia. Le document : quai 44,40 NGF (p. 64) et quai à +5,80 m au-dessus du RDC à 38,60 NGF
  (p. 62). Avec un rail environ 1 m sous le quai, le rail serait vers 43,4 NGF, et 43,3 − 38,6 = 4,7 m : accord à
  0,1 m près. Le document est une source primaire de meilleure qualité que l'ancrage actuel.
- creteil_l_echat M8, le_vert_de_maisons RER D, les_ardoines RER C : pas d'ancrage actuel. Le document ne donne pas
  de cote de rail ou de quai écrite pour M8 ni RER D ; pour RER C, seulement les étiquettes de la figure 213 (objet
  présumé) et le dénivelé de 7,28 m.

## Pages lues

- **En image (200 dpi), avec zooms** : 62, 64, 67, 68, 69 (zooms fig. 97 et 99), 70, 88, 90 (zoom fig. 130), 96,
  97, 106, 110, 111 (zoom fig. 167), 114, 116, 127, 130, 133 (zoom fig. 213), 134, 136. Parmi elles, seules 62, 64,
  68, 69, 88, 90, 97, 106, 111, 130, 133 ont été réellement examinées à l'écran ; 67, 70, 96, 110, 114, 116, 127,
  134, 136 ont été rendues mais pas regardées (texte suffisant).
- **En texte seulement** : 1-151 (toutes), lues en entier pour 56-138 ; parcourues par recherche de mots pour
  3-55 et 139-151.
- **Non lues en image** : toutes les autres, en particulier les gares hors modèle (3-55, 139-151).

## Doutes et choix

- **Sigma des altitudes projetées.** La règle « +10 % de la valeur » n'a pas de sens pour une altitude NGF (elle
  dépend de l'origine du repère). Choix : +10 % de la profondeur sous le terrain (champ interne `prof_tn` du script),
  plus `sigma_reading`. Altitudes existantes : sigma = sigma de lecture.
- Repère : noté tel qu'écrit (`NGF`, `NGF IGN69`, ou « non écrit »). Créteil l'Échat écrit « (14,12)f » sans repère ;
  le reste du chapitre emploie NGF IGN69 : noté « non écrit (NGF IGN69 probable) ».
- Contradictions internes gardées : Saint-Maur quai −51,70 m (p. 62) contre −51,60 m (p. 63) ; mezzanine
  « −42,60 m / −07,00 NGF » (coquille p. 62) ; zone voûtée « nord » sous le RER A (p. 70) contre partie « sud » sous
  le RER A (p. 59). Vert de Maisons : profondeur des quais −36,96 m (p. 107) contre −36,59 m (p. 110) ; RDC 32,61 /
  32,77 / 32,75. Ardoines : mezzanine 2 28,32 (p. 127) contre 28,22 (p. 130), quais 11,10 contre −22,40 m sous une
  référence de 33,10 (soit 10,70) ; terrain « 3,70 NGF » (coquille probable pour 33,70).
- Étiquettes de la figure 213 (Ardoines) et de la figure 99 (Saint-Maur) : l'objet pointé est interprété (rail,
  sol) : confiance 0,5 à 0,6.
- Entités : ENTITES.yaml ne couvre que Châtelet-Les Halles ; `entities` est vide, `proposed_entities` reprend les
  identifiants du livret 1.

## Ce qui n'a pas été vérifié

- Les livrets 3 à 5 (gares de l'ouest, chapitre 4.5 des correspondances RATP/SNCF) : non fournis ici.
- Les pages rendues mais non regardées (liste ci-dessus) peuvent porter d'autres cotes sur leurs figures.
- Aucun recoupement géométrique (plan) : rien n'a été mesuré sur les dessins.
