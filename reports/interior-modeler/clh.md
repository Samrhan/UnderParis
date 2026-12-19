# Modeleur d'intérieurs : pôle Châtelet-Les Halles (lot clh)

Produit par `uv run python -m pipeline.export.pilot_interior` (rejouable ; aucune valeur d'altitude de quai n'est figée : elles sont relues dans `data/canonical/features.parquet`). À cette exécution : quais RER à 12.41 m (cite), soit 5.2 m sous le plancher de la salle d'échanges ; l'avis de l'Ae donne +12,50 NGF (5,1 m).

## 1. Ce qui est produit

| Type | Objets | Longueur réelle (m) | dont supposés (objets) | dont supposés (m) |
|---|---|---|---|---|
| couloir | 43 | 411 | 2 | 127 |
| escalier | 112 | 1285 | 4 | 69 |
| escalier_mecanique | 93 | 993 | 0 | 0 |
| ascenseur | 11 | 125 | 0 | 0 |
| ensemble des liaisons | 259 | 2814 | 6 | 197 |

Part de supposé parmi les liaisons dessinées : 2.3% en nombre, 7.0% en longueur. Espaces (`hall`, Polygon Z au plancher) : 89, 41369 m², tous issus de polygones OSM (aucun espace supposé).

Salle d'échanges (`clh_salle_echanges`, relation OSM 13878511, level -4) : 7307 m² trémies déduites, rectangle englobant orienté 162.5 × 69.6 m, plancher à 17.6 m (cote_document), hauteur 3.1 m.

Graphe piéton : acces 14, jonction 540, palier 92, quai_metro 12, quai_rer 4, salle 1 (663 nœuds) ; 858 arcs.

| Arcs | Origine | Nombre | Longueur (m) |
|---|---|---|---|
| ascenseur | attesté par un objet OSM | 21 | 125 |
| couloir | attesté par un objet OSM | 468 | 11451 |
| couloir | déduit de la contiguïté de deux espaces OSM | 162 | 3489 |
| couloir | supposé | 2 | 127 |
| escalier | attesté par un objet OSM | 108 | 1215 |
| escalier | supposé | 4 | 69 |
| escalier_mecanique | attesté par un objet OSM | 93 | 1194 |

