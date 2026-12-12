# Vérification des ancrages de profondeur, lot m01_m04 (lot c)

Date : 2026-12-12. Les 40 ancrages ont tous été contrôlés (section 12 : 100 % des ancrages de profondeur), dont 30 de station et 10 points de tunnel. Verdicts : `reports/verification/ancrages_m01_m04.json`.

## Méthode

- Pages Wikipédia : citations retrouvées mot pour mot dans le HTML en cache (FR, DE, IT, ES, NL). Les références ont été suivies pour repérer les doublons.
- PDF à couche texte (RATP, AFTES) : citations retrouvées mot pour mot.
- Ouvrages anciens : chaque valeur a été relue sur l'image de la page, et non sur l'OCR. Pour Hervieu 1903 et 1908 et Biette 1906, pages rendues à 250 dpi avec PyMuPDF. Pour l'ICF 1905, l'AFAS 1900 et le Génie civil t. 48, ce sont les JPEG d'archive.org en cache, découpés en tiers, avec un agrandissement x3 sur « 15m 50 ». Images dans `<dossier temporaire de session>/verif_m0104/`.
- Chaque couple `station_id` × `line` a été cherché dans `data/interim/model/rail_stations.parquet` : les 30 existent.
- Pour situer les points de tunnel : voies OSM en cache (`data/interim/osm/network_tracks.parquet`, `network_nodes.parquet`). Aucun téléchargement.

## Taux

| | nombre | taux |
|---|---|---|
| accord | 27 | 67,5 % |
| désaccord | 10 | **25 % brut** |
| indécidable | 3 | 7,5 % |

Les 10 désaccords se répartissent ainsi :
- 3 doublons : a002, a014, a020 ;
- 2 bornes : a005, a021 ;
- 5 fourchettes de tronçon : a026 à a030.

**Hors doublons, bornes et fourchettes, le taux de désaccord est de 0 / 30, soit 0 %.** Aucune valeur n'est mal lue, aucune citation n'est absente ou inexacte, aucune station ou ligne n'est fausse.

Verdict du lot : **rejeté au taux brut** (25 % > 10 %, section 12). Ce rejet tient uniquement à l'application des règles, pas à des erreurs de lecture. Pour refaire le lot, il suffit de retirer les 10 lignes en désaccord et de traiter à part les 3 indécidables.

## Erreurs types

