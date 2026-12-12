# Chasseur de profondeurs, lot « rer » (RER A à E), 2026-12-12

## Ce qui a été fait

- Relecture par script des pages Wikipédia FR et EN en cache des 118 gares du lot et des cinq lignes, puis de
  9 pages FR supplémentaires (lignes du réseau ferré empruntées par le RER, prolongement d'Eole, article général
  du RER) et de 22 pages DE, téléchargées par `pipeline/adapters/download.py` (chemin `/wiki/`, 2,5 s).
- Wikidata : aucune P4511 sur une gare RER. Les P2044 reprennent les altitudes d'infobox de Wikipédia FR (avec deux
  erreurs de virgule : Pont de l'Alma 285, Champ de Mars 308) ; elles ne sont pas comptées comme recoupement.
- Article RGCF de 1938 sur la ligne de Sceaux, lu en entier (10 pages rendues à 200 dpi) : il ne contient pas de
  profil en long. « Profil en long » n'apparaît que dans une phrase ; les figures sont un plan de la ligne et des
  photographies. Un seul fait retenu (souterrain de 520 m sous la Cité universitaire).
- Documents du documentaliste relus pour le lot : avis Ae Eole La Défense 2015 (1 ancrage et 3 faits nouveaux),
  avis MRAe et rapport d'enquête Gare du Nord (niveaux seulement), article HAL sur Nation (rien de plus).
- Recherche web (10 requêtes) puis 24 fichiers téléchargés dans `data/raw/docs/` : 15 fiches de l'Inventaire des
  tunnels ferroviaires de France et 4 pages d'index du même site, 3 articles hébergés par icop.it (2 extraits
  de la revue Travaux, 1 de la revue de l'AFTES), un compte rendu AFGC, un diaporama IESF.
- Contrôle automatique à l'écriture : citation de 12 mots au plus, retrouvée mot pour mot dans le fichier en cache
  (page HTML, ou page du PDF), identifiants uniques. 0 erreur sur les 76 lignes.

## Volumes

| Fichier | Lignes |
|---|---|
| `data/interim/depth-hunter/rer.jsonl` | 26 ancrages |
| `data/interim/depth-hunter/rer_faits.jsonl` | 50 faits (28 dimensions et pentes, 11 profondeurs, 11 niveaux) |
| `data/interim/new_sources/chasseur_rer.yaml` | 73 entrées (59 pages Wikipédia dont 31 téléchargées par ce lot, 8 documents, 6 inaccessibles, introuvables ou écartées) |

Ancrages par ligne : RER A 0, RER B 1, RER C 15, RER D 0, RER E 10.
Par nature : 10 profondeurs sous le sol, 16 altitudes. Par objet : 3 « quai », 23 « inconnu ».

Gares couvertes par un ancrage de ce lot : Magenta, Haussmann - Saint-Lazare, La Défense (Eole), Porte Maillot
(Eole), Saint-Ouen, Boulainvilliers, Avenue Foch, Avenue Henri Martin, Neuilly - Porte Maillot, Invalides,
Pont de l'Alma, Champ de Mars - Tour Eiffel, Musée d'Orsay, Bibliothèque François Mitterrand, Paris Austerlitz,
Avenue du Président Kennedy, Pont du Garigliano, Viroflay Rive Gauche, Antony.

## Gares souterraines ou couvertes sans valeur trouvée

Ni dans ce lot ni chez le documentaliste (qui couvre Châtelet - Les Halles et Nation) :

- RER A : Auber, Charles de Gaulle - Étoile (seulement « 30 m deeper » que le métro, valeur relative gardée en
  fait), Gare de Lyon, Vincennes, La Défense (gare RATP ; seulement un puits de chantier de 23 m), Nanterre-Préfecture
  (niveaux -1 à -3 sans mètres), Nanterre-Université, Fontenay-sous-Bois, Nogent-sur-Marne, Val-de-Fontenay,
  Noisy-le-Grand - Mont d'Est, La Varenne - Chennevières.
- RER B : Gare du Nord (niveau -3 sans mètres), Saint-Michel Notre-Dame, Luxembourg, Port-Royal, Denfert-Rochereau,
  Bagneux, Sevran - Beaudottes.
- RER C : Saint-Michel Notre-Dame, Pereire - Levallois, Porte de Clichy.
- RER D : Gare de Lyon, Gare du Nord.

Pour le tronçon central des RER A, B et D, les seules valeurs publiées trouvées sont des fourchettes de tunnel
(faits) : 25 m pour Auber - Nation, 13 à 25 m pour Châtelet - Gare du Nord, 10 à 50 m pour l'ensemble du réseau.
Rosa Parks, Nanterre-La Folie et Cité Universitaire sont en surface dans le modèle : non cherchées.

## Sources inaccessibles

