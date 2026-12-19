# Vérification du lot ordres_ecrits (ordres verticaux écrits), passage 1

Décompte : 19 candidats jugés sur 54. 19 accords, 0 désaccord, 0 invérifiable. Taux de désaccord : 0 %. Lot accepté
pour les 19 candidats jugés. Les 35 autres n'ont pas de verdict et n'entrent pas dans le calcul. Aucune correction de
rayon.

Verdicts : `reports/verification/ancrages_ordres_ecrits.json`.

## Échantillon

- Liste 1 (imposée) : or_001, or_007, or_009, or_021, or_022, or_032, or_040, or_041, or_048.
- Liste 2 (règle) : un identifiant sur cinq à partir de or_002 (or_002, or_007, …, or_052), en sautant ceux de la
  liste 1. Il en reste 8 : or_002, or_012, or_017, or_027, or_037, or_042, or_047, or_052. Pour arriver à dix, on
  applique la même règle à partir de or_004, dans l'ordre, en sautant la liste 1 : or_004, or_014 (or_009 sauté).
- Pas de tirage au hasard, donc pas de graine.

## Méthode

1. Lecture à l'aveugle. Un script n'affichait que l'identifiant, le lieu, les deux lignes triées, le rayon, les faits
   et les sources. Le sens annoncé, la clé et l'état du modèle étaient cachés. Limite : le champ `quantity` des faits
   donne souvent le sens. Pour chaque candidat, j'ai lu la phrase dans le document en cache (texte de la page
   Wikipédia, texte du PDF, OCR, ou image de la page), avec sa suite.
2. Croisements : pour chaque paire de lignes, j'ai listé tous les croisements de `crossings.parquet` avec leur
   distance au point `xy_l93`.
3. Recoupement. J'ai cherché les phrases d'ordre (dessus, dessous, sous la, passe sous) dans les lots de faits des
   mêmes lieux, et dans les articles de ligne en cache qui décrivent le même croisement.
4. Ensuite seulement : sens annoncé révélé et comparé. Les 19 lectures donnent le même sens que le candidat.

## Par candidat

Forme : ce que je lis → sens annoncé. « Wikipédia seule » veut dire : aucune référence sur la phrase, confiance moindre
(admis par la règle).

### Liste 1

- **or_001** (Madeleine, M8/M12). Revue RATP 1971 p. 27 : « la ligne n° 12 qui passe sous la ligne n° 8 » (stations,
  existant). Même phrase dans le projet de 1969 (p. 18). Génie civil 1905 (projet) : sous la ligne 8, boulevard de la
  Madeleine. Wikipédia Ligne 8 et Ligne 12 : M8 au-dessus juste avant Madeleine. Lecture : M8 au-dessus de M12.
  Annoncé : M8 au-dessus. Accord. Un seul croisement dans 250 m (70 m). Trois textes publiés avec page.
- **or_007** (Montparnasse, M6/M13). Page de la station : « le tunnel de la ligne 6 passant au-dessus de celui de la
  ligne 13 ». Les articles Ligne 6 et Ligne 13 (« franchit la ligne 6 par un passage inférieur ») concordent.
  Lecture : M6 au-dessus. Annoncé : M6 au-dessus. Accord. Wikipédia seule. Croisements à 56-57 m.
- **or_009** (Sèvres - Babylone, M10/M12). Ligne 12 : « puis au-dessus de la ligne 10 à laquelle elle donne
  correspondance à Sèvres - Babylone, après un profil en cuvette ». Lecture : M12 au-dessus. Annoncé : M12 au-dessus.
  Accord. Une seule phrase, Wikipédia seule, rien de contraire. Croisements à 22-24 m.
- **or_021** (Strasbourg - Saint-Denis, M4/M8). Page de la station : les lignes 8 et 9 « franchissent la ligne 4
  perpendiculairement et par en dessous ». L'article Ligne 4 concorde : à fleur de sol, « passant au-dessus des lignes
  8, 9 puis 3 ». La station M4 a un tablier métallique. Lecture : M4 au-dessus. Annoncé : M4 au-dessus. Accord.
  Wikipédia seule. Croisements à 19-25 m. Le modèle actuel met M8 6 m au-dessus de M4.
- **or_022** (Strasbourg - Saint-Denis, M4/M9). Même phrase, qui nomme les lignes 8 et 9. Même recoupement par
  l'article Ligne 4. Lecture : M4 au-dessus de M9. Accord. Wikipédia seule.
