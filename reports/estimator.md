# Estimateur : table des gabarits (valeurs types)

Date : 2026-12-12. Sortie : `data/interim/estimator/gauges.yaml` (liste YAML, 227 enregistrements).

## 1. Résumé

- 227 valeurs types, dont 151 sourcées (67 %) et 76 approximatives (33 %).
- Chaque valeur sourcée porte une citation exacte de 12 mots au plus. 147 citations ont été contrôlées par script contre le texte de la page ; les 4 autres sont signalées au paragraphe 6.
- Une valeur « approximative » est soit une valeur d'usage, soit un calcul à partir de valeurs sourcées (le calcul est en note). Elle ne doit jamais être affichée comme une mesure : méthode `heuristic`.

| Famille | Valeurs | Sourcées | Approximatives |
|---|---|---|---|
| metro (tunnels, stations, quais, profondeurs, viaducs) | 102 | 72 | 30 |
| rer | 35 | 24 | 11 |
| pente (pentes et rayons, métro et RER) | 27 | 23 | 4 |
| pieton | 26 | 10 | 16 |
| carrieres | 13 | 8 | 5 |
| eau (Seine, canaux, traversées) | 12 | 8 | 4 |
| egouts | 12 | 6 | 6 |

Sources des valeurs sourcées : Wikipédia FR (115), L. Biette, *Le Métropolitain de Paris*, 1906, texte intégral sur archive.org (31), brochure CMP de 1931 sur archive.org (1), Structurae (3), document VNF/HAROPA sur la navigation dans Paris (1).

## 2. Corrections apportées aux hypothèses de départ

| Hypothèse de la mission | Ce que disent les sources |
|---|---|
| Tunnel à double voie : 7,10 m de large, 5,20 m sous clé | 7,10 m est l'ouverture aux naissances (6,60 m au niveau du rail). 5,20 m est la hauteur intérieure totale, du fond du radier à la clé. La clé est à 4,50 m au-dessus du rail (Biette 1906). |
| Station voûtée : 14,14 m × 5,90 m | Confirmé. 5,90 m est aussi une hauteur totale : la clé est à 5,20 m au-dessus du rail (1,50 m + 3,70 m), le radier à 0,70 m dessous. |
| Rail à 6-9 m sous la chaussée | Cohérent : un tunnel voûté demande environ 6 m entre rail et sol, une station voûtée au moins 7 m. En dessous, plancher métallique (rail vers 4,7 à 6 m). |
| Pente métro jusqu'à 40 ‰ | 40 ‰ est le plafond du cahier des charges, atteint sur presque toutes les lignes. Dépassements publiés : 60 ‰ (M1, pont de Neuilly), 50 ‰ (M13 et M14), 45 ‰ (M14), 41 ‰ (M13), 40,14 ‰ (M8). |
| Retenue normale de la Seine ≈ 26,7 m NGF | 26,72 m NGF (IGN 69) selon VNF. Wikipédia donne 26,7 et, plus loin, 26,92 : plage retenue 26,70-26,92. |
| Catacombes ≈ 20 m, carrières de calcaire 15-25 m | Catacombes : vingt mètres (sourcé). Exemples sourcés de carrières : 13, 18, 19, 19 m. Valeur type 20 m, plage 5-35 m (approximative). |
| Galeries de carrière de 1,8 à 2 m de haut | Non sourcé en valeur type. Un exemple sourcé à 2,40 m. Valeur type 1,9 m, plage 1,0-3,5 m. |
| Hauteur de marche 16-17 cm, escalier mécanique à 30° | 16 cm au plus dans les lieux recevant du public, giron de 28 cm au moins, pente d'environ 30° ; escalier mécanique à environ 30° et 0,6 m/s (Wikipédia). |

## 3. Principales valeurs retenues

### Métro : tunnels

| Ouvrage | Grandeur | Valeur | Statut |
|---|---|---|---|
| Tunnel voûté à 2 voies (CMP) | ouverture aux naissances / au rail | 7,10 m / 6,60 m | sourcé |
| | hauteur intérieure totale ; clé au-dessus du rail | 5,20 m ; 4,50 m | sourcé |
| | voûte / piédroits / radier | 0,55 / 0,75 / 0,50 m | sourcé |
| | hors tout (largeur × hauteur) | 8,60 × 6,25 m | dérivé |
| Tunnel voûté à 1 voie | ouverture ; hauteur totale ; clé au-dessus du rail | 4,30 ; 4,695 ; 4,00 m | sourcé |
| Tunnel à tablier métallique | hauteur libre minimale sur le rail | 3,50 m | sourcé |
| Nord-Sud (M12, M13 nord) | largeur ; clé au-dessus du rail | 7,0 ; 4,6 m | approximatif |
| Tubes sous la Seine de M12 | diamètre intérieur / extérieur | 5,00 / 5,24 m | sourcé |
| M14 historique (tunnelier) | diamètre d'excavation ; intérieur | 8,6 m ; 7,5 m | sourcé ; approximatif |
| Prolongements récents (tunnelier) | diamètre d'excavation ; intérieur | 9,1 m ; 7,9 m | approximatif |
| Voie | entraxe ; gabarit ; écartement | 2,90 ; 2,40 ; 1,435 m | sourcé |