1. **Fourchette de rue appliquée à des stations** (a026 à a030). La phrase de Bienvenüe (« le rail se tient sous la rue de Rivoli entre les cotes 27 et 29 ») ne nomme aucune station, et l'étendue des abaissements n'est pas donnée. Pour Sébastopol, l'AFAS indique une descente sur 162 m entre la rue Saint-Martin et la rue des Halles, au contact de Châtelet et d'Hôtel de Ville. À convertir en contrainte de tronçon (27 à 29, cote d'époque).
2. **Doublons par traduction ou par source commune** :
   - a020 : WP DE reprend la fourchette 19-25 de WP FR.
   - a014 : WP NL reprend la phrase de WP FR sur Barbara.
   - a002 / a001 : les deux « 25 m » de Cité viennent du même article (Hasquenoph, réf. [1]), qui cite Georges Cain.
3. **Bornes** gardées comme ancrages : a005 (« más de 20 »), a021 (« plus de 13 mètres »).
4. **Lieu ajouté par le chasseur sans contrôle du côté** (a035, a036). L'attribution à l'interstation Concorde - Champs-Élysées n'est pas soutenue (voir plus bas).
5. Sans gravité : les lectures OCR fautives signalées par le chasseur sont confirmées sur image. Il s'agit de 15m 50 (et non 30), de 16,52 (et non 46,32), de 25,40 (et non « 2o,40 ») et de 13 m à l'Étoile (et non « là »).

## Sources indépendantes en désaccord

- **Cité M4** : 19 m pour les quais (Génie civil, projet), rail à 16,05 (ICF), 19,83 m (WP DE) et 20 m (WP IT) s'accordent entre eux. La valeur de 25 m (a001, WP FR) remonte à une phrase littéraire de Cain (« passera ici à 25 mètres sous terre ») : **indécidable**. Probablement un autre objet (fond de caisson ou de fouille) ou une approximation.
- **Barbara M4** : 20 m pour le quai (RATP) contre 25 m pour les quais (AFTES) et « creusée à 25 m » (WP FR, d'après Le Parisien). Les trois sont exactes et indépendantes, donc gardées. La valeur « creusée à » vise peut-être le fond de fouille (objet déjà marqué inconnu). Aucune des deux valeurs de quai ne se désigne comme un autre objet.
- **Saint-Michel M4** : le quai à 15,50 m (projet) et le rail à 19,17 supposent une chaussée vers 35,7, alors que le modèle donne 34,2. C'est un doute de cohérence, pas de lecture, à surveiller lors de la fusion.

## Ancrages retenus par station × ligne

| station × ligne | ancrages retenus (accord) | valeur | objet |
|---|---|---|---|
| cite × M4 | a003, a004, a006, a007 | 19,83 m ; 20 m ; ~19 m (projet) ; rail cote 16,05 (époque) | inconnu ; inconnu ; quai ; rail |
| saint_michel × M4 | a008, a009, a010 | 15,4 m ; 15,50 m (projet) ; rail cote 19,17 (époque) | inconnu ; quai ; rail |
| barbara × M4 | a011, a012, a013 | 20 m ; 25 m ; 25 m | quai ; quai ; inconnu |
| bagneux_lucie_aubrac × M4 | a015, a016 | 8 m ; 8 m | quai ; inconnu |
| pelleport × M3bis | a017 | 19-25 m (milieu 22, sigma 3) | quai |
| saint_fargeau × M3bis | a018 | 19-25 m (milieu 22, sigma 3) | quai |
| porte_des_lilas × M3bis | a019 | 19-25 m (milieu 22, sigma 3) | quai |
| pere_lachaise × M2 | a022 | 13 m | inconnu |
| charles_de_gaulle_etoile × M2 | a023, a024 | 13 m ; 13 m | quai |
| opera × M3 | a025 | rail cote 29,73 (époque) | rail |

Retirés : a002, a005, a014, a020, a021, a026 à a030. À ne pas retenir comme ancrage de station : a001 (indécidable).

## Points de tunnel

Tous ont une valeur et une citation exactes.

| id | ligne | valeur | localisation (à 50 m près) | utilisable |
|---|---|---|---|---|
| a031 | M1 | rail 25,40 (époque) | bd Diderot × rue Crozatier (collecteur des Coteaux), entre Gare de Lyon et Reuilly-Diderot | oui |
| a032 | M1 | rail 23,96 (époque) | rue de Lyon × av. Ledru-Rollin, entre Gare de Lyon et Bastille | oui |
| a033 | M1 | rail 22,69 (époque) | rue de Rivoli × bd de Sébastopol (alignement de la grille du square Tour Saint-Jacques), entre Châtelet et Hôtel de Ville | oui |
| a034 | M1 | rail 13,70 m sous la chaussée | même point que a033 | oui |
| a035 | M1 | rail 21,73 (époque) | place de la Concorde, traversée de l'axe de la rue Royale (AFAS p. 329) | **indécidable** (côté) |
| a036 | M1 | rail 11,43 m sous la chaussée | même point que a035 | **indécidable** (côté) |
| a037 | M3 | rail 29,73 (époque) | carrefour Auber × Scribe, entre Opéra et Havre-Caumartin | oui |
| a038 | M3 | radier 16,52 (époque) | sous le canal Saint-Martin, bd Richard-Lenoir × av. de la République, à 270 m de la station République (115 + 155 m), entre République et Parmentier | oui |
| a039 | M3 | rail 19 m sous la chaussée | même point que a038 | oui |
| a040 | M4 | rail 11,15 m sous le plan d'eau (cote 27,20), soit cote 16,05 | palier sous le grand bras, entre Châtelet et Cité | oui (lire en cote 16,05 et non en profondeur sous le sol) |

**Côté de Concorde.** Les sources (Hervieu, AFAS, Biette) ne disent pas si le point bas est à l'est ou à l'ouest de la station. J'ai prolongé l'axe de la rue Royale avec le tracé du M12 sous cette rue (déduction, pas une mesure). Cet axe coupe le M1 vers x 650400, y 6863135 (Lambert-93). C'est environ 40 m à l'ouest du point d'arrêt M1 de Concorde (650440, 6863120). Le point bas tombe donc à la tête ouest de la station, ou dans son emprise, et pas nettement dans l'interstation Concorde - Champs-Élysées - Clemenceau. Placer ce point exige de connaître l'emprise des quais M1 de Concorde, qui manque dans le cache OSM : les quais marqués M1 y sont ceux du M8.

## Ambiguïtés tranchées

- Les « fourchettes » ne sont acceptées que si la source nomme les stations, ce qui est le cas pour la ligne 3 bis et non pour la rue de Rivoli.
- Deux grandeurs différentes au même point (cote et profondeur sous la chaussée : a033 et a034, a035 et a036, a038 et a039) ne sont pas des doublons.
- Deux publications d'époque distinctes donnant la même valeur (ICF et Génie civil, 13 m à l'Étoile) ne sont pas des doublons. Une page Wikipédia qui reprend une autre page Wikipédia en est un.
- Valeurs de projet de 1905 (Cité, Saint-Michel, rue Auber) : acceptées, parce que les ouvrages ont été exécutés selon ces dispositions. Biette 1906 atteste que le premier caisson du grand bras a atteint son niveau définitif, et Hervieu 1908 décrit l'exécution à la rue Auber.
- a040 : une correction `altitude_ngf_m` = 16,05 est proposée, pour qu'une profondeur comptée sous la Seine ne soit pas lue comme une profondeur sous le sol. La valeur est écrite en clair par l'ICF p. 912.
