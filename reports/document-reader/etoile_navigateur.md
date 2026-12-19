# Lot etoile_navigateur : trois pages web sur la gare RER A de Charles de Gaulle - Étoile

Sources (fiches dans `data/interim/new_sources/navigateur_etoile.yaml`, obtenues par l'agent principal dans le
navigateur intégré, D-025) :
- `navigateur_ratp_renouveau_etoile` : page RATP sur la rénovation (modifiée le 15 janvier 2026), `page.txt` et
  capture d'écran du schéma `image_146_capture_ecran.jpg` (800 x 492 px).
- `navigateur_ratp_ascenseurs_etoile` : état des ascenseurs du RER A (13/12/2026, 20:23).
- `navigateur_bonjour_ratp_gare_etoile` : fiche Bonjour RATP de la gare (extrait).

Documents sous droits, licence non précisée : faits seulement, `republiable: non`, aucune image reproduite, aucun tracé
recopié, aucune mesure ni coordonnée prise sur le schéma (schéma sans échelle, D-015).

Sorties : `data/interim/document-reader/etoile_navigateur.jsonl` (50 faits, `etnav_001` à `etnav_050`) et
`data/interim/document-reader/etoile_navigateur_entites.yaml` (18 entités reprises, 9 proposées).
Images de travail (recadrages agrandis de la capture) dans `data/interim/document-reader/etoile_browser_work/`,
ignoré par Git (vérifié avec `git check-ignore`). Aucun accès réseau, rien de modifié dans `data/raw/`.

## Méthode et choix

- Textes lus en entier ; citations (12 mots au plus) contrôlées par script contre `page.txt` (toutes retrouvées).
  `page: null`, le fichier est dans le champ `file`.
- Schéma : capture lue entière puis en recadrages agrandis 3 et 5 fois (PyMuPDF). Faits `observation_image`, sans
  valeur ; citation = libellé écrit sur le schéma quand il y en a un, sinon `null`.
- État : les salles et liaisons du schéma et du texte sont `existing` (la page décrit la rénovation et la fermeture
  d'accès qui existent, pas des espaces nouveaux) ; les travaux et fermetures futurs sont dits dans les notes, ou
  `projected` quand le fait est le chantier lui-même (5 février 2026, salle Friedland 2029-2030). Les pastilles et leur
  rapprochement avec le calendrier : `unknown`.
- Entités : `entites: []` (ENTITES.yaml n'a aucune entité d'Étoile), identifiants dans `proposed_entities`.
  « espace Wagram » et « SALLE WAGRAM » = même objet (choix consigné) ; « salle des échanges Carnot » = alias de la
  salle Carnot.

## Le schéma décrit en mots

Une bande horizontale représente les deux quais et les voies du RER A. Le libellé « QUAI EST DIRECTION
Boissy-Saint-Léger Marne-la-Vallée Chessy » désigne le quai du haut ; « QUAI OUEST DIRECTION Saint-Germain-en-Laye
Cergy Poissy » celui du bas ; le logo RER A est au milieu de la bande. Trois ensembles colorés s'y raccordent, chacun
autour d'une salle nommée : vert (salle Carnot) à gauche, bleu (salle Wagram) à droite du milieu, rouge (salle
Friedland) au-delà de l'extrémité droite des quais. Les trois salles sont dessinées du côté du quai est ; aucune du
côté du quai ouest. Un long couloir fait le tour du dessin par le haut, de la salle Carnot à la salle Friedland.
Cinq pastilles numérotées 1 à 5 désignent des parties du dessin.

Deux conventions graphiques sans légende : certains couloirs sont dessinés **par-dessus** la bande des voies (les
couloirs directs vert foncé, vert clair et bleu vers le quai ouest), d'autres sont **interrompus** par elle (les
boucles aux extrémités de chaque ensemble). Le dessin ne dit pas en mots quel couloir passe au-dessus ou au-dessous
des voies : non tranché.

Ce que le schéma ne porte pas (vérifié sur les agrandissements) : titre, légende des couleurs et des pastilles,
échelle, nord, niveaux, cotes, ascenseurs, sorties, quais des lignes 1 et 6 (non nommés), distinction escaliers fixes
/ mécaniques. Il ne dit pas quelle extrémité des quais est à l'est : orientation non déduite.