Part de supposé dans le graphe : 0.7% des arcs, 1.1% de la longueur ; passages déduits de la contiguïté : 18.9% des arcs. Un arc « couloir » attesté par OSM est, pour l'essentiel, un cheminement entre le centre d'un espace OSM et l'un de ses seuils (bout d'escalier, ascenseur) : l'espace est attesté, le trajet en ligne droite à l'intérieur est une abstraction (`feature_id` = l'espace).

Ce que la salle d'échanges atteint, selon les arcs admis :

| Arcs admis | Quais RER | Accès de surface | Lignes de métro (quais atteints) |
|---|---|---|---|
| objets OSM seuls | 4 | 0 | M1, M14, M4 |
| + contiguïtés OSM | 4 | 14 | M1, M14, M4 |
| + tracés supposés | 4 | 14 | M1, M11, M14, M4, M7 |

La salle est reliée aux 4 quais RER par des escaliers, escaliers mécaniques et ascenseurs tous présents dans OSM. Les accès de surface demandent en plus de traverser des espaces OSM contigus de même niveau (salle, galerie, paliers S3) : ces passages ne sont pas des objets OSM, ils sont déduits et comptés à part (`origine = osm_contiguite`).

Longueurs de cheminement (plus court chemin dans le graphe) :

- salle d'échanges (centre) → quai M1 (osm:way:394652572) : 305 m
- salle d'échanges (centre) → quai M11 (osm:way:566440014) : 589 m
- salle d'échanges (centre) → quai M14 (osm:way:567437776) : 254 m
- salle d'échanges (centre) → quai M4 (osm:way:330978940) : 195 m
- salle d'échanges (centre) → quai M7 (osm:way:330993920) : 658 m
- quais de Les Halles (ligne 4) → quais de Châtelet (ligne 7) : 786 m, à comparer à « environ 800 m » (clh_concertation2007_p1_5) et « plus de 700 mètres » (web_archive_polerer_le_lieu_33_web_10). Ce n'est pas un calage : aucune longueur n'a été ajustée sur ces valeurs.
- trottoirs roulants OSM vers Châtelet (osm:way:567389721, osm:way:567389722) : 167 m bout à bout, pour « 153 m » et « plus de 150 mètres » (web_wikipedia_fr_gare_clh_web_9 et _8).

Aucune contrainte `temps_parcours` : les six documents ne publient aucun temps de correspondance vérifié (les « 7 min » de clh_8e95 p. 15 viennent d'une signalétique d'image de synthèse).

## 2. Altitudes retenues

| Niveau OSM | Altitude (m) | Méthode | Sigma (m) | Preuve |
|---|---|---|---|---|
| 0 | relief IGN au point (35,1 à 36,1 aux accès) | cite | 0,5 | MNT ; la coupe donne R0 = 35,5 place Marguerite de Navarre |
| -1 (S1) | 31.1 | niveau_converti ; cote_document pour la salle d'échanges et l'accès Marguerite de Navarre | 0.8 (Forum), 1.5 (Châtelet) ; 0.5 en cote_document | clh_3e0e_p27_2 |
| -2 (S2) | 27 | niveau_converti ; cote_document pour la salle d'échanges et l'accès Marguerite de Navarre | 0.8 (Forum), 1.5 (Châtelet) ; 0.5 en cote_document | clh_3e0e_p27_3 |
| -3 (S3) | 21.5 | niveau_converti ; cote_document pour la salle d'échanges et l'accès Marguerite de Navarre | 0.8 (Forum), 1.5 (Châtelet) ; 0.5 en cote_document | clh_3e0e_p27_4 |
| -4 (S4) | 17.6 | niveau_converti ; cote_document pour la salle d'échanges et l'accès Marguerite de Navarre | 0.8 (Forum), 1.5 (Châtelet) ; 0.5 en cote_document | clh_3e0e_p27_5 |
| -5 | 12.41 (relu du modèle, chaque quai garde la sienne) | cite | 0.6 | quais du modèle ; +12,50 NGF selon igedd_ae_clh_2011_p4_2 |
| fractionnaire (-0,5 ; -0,75 ; -2,5 ; -3,5…) | interpolation linéaire entre les deux niveaux entiers | interpole | 1,0 à 1,5 | - |

`elevation_document` n'est porté que par ce que la coupe montre : le plancher de la salle d'échanges (S4 = 17,6) et les paliers de l'accès Marguerite de Navarre (rayon de 30 m autour de ses entrées). Ailleurs, la même cote est étendue par le `level` OSM : `floor_level_converted`, sigma élargi. Le référentiel NGF n'est pas écrit sur la coupe : sigma 0,5 m et non 0,2 m.

Altitudes par méthode (lignes de `z_pilot`) : cite 146, cote_document 102, heuristique 12, interpole 52, niveau_converti 316. Objets par méthode : cite 22, cote_document 69, heuristique 6, interpole 36, niveau_converti 215.

Planchers de plain-pied avec un quai de métro au sud de la zone du Forum : ils prennent l'altitude du quai du modèle (consigne : les quais donnent l'altitude des extrémités basses des liaisons), pas celle de la table.

| Niveau OSM | Quais | Altitude du quai (m) | Table (m) | Écart (m) |
|---|---|---|---|---|
| -5 | osm:way:567437776 | 13.54 | 12.41 | +1.13 |
| -5 | osm:way:567437777 | 13.54 | 12.41 | +1.13 |
| -3.5 | osm:way:330978940 | 22.05 | 19.55 | +2.50 |
| -3.5 | osm:way:330978941 | 22.06 | 19.55 | +2.51 |
| -2 | osm:way:394652572 | 29.43 | 27.00 | +2.43 |
| -2 | osm:way:591790618 | 29.43 | 27.00 | +2.43 |

Quais de métro dans la zone du Forum : le plancher voisin garde la table documentée, le quai garde son altitude du modèle, l'écart est écrit dans `data/interim/constraints.parquet` (`same_floor_level`) pour l'ajustement :

