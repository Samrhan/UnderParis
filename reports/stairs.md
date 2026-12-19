# Profondeur des quais par les escaliers OSM (nombre de marches)

Date : 2026-12-12. Lot : réseau entier (métro + RER, 420 stations, 522 couples station x ligne).
Scripts : `data/interim/stairs/extraire.py`, `data/interim/stairs/depths.py`.
Sorties : `data/interim/stairs/stairs.parquet`, `depths.jsonl`, `cover.json`,
`diagnostic_stations.jsonl`, `validation.csv`. Source : `data/interim/new_sources/escaliers_osm.yaml`.

**Recommandation : borne inférieure seulement.** La méthode ne doit pas servir d'ancrage, même faible.
Elle sous-estime nettement les deux quais profonds où l'on peut la vérifier, et ne couvre que 6 % des
couples station x ligne.

## 1. Extraction

- Une seule requête Overpass, via `pipeline.adapters.overpass.query` (cache, verrou, délai, SHA-256).
  Elle est ancrée par identifiant sur les objets OSM des stations, des quais et des entrées, avec
  `around:150`. Brut : `data/raw/osm/reseau_escaliers_ascenseurs.json` (sha256 `0c4d40c7…`, état OSM
  2026-12-12T10:12Z). 6 757 éléments.
- `stairs.parquet` (EPSG:2154) contient 6 419 objets dont la station la plus proche est à moins de 400 m.
  6 390 d'entre eux sont dans le rayon de 150 m : 5 754 `highway=steps` et 636 `highway=elevator`.
  Colonnes : osm_id, station la plus proche et distance, level brut, level de départ et d'arrivée,
  step_count (brut et entier), conveying, incline, indoor, tunnel, layer, longueur en plan.
- `step_count` de la forme « 13+12+10 » (volées successives) : additionné.
- `level` à plusieurs valeurs (« -2;-1;0 ») : l'escalier est traité comme franchissant l'écart entre le
  minimum et le maximum.

## 2. Couverture

| Indicateur | Valeur |
|---|---|
| Escaliers retenus (≤ 150 m) | 5 754, dont 1 120 mécaniques |
| avec `step_count` | 2 137 (37 %) |
| avec `level` | 2 671 (46 %) ; 4 `level` non numériques (« -1,-2 », « -2-0 »…) |
| Stations (sur 420) ayant des escaliers | 412 |
| … avec au moins un `step_count` | 355 |
| … avec au moins un `level` sur un escalier | 182 |
| … avec un escalier fixe à `step_count` et deux niveaux | 113 |
| Couples station x ligne (sur 522) dont un quai porte un `level` | 213 |
| … quai à un level < 0 (souterrain) | 166 |
| … chaîne complète du niveau 0 au quai | **26 (23 stations)** |
| … chaîne incomplète (borne inférieure) | 52 |
| … aucun couple de niveaux mesuré | 88 |
| Quai sans `level` (rien à faire) | 309 |
| Quai au niveau 0 ou au-dessus (aérien, en surface, ou level relatif) | 47 |

Le verrou principal, c'est le `level` : 309 couples station x ligne n'ont pas de quai avec un `level`.
Le nombre de marches est souvent présent, mais sans `level` on ne sait pas quels niveaux il relie.

## 3. Profondeurs complètes obtenues (quai, sous le niveau 0 OSM)

Le modèle donne une profondeur de rail. La colonne « modèle » montre la profondeur du quai, soit le rail
moins 1 m.