## Salles

| Salle | Libellé | Position relative sur le schéma | Liaisons dessinées |
|---|---|---|---|
| Carnot | SALLE CARNOT (pastille 3) | côté quai est, au droit de la partie gauche des quais, hors de la bande | quai est (escaliers puis couloir puis escaliers le long du quai) ; quai ouest (deux couloirs dessinés par-dessus les voies, deux groupes d'escaliers le long du quai) ; couloir périphérique (flanc gauche et haut de la salle). Deux traits gris non légendés traversent la salle dans sa longueur. |
| Wagram | SALLE WAGRAM | côté quai est, au droit de la partie droite des quais, entre le milieu (logo) et le groupe Friedland ; entre les quais du RER et les « Quais M2 » | Quais M2 (trois couloirs, sans escalier) ; quai ouest (escaliers dans la salle, couloir par-dessus les voies, escaliers le long du quai) ; côté quai est : couloir (pastille 2) qui longe le quai sans escalier dessiné. Pas de liaison au couloir périphérique. |
| Friedland | SALLE FRIEDLAND (pastille 5) | au-delà de l'extrémité droite des quais, à hauteur des voies, un peu côté quai est | quai ouest (grand escalier, bloc, couloir, escaliers le long du quai) ; côté quai est : second escalier puis couloir longeant le quai, sans escalier le long du quai ; couloir périphérique (dernière partie rouge) ; couloir sortant à l'opposé des quais, extrémité ouverte non nommée. |

Ordre le long des quais (gauche à droite du dessin) : Carnot, milieu (logo RER A), Wagram, Friedland.

## Liaisons

| De | Vers | Moyen (dessin ou texte) | État | Faits |
|---|---|---|---|---|
| salle Carnot | quai est | escaliers, couloir, escaliers le long du quai | existant | etnav_009 |
| salle Carnot | quai ouest | couloirs par-dessus la bande des voies, deux groupes d'escaliers | existant | etnav_010 |
| quai est (côté) | quai ouest (côté) | boucles de l'ensemble Carnot interrompues par les voies (dessus/dessous non dit) | existant | etnav_011 |
| salle Wagram | quais M2 | trois couloirs, aucun escalier dessiné | existant | etnav_012 |
| salle Wagram | quai ouest | escaliers dans la salle, couloir par-dessus les voies, escaliers | existant | etnav_013 |
| salle Wagram | quai est | couloir longeant le quai, sans escalier : non lisible | existant (confiance 0,4) | etnav_014 |
| salle Friedland | quai ouest | escaliers, couloir, escaliers le long du quai | existant | etnav_015 |
| salle Friedland | quai est | escaliers puis couloir longeant le quai, sans escalier : non lisible | existant (0,45) | etnav_016 |
| salle Carnot | salle Friedland | long couloir périphérique (vert clair, gris, rouge), sans nom | existant | etnav_017 |
| salle Friedland | (non dit) | couloir à extrémité ouverte | existant | etnav_018 |
| ligne M2 | quais est et ouest | « accès de correspondance », espace Wagram ; fermé en 2025 | existant | etnav_023 |
| salle Carnot | métro (lignes non dites) | correspondances ; rénovation 2026-2029 | existant | etnav_025 |
| salle Carnot | quais est et ouest | accès ; fermeture 2027-2029 | existant | etnav_026 |
| gare RER | lignes 1 et 6 | principaux couloirs de correspondance ; fermeture à partir du 1er avril 2026 | existant | etnav_029 |
| quai ouest | vers M1 et M6 | ascenseur au milieu du quai | existant | etnav_034, 035 |
| sortie 3 Avenue Hoche | sortie 2 Avenue de Friedland | couloir | existant | etnav_050 |

Groupes d'escaliers hachurés comptés (observation, sans valeur dans le fait) : vert 6, bleu 2, rouge 3, total 11 ;
aucun côté Quais M2. Escaliers le long du quai est : un seul groupe (vert foncé, ensemble Carnot) ; le long du quai
ouest : quatre (vert foncé, vert clair, bleu, rouge).

## Pastilles 1 à 5

1 : bande des quais, partie gauche. 2 : couloir bleu longeant le quai est. 3 : salle Carnot. 4 : couloir vert clair de
l'ensemble Carnot côté quai est. 5 : salle Friedland. **La légende manque** (ni sur le schéma ni dans le texte). Le
texte placé sous l'image énumère cinq étapes non numérotées dont l'ordre et les objets concordent (quais 2019-2024 ;
espace Wagram 2025 ; correspondances depuis la salle Carnot 2026-2029 ; accès aux quais au niveau de la salle Carnot
2027-2029 ; salle Friedland et couloir urbain 2029-2030) : rapprochement noté comme hypothèse (etnav_020, confiance
0,45), non écrit par la source.

## Texte de la page de rénovation

| Fait | État | Fait n° |
|---|---|---|
| 2019-2024 : réaménagement des quais et des accès | existant (achevé) | etnav_022 |
| 2025 : fermeture de l'accès de correspondance ligne M2 - quais est et ouest (rénovation de l'espace Wagram) | liaison existante | etnav_023, 024 |
| 2026-2029 : rénovation de correspondances métro depuis la salle Carnot et d'une partie des accès RER | liaison existante, travaux projetés | etnav_025 |
| 2027-2029 : fermeture des accès aux quais est et ouest au niveau de la salle des échanges Carnot | liaison existante, fermeture projetée | etnav_026 |
| 2029-2030 : réaménagement de la salle Friedland et de la dernière partie du couloir urbain | projete | etnav_027 |
| à partir du 5 février 2026 : fermeture d'une partie des accès aux quais du RER | projete (annonce) | etnav_028 |
| à partir du 1er avril 2026 : fermeture des principaux couloirs de correspondance vers les lignes 1 et 6 | liaison existante | etnav_029 |
| 15 500 m² dédiés aux voyageurs (périmètre non défini) | existant, résolution 50 m² | etnav_030 |