- **or_032** (République, M5/M9). Ligne 9, après République : « passe au-dessus des lignes 3 et 11, puis sous la ligne
  5 dont le tracé est parallèle jusqu'à Oberkampf ». Ligne 5 : « atteint République après être passée au-dessus des
  tunnels des lignes 9, 3 puis 11 ». Lecture : M5 au-dessus de M9, entre République et Oberkampf, pas sur la place.
  Annoncé : M5 au-dessus. Accord. Lieu : les quatre croisements M5/M9 sont à 236-256 m à l'est-sud-est, sur ce trajet.
  C'est bien le croisement décrit, et il n'y en a pas d'autre dans 300 m. Le libellé « place de la République » est
  approximatif. Le rayon reste juste : un rayon plus court perdrait le croisement décrit. Deux articles Wikipédia, sans
  référence.
- **or_040** (place de Clichy, M2/M13). Image de la page de La Revue électrique (1911, p. 82) : « A la place Clichy la
  ligne B passe sous la ligne 2 du Métropolitain ». Mémoires des ingénieurs civils 1904, p. 905-906 (projet) : la
  ligne passe sous les lignes concédées, « 6° Place Clichy, la ligne n° 2 ». La ligne B du Nord-Sud est l'actuelle 13.
  Lecture : M2 au-dessus. Annoncé : M2 au-dessus. Accord. Deux textes publiés indépendants. Croisements à 52-57 m.
- **or_041** (Miromesnil, M9/M13). Page de la station : quais « sur la ligne 13, en dessous du point d'arrêt de la
  ligne 9 ». Lecture : M9 au-dessus. Annoncé : M9 au-dessus. Accord. Les deux faits cités viennent de la même page :
  une seule source, Wikipédia seule. Croisements à 24-29 m.
- **or_048** (après Pereire, M3/RER C). Ligne 3 : « en pente de 40 ‰ pour passer sous la ligne d'Auteuil, actuelle
  ligne C du RER ». La partie historique dit « franchir par-dessous la ligne de chemin de fer de Petite Ceinture »
  (même emprise). Lecture : RER C au-dessus de M3. Annoncé : RER C au-dessus. Accord. Le fait m3_114 porte une pente,
  mais sa phrase établit l'ordre. Wikipédia seule. Croisements à 84-91 m.

### Liste 2

- **or_002** (Madeleine, M12/M14). Ligne 12 : « le tracé passe au-dessus du tunnel de la ligne 14 et se poursuit vers
  le nord sous la rue Tronchet ». Lecture : M12 au-dessus. Accord. Wikipédia seule. Croisements à 76-78 m.
- **or_004** (Concorde, M1/M12). La Revue électrique 1911 : remonte à la Concorde, « passe sous cette ligne [la ligne
  1] ». Van Bonn : station de la ligne 1 « à une cote supérieure ». Génie civil 1905, Mémoires 1904 et Wikipédia
  Ligne 12 concordent. Lecture : M1 au-dessus. Accord. Croisements à 52-54 m.
- **or_012** (Saint-Lazare, M3/M13). Page de la station : quais de la ligne 3 « à fleur de sol au-dessus du tunnel de
  la ligne 13 ». Mémoires 1904, p. 905 : sous « la ligne n° 3, rue Saint-Lazare, au droit de la cour de Rome ».
  Lecture : M3 au-dessus. Accord. Croisements à 41-42 m.
- **or_014** (boulevard Haussmann, M3/M9). Ligne 9 : « passe sous la ligne 3, puis au-dessus du tunnel de la ligne
  12 ». Lecture : M3 au-dessus. Accord. Wikipédia seule. Croisement à 137 m. Le suivant est à 2,7 km.
- **or_017** (rue Halévy, M7/M9). Ligne 7 : « le tracé passe au-dessus de la ligne 9 sous la rue Halévy ». Lecture :
  M7 au-dessus. Accord. Le second fait (« ligne 9, établie à plus grande profondeur ») n'est qu'une impression de
  profondeur entre stations : il ne prouve pas l'ordre au croisement. Croisements à 54-56 m.
- **or_027** (République, M3/M9). Ligne 3 : « passe au-dessous des lignes 5, 8 et 9 ». Ligne 9 : « au-dessus des
  lignes 3 et 11 ». Page République : stations 8 et 9 « au-dessus du tunnel de la ligne 3 ». Lecture : M9 au-dessus.
  Accord. Croisements à 11-32 m.