- osm:way:331602720 (M4, level -2) : quai à 24.48 m (sigma 2.3), plancher de même niveau à 27.0 m ; écart -2.5 m.
- osm:way:331602721 (M4, level -2) : quai à 24.48 m (sigma 2.5), plancher de même niveau à 27.0 m ; écart -2.5 m.

Conséquence visible : osm:way:508164293 passe à 3.0 m sous osm:way:331602721; osm:way:508164293 passe à 3.0 m sous osm:way:331602720; osm:way:508183386 passe à 3.0 m sous osm:way:331602720; osm:way:605684534 passe à 3.0 m sous osm:way:331602721; osm:way:605684534 passe à 3.0 m sous osm:way:331602720. La hauteur de ces espaces n'a pas été rabotée pour autant (le quai n'appartient pas à cette partie).

## 3. Volées et hauteurs

- Escaliers mécaniques : 93 ; tracé OSM gardé tel quel 24, partie inclinée à 30° centrée sur un tracé trop long 47, tracé allongé autour de son milieu pour tenir 35° 22 ; angle final de 27.6° à 35.0° ; dénivelé de 3.90 à 13.78 m.
- Escaliers fixes : 112 ; tracé OSM gardé tel quel 72, partie inclinée à 30° centrée sur un tracé trop long 0, tracé allongé autour de son milieu pour tenir 35° 40 ; angle final de 5.5° à 35.0° ; dénivelé de 0.55 à 13.79 m.
- Marches : 3507 au total, hauteur de 13.9 à 16.7 cm ; `step_count` d'OSM repris pour 7 escaliers, nombre calculé pour les autres (dénivelé / 16 cm).
- Les 62 tracés allongés viennent surtout des volées salle-quais : avec des quais relus à 12.41 m le dénivelé est de 5.2 m, trop pour la longueur des ways OSM ; à +12,50 NGF (5,1 m) la plupart tiennent sans retouche.
- 5 volées de moins de 1,5 m de dénivelé (osm:way:1200675634, osm:way:562724406, osm:way:591562330, osm:way:591562335, osm:way:591569661) : elles relient un plancher calé sur un quai de métro et un plancher de la table ; leur faible hauteur trahit l'écart entre les deux, pas un ouvrage réel.
- Hauteurs des espaces : S4 du Forum 3,1 m (faits, voir 4) ; S3 et niveaux profonds du Forum : gabarit `pieton_grand_pole_hauteur_sous_plafond` borné par le plancher du dessus moins une dalle de 0,4 m ; ailleurs gabarit `pieton_salle_billets_hauteur_sous_plafond` ; toujours bornées par le relief moins 1 m et par le plancher de tout espace de cette partie situé au-dessus.
- Espaces dont la borne tombait sous 2,5 m (hauteur ramenée à 2,5 m, à revoir) : osm:way:330978940 (1.8 m, gabarit pieton_salle_billets_hauteur_sous_plafond, borné par plancher de osm:way:579232951); osm:way:330978941 (1.79 m, gabarit pieton_salle_billets_hauteur_sous_plafond, borné par plancher de osm:way:579232951); osm:way:568968546 (2.24 m, gabarit pieton_salle_billets_hauteur_sous_plafond, borné par relief moins 1 m de couverture); osm:way:591790619 (2.37 m, gabarit pieton_salle_billets_hauteur_sous_plafond, borné par plancher de osm:way:569330359); osm:way:593124394 (2.37 m, gabarit pieton_salle_billets_hauteur_sous_plafond, borné par plancher de osm:way:569330359).
- Largeurs : `width` d'OSM s'il est dans la plage du type, sinon gabarit (couloir 3,0 m ; escalier 2,75 m ; escalier mécanique 1,0 m, valeur d'usage hors table ; ascenseur : gaine de 2,0 m). Aucune largeur n'est mesurée.

## 4. Désaccords tranchés (section 5 : garder les deux, médiane, sigma élargi à l'écart)

- Hauteur sous plafond de la salle d'échanges : 2,90 m (clh_patrimoine_2004_souterrain_p1_6, moyenne d'origine), 3,1 m sous poutres et 3,5 m sous dalle (clh_gtt_20090907_cr_p24_5 et _p24_4). Médiane 3,1 m, sigma 0,6 m ; les trois valeurs sont dans les contraintes. Les 7 à 8 m du vestibule en double hauteur de l'accès Marguerite de Navarre (clh_8e95_p6_2, clh_gtt_20090907_cr_p18_7) ne sont pas modélisés : OSM ne dessine pas ce volume.
- Dimensions de la salle : 160 m × 68 m projetés et 55 m avant travaux (clh_8e95_p5_1 à _p5_3), 250 m × 70 m pour le niveau entier (clh_patrimoine_2004_souterrain_p1_4 et _p1_5), 185 m mesurés sur image (clh_concertation2007_p1_15, confiance 0,35). Géométrie retenue : le polygone OSM (162.5 × 69.6 m), dans le sigma des valeurs de 2011 (16,5 et 7,3 m) ; les dimensions documentées restent des contraintes, pas la géométrie.
- S3 : 21,5 (coupe) et 21,40 NGF (clh_patrimoine_2004_souterrain_p13_14) ; S2 : 27,0 et 27,20 NGF (p13_15). Écarts de 0,1 et 0,2 m, sous le sigma de 0,5 m : valeurs de la coupe gardées (consigne du pilote), les deux en contraintes.
- Surface : 35,5 (coupe), +35 NGF (igedd_ae_clh_2011_p4_1), relief IGN 35,1 à 36,1 aux accès. Les bouts hauts des liaisons prennent le relief au point (comme les accès déjà dans le modèle).
- Plancher de la salle : 17,6 (coupe) ; « à 17,5 m de profondeur » (deux sources) donne 17,5 à 18,0 selon le zéro : cohérent, 17,6 gardé.
- Quais RER : +12,50 NGF (Ae), 22,5 m sous le sol (deux sources) ; le modèle donne 12.41 m à cette exécution. Cette partie suit le modèle ; la contrainte est écrite pour l'ajustement.
- Appareils de l'accès Marguerite de Navarre (désaccord V3 : 4 escaliers mécaniques au total ou 4 par volée) : OSM en dessine 4 sur la volée S4-S3 et 4 sur la volée S3-surface, avec 2 ascenseurs, comme le plan de 2011 et le site du projet ; c'est ce qui est modélisé.
- Prolongements Berger et Rambuteau S3-S4 (désaccord V4) : OSM donne 2 escaliers mécaniques et 1 escalier fixe à chaque accès, comme clh_3e0e et clh_276c.
- Numéro de la Porte Berger (5 selon la signalétique de projet, 2 dans OSM) : non tranché ; les accès gardent leurs identifiants OSM.
- Faits du pôle écartés : clh_276c_p1_13, clh_38cb_p23_5, clh_3e0e_p27_6, clh_3e0e_p27_7, clh_3e0e_p27_8, clh_8e95_p15_5, clh_8e95_p15_6, clh_8e95_p15_7, clh_8e95_p15_8, clh_concertation2007_p1_18, clh_concertation2007_p2_2 (désaccord du Vérificateur ou signalétique fictive) ; 79 autres faits en désaccord, hors pôle, ne sont pas utilisés non plus.