### Métro : stations et quais

| Ouvrage | Grandeur | Valeur | Statut |
|---|---|---|---|
| Station voûtée | largeur ; hauteur totale ; voûte ; culées | 14,14 ; 5,90 ; 0,70 ; 2,0 m | sourcé |
| | hors tout (largeur × hauteur) | 18,1 × 7,1 m | dérivé |
| Station à plancher métallique | largeur ; rail sous poutre ; poutres | 13,50 ; 4,70 ; 1,02 m | sourcé |
| Stations en caissons (Cité, Saint-Michel) | largeur ; clé ; quais | 16,5 ; 12,5 ; 118 m | sourcé |
| Station M14 | longueur ; largeur ; hauteur | 120 m ; 20 m ; 9 m | sourcé ; approximatif ; approximatif |
| Quai | largeur ; entre nez de quais ; hauteur sur le rail | 4,0 ; 5,33 ; 0,85 m (1906) | sourcé |
| Longueur des quais | M1, M4 | 90 m | sourcé |
| | M14 | 120 m | sourcé |
| | M3, M7 bis, M8, M11, M12, M13 ; M6 (stations aériennes) | 75 m | sourcé |
| | M2, M3 bis, M5, M7, M9, M10 | 75 m | approximatif |
| | Stations de M7, M8, M9 ouvertes après 1926 | 105 m | sourcé |

### Métro : profondeurs (rail ou quai sous la chaussée)

| Famille | Valeur type | Plage | Statut |
|---|---|---|---|
| Rail, lignes anciennes sous voirie | 7,5 m (sigma 2) | 4,7-12 m | approximatif, calé sur les seuils sourcés de 6 et 7 m |
| Points bas sous obstacle | 13,70 m (M1 sous collecteur), 19 m (M3 sous canal Saint-Martin) | | sourcé |
| Quais des tronçons profonds du réseau ancien | 24 m (sigma 5) | 15-36 m | approximatif, 7 ancrages sourcés (19 à 36 m) |
| Tunnel de M14 | 25 m (sigma 5) | 12-35 m | sourcé (« environ 25 m ») |
| Indice : ascenseurs d'origine | quais à plus de 12 m | | sourcé |

### RER

| Ouvrage | Grandeur | Valeur | Statut |
|---|---|---|---|
| Tunnel à 2 voies, RER A | diamètre intérieur | 8,70 m | sourcé |
| Tunnel Châtelet - Gare du Nord (B, D) | diamètre ; profondeur | 9,10 m ; 13 à 25 m | sourcé |
| Tunnel à 1 voie (E, D) | diamètre intérieur | 6,3 m | approximatif |
| Quais | longueur ; hauteur A/B ; hauteur E | 225 m ; 1,10 m ; 0,92 m | sourcé |
| Nation | voûte ; largeur aux quais ; quais | 25 m ; 36,4 m ; 228 m | sourcé |
| Étoile | longueur × largeur | 225 × 21 m | sourcé |
| Châtelet - Les Halles | longueur × largeur | 315 × 63 m | sourcé |
| Haussmann - Saint-Lazare | longueur × largeur × hauteur | 255 × 58 × 15 m | sourcé (Structurae) |
| La Défense (RER E) | quai ; hauteur ; profondeur | 225 × 25 m ; 15 m ; 32 ou 36 m | sourcé |
| Auber | largeur | 40 m (sigma 8) | approximatif |
| Profondeur des gares centrales | A : 25 m ; Magenta : 30 m ; E : 25 à 45 m | | sourcé |
| | valeur type toutes gares centrales | 25 m (sigma 6), plage 13-45 m | approximatif |
| RER C le long de la Seine | rail | 7 m (sigma 2,5) | approximatif |

### Viaducs, eau, piétons, carrières, égouts

