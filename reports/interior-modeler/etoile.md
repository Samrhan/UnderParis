# Modeleur d'intérieurs : Charles de Gaulle - Étoile, puis Auber (salles documentées, correspondances)

Produit le 2026-12-13. Rejouable : `uv run python -m pipeline.export.hub_interiors`. Aucun accès réseau, rien dans
`data/raw/`, `data/canonical/` et `pipeline/inference/` non modifiés. Aucune source nouvelle (tous les faits étaient déjà
extraits et contrôlés) : pas de fichier dans `data/interim/new_sources/`.

## Ce qui a été fait

1. **Mécanisme « salle documentée par un texte »**, réutilisable pour d'autres pôles :
   - table versionnée `data/interim/hubs/documented_halls.yaml` (règles en en-tête : existence, nom, date et
     dimensions écrites citent leurs faits ; position, orientation, emprise type et niveau sont supposés et dits tels) ;
   - `pipeline/export/hub_interiors.py` : `documented_halls()` (chargement, faits contrôlés), `halls_doc()`
     (placement), appelée après la règle d'existence de D-019 (une salle documentée ne crée jamais à elle seule un
     intérieur). Chaque salle est un polygone au plancher (`type` salle, `assumed` vrai, `doc_id`, `doc_text`,
     `doc_part` « écrit : … ; supposé : … », `fact_id`, `source_id`) et un nœud `hall` du graphe piéton ;
   - trois placements : `long` (salle accolée à la bande des quais de référence, du côté de la sortie du même nom, au
     droit de celle-ci), `at_beyond` (au-delà du bout des quais le plus proche de la sortie, sur leur axe), `footprint_platforms`
     (salle dans la même voûte que les quais : emprise = rectangle des quais du modèle, ou une partie centrée ou calée à
     un bout) ; niveau soit par un level supposé (échelle des niveaux du pôle, méthode `heuristic`), soit écrit
     relativement au quai (écart de deux cotes d'une même figure ajouté à l'altitude des quais du modèle, méthode
     `floor_level_converted`, aucun repère converti) ;
   - contrôles écrits au rapport, jamais forcés : ordre écrit le long des quais, côté commun, voies du modèle sous la
     salle avec moins que la garde de 4,4 m au-dessus du rail.
2. **Table des correspondances** (`data/interim/hubs/documented_connections.yaml`) : nouveaux genres de bouts
   (`hall`, `access` = sortie du modèle par son nom et son numéro, `quai: proche | oppose` relatif à la salle de l'autre
   bout), `assumed_floor_level` (level supposé, dit supposé), `written_height_differences_m` (annotation, jamais imposée),
   `existence: deduite` (avec la déduction écrite), `distinct` (ouvrage superposé tracé même si déjà relié), `gallery`
   (nom du palier), `stairs_extremity` (escaliers de dénivelée écrite au bout du palier, position supposée). Une
   entrée dont un bout est une salle ou une sortie est tracée même si ses bouts sont déjà reliés ailleurs. Une entrée à
   bout salle ou sortie ne sert jamais de preuve aux liaisons génériques entre lignes.
3. **Carte** : `pipeline/export/tiles.py` exporte `doc_part` (clé `dp`) ; la fiche (`viewer/src/main.ts`) ajoute la
   rubrique « Écrit / supposé » et, pour une salle documentée, ne dit plus « étage OpenStreetMap » ni « plancher déduit
   de l'étage OSM ». Le texte d'une salle n'est plus suffixé « tracé supposé ».
4. **Tests d'abord** : `tests/test_documented_halls.py` (8 tests) et `tests/test_documented_auber.py` (5 tests), vus
   en échec avant le code (4 échecs et 4 erreurs, puis 5 échecs). Un test existant n'a pas été modifié. Deux
   corrections de mes propres tests nouveaux avant qu'ils passent : côté d'une salle « au-delà » (gardé = côté de la
   sortie, code et non test changé) et comptage des mezzanines limité aux objets `hall` (le test comptait aussi leurs
   liaisons).