| station_id | ligne | escaliers (m) | level quai | n esc. | modèle (méthode) | publié |
|---|---|---|---|---|---|---|
| la_defense_grande_arche | RER E | 31.3 ± 6.8 | -7 | 13 | 5.3 (niveau_converti) | 36.0 (quai) |
| magenta | RER E | 22.7 ± 5.7 | -7 | 9 | 28.4 (niveau_converti) | 30.0 (quai) |
| la_defense_grande_arche | RER A | 15.9 ± 3.4 | -4 | 14 | 27.7 (niveau_converti) | |
| la_defense_grande_arche | M1 | 12.9 ± 3.0 | -3 | 15 | 16.2 (niveau_converti) | |
| gare_du_nord | M5 | 11.4 ± 2.9 | -3 | 4 | 14.8 (niveau_converti) | |
| berault | M1 | 10.6 ± 1.8 | -2 | 1 | 9.1 (niveau_converti) | |
| nanterre_la_folie | RER E | 8.0 ± 1.5 | -1 | 4 | -1.1 (cite) | |
| pereire_levallois | RER C | 7.7 ± 1.9 | -1 | 3 | 13.0 (heuristique) | |
| basilique_de_saint_denis | M13 | 7.4 ± 1.9 | -2 | 3 | 6.8 (niveau_converti) | |
| epinay_sur_seine | RER C | 6.6 ± 1.3 | -2 | 1 | -0.8 (cite) | |
| meudon_val_fleury | RER C | 6.5 ± 1.3 | -1 | 2 | 1.0 (cite) | |
| val_de_fontenay_rer_a | RER A | 6.4 ± 1.3 | -1 | 7 | 4.5 (heuristique) | |
| gambetta | M3 | 6.2 ± 1.2 | -2 | 1 | 7.9 (heuristique) | |
| gambetta | M3bis | 6.2 ± 1.2 | -2 | 1 | 8.2 (heuristique) | |
| mairie_de_montrouge | M4 | 6.1 ± 1.7 | -2 | 5 | 8.7 (niveau_converti) | |
| viroflay_rive_gauche | RER C | 5.8 ± 1.2 | -1 | 3 | 4.6 (cite) | |
| pont_de_l_alma | RER C | 5.8 ± 1.2 | -1 | 2 | 4.1 (niveau_converti) | |
| avenue_henri_martin | RER C | 5.8 ± 1.2 | -1 | 2 | 8.5 (niveau_converti) | |
| saint_michel_notre_dame | RER C | 5.7 ± 1.7 | -2 | 9 | 7.5 (niveau_converti) | |
| pantin | RER E | 5.1 ± 1.1 | -1 | 5 | -1.0 (cite) | |
| javel | RER C | 4.9 ± 1.1 | -1 | 4 | -1.5 (heuristique) | |
| fontenay_sous_bois | RER A | 4.3 ± 1.0 | -1 | 2 | 3.9 (niveau_converti) | |
| avenue_foch | RER C | 3.8 ± 1.0 | -1 | 1 | 6.5 (niveau_converti) | |
| champ_de_mars_tour_eiffel | RER C | 3.8 ± 1.0 | -1 | 2 | 3.6 (niveau_converti) | |
| nanterre_universite | RER A | 1.5 ± 1.0 | -1 | 2 | -1.2 (cite) | |
| le_blanc_mesnil | RER B | 1.3 ± 1.0 | -1 | 1 | -0.5 (cite) | |

Environ la moitié de ces chaînes « complètes » sont des gares en surface ou en tranchée. On y descend
d'une rue, souvent sur un pont, vers des voies au niveau du terrain : Pantin, Le Blanc-Mesnil,
Nanterre-Université, Épinay, Meudon, Nanterre-la-Folie. La valeur obtenue est la hauteur entre la rue et
le quai. Ce n'est pas une profondeur sous le terrain naturel, et elle n'est pas comparable au `ground` du
modèle, qui vient du MNT au droit de la voie. Un tel écart se lit donc comme une différence de repère,
pas forcément comme une erreur du modèle.

Bornes inférieures notables (chaîne incomplète) :

| station_id | ligne | borne inf. (m) | level quai | modèle | publié |
|---|---|---|---|---|---|
| porte_maillot | RER E | 23.4 | -6 | 26.8 | 30.0 |
| haussmann_saint_lazare | RER E | 21.7 | -7 | 34.4 | |
| chatelet_les_halles | RER A/B/D | 17.8 | -5 | 25.6–25.8 | 22.5 |
| pont_cardinet | M14 | 17.5 | -2 | 20.6 | 20.0 |
| barbara | M4 | 17.3 | -5 | 9.7 | |
| bibliotheque_francois_mitterrand | RER C | 17.0 | -3 | 6.7 | |
| saint_ouen | M14 | 12.3 | -4 | 18.9 | 18.3 |

Barbara (M4) et Bibliothèque François-Mitterrand (RER C) : la borne dépasse de 7 à 10 m la profondeur du
modèle. Le cas de BFM est sans doute un effet de repère : la rue est sur la dalle de l'avenue de France.
Barbara mérite une vérification. Au total, 16 des 78 couples ont une profondeur modèle inférieure de plus
de 1 m à la borne. Pour la plupart, ce sont des gares en surface (repère rue ≠ terrain).

## 4. Validation

- **Quais complets avec une valeur publiée : 2 seulement.**
  - Magenta RER E : 22,7 m contre 30,0 m, soit −7,3 m.
  - La Défense RER E : 31,3 m contre 36,0 m, soit −4,7 m.
  - **Erreur médiane : 6,0 m en valeur absolue, toujours par défaut (−5 à −7 m, 15 à 25 %).** Les sigma
    calculés (5,7 et 6,8 m) couvrent tout juste ces écarts.