- **or_037** (gare de l'Est, M4/M5). La Revue électrique 1910 : la ligne 5 « passe au-dessus de la ligne n° 4 à la gare
  de l'Est ». Revue RATP 1975 p. 18 : la ligne 4 « les croise par en dessous ». Wikipédia : « pont » au-dessus de la
  station. Lecture : M5 au-dessus. Accord. Deux textes publiés indépendants. Croisements à 25-29 m. Un autre est à
  359 m, hors rayon.
- **or_042** (boucle d'Auteuil, M9/M10). Wikipédia EN et FR Ligne 10 : la voie 2 « passe au-dessus des voies de la
  ligne 9 » avant Michel-Ange - Auteuil. Ligne 9 : passe sous les voies sud puis nord de la boucle. Lecture : M10
  au-dessus. Accord. À noter : l'article EN met les voies 1 et 3 (côté Molitor) sous la ligne 9, contre les deux
  articles FR. Cela touche le croisement sud (353 m), hors rayon. Le seul croisement dans le rayon est à 15 m.
- **or_047** (Villiers - Malesherbes, M2/M3). Ligne 3 : « passe sous la ligne 2 par deux tunnels à voie unique ». Page
  Villiers : M3 abaissée « afin d'amorcer le passage des voies en dessous de celles de la ligne 2 ». Lecture : M2
  au-dessus. Accord. Le rayon de 450 m est large, mais il ne contient que les croisements décrits (95-98 m).
- **or_052** (Étoile, M1/M2). Mémoires 1904, OCR p. 408 : la ligne 2 Nord, au niveau de l'Étoile, « passe en dessous
  des ouvrages des lignes n° 1 et n° 2 Sud ». Lecture : M1 au-dessus. Accord. L'image en cache, page_n410.jpg, ne
  montre que des figures : lecture faite sur l'OCR. Croisements à 22-26 m.

## Contrôles transverses

- Ordre entre voies, ou impression de profondeur. Les 19 phrases retenues disent qui passe sous qui. Trois faits
  d'appoint ne donnent qu'une impression de profondeur : or_017 (« plus grande profondeur »), or_004 (Van Bonn, « cote
  supérieure ») et or_014 (Havre - Caumartin). Pour chacun, une autre phrase établit l'ordre au croisement.
- Rayons. Aucun rayon n'englobe un croisement des deux mêmes lignes que la phrase ne décrit pas. Les croisements les
  plus proches hors rayon : or_042 à 353 m pour 300, or_037 à 359 m pour 250.
- Sources contraires. Aucune trouvée dans les lots de faits ni dans les articles en cache. Seule exception : l'article
  EN sur la boucle d'Auteuil, qui porte sur un croisement hors rayon (voir or_042).
- Anciens numéros. Ligne B = 13 (or_040). Nord-Sud = 12 (or_001, or_004). Ligne 2 Nord = 2 et Ligne 2 Sud = 6
  (or_052). Ligne d'Auteuil et Petite Ceinture = RER C (or_048). Pas de confusion dans les candidats jugés.

## Tests

Commande : `uv run pytest tests/test_written_orders.py tests/test_platforms_rail.py -q`. Sortie exacte :

```
......................                                                   [100%]
22 passed in 1.37s
```

- Les deux fichiers ne sont pas suivis par Git : je ne peux pas voir d'assouplissement depuis leur création.
- Aucun test vide, aucun `skip` ni `xfail` posé.
- `test_quais_rail._real` saute si les données du modèle manquent. Elles sont présentes : rien n'a sauté.
- Tests faibles, sans être écrits pour passer quoi qu'il arrive :
  - `test_batch_only_contradicted_or_layer` accepte toute source autre que « texte » ou « ancrages », y compris
    « indetermine » ou « retire:layer_osm ».
  - `test_branche_dans_croisements_apres_topologue` compare des positions de chaînes dans le code source : il contrôle
    la structure, pas le comportement.
  - Aucun test ne contrôle, sur le lot réel, qu'un rayon n'englobe pas un autre croisement des mêmes lignes.
    `test_place_honest_radius` ne porte que sur des données synthétiques.
  - Aucun test ne vérifie que la citation soutient le sens annoncé. C'est le rôle de cette vérification.

## Rapport de l'auteur (`reports/modeler/written_orders.md`)

Le rapport n'est pas incohérent. Son bilan dit « contradiction 6, indetermine 3 ». Son tableau contient 6 lignes
« contradiction » (or_001, 021, 022, 032, 040, 048) et 3 lignes « indetermine » (or_007, 009, 041). Les « 9 » sont
6 contradictions plus 3 ordres que le modèle ne fixe pas, pas 9 contradictions. Le total tombe juste : 47 accords + 2
sans croisement + 6 + 3 = 58 ordres inventoriés. Par différence, les 54 candidats sont ces 9 plus 45 des 47 accords. Je n'ai pas vérifié un par un les
2 accords exclus (fixés, semble-t-il, par un texte du Topologue).