## Charles de Gaulle - Étoile

### Objets avant / après

| | avant | après |
|---|---|---|
| total | 22 | 36 |
| salles | 0 | 3 (documentées, position, emprise et niveau supposés) |
| couloirs | 15 (8 OSM, 7 supposés) | 22 (8 OSM, 10 documentés à tracé supposé, 4 supposés par la règle générique) |
| escaliers | 7 (supposés) | 11 (7 documentés à tracé supposé, 4 supposés par la règle générique) |
| supposés (objets) | 14 (64 %) | 28 (78 %) : 20 rattachés à une entrée documentée, 8 génériques |
| mètres supposés | 326 m (51 %) | 624 m (66 %) |
| lignes reliées à la surface | aucune | M1, M2, M6, RER A |
| qualité (D-019) | fragments | fragments (part supposée > 50 %) |

### Salles

| salle | écrit | supposé | plancher |
|---|---|---|---|
| Carnot | existence, nom, février 1970, 68 m x 36 m (`hl_020`), « sous l'avenue Carnot » (`etoile_cotes_f025`) | accolée au nord de la bande des quais RER au droit de la sortie 5 Avenue Carnot ; orientation ; niveau | level -1 (51,9 m au moment du calcul) |
| Wagram | existence et nom (schéma et texte RATP 2026, `etnav_001`, `etnav_024`), rénovation 2025 | emprise type 30 x 20 m (plus petite salle écrite de la gare, Friedland ; aucune dimension écrite pour Wagram) ; accolée au nord des quais au droit de la sortie 4 ; niveau | level -1 |
| Friedland | existence, nom, 4 mars 1971, 30 m x 20 m (`hl_021`), « sous l'avenue de Friedland » (`etoile_cotes_f026`) | au-delà du bout est des quais, sur leur axe, du côté de la sortie 2 ; orientation ; niveau | level -1 |

Niveau : aucune cote écrite. Raison consignée : mezzanine unique B1 au-dessus de M1/M6 (Wikipédia en, `etoile_int_f017`),
palier intermédiaire entre quais et salle Friedland (`etoile_cotes_f027` à `f029`). Le level -1 est converti par
l'échelle du pôle (sol IGN et quais du modèle) : aucune altitude en dur ; elle bougera avec le recalcul des voies.
Contrôles : ordre écrit Carnot, Wagram, Friedland (`etnav_007`) respecté par les abscisses calculées ; les trois salles
du même côté (nord), ce qui est cohérent avec « toutes les salles côté quai est » (`etnav_002`) mais n'a pas servi à
dire lequel des deux quais OSM est le quai est.

### Correspondances (table)

Tracées (tracé supposé) : `etoile_wagram_m2` (39 m), `etoile_wagram_rer_oppose` (106 m), `etoile_friedland_rer_proche`
(174 m, long détour : le tracé direct coupait les voies M6/M2 à niveau), `etoile_friedland_sortie2` (16 m, 2 escaliers
mécaniques écrits), `etoile_carnot_sortie5` (37 m, **existence déduite** : salle d'entrée sous l'avenue Carnot, sortie 5
Avenue Carnot avec valideurs ; que la sortie débouche dans la salle n'est pas écrit), `etoile_hoche_friedland` (94 m, palier
au level -1 supposé). `etoile_m2_m1_m6` porte maintenant les dénivelées écrites des escaliers mécaniques (3,20 m côté
Nation, `etb67_023` ; 3,50 m côté Dauphine, `etb67_027`) et « à peu près de moitié » ; le tracé (5,8 m de dénivelé entre
quais) n'est pas ajusté : la dénivelée totale déduite (6,4 à 7 m) n'est pas écrite.