## 5. Ce qui est supposé

- Quais M11 (osm:way:566440014, osm:way:566440015) : hors de l'extraction OSM fine du pôle. Liaison connue par clh_3e0e_p9_5, clh_concertation2007_p1_20 ; tracé supposé depuis osm:way:558799202 (level -1), rectiligne sous l'espace public (par les axes de rues : 97 m pour 46 m en ligne droite) ; 3 objets, 66 m ; `assumed` vrai, méthode heuristique, sigma 2 m au moins. Le tracé peut passer sous du bâti : non vérifié.
- Quais M7 (osm:way:330993920, osm:way:330993922) : hors de l'extraction OSM fine du pôle. Liaison connue par clh_3e0e_p9_5, clh_concertation2007_p1_20 ; tracé supposé depuis osm:way:558799202 (level -1), rectiligne sous l'espace public (par les axes de rues : 216 m pour 106 m en ligne droite) ; 3 objets, 131 m ; `assumed` vrai, méthode heuristique, sigma 2 m au moins. Le tracé peut passer sous du bâti : non vérifié.
- Sens de montée de quelques escaliers sans `inclined` et sans rattachement net : 3 cas (512295058, 630886110, 630886112) ; `inclined` contredit par les rattachements : 1.
- Niveaux déduits pour 3 escaliers sans `level` (trémie englobante ou espaces aux deux bouts) ; 56 volées tracées sur le grand axe d'un polygone d'escalier OSM sans way `steps`.