## Ascenseurs (page RATP, 13/12/2026)

| Emplacement écrit | État affiché | Entité | Fait |
|---|---|---|---|
| depuis l'avant du quai direction Boissy-St-Léger / Marne-La-Vallée (destination non écrite) | donnée indisponible | etoile_ascenseur_rer_est_avant | etnav_031 |
| dans la salle d'échange entre les différents quais du RER A, à côté de « Croquemie » | disponible | etoile_ascenseur_salle_echanges | etnav_032 |
| pour accéder à la sortie 5 (Avenue Carnot), au bout d'un couloir, à gauche d'un poste de renseignement | disponible | etoile_ascenseur_carnot | etnav_033 |
| depuis le milieu du quai direction Saint-Germain / Cergy, sur le chemin des lignes M1 et M6 (« Direction : Ouest ») | disponible | etoile_ascenseur_rer_ouest_milieu | etnav_034, 035 |

## Sorties et toilettes (Bonjour RATP)

Sorties : 1 Champs-Élysées ; 2 Avenue de Friedland ; 3 Avenue Hoche ; 4 Avenue de Wagram ; 5 Avenue Carnot ; 6 Avenue
de la Grande Armée ; 7 Rue de Presbourg ; 8 Avenue Foch ; 9 Rue Beaujon (etnav_036 à 045). Correspondances : métro 1,
2, 6 (etnav_046).

Toilettes (toutes payantes) : sortie avenue Carnot, après la ligne de valideurs en venant de l'extérieur (non
accessibles, etnav_047) ; près du point de vente Information, sortie avenue des Champs-Élysées, après les valideurs
(accessibles, etnav_048) ; en entrant par la sortie 3 Avenue Hoche, dans le couloir menant vers la sortie 2 Avenue de
Friedland (non accessibles, etnav_049) ; d'où la liaison couloir sortie 3 - sortie 2 (etnav_050). Le plan lié est un
plan de quartier (non déposé), sans espace souterrain.

## Confirmations et contradictions avec les faits déjà relevés

Confirmations :
- etoile_int_f047 (salle des échanges Friedland - quai ouest) : le schéma relie la salle Friedland au quai ouest par
  escaliers (etnav_015).
- etoile_int_f048 (salle Carnot - quai M1) : le texte cite des correspondances métro depuis la salle Carnot (etnav_025) ;
  le schéma ne nomme pas les quais M1.
- etoile_int_f049, f051 : mêmes ascenseurs, mêmes emplacements (etnav_033, 034) ; f050 et f052 : mêmes emplacements
  (etnav_031, 032).
