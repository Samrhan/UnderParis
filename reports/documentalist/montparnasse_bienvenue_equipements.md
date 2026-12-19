# Documentaliste, pôle Montparnasse-Bienvenüe : équipements (2026-12-13)

Mission : équipements chiffrés du pôle (grand couloir à trottoirs roulants entre M4-M12 et M6-M13, salles aux deux
bouts, liaisons vers la gare SNCF, escaliers mécaniques, marches, niveaux nommés). Aucun commit, rien dans
`data/canonical/` ni dans les tables de `data/interim/hubs/`.

## Inventaire de départ (faits déjà au dépôt, non refaits)

- hl_055 (bulletin RATP 1968) : couloir voûté de 210 m, large de 10 à 11 m.
- hl_046 (bulletin RATP 1977) : trottoirs de 185 m, largeur 1,12 m, 0,83 m/s, 1968.
- campagne_m4_045 à 050 (Apur 2005, Wikipédia) : couloir de 185 m à 3 trottoirs ; M4 et M12 sous la place du 18-Juin ;
  plus de 500 m entre quais M4 et M6 ; M12 plus profonde que M4 ; M6 au-dessus de M13 ; 4 trottoirs neufs 2019-2021.
- m6_074, m6_079 (Bienvenüe 1906) : escalier d'accès de 3,70 m, salle des billets latérale.
- gc06_m4_041, gc06_m4_042 : cotes du profil en long de 1906 (repère non dit).
- Table `documented_connections.yaml`, entrée `montparnasse_nord_sud`.

## Ce qui a été fait

- Relecture complète des articles Montparnasse des bulletins RATP déjà au registre (1966 à 1977, recherche sur 74 PDF
  Histolab) et des pages Apur 45 à 50. Lecture des légendes du plan de 1968 sur l'image de la page (cotes écrites
  seulement, rien mesuré, rien recopié).