## 6. Contrôles internes à cette partie

- marche_hors_14_18_cm : 1 (('osm:way:591562330', 0.139))
- niveaux_qui_se_recouvrent : 1 ((-3.5, -3.0, 22.06, 21.5))
- Les contrôles du projet se lancent ensuite : `uv run python -m pipeline.export.canonical`, `uv run python -m pipeline.checks`, `uv run pytest tests/acceptance/test_v0.py -k "c1 or c2 or c6" -q`.

## 7. Ce qui manque, doutes, choix d'ambiguïté

- 17 bouts d'escaliers ou d'ascenseurs débouchent en surface sans entrée numérotée dans OSM (portes du Forum, trémies de rue) ; 6 liaisons finissent en cul-de-sac sous terre (espace d'arrivée absent d'OSM) : clh:centre:way:566438500, clh:centre:way:593124390, osm:node:5009327508, osm:node:8758692838@-2, osm:node:8758692838@-3, osm:node:8758692839.
- Hors de la composante de la salle, donc non exportés : 4 espaces et 26 liaisons OSM (Étienne Marcel, Pont Neuf, accès isolés) ; 54 escaliers OSM sans `level` et sans niveau déductible (voirie de surface pour la plupart) ; ascenseurs sans niveaux exploitables : node/4426707044, node/8719349085, node/9383604200, node/11745043460, way/928025310, node/8758692838, node/8758692839, way/614840613.
- Quais des lignes 7 et 11 : l'extraction OSM fine s'arrête au sud du couloir de level -1 ; mezzanines, escaliers réels et niveaux de ces deux stations manquent. Une extraction Overpass étendue au sud (place du Châtelet, quai de Gesvres) lèverait le supposé.
- Stations Châtelet : leurs `level` OSM sont lus dans la table du Forum, à 150-400 m de la coupe (sigma 1,5 m) ; aucune cote documentaire n'existe pour leurs mezzanines.
- Rapprochements possibles non inscrits dans `entity` (ENTITES.yaml ne donne pas ces objets OSM, rien n'est tranché) : way 558799202 (level -1, description OSM « Grand tapis roulant de la station Châtelet ») pour `clh_couloir_tapis_m1_m7` ; way 558799205 (level -4, « Lien entre métro et RER ») et les trottoirs roulants 567389721 et 567389722 pour `clh_couloir_m4_m7`, `clh_couloir_ferronnerie` ou `clh_tunnel_correspondance_m14` ; way 508164294 (level -4, 3 277 m², contiguë à la salle à l'ouest, 159 × 53 m) : nature non établie, trop large pour être la seule `clh_galerie_laterale`.
- L'ascenseur de la rue de la Ferronnerie (existant avant travaux, déséquipé au projet), les tours de sécurité et les escaliers pompiers ne sont pas dans OSM : non modélisés. La way OSM 1041199620 (`highway=elevator` avec `inclined`, level -4;-3, à 20 m de la salle) est modélisée comme un ascenseur vertical S4-S3 ; si c'est un ascenseur incliné, sa course est sous-estimée.
- Choix : un cheminement dans un espace passe par son centre (longueurs majorées dans les grands espaces, jusqu'à deux fois le trajet direct) ; deux espaces OSM de même niveau qui se touchent sur 1,5 m au moins communiquent (`indoor=area` est sans cloison par définition ; pour `indoor=corridor` c'est une hypothèse) ; un bout de liaison se rattache à l'espace de même niveau à moins de 0,75 m (3 m pour un bout isolé et pour les ascenseurs) ; un cheminement de niveau 0 de plus de 30 m est tenu pour de la voirie.
- Sources inaccessibles : aucune nouvelle ; aucune source nouvelle déclarée. Rien n'est tiré des axonométries ni de cartometro.