| Objet | Valeur | Statut |
|---|---|---|
| Viaduc : hauteur libre sous poutres ; rail au-dessus de la chaussée | 5,20 m ; 6,36 m au moins (type 7,0 m) | sourcé (type approximatif) |
| Rampe viaduc / tunnel | 40 ‰ ; environ 340 m pour 13,5 m de dénivelé | sourcé ; dérivé |
| Seine : retenue normale ; profondeur d'eau ; fond du lit | 26,72 m NGF ; 3,4 à 5,7 m ; environ 22,2 m NGF | sourcé ; sourcé ; dérivé |
| M4 sous la Seine : extrados / rail sous le plan d'eau | 5,62 m / 11,15 m | sourcé |
| Canal Saint-Martin : profondeur d'eau | 2,2 m | sourcé |
| Marche : hauteur ; giron ; pente | 0,16 m ; 0,28 m au moins ; 30° | sourcé |
| Escalier mécanique : pente ; vitesse | 30° ; 0,6 m/s (0,28 m/s en vertical) | sourcé |
| Escaliers et passerelle d'origine (largeur) | 3 à 3,5 m ; 2,75 m ; 3 m | sourcé |
| Hauteur d'étage : métro ; grand pôle | 4,0 m ; 5,5 m | approximatif |
| Niveau OSM : métro ; grand pôle | 4,2 m par niveau (sigma 1,5) ; 5,0 m par niveau (sigma 2,0) | approximatif |
| Vitesse de marche en correspondance | 1,2 m/s (1,0 à 1,4) | approximatif |
| Catacombes | 20 m | sourcé |
| Carrières de calcaire : profondeur ; hauteur de galerie | 20 m (5-35) ; 1,9 m | approximatif |
| Carrières de gypse : profondeur ; hauteur des vides | 25 m (5-60) ; 8 m (2-20) | approximatif |
| Égout élémentaire : largeur ; hauteur ; radier | 1,30 m ; 2,1 m ; 4 m | sourcé ; approximatif ; approximatif |
| Collecteur secondaire / principal : largeur | 3 m / 5 à 6 m | sourcé |
| Émissaire : diamètre ; profondeur | 2,5 à 6 m ; 20 m (8-40) | sourcé ; approximatif |

### Conversion d'un niveau OSM en mètres

- Station de métro ordinaire : z = sol − 4,2 m × |level|, sigma 1,5 m par niveau. Le plancher du niveau −1 est vers 4 m sous la chaussée (2,5 à 6 m).
- Grand pôle : 5,0 m par niveau, sigma 2,0 m. Calage sur Châtelet - Les Halles : quais RER en `level=-5` pour 22 à 27,5 m, soit 4,4 à 5,5 m par niveau.
- Les niveaux OSM ne sont pas régulièrement espacés. Un ancrage publié (méthodes `cited` ou `elevation_document`) prime toujours sur la conversion.

## 4. Valeurs les moins sûres

1. **Gare d'Auber** (largeur 40 m, sigma 8) : aucune cote publique trouvée, ni sur Wikipédia FR/EN ni sur Structurae.
2. **Tunnels Nord-Sud** (M12, M13 nord) : aucun profil publié trouvé ; valeurs CMP reprises avec sigma élargi.
3. **Tunnels au tunnelier des prolongements** (M4, M11, M12, M14 nord et sud) : diamètres non vérifiés ; 9,12 à 9,15 m rapportés pour M11 par la presse technique, lus en résultat de recherche seulement.
4. **Tunnels RER à voie unique, RER C, RER E ouest** : gabarits non sourcés.
5. **Profondeurs et hauteurs des égouts** : seules les largeurs sont sourcées. Les profondeurs de radier (4 m, 7 m, 20 m) sont des ordres de grandeur.
6. **Carrières de gypse** : profondeur et hauteur des vides très dispersées, carrières comblées ; sigma de 12 m.
7. **Hauteurs d'étage, épaisseur de dalle, hauteur par niveau OSM** : aucune source ; le seul recoupement est Châtelet - Les Halles.
8. **Vitesse de marche et convention des temps de correspondance** : aucune convention propre à Île-de-France Mobilités trouvée. La spécification GTFS dit seulement que `min_transfer_time` inclut une marge.
9. **Longueur des quais ligne par ligne** : sourcée pour 10 lignes sur 16 (dont M6 pour ses seules stations aériennes), supposée à 75 m pour M2, M3 bis, M5, M7, M9, M10. Désaccord interne à Wikipédia sur M3 (75 ou 90 m).
10. **Pentes maximales** de M3 bis, M9, RER A et RER C : aucune valeur publiée trouvée ; plafond de norme retenu.
11. **Pente du RER B à 45 mm/m** entre Saint-Michel et Luxembourg : une seule mention, dans l'article sur le prolongement du RER E. À recouper.
12. **Hauteur de quai du métro** : 0,85 m est la valeur de 1906 ; les quais actuels sont plus hauts (plage portée à 1,15 m sans source).
13. **Entraxe des voies (2,90 m)** : le chiffre des unités est illisible dans l'OCR de la source ; lu « 2 m. 90 » et recoupé par le calcul.