- Recherche web. Obtenus : 4 avis TED de la RATP sur les trottoirs roulants (plus un cinquième sans fait propre), la
  présentation SNCF 2017 du projet de modernisation de la gare (cdn.paris.fr), Wikipédia « Trottoir roulant rapide » et
  « Gare de Paris-Montparnasse », Progressive Railroading (2002), Paris Zigzag. Lecture du jeu SNCF ODbL des ascenseurs
  et escaliers mécaniques (déjà déposé par l'utilisateur).
- 60 faits (`mpb_eq_001` à `mpb_eq_060`). 58 citations vérifiées par script sur le texte du document. Deux légendes du
  plan de 1968 (mpb_eq_011, mpb_eq_012) n'ont été lues que sur l'image (OCR illisible) : `citation_verifiee: false`.

## Ce qui est écrit (principaux faits)

| Grandeur | Objet | Source, page | Fait |
|---|---|---|---|
| 3 trottoirs, bande 1,12 m, 50 m/min | couloir de 1968 | bulletin RATP 1968, PDF p. 16 | mpb_eq_001 à 003 |
| 183 m | trottoirs, légende du plan | bulletin 1968, PDF p. 17 | mpb_eq_010 |
| 183 m | trottoirs, rapport annuel 1968 | bulletin sept. 1969, PDF p. 13 | mpb_eq_019 |
| hauteur 4,50 m, 3 escaliers mécaniques | salle devant la gare - galerie des trottoirs | plan 1968, PDF p. 17 (image) | mpb_eq_011 |
| « de 1,50 m », 3 escaliers mécaniques | même liaison | bulletin mars 1969, PDF p. 12 | mpb_eq_015 |
| hauteur 3,35 m (lecture incertaine), 2 escaliers mécaniques | salle - rez-de-chaussée de la gare | plan 1968, PDF p. 17 (image) | mpb_eq_012 |
| salle ouverte le 5 mars 1969, 10 points de contrôle | salle de contrôle devant la gare | bulletin mars 1969, PDF p. 10-11 | mpb_eq_014, 018 |
| 22 marches, 3,50 m | débouché de la salle Bienvenüe | bulletin janv. 1973, PDF p. 14 | mpb_eq_022, 023 |
| couloir de 5 m de large | salle devant la gare - tour | bulletin janv. 1973, PDF p. 14 | mpb_eq_024 |
| plus de 120 marches (« plus de 7 étages ») | quai M4 - quai M6 | Apur, PDF p. 46 | mpb_eq_029 |
| 9 min | correspondance M4 - M6 | Apur, PDF p. 46 | mpb_eq_030 |
| 4 trémies | salle d'accueil du 18-Juin | Apur, PDF p. 49 | mpb_eq_033 |
| 2 x 180 m remplacés par 4 x 90 m | trottoirs, marché 2018 | TED 455518-2018, p. 2 | mpb_eq_039, 040 |
| marché conclu le 17/06/2019 (Kone) | trottoirs neufs | TED 325417-2019, p. 3 | mpb_eq_042 |
| T1, T3, T4, T5 (448 palettes) ; T2 (909 palettes) | appareils de la station | TED 53327-2022, p. 4 et 6 | mpb_eq_043, 044 |
| 11 km/h puis 9 km/h ; ~180 m ; 606 pieds | trottoir rapide (2002) | Wikipédia, Progressive Railroading | mpb_eq_045 à 052 |
| niveaux Y métro, A parvis, B mezzanine, C quais | hall Maine de la gare | SNCF 2017, PDF p. 4 | mpb_eq_054 |
| 11 escaliers mécaniques métro (-1) - niveau 0 ; 1 métro - niveau +2 ; 2 ascenseurs -1/0/2 | gare SNCF | jeu SNCF ODbL | mpb_eq_058 à 060 |

## Ce qui se contredit (gardé, non tranché)

- Longueur des trottoirs de 1968 : 185 m (textes 1968, 1970, 1973, 1975, 1977), 183 m (plan 1968, rapport 1968,
  bulletin 1969), 180 m (avis de marché 2018). Couloir : 210 m (1968), « 185 m » (Apur), « près de 200 m » (vulgarisation).
- Escaliers mécaniques entre la salle devant la gare et la galerie : « Hauteur 4,50 m » (plan) contre « de 1,50 m »
  (texte, grandeur non dite). La photo de 1969 montre des appareils longs.
- Vers la gare : 2 escaliers mécaniques (plan 1968) contre « dont un escalier mécanique » (1969).
- Mise en service : 25 ou 27 juillet 1968. Trottoirs anciens « installés en 1960 » (Wikipédia) contre 1968.
- Trottoir rapide : démonté en septembre 2009 ou en mars 2011 ; abandon annoncé en mai 2009 ou mai 2010.
- Date du couloir « fin des années 30 » (Apur, Wikipédia) : c'est le couloir primitif sous l'ancienne gare, remplacé en 1968.

## Choix d'ambiguïté

- « 1,50 m » est noté sans grandeur (hauteur ou largeur) ; confiance 0,4.
- La légende « Hauteur 335… » est lue 3,35 m (3,54 m non exclu) ; confiance 0,35.
- Le nombre d'escaliers mécaniques de la gare (11) est un décompte des enregistrements du jeu SNCF, dit comme tel.
- Le lien entre 448 et 909 palettes et des longueurs n'est pas fait (pas de palette non écrit).
- Aucune entité de `ENTITIES.yaml` ne couvre ce pôle : 15 entités proposées (préfixe `mpb_`).

## Introuvable

- Aucune profondeur ni altitude écrite du couloir, des salles ou des quais (hors profils de 1906 déjà au dépôt).
- Aucune hauteur écrite des escaliers mécaniques actuels du métro ni de la gare ; aucune dénivelée entre le couloir et
  les quais M4 / M12 ou M6 / M13.
- Nombre d'ascenseurs RATP du pôle et niveaux desservis (page IDFM refusée).
- Cotes de niveau du plan de 1968 : illisibles à la résolution du scan.

## Documents non obtenus

Liste complète dans `data/interim/document_campaign/a_telecharger_montparnasse_bienvenue.jsonl` :
pages RATP « histoire de la station » et « un jour une station » (403), actualité IDFM sur l'accessibilité de la
ligne 4 (403), livrets d'accessibilité RATP L4 (401, essayé une fois), L6, L12, L13 (401, déjà au registre), Structurae,
Le Parisien 2019, L'Express 2009, Rue89 2008 (robots.txt fermé aux agents de ce type), RGCF 2002 (aucune copie en ligne).

## Fichiers

- `data/interim/documentalist/montparnasse_bienvenue_equipements_faits.jsonl` (60 faits)
- `data/interim/new_sources/montparnasse_bienvenue_equipements.yaml` (17 sources : 9 obtenues, 8 non obtenues)
- `data/interim/document_campaign/a_telecharger_montparnasse_bienvenue.jsonl` (13 entrées)
- `data/interim/hubs/propositions/montparnasse_bienvenue.yaml` (7 propositions)
- `data/raw/ted_455518-2018/`, `ted_101772-2018/`, `ted_325417-2019/`, `ted_348424-2019/`, `ted_53327-2022/`,
  `paris_gare_montparnasse_modernisation_2017/`, `wikipedia_fr_trottoir_roulant_rapide/`,
  `wikipedia_fr_gare_de_paris_montparnasse/`, `progressiverailroading_montparnasse_walkway_2002/`,
  `pariszigzag_trottoir_roulant_montparnasse/` (fichier et `.sha256`)