- Modèle actuel sur les mêmes points : −1,6 m (Magenta) et −30,7 m (La Défense RER E, le modèle place
  ce quai à 5 m, ce qui est manifestement faux). Médiane : 16,2 m. Sur deux points, cette comparaison ne
  prouve rien. Hors La Défense, le modèle fait mieux que les escaliers (Magenta : 1,6 m contre 7,3 m).
  **La méthode ne bat donc pas de façon démontrée la profondeur type actuelle.** Elle corrige seulement
  un gros défaut local du modèle, à La Défense RER E.
- **Bornes inférieures : 12 sur 12 inférieures ou égales à la valeur publiée** (écart de −2,5 à −11,7 m,
  médiane −6,3 m). Aucune borne ne dépasse le publié. La règle de la borne inférieure est donc respectée
  partout où on peut la tester.
- Contrôle par niveau à Châtelet-Les Halles : la liaison du niveau -3 à la surface donne 13,6 m pour
  14,0 m documentés (−0,4 m), ce qui confirme le test pilote. Le couple -5/-4 (quais RER) n'est franchi
  que par des escaliers mécaniques et des ascenseurs : borne de 17,8 m pour 22,5 m publiés.

Pourquoi les valeurs sont trop basses aux deux quais profonds :

- Les `level` OSM sont une numérotation logique, pas des étages d'altitude constante. À Magenta, un
  escalier de 28 marches (4,5 m) est étiqueté `-7;-6;-5`. À La Défense, le même couple -6/-4 est franchi
  par des escaliers de 46 et de 92 marches.
- La médiane retient alors le plus court.
- Les grands dénivelés sont faits par des escaliers mécaniques, que la règle exclut.

## 5. Limites

- Escaliers non cartographiés, ou sans `step_count` : 63 % des escaliers n'ont pas de nombre de marches.
- Le `level` du quai manque pour 309 couples sur 522.
- `level` incohérents :
  - quais au niveau 0 ou au-dessus pour des lignes souterraines (Gare de l'Est M7 : quais au niveau 0) ;
  - 26 couples station x ligne dont les entrées tagguées sont toutes en `level=-1` : la surface n'y est
    pas au niveau 0 ;
  - level non numériques ;
  - un même numéro de niveau à des hauteurs différentes dans les grands pôles.
- Surface supposée au niveau 0 partout (règle de la mission), sans contrôle par l'altitude des entrées.
- Stations à plusieurs niveaux et pôles imbriqués :
  - la zone de 150 m d'une station empiète sur sa voisine. Châtelet M4/M14 et Les Halles M4 utilisent des
    escaliers du pôle Châtelet-Les Halles, d'où la même borne de 13,6 m ;
  - quand une ligne a des quais à plusieurs `level`, le plus bas est retenu (signalé dans
    `floor_levels_multiple_platform`).
- Repère : profondeur sous la rue d'accès, pas sous le terrain à l'aplomb des quais (gares sous dalle, sur
  pont ou en tranchée).
- Escaliers mécaniques : jamais utilisés pour mesurer, seulement notés comme liaisons constatées
  (`holes[].observed_links`).

## 6. Choix consignés

- Rayon : 150 m du point station, ou 60 m d'un quai de la ligne (quais de la ligne cherchés à 250 m du
  point station).
- Chaîne : on prend la chaîne monotone de 0 au quai qui a le moins de couples, puis, à égalité, le plus
  d'escaliers.
- Borne inférieure : plus grande somme de couples mesurés disjoints dans l'intervalle [quai, 0].
- Références publiées, par ordre de préférence :
  1. `measured_object` quai ;
  2. rail − 1 m (chasseurs et `anchors.parquet`) ;
  3. objet inconnu (pris comme quai).
- Les « ordonnées de profil en long » sans profondeur ne sont pas utilisées.
- `method: floor_level_converted` ; règle « nombre de marches OSM x hauteur de marche type » ; gabarit
  `pieton_marche_hauteur` (0,16 m ; fourchette 0,14–0,18 m donnée dans `range_tread_m`).

## 7. Recommandation

**Borne inférieure seulement.**

- Les chaînes incomplètes et complètes peuvent alimenter `constraints` comme « quai au moins à X m sous
  la rue d'accès », avec une marge d'au moins 1 m. Elles sont fiables dans ce rôle : 12 sur 12.
- Ne pas s'en servir comme valeur centrale ni comme ancrage faible. Il n'y a que 2 validations, avec un
  biais de −5 à −7 m, et la couverture est de 26 couples sur 522.
- Seul usage ponctuel justifié : signaler les incohérences du modèle quand la borne le dépasse. C'est le
  cas de La Défense RER E (modèle 5 m, borne 31 m, publié 36 m) et de Barbara M4 (modèle 10 m, borne
  17 m).