## 5. Règles de réalisme recommandées

### 5.1 Pente maximale par ligne (‰)

Contrôler la pente moyenne sur une fenêtre glissante d'au moins 50 m, avec 10 % de tolérance, pour ne pas réagir au bruit des sommets.

| Ligne | Plafond | Base |
|---|---|---|
| M1 | 60 (point singulier : rampe du pont de Neuilly) ; 40 ailleurs | sourcé |
| M2, M3, M4, M5, M7, M7 bis, M10, M11, M12 | 40 | sourcé |
| M3 bis, M9 | 40 | cahier des charges, non publié par ligne |
| M6 | 40 (maximum publié trouvé : 33,2) | cahier des charges |
| M8 | 41 (40,14 sur le viaduc de Charenton) | sourcé |
| M13 | 50 (maximum du réseau sur fer) | sourcé |
| M14 | 50 | sourcé |
| RER A | 35 | norme, non publié |
| RER B | 45 (Saint-Michel - Luxembourg) ; 37,9 dans le tunnel commun B/D | sourcé |
| RER C | 40 | norme avec tolérance, non publié |
| RER D | 40 (37,9 publié dans le tunnel commun) | sourcé en partie |
| RER E | 40 (dérogatoire ; norme 35) | sourcé |

Rayons : 75 m au moins sur le métro ancien, 50 m par exception, 40 m en dernier recours (Bastille) ; environ 500 m dans les tunnels RER, 250 m au moins.

Quais : horizontaux sur toute leur longueur (75, 90, 105, 120 m pour le métro ; 225 m pour le RER).

### 5.2 Garde verticale entre deux tunnels qui se croisent

Écart minimal de rail à rail = (rail à extrados de l'ouvrage du dessous) + (rail à dessous du radier de l'ouvrage du dessus) + terrain intercalaire.

| Dessous | Dessus | Minimum (ouvrages jointifs) | Valeur conseillée |
|---|---|---|---|
| Tunnel voûté métro (5,05 m) | Tunnel voûté métro (1,20 m) | 6,25 m | 7,5 m |
| Station voûtée métro (5,90 m) | Tunnel voûté métro (1,20 m) | 7,10 m | 8 m |
| Tunnel foré métro, M14 ou prolongements (environ 6,2 m) | Tunnel voûté métro (1,20 m) | 7,4 m | 10 m (couverture de tunnelier) |
| Tunnel RER à 2 voies (environ 7,3 m) | Tunnel voûté métro (1,20 m) | 8,5 m | 11 m |
| Gare RER de type cathédrale (10 à 20 m) | Métro | 12 m | 15 m et plus |

Les deux premières lignes viennent de valeurs sourcées ; les trois suivantes de gabarits approximatifs. L'ordre vertical reste celui d'OSM (`layer`, `level`).

### 5.3 Plages de profondeurs plausibles

Bornes observées sur les valeurs sourcées, élargies de 20 % comme le demande la section 11 de la consigne.

| Objet | Plage observée | Plage de contrôle |
|---|---|---|
| Rail du métro ancien, sous la chaussée | 4,7 m (dérivé du plancher métallique) à 37 m (Abbesses, quai à 36 m) | 4,0 à 44 m |
| Rail du métro ancien, hors tronçons profonds | 4,7 à 19 m | 4,0 à 23 m |
| M14 | 12 à 35 m | 10 à 42 m |
| RER A, B, D, E dans Paris | 13 à 45 m | 10 à 54 m |
| RER C le long de la Seine | 4 à 12 m (non sourcé) | 3 à 15 m |
| Rail en viaduc, au-dessus de la chaussée | 6,36 à 12 m | 6,3 à 14,5 m (jamais sous 6,3 m hors rampe) |
| Carrières de calcaire | 13 à 20 m sourcés ; 5 à 35 m estimés | 4 à 42 m |
| Égouts (radier) | non sourcé | 2 à 12 m ; émissaires 8 à 48 m |

### 5.4 Autres règles

