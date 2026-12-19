# Lot etoile_bulletins_1967_1968 : transformation de la station Étoile (bulletins RATP 1967-1968)

Sources (registre `SOURCES.yaml`, les trois identifiants existent) : `histolab_ratp_per001_196712` (déc. 1967, 48 p.),
`histolab_ratp_per001_196803` (mars-avril 1968, 40 p.), `histolab_ratp_per001_196811` (nov.-déc. 1968, 48 p.).
Documents sous droits : faits seuls, `republiable: non`, aucune image reproduite.

Sortie : `data/interim/document-reader/etoile_bulletins_1967_1968.jsonl` (32 faits, `etb67_001` à `etb67_032`) et
`data/interim/document-reader/etoile_bulletins_1967_1968_entites.yaml` (6 entités proposées, 9 reprises).
Images de travail (200 dpi, zoom 600 dpi sur une date) dans `data/interim/document-reader/etoile_bulletins_1967_1968_work/`
(ignoré par Git, vérifié avec `git check-ignore`).

## Méthode

- Couche texte des trois PDF extraite en entier (PyMuPDF) ; recherche de « toile », « Wagram », « Friedland », « Carnot »,
  « profondeur », « NGF », « sous le sol », « cote ».
- Pages rendues à 200 dpi et lues à l'image : 196712 p. 5, 6, 8, 14, 15 ; 196803 p. 11 ; 196811 p. 10, 15, 16.
  Pages lues au texte seulement (mention isolée d'Étoile) : 196712 p. 9 ; 196811 p. 23.
- Numéros de page : `page` = page du PDF ; `printed_page` = folio imprimé.
- Citations contrôlées par script contre la couche texte de la page (12 mots au plus, toutes retrouvées).
- `entites: []` partout : ENTITES.yaml ne contient aucune entité d'Étoile. Identifiants dans `proposed_entities`, `from`, `to`.

## Pages lues et contenu

| Source | PDF p. (folio) | Contenu Étoile |
|---|---|---|
| 196712 | 5 (3) | Avancement du RER : tunnel continu de plus de 6 km « comportant la future station ÉTOILE » ; carte schématique de la ligne |
| 196712 | 6 (4) | « 4. STATION ÉTOILE » : gros oeuvre 225 x 21 x 8,50 m terminé en juin 1966 ; accès et salles de billets en travaux |
| 196712 | 8 (6) | Photographie « Station Etoile » (voûte du RER en chantier), sans cote ni échelle |
| 196712 | 9 (7) | Navettes La Défense - Étoile annoncées pour l'automne 1969 |
| 196712 | 14-15 (12-13) | Article « Transformation progressive de la station Étoile (lignes 1, 2 et 6) » ; deux photographies |
| 196803 | 11 (9) | Brève « Transformation de la station Étoile » : escalier mécanique de 3,20 m (2 avril 1968) |
| 196811 | 10 (8) | Avancement du RER : escaliers mécaniques et aménagement de la station Étoile en cours ; mise en service fin 1969 ; carte schématique |
| 196811 | 15-16 (13-14) | Brève « Transformation de la station Étoile » : couloir côté Dauphine, deux escaliers mécaniques de 3,50 m ; photographie |
| 196811 | 23 (21) | Conseil d'administration : marchés pour deux ouvrages de ventilation de la station RER Étoile |

## Figures

| Source, page | Titre ou légende | Nature | Coté | Échelle écrite |
|---|---|---|---|---|
| 196712 p. 5 | « État d'avancement des travaux » | carte schématique de la ligne Est-Ouest (stations nommées, Étoile comprise) | non | non |
| 196712 p. 8 | « Station Etoile. » | photographie de la voûte en chantier | non | non |
| 196712 p. 14 | « Station Etoile - Installations provisoires des nouveaux couloirs de correspondance. » | deux photographies : un escalier fixe à main courante, panneaux « Directions Porte Dauphine / Nation par Barbès Rochechouart », « Direction Pont de Neuilly » ; un débouché voûté de couloir | non | non |
| 196811 p. 10 | « Ligne régionale Est-Ouest » (état au 30 septembre 1968) | carte schématique | non | non |
| 196811 p. 15 | « Station Etoile. Escaliers mécaniques à l'usage des voyageurs en provenance de la ligne n° 2… » | photographie de deux escaliers mécaniques côte à côte | non | non |

Aucun plan ni aucune coupe d'Étoile dans les trois numéros. Aucune mesure sur dessin n'a donc été faite (D-015 sans objet).
Hors sujet mais signalé : 196803 p. 10-11, plan non coté et sans échelle « Élargissement du quai du terminus Nation L. 2 »
(quai porté de 2,50 à 3 m, puis 9 m sur la partie de stationnement ; nouvel escalier de 3 m de large pour la correspondance RER) ;
ce n'est pas une coupe cotée : aucun fait relevé.

## Cotes, profondeurs et dimensions écrites

| Fait | Valeur | Objet tel qu'écrit | Repère tel qu'écrit | Source, page | État |
|---|---|---|---|---|---|
| (hl_053, non dupliqué) | 15 m | « station de la ligne n° 2 » | « en dessous du niveau du sol » | 196712 p. 14 | existant ; lecture confirmée |
| etb67_012 | 25 m | « station nouvelle du Réseau Express Régional » | « en dessous du sol » | 196712 p. 14 | projete (gros oeuvre fait, station fermée) |
| etb67_005 | sans valeur | station de la ligne n° 1 | « à faible profondeur sous la chaussée » | 196712 p. 14 | existant |
| etb67_001 | 225 m | gros oeuvre de la station Étoile (longueur) | - | 196712 p. 6 | existant (ouvrage brut) |
| etb67_002 | 21 m | idem (largeur) | - | 196712 p. 6 | existant |
| etb67_003 | 8,50 m | idem (hauteur) | non écrit | 196712 p. 6 | existant |
| etb67_011 | 90 m | quais de la ligne n° 1 (allongement 1962-1963) | - | 196712 p. 14 | existant |
| etb67_023 | 3,20 m | élévation d'un escalier mécanique, quai M2 direction Nation vers M1/M6 | - | 196803 p. 11 | existant (2 avril 1968) |
| etb67_027 | 3,50 m | élévation de deux escaliers mécaniques en parallèle, quai M2 direction Dauphine vers M6/M1 | - | 196811 p. 15 | existant (novembre 1968) |

Désaccords à garder : gros oeuvre 225 x 21 m (1967) contre 228 x 30 m (hl_019, 1971) ; 21 m correspond à la portée de voûte
de 1971. La profondeur de 25 m (1967, objet « station ») et hl_018 (1971, « rail à 25 m sous le sol ») ont la même valeur.

Déduction, sans valeur dans le .jsonl (etb67_025, etb67_030) : les escaliers mécaniques réduisent « à peu près de moitié »
la dénivelée. Dénivelée totale quai M2 - niveau M1/M6 de l'ordre de 6,4 m (côté Nation) à 7 m (côté Dauphine). Ce n'est
pas une cote, et les repères ne sont pas écrits.

## Liaisons

| Fait | De | Vers | Moyen | Longueur | Niveau, dénivelée | État |
|---|---|---|---|---|---|---|
| hl_054 (non dupliqué) | quais M1 et M6 | salle des billets avenue Wagram | couloirs passant au-dessus des voies | non écrite | au-dessus des voies | existant (1962-1963) ; lecture confirmée |
| etb67_014 | quais M1 et M6 (« stations supérieures ») | quai M2 direction Nation (« station inférieure ») | plusieurs escaliers fixes et couloirs à sens unique | non écrite | non écrite | existant (oct.-nov. 1967) |
| etb67_015 | quai M2 direction Dauphine | M1/M6 (déduit) | escaliers fixes | non écrite | non écrite | projete (janvier 1968) |
| etb67_018 | accès Hoche - Friedland | quais M1 et M6 | « vastes couloirs » passant par-dessus les voies | non écrite | au-dessus des voies | existant (provisoire, 1967) |
| etb67_021 | quais M2 | M1/M6 | escaliers mécaniques | - | - | projete (1967) ; réalisé en 1968 (etb67_023, 027) |
| etb67_022 | non situé | non situé | couloir et escalier fixe (photographies) | - | - | existant (provisoire), observation_image |
| etb67_023 | quai M2 direction Nation | stations M1 et M6 | 1 escalier mécanique | - | élévation 3,20 m | existant (2 avril 1968) |
| etb67_024 | quais M2 | M1/M6 | 4 escaliers mécaniques en tout | - | - | projete (3 réalisés d'après ces bulletins) |
| etb67_026 | quai M2 direction Dauphine | M1/M6 | nouveau couloir | non écrite | non écrite | existant (« 23 » ou « 20 » novembre 1968) |
| etb67_027, 028 | quai M2 direction Dauphine (par le couloir etb67_026) | M6 direction Nation ; M1 directions Neuilly et Vincennes | 2 escaliers mécaniques en parallèle | - | élévation 3,50 m | existant (novembre 1968) |

Aucune liaison écrite entre le RER et les lignes 1, 2, 6 : les bulletins annoncent les « accès et correspondances » de la
station RER sans les décrire.

## Salles et accès

- Avant 1966 : deux accès principaux (etb67_008) : Wagram - Carnot, avec salle des billets (etb67_009) ; Hoche - Friedland,
  sans bureau de vente (etb67_010). Existant à l'époque, remanié ensuite.
- 1967 : accès Hoche - Friedland rouvert après quelques mois de fermeture, « dimensions largement accrues », aménagement
  provisoire (etb67_017, existant).
- Projet 1967 : nouvelle salle de distribution des billets à Hoche - Friedland (etb67_019), l'ancienne salle (Wagram)
  réservée à la sortie (etb67_020). Projet : ces bulletins ne disent pas ce qui a été construit ; rapprochement possible
  avec la salle Friedland actuelle, non établi.
- Projet 1967 : quai M1 direction Vincennes débarrassé des escaliers qui en réduisaient la largeur sur plus du quart de sa
  longueur (etb67_016).
- Novembre 1968 : nouveau débouché sur le quai M1 direction Neuilly (etb67_029, existant).
- Station RER : « accès et salles de distribution de billets » en travaux (etb67_004, projete) ; escaliers mécaniques en
  cours d'installation (etb67_031) ; deux ouvrages de ventilation approuvés (etb67_032). Noms, niveaux, dimensions non écrits.

## Absent ou illisible

- Absent : toute cote NGF ; toute cote de rail, de quai, de salle ou de mezzanine pour M1, M6 ou le RER ; tout plan ou
  toute coupe d'Étoile ; toute longueur ou largeur de couloir ; tout nombre d'accès de surface après travaux, avec rues ou
  numéros ; tout trottoir roulant ; tout ascenseur ; les noms des salles du RER (Friedland, Carnot, etc.) ; toute coupe
  cotée d'Auber ou de Nation.
- Douteux : la date de mise en service du couloir côté Dauphine (196811 p. 15) est « 23 » selon la couche texte ; à
  l'image (600 dpi), le second chiffre est mal imprimé : lectures possibles 20 ou 23. Non tranché.
- Coquille imprimée : titre de 196811 p. 15, « LIGNES N° 1, 5 ET 6 » au lieu de 1, 2 et 6 (le texte parle de la ligne 2).
- Repère non écrit : hauteur de 8,50 m (radier, quai ou rail jusqu'à la voûte ?) ; objet de la profondeur de 25 m
  (« station »).

## Choix d'ambiguïté

- Station RER en 1967-1968 : gros oeuvre achevé, station fermée. Dimensions de l'ouvrage brut notées `existing`,
  profondeur et équipements notés `projected`.
- « Salle actuelle » (196712 p. 15) rattachée à la salle Wagram : c'est la seule salle de billets citée p. 14 (confiance 0,65).
- « Quai direction Neuilly » de 1968 rapproché de `etoile_quai_m1_vers_defense` (même quai, terminus changé), à confirmer.
- Les phrases de hl_053 et hl_054 n'ont pas été dupliquées. Les faits voisins de la même page (faible profondeur M1,
  juxtaposition, perpendicularité de M2, quais de 90 m) sont relevés à part : ces faits sont seulement paraphrasés en note de hl_053.