Refusées par les gardes (couperaient une voie à niveau, M6 ou M1 entre 3 et 3,8 m sous le palier, ou les voies RER) :
`etoile_carnot_rer_proche`, `etoile_carnot_rer_oppose`, `etoile_carnot_m1`, `etoile_friedland_rer_oppose`, et toujours
`etoile_rer_m1_m6`. Conséquence : **la salle Carnot n'est reliée qu'à la sortie 5** (composante à part ; 3 composantes
au total). Non tracées (annotation) : `etoile_wagram_rer_proche` (le schéma ne montre pas d'escalier Wagram le long du
quai est ; le texte dit l'accès M2 - quais est et ouest), `etoile_friedland_hors_controle` (les « salles d'accès au
métropolitain » de 1971 ne sont pas des objets du modèle).

### Ce que les faits ne permettent pas de placer

- Les quatre ascenseurs (avant du quai est, milieu du quai ouest, salle d'échange « entre les quais », sortie 5) : la
  page ne situe pas l'« avant » du quai, ni laquelle des salles est « la salle d'échange » (`etnav_031` à `035`).
- Les pastilles 1 à 5 du schéma : aucune légende (`etnav_019`, rapprochement avec le calendrier = hypothèse du Lecteur).
- Passage dessus ou dessous les voies RER des couloirs vers le quai ouest, et des boucles de l'ensemble Carnot
  (`etnav_010`, `etnav_011`) : non écrit ; les tracés acceptés passent au niveau de la salle, les autres sont refusés.
- La passerelle sur les voies de la ligne 2 (`etm05_044`), la coursive M6 (`etoile_int_f010`), le couloir dans l'ancienne
  voie M6 (`etoile_int_f011`), le long couloir périphérique Carnot - Friedland (`etnav_017`), le second débouché
  Champs-Élysées de 1971, le palier intermédiaire Friedland (niveau non chiffré), le « couloir urbain ».
- Le quai précis (sens) des liaisons Carnot - M1 « direction La Défense » et M2 « direction Nation / Dauphine ».
- Les dimensions de la salle Wagram et l'orientation des trois salles.

### Contradictions gardées, non tranchées

- Nombre d'accès : 9 (Wikipédia fr, page RATP 2026) ou 11 (Wikipédia en, numérotation différente).
- « Salle d'échanges » générique : la page RATP l'emploie pour Carnot, un blog pour Friedland, la page des ascenseurs
  sans nom : non attribuée.
- Friedland - quai est : 4 escaliers mécaniques depuis « le niveau des deux quais » (1971) contre aucun escalier rouge le
  long du quai est sur le schéma de 2026.
- Salle Wagram (2026) et salle des billets de l'avenue de Wagram de 1962-1967 (`hl_054`, « au-dessus des voies ») :
  non fusionnées. La salle Wagram placée a son plancher 3,6 m au-dessus du rail M6 : moins que la garde de 4,4 m,
  signalé au rapport des pôles (position et niveau supposés à revoir ; le sol IGN de référence du pôle, 55,6 m, laisse
  peu de place entre le métro et la rue).
- Dimensions des ouvrages RER : 225 x 21 m (1967) contre 228 x 30 m (1971) : non utilisées.

## Auber (pôle saint_lazare_auber_opera)

Objets du pôle : 749 avant, 772 après. Objets rattachés à une entrée documentée : 36 (4 salles, 16 couloirs,
13 escaliers, 3 escaliers mécaniques), tous `assumed` ; deux liaisons génériques ont disparu, remplacées par des
entrées documentées (Auber, preuve Wikipédia « Opéra », 38 m ; Havre-Caumartin - Haussmann, 126 m).

### Salle d'échanges et mezzanines

- `auber_salle_echanges` : emprise en plan = rectangle des quais RER A du modèle (222,8 x 22,3 m), documenté (la salle
  est dans la même voûte, au-dessus des quais) ; plancher = quais du modèle + 5,20 m (cote « 5,20 m » et cotes (2,80) et
  (8,00) d'une même coupe, `hlra_019`, `hlra_026`, `etrer_038`), méthode `floor_level_converted`, sigma élargi de 2 m ; hauteur
  3,50 m écrite (`hlra_020`). Supposé : forme exacte. Désaccord gardé : le texte de 1971 dit quais à 31,40 m et salle à
  22,20 m sous la rue (9,20 m d'écart, `hl_001`, `hl_002`) ; la coupe est retenue pour le plancher, l'écart est écrit.
- `auber_mezzanine_centre`, `_ouest`, `_est` : plancher = quais + 8,70 m ((11,50) - (2,80), même coupe) ; largeur 17 m
  écrite pour la mezzanine centrale (`hlra_025`), supposée identique aux extrémités ; longueur supposée 26 m
  ((223 m de quais du modèle - 2 x 72 m de nefs écrits) / 3). Place « au centre et aux deux extrémités » écrite (`hl_006`).
- Liaisons : salle ↔ chacun des deux quais (`auber_salle_quai_a`, `_b` ; 8 escaliers mécaniques et 4 fixes par côté
  écrits, une volée tracée par côté, position supposée) ; mezzanines ↔ salle (existence déduite : planchers partiels de la
  même halle ; ascenseur « Mezzanine Centre - Salle d'échange » dont la citation n'est pas vérifiée sur la page).
- Non placés : la place exacte des escaliers dans les culées, les ascenseurs de queue et de tête de quai (`auber_c_041`),
  les sorties latérales du projet de 1966 (Capucines, Scribe), les nefs de 8,7 m (annotation seulement).

### Couloir Auber - Opéra

Ce que la carte affiche : deux galeries superposées distinctes, tracé en plan supposé (le même pour les deux) :
- galerie inférieure « du R.E.R » (`auber_opera`) au niveau de la salle d'échanges (quais + 5,20 m) ;
- galerie supérieure « vers R.E.R » (`auber_opera_galerie_superieure`) 4,00 m plus haut : seul l'écart des cotes 12.50 et
  8.50 du schéma d'Opéra (`hlra_037`, `hlra_038`, repère non dit) est repris. Désaccord gardé : les galeries d'accès
  « arrivent sur les mezzanines » (8,70 m au-dessus des quais), la galerie supérieure est tracée à 9,20 m ;
- trottoirs roulants : attribut visible (nom du couloir « … à trottoirs roulants », texte de la fiche : 77 m, 70 à 78 m
  selon les sources, non tranché) ; la carte n'a pas de type « trottoir roulant », ils ne sont pas des objets séparés ;
- trois escaliers mécaniques montants de 11,50, 17,10 et 20,30 m (`hl_061`) au bout est de la galerie inférieure, côte à
  côte, pente gabarit : dénivelées écrites, position, direction et départ supposés ; non plafonnés (sous le sol). Non
  dessinés : les descendants (3 de 10,84 m, 1 de 7,50 m), les trois escaliers vers la galerie supérieure (`hlra_043`, sans
  valeur), les ascenseurs. Le palier tracé (107 m) dépasse la longueur des trottoirs (borne basse) : pas d'écart signalé.

### Jonction Auber ↔ RER E

Corrigée avec le lot `haussmann_auber_jonction` (`hsl_j_001` à `hsl_j_034`).

- **Hall Caumartin** (`haussmann_hall_caumartin`, nouvelle salle documentée, tests `tests/test_haussmann_junction.py`).
  - Écrit : existence et nom (`hsl_j_009`, `hsl_j_017`, `hsl_j_023`, `hsl_j_025`), « au-dessus de la station »
    (`hsl_j_009`), surface 2 400 m² (`hsl_j_009`), voûte « à la cote NGF 22, soit 10 m sous le niveau » du sol (`hsl_j_001`,
    `hsl_j_002`).
  - Supposé : position en long (centrée au droit de la sortie « Place Georges Berry » du modèle, d'après `hsl_j_016` et
    `hsl_j_025` lus en mots) ; forme (rectangle de la largeur de la bande des quais RER E du modèle, 47,4 m, longueur
    2 400 / 47,4 = 50,6 m) ; plancher = voûte - 3 m de hauteur sous plafond type.
  - Niveau : voûte = sol IGN au centre - 10 m écrits = 22,92 m ; la cote écrite NGF 22 sert de contrôle seulement :
    écart de +0,92 m, rapporté, non corrigé. Plancher à 19,92 m, méthode `heuristic`, sigma 2 m. Aucune altitude en dur.
  - Choix consigné : l'article dit « halls Nord et Sud », le bilan LOTI un hall unique issu de la fusion de deux halls
    prévus. J'applique la cote de voûte au hall Caumartin.
  - Mécanisme étendu dans `halls_doc` : ancrage `access`, `relation`, `dimensions.surface_m2`,
    `floor_level.depth_under_ground`. Les champs sont documentés dans l'en-tête de `documented_halls.yaml`.
- **`haussmann_havre_caumartin_m9`**.
  - Départ : le bord du hall Caumartin (bout `hall`), et non plus le bout est des quais, que `hsl_j_016` contredit.
  - Tracé supposé de 127,5 m (escalier de 5,6 m, puis couloir de 121,9 m vers le sud) au lieu de 236 m. Le départ est au
    coin sud-ouest du hall, le plus proche de la cible. Le couloir est à 23,1 m (niveau des nœuds M9), donc l'escalier
    monte de 3,2 m depuis le plancher du hall, au bord sud de celui-ci : supposé, à relire.
  - Faits ajoutés : `hsl_j_012`, `hsl_j_016`, `hsl_j_029` à `hsl_j_034` et `hsl_j_031` (communication par un espace de
    Havre-Caumartin), avec leurs sources.
  - Dates : mise en service le 14 juillet 1999 ; Wikipédia (en) donne le 12 juillet, désaccord gardé. Fermeture
    annoncée de mars 2027 à 2029.
  - Longueur, largeur et niveau du couloir ne sont pas écrits. Le tracé ne suit pas la rue de Caumartin : c'est un plus
    court chemin, et rien n'est mesuré sur le plan de la revue.
- Non faits : les liaisons Haussmann ↔ Saint-Lazare M12 (`hsl_j_014`, `hsl_j_026`), hall Havre ↔ M13 (`hsl_j_015`,
  `hsl_j_027`) et la galerie Mogador (`hsl_j_013`). Aucune entrée n'a été ajoutée ; OSM décrit déjà des couloirs dans ce
  pôle, et les doublonner sans contrôle risquait de fausser le graphe.
- Le désaccord sur la longueur de la gare (225 ou 255 m) est gardé dans la table, sans effet sur l'emprise.

## Résultats

- `uv run pytest tests -q` : 154 passed, 2 warnings (avertissements d'osqp dans test_ajustement), après l'ajout
  Haussmann (4 tests neufs dans `tests/test_haussmann_junction.py`, vus en échec avant le code).
- `uv run python -m pipeline.checks` : 0 violations. Ce contrôle lit `data/canonical/`, qui n'a pas été régénéré : il ne
  voit pas encore les objets ajoutés (régénération de la chaîne laissée à l'agent principal).

## Pas vérifié

- **Rien n'a été vu à l'écran** : les tuiles de la carte sont produites depuis `data/canonical/`, que je ne modifie pas ;
  les captures n'ont pas été lancées. La rubrique « Écrit / supposé » est vérifiée par `tsc` seulement.
- Les altitudes dépendent des quais et voies du modèle à l'instant du calcul (le recalcul des voies de l'Étoile va les
  déplacer d'un à deux mètres) : refusés et acceptés peuvent changer après régénération, à relire dans
  `reports/hub_interiors.md`.
- Les citations des faits n'ont pas été relues sur les documents (faits déjà contrôlés par le Vérificateur).