- **Seine** : l'extrados de tout tunnel sous-fluvial reste sous le fond du lit, soit sous environ 22,2 m NGF (21,0 à 23,3). Couverture de 0 à 3 m pour un ouvrage en caissons (M4), de 4 m au moins pour un tunnel foré.
- **Canaux** : extrados sous le radier du canal ; 2,2 m d'eau pour le canal Saint-Martin.
- **Viaducs** : rail à 6,36 m au moins au-dessus de la chaussée ; transition vers le tunnel à 40 ‰ au plus, donc 300 m au moins de développement.
- **Niveaux d'un pôle** : surface, salles, quais ; deux niveaux consécutifs distants de 3 à 8 m.
- **Escaliers** : longueur en plan ≈ dénivelé / tan(30°), soit 1,73 m par mètre de dénivelé ; nombre de marches ≈ dénivelé / 0,16 m.
- **Correspondances** : longueur de couloir ≤ (temps publié − marge) × 1,4 m/s. La marge étant inconnue (0 à 180 s), le temps publié ne donne qu'une borne supérieure de longueur.
- **Stations anciennes** : rail à moins de 7 m sous la chaussée implique un plancher métallique, pas une voûte.

## 6. Méthode, contrôles et limites

- Lecture des pages Wikipédia par l'API publique (texte brut), des deux ouvrages d'archive.org en texte intégral, et de quelques pages par l'outil de lecture. Rien n'a été écrit dans le projet hors des deux fichiers demandés ; le cache de lecture est resté dans le dossier temporaire de la session.
- Contrôle par script : identifiants uniques, min ≤ valeur type ≤ max, citation de 12 mots au plus, présence mot pour mot de chaque citation dans le texte de la page.
- 16 citations de Biette 1906 corrigent un défaut de l'OCR (« 5o » pour « 50 », « o m. » pour « 0 m. », « i3 » pour « 13 », « ni. » pour « m. », une espace parasite). Le script a vérifié la forme brute ; la note de chaque enregistrement le signale.
- 4 citations non contrôlées par le script : la retenue normale (vérifiée à part dans le texte extrait du PDF de VNF) et les trois valeurs de Structurae pour Haussmann - Saint-Lazare, rapportées par l'outil de lecture de page.
- Les bornes min et max sont des plages de contrôle estimées, sauf quand la citation donne elle-même une plage.
- Le fichier de rôle prévoyait un JSONL et la déclaration des sources nouvelles dans `data/interim/new_sources/`. La mission demandait un YAML et seulement deux fichiers : les sources nouvelles sont donc listées ci-dessous, à fusionner par l'agent principal.

### Sources nouvelles à déclarer dans SOURCES.yaml

| Identifiant proposé | URL | Format | Licence | Accès |
|---|---|---|---|---|
| biette_1906_metropolitain | https://archive.org/details/lemtropolitaind00bietgoog | livre numérisé, texte OCR | domaine public (1906) | ok |
| cmp_1931_brochure | https://archive.org/details/le-chemin-de-fer-metropolitain-de-paris-1931 | brochure numérisée, texte OCR | inconnue, non republiable | ok |
| vnf_navigation_paris | https://realestate.haropaport.com/appel_a_projets/41/telechargement/354/annexe-navigation-regles-incontournables | PDF, 8 pages | inconnue, non republiable | ok |
| structurae_haussmann_saint_lazare | https://structurae.net/en/structures/haussmann-saint-lazare-station | page web | inconnue, non republiable | ok |
| gtfs_reference | https://gtfs.org/documentation/schedule/reference/ | page web | à vérifier | ok |
| wikipedia_fr_tunnel_chatelet_gare_du_nord | https://fr.wikipedia.org/wiki/Tunnel_Châtelet-Gare_du_Nord | page web | CC BY-SA | ok |
| wikipedia_fr_amenagement_stations | https://fr.wikipedia.org/wiki/Aménagement_des_stations_du_métro_de_Paris | page web | CC BY-SA | ok |

Le livre de Biette contient d'autres cotes utiles au chasseur de profondeurs et au topologue : croisements de l'Opéra (rails de M7 à 11 m, de M8 à plus de 16 m), caissons de M4, viaducs.

### Sources inaccessibles ou sans résultat

- CETU, note sur les prix des tunnels (intrados de 8,20 m pour un métro à deux voies) : HTTP 403.
- Cité de l'architecture, dossier pédagogique sur le métro : PDF non lu (texte non extrait).
- paris.fr, pages « égouts » et « sous-sols / Inspection générale des carrières » : lues, sans cote de profondeur ni de hauteur.
- tunnelbuilder.com (tunnelier de M11) : page lue, diamètre absent.
- API de Wikipédia : limite de débit atteinte une fois (HTTP 429), respectée en ralentissant à une requête toutes les 7 secondes.
- Gallica : non interrogé, le texte intégral d'archive.org ayant suffi.