- etoile_int_f053 (couloirs RER vers M1 et M6, fermeture au 1er avril 2026) : même fait, source RATP (etnav_029).
- etoile_int_f054 (couloir urbain, dernière partie avec la salle Friedland, 2030) : même fait, source RATP (etnav_027).
- etoile_int_f023 (rénovation des quais 2019-2024) : concorde (etnav_022).
- etoile_int_f013 (9 accès, Wikipédia FR) : neuf sorties numérotées 1 à 9 (etnav_036) ; noms des accès 2 (Friedland) et
  5 (Carnot) identiques.
- etoile_int_f003, f004 (quais M2 sous le début de l'avenue de Wagram) : la salle Wagram est la salle reliée aux Quais
  M2 sur le schéma (etnav_012), cohérent sans le prouver.

Contradictions ou écarts :
- etoile_int_f021 (11 accès, Wikipédia EN) : Bonjour RATP en liste 9. Écart déjà connu (numérotations), gardé.
- etoile_int_f050 : la destination « M1, M6, sorties 5 à 8 » et la lecture « avant = extrémité est » ne figurent pas
  sur la page RATP, qui ne donne que « depuis l'avant du quai ». Non contradictoire, non confirmé.
- etoile_int_f052 (« salle d'échange » unique, entité etoile_salle_echanges_rer) : la page de rénovation emploie
  « salle des échanges » pour Carnot, le blog de f047 pour Friedland, et le schéma montre trois salles reliées aux
  deux quais. La « salle d'échange » de l'ascenseur est l'une d'elles ou une autre : non identifiée. Le terme
  paraît générique ; l'entité etoile_salle_echanges_rer risque de doubler une des trois salles (non fusionné).
- etoile_int_f052 suppose la salle d'échange « probablement au-dessus des voies » : le schéma est dessiné en plan,
  sans niveaux ; les couloirs franchissant la bande des voies y suivent deux conventions sans légende. Ni confirmé
  ni contredit.
- etb67_009, etb67_020, hl_054 (salle des billets de l'avenue de Wagram, 1962-1967, reliée à M1/M6 par des couloirs
  au-dessus des voies) : la salle Wagram du schéma est reliée à M2 et au RER. Même nom, rôles différents ; pas
  d'élément pour les fusionner.
- etb67_010, etb67_017 (accès Hoche - Friedland de 1967) : aujourd'hui deux sorties distinctes (3 Hoche, 2 Friedland)
  reliées par un couloir (etnav_050), compatible avec un accès commun agrandi ; non écrit.
- etb67_019 (nouvelle salle de billets Hoche - Friedland, projet 1967) et etoile_int_f045 (« Salle des Billets
  Friedland-Champs Élysées ») : la salle Friedland existe sur le schéma ; lien avec ces projets non écrit.
- histolab_rer_a_coupes : hlra_016 (empilement M1/M6, M2, RER, collecteur) et hlra_013 à 015 (coupe de la voûte) ne
  se recoupent pas avec un schéma en plan sans niveaux ; hlra_062 (1977 : 25 escaliers mécaniques intérieurs, 6 à
  l'air libre) n'est pas comparable aux 11 groupes hachurés, qui ne distinguent pas fixes et mécaniques.

## Ce que ces pages ne disent pas

- Aucune profondeur, altitude, niveau ni hauteur de salle ; aucune dimension sauf la surface globale de 15 500 m²
  (périmètre non défini).
- Ni échelle, ni nord, ni légende sur le schéma ; aucune extrémité des quais n'y est dite est ou ouest.
- Passage des couloirs au-dessus ou au-dessous des voies : non écrit.
- Accès au quai est depuis les salles Wagram et Friedland : pas d'escalier dessiné le long de ce quai.
- Nom et destination du long couloir périphérique ; destination du couloir sortant de la salle Friedland et de
  l'extrémité gauche du couloir périphérique.
- Objet des deux traits gris non légendés dans la salle Carnot.
- Emplacement des sorties et des ascenseurs par rapport aux salles ; quelle salle est la « salle d'échange » de
  l'ascenseur ; destination de l'ascenseur de l'avant du quai est.
- Nature des escaliers (fixes ou mécaniques) et leur nombre exact de volées.