| Source | Diagnostic |
|---|---|
| cpdp.debatpublic.fr (débat Eole 2010 : configuration du tunnel, fonctionnalités des gares) | L'hôte ne répond pas, comme pour le documentaliste. Meilleure piste restante pour le profil d'Eole. |
| parisladefense.com (page du projet Eole) | HTTP 404. La valeur de 32 m vue dans le résultat de recherche n'est pas retenue de cette source. |
| pantin.fr (brochure Eole) | robots.txt en 403 : hôte fermé. |
| ratp.fr (pages Auber et Étoile) | 403 aux automates (diagnostic antérieur), non retenté. |
| Travaux 1971 et 1973 (Auber), AFTES 1977 (gare souterraine de Paris-Nord), AFTES 1996 et 1999 (Eole) | Références relevées, aucune copie en ligne trouvée. |
| audiala.com (Auber « 30 m sous la rue ») | Page touristique sans référence : non téléchargée, valeur non retenue. |

## Doutes

- Les 16 altitudes viennent des infobox ou de la phrase « Situation ferroviaire » de Wikipédia FR. Ni l'objet
  (rail, quai) ni le référentiel ne sont dits : objet « inconnu », sigma d'au moins 2 m. Elles sont cohérentes entre
  elles le long de la Seine (27 à 30,8 m, soit 6 à 7 m sous le sol IGN).
- Avenue du Président Kennedy (37 m pour un sol à 34,0) et Pont du Garigliano (36,9 pour 35,6) sont au-dessus du
  terrain alors que le modèle classe leurs voies « souterrain ». Les deux ancrages sont gardés pour ce contrôle.
- Haussmann - Saint-Lazare : « altitude 2 m », soit 31 m sous le sol. Plausible, mais c'est une valeur unique, sans
  objet, et la même phrase est déjà dans un fait du documentaliste (attribuée à Structurae).
- Magenta : trois lignes à 30 m, de trois pages Wikipédia qui dérivent très probablement l'une de l'autre. Seule la
  page allemande parle des quais.
- La Défense (Eole) : 32 m et 36 m coexistent, une ligne par valeur. L'avis Ae dit « plus de 36 mètres sous le
  parvis » pour les quais (borne inférieure, état projeté).
- Porte Maillot (Eole) : 30 m ici (Wikipédia pour les quais, AFGC pour « l'ouvrage »), 35 m chez le documentaliste
  (dossier de presse 2018). Non tranché.
- Saint-Ouen : « tranchée couverte de 12 m de profondeur » ; j'ai laissé l'objet « inconnu » plutôt que « radier »,
  la source ne le disant pas.
- Inventaire des tunnels ferroviaires : les « altitudes moyennes » sont rondes et deux d'entre elles contredisent
  Wikipédia (Austerlitz 18 m contre 28 m, Bibliothèque François Mitterrand 28 m contre environ 35 m). Mises en
  faits avec une confiance de 0,3, pas en ancrages.
- Pente du RER B sous la Seine : 4 % (article Gare du Luxembourg) ou 45 mm/m (article du prolongement d'Eole).
  Les deux sont gardées.
- Gare souterraine de Paris-Nord « 24 m de large sur 70 m de long » : la longueur est douteuse (confiance 0,5).

## Choix d'ambiguïté

- Altitudes d'infobox gardées seulement pour les gares que le modèle classe en souterrain ou en couvert, plus
  Antony et Viroflay Rive Gauche (en tranchée d'après l'écart au sol). Les gares de surface sont écartées.
- Une traduction de la même phrase (Magenta en anglais) n'est pas répétée ; elle est signalée dans la note.
- « Environ 35 mètres » (Bibliothèque François Mitterrand) : résolution prise à 2,5 m.
- Valeurs relatives (Étoile « 30 m deeper », La Défense « 12 mètres sous le dernier niveau de parkings ») : faits,
  pas ancrages.
- `ENTITIES.yaml` ne contient que des entités `clh_` : `entity` est nul dans les ancrages, `entities` vide dans les
  faits, et l'entité proposée est notée.
- Le fichier de statut en erreur de cpdp.debatpublic.fr n'a pas été supprimé ; une seule nouvelle lecture de son
  robots.txt, sans réponse.
- Le dossier de travail temporaire est partagé entre agents : un de mes scripts y a été écrasé par un autre agent
  en cours de route. Sans effet sur les sorties (scripts refaits dans un sous-dossier).

## entites_proposees

`gdn_gare_magenta`, `gdn_gare_souterraine_rer`, `stl_gare_haussmann_saint_lazare`, `def_gare_eole_cnit`,
`def_puits_chantier_rer_a`, `eole_gare_porte_maillot`, `saint_ouen_gare_rer_c`, `etoile_gare_rer_a`,
`nation_gare_rer_a`, `nanterre_prefecture_gare`, `rer_a_tunnel_auber_nation`,
`rer_bd_tunnel_chatelet_gare_du_nord`. Les cinq premières du documentaliste sont reprises telles quelles.

## Pistes non suivies

- Diaporama IESF 2020 (coupes de la gare Eole sous le CNIT) et figures 8 et 9 de l'avis Ae 2015 : images non lues.
- Inventaire des tunnels ferroviaires : départements 93 et 94 non explorés ; fiche 75101.1 (22 pages sur le réseau
  RER souterrain) lue par mots-clés seulement.
- rer-eole.fr (accessible selon le documentaliste) : non exploré, faute de temps.
- L'extrait de Travaux n° 916 (2015) porte sur la station de métro Porte de Clichy (ligne 14), avec une nappe à
  8 m de profondeur (24 m NGF) : à passer au lot M10-M14.
