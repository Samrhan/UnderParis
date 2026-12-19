# Apports de l'utilisateur : jeux ouverts de la Ville de Paris (groupe `paris`)

Éclaireur de sources, 2026-12-13. Consigne : `data/interim/document_campaign/consigne_apports.md`.
Aucune requête réseau. Les fichiers déposés ont été lus sans être modifiés. Les 15 SHA-256 recalculés sont égaux à
ceux du journal des apports. Tous les `source_id` figurent au journal (`apport_paris_<jeu>`).
Sorties : `data/interim/source-scout/contributions_paris.jsonl` (15 lignes) ; extraits et `LISEZMOI.md` dans
`data/interim/contributions/paris/` ; scripts dans `data/interim/contributions/paris/scripts/`.

## Ce qui a été fait

- Les notices `data/raw/paris_ods/*.information.html` sont des pages construites en JavaScript. Leur texte visible
  est vide, mais le bloc JSON-LD « Dataset » contient la description : je l'ai extrait dans `notices.json`. Aucune
  notice ne décrit les champs un par un.
- Les deux fichiers de 400 Mo ont été lus en flux, par lots de 200 000 (`pyogrio.open_arrow`), et convertis une
  fois en Parquet (`brut_parquet/`).
- Comptes vérifiés par deux chemins (lecture GDAL, puis comptage des `"type":"Feature"` dans le fichier brut) :
  1 638 017 étiquettes, 1 684 532 points, 1 151 accès, 9 852 repères, 343 emprises ferroviaires, 77 rampes.
  Les deux chemins donnent les mêmes nombres.
- Sol du modèle : colonne `ground` de `data/interim/model/rail_stations.parquet`. C'est le MNT de l'IGN
  (`data/interim/terrain/dem.tif`, NGF-IGN69, maille de 10 m) au centre des quais. `pipeline.adapters.terrain.altitude`
  a été appelé en lecture seule.
- Station « souterraine » (station x ligne) : rail du modèle à plus de 3 m sous le sol, et quai non aérien. Cela
  donne 378 station x ligne sur 522, soit 292 stations distinctes. 48 station x ligne n'ont pas d'altitude de rail
  connue.

## Tableau de couverture

| Jeu (`apport_paris_…`) | Objets | Géométrie | Champs utiles | Millésime | Usage pour la carte |
|---|---|---|---|---|---|
| plan-de-voirie-points-de-nivellement-etiquettes | 1 638 017 (21 698 sans valeur) | point | `altitude_en_metre` (cm), `display_name` = altitude x 100, `pave` | fiche du 2026-12-11 | **Oui** : sol de voirie au cm |
| plan-de-voirie-points-de-nivellement-reperes | 1 684 532 | point | aucune altitude (`lib_level` = ALTITUDE) | fiche du 2026-12-11 | position des étiquettes, rien de plus |
| plan-de-voirie-repere-de-nivellement | 9 852 | point | `altitude_ign69`, `altitude_nvp` (mm), `complement`, `year` (1933-2019) | fiche du 2026-12-10 | contrôle du système d'altitude ; quelques points d'appui de surface |
| plan-de-voirie-acces-pietons-metro-et-parkings | 1 151 | polygone | la géométrie seule | fiche du 2026-12-10 | **Oui** : forme et orientation des trémies |
| plan-de-voirie-emprises-ferroviaires | 343 (4,37 km²) | polygone | aucun attribut | fiche du 2026-12-10 | contrôle des tranchées |
| plan-de-voirie-rampes-de-souterrains | 77 (9,3 ha) | polygone | aucun attribut | fiche du 2026-12-10 | trémies routières, hors du périmètre |
| plub_carriere | 23 (30,25 km²) | polygone | `n_sq_car` | PLU voté le 2024-11-20 | déjà présent (identique) |
| plub_gypse | 11 (20,98 km²) | polygone | `origin` | PLU voté le 2024-11-20 | déjà présent (identique) |
| plub_pprizone | 1 653 (16,1 km²) | polygone | `zonage` (BC, BCH, BS, BSH, R, V) | PLU voté le 2024-11-20 | contexte |
| zones-de-caves-inondees-1910 | 595 (50 dans Paris, 21,6 km²) | polygone | `cdep`, `intramuros` | fiche de 2017 | contexte |
| plan-de-voirie-voies-deau | 62 (2,2 km²) | polygone | `lib_classe` (bief, écluse…) | fiche du 2026-12-10 | dessin de surface |
| plan-de-voirie-chaussees | 20 971 | polygone | aucun | fiche du 2026-12-10 | non |
| troncon_voie | 25 096 | ligne | `c_niveau`, `n_sq_tv` | mise à jour de juin 2018 (notice) | déjà employé (`data/interim/roads/spans.parquet`, 25 013 objets) |
| voie | 6 664 | ligne | `l_voie` | fiche du 2026-12-07 | noms de rue seulement |
| zonage-pluvial | 5 | polygone | `type`, `superficie_ha` | révision 2025 | non |

Licence au registre pour les 15 jeux : ODbL, `republiable: oui`.

## 1. Nivellement : ce que contiennent les trois jeux

- **Les « Points de nivellement - Repères »** (1 684 532) ne portent aucune altitude. Ce sont les positions des
  points cotés. Champs : `num_pave` (370 planches), `igds_level` = 5, `lib_level` = « ALTITUDE », `lib_classe` vide.
- **Les « Points de nivellement - Étiquettes »** (1 638 017) portent la valeur.
  - Elles sont placées exactement sur un point du jeu précédent : distance médiane 0 m, 99 % des cas à moins de
    2 mm.
  - 1 602 276 points n'ont qu'une étiquette, 1 835 en ont plusieurs. La notice cite le cas du « fil d'eau et nez de
    bordure de trottoir ». 80 421 points n'ont pas d'étiquette.
  - Champs : `id`, `pave`, `display_name` (entier, égal à 100 fois l'altitude dans 1 616 319 cas sur 1 616 319) et
    `altitude_en_metre`.
  - Précision écrite : **le centimètre**. Les derniers chiffres sont répartis de façon uniforme.
  - 21 698 étiquettes sont vides. 72 valeurs sont aberrantes (0,00, 0,02, 1,40… jusqu'à 3 969,66) : elles sont
    sans effet sur les médianes, mais à écarter avant tout autre usage.
  - Valeurs : médiane 45,11 m, 1 % sous 30,05 m, 1 % au-dessus de 113,54 m.
  - Emprise : Paris et ses bords immédiats. Le texte de la fiche dit « Métropole du Grand Paris », mais il n'y a
    aucun point à La Défense ni plus loin en banlieue.
- **Système d'altitude des étiquettes : non écrit** dans les données.
  - La notice commune du Plan de voirie dit que les mises à jour sont « désormais établies » en NGF.IGN69. Cela
    laisse entendre que les levés plus anciens ont pu être faits autrement.
  - **Déduction chiffrée** : l'écart médian étiquette - MNT IGN, sur 1 616 319 points, est de +0,087 m (écart absolu
    médian 0,09 ; 92 % à moins de 0,5 m).
  - Sur les 347 planches de plus de 500 points, la médiane par planche va de -0,1 à +0,2 m. Aucune planche n'est
    décalée vers -0,33 m.
  - Des étiquettes en nivellement Ville de Paris (0,332 m sous NGF-IGN69) donneraient un écart d'environ -0,25 m.
  - Les étiquettes sont donc **cohérentes avec NGF-IGN69**. Le +0,09 m restant est l'ordre de grandeur des
    bordures et du lissage du MNT à 10 m.
- **Le « Repère de nivellement »** (9 852 repères, tous « EN SERVICE ») écrit deux altitudes au millimètre :
  `altitude_ign69` et `altitude_nvp`. La description dit : « Système orthométrique (mm) et altitude au sol en
  (cm) ».
  - L'écart IGN69 - NVP vaut 0,332 m pour 9 851 repères ; il vaut 0,266 m pour un seul, probablement par erreur.
  - Le champ `altitude` (le sol) est **vide partout**.
  - Les repères sont posés sur des murs, des piles ou des bouches de métro. En médiane, ils sont 0,63 m au-dessus du
    MNT et 0,51 m au-dessus des étiquettes situées à moins de 3 m (7 593 cas).
- **Densité autour des stations souterraines couvertes** (306 station x ligne, 225 stations) : médiane de 44 points
  à moins de 20 m, 217 à moins de 50 m et 1 382 à moins de 150 m. Seules 2 en ont moins de 20 à 50 m (Pont
  Cardinet M14, 7 points).
- **72 station x ligne souterraines n'ont aucun point à 50 m.** Elles sont hors de Paris : La Défense, Saint-Denis,
  Montreuil, Issy, Boulogne, le prolongement sud de la M14… Les étiquettes n'y apportent rien.

## 2. Sol des étiquettes contre le sol du modèle

Méthode : pour chaque station x ligne souterraine, médiane des étiquettes à moins de 50 m du centre de quai, moins
le `ground` du modèle. C'est une valeur **déduite**. L'écart se décompose en deux parts :
- (a) étiquette - MNT aux mêmes points : effet du système d'altitude, ou d'un sol à deux niveaux ;
- (b) MNT aux points - MNT au centre : effet du choix du point central.

- 306 station x ligne : **biais médian +0,11 m**, moyen +0,10 m ; écart type 0,73 m, porté par quelques cas
  extrêmes (écart absolu médian 0,10 m ; 5e et 95e centiles : -0,43 et +0,52 m).
- Sans les écarts de plus d'1 m (297 cas) : médiane +0,11 m, écart type 0,25 m. 275 cas sont à moins de 0,5 m.
- Part (a), médiane : +0,11 m. Part (b), médiane : 0,00 m. Il n'y a **pas de décalage de système** entre les
  étiquettes et le sol du modèle.

**Écarts de plus d'1 m (9 station x ligne, 8 stations).** Une profondeur publiée y serait mal convertie si le sol de
référence est mal choisi.

| Station x ligne | Sol du modèle | Étiquettes (médiane, p10-p90) | Écart | (a) même point | (b) échantillon | Lecture |
|---|---|---|---|---|---|---|
| Port-Royal RER B | 49,95 | 56,28 (55,90-56,68) | **+6,33** | +0,13 | +6,21 | centre de quai sur le fond de la tranchée du MNT ; boulevard à 56,3 |
| Pont Cardinet M14 | 36,83 | 42,59 (42,09-42,68), 7 points à 48 m | **+5,76** | +2,07 | +3,57 | centre dans la tranchée ferroviaire de Saint-Lazare ; rue au pont à 42,6 |
| Gare de Lyon RER A | 39,10 | 34,09 (33,83-34,28) | **-5,01** | **-4,25** | -0,70 | sol à deux niveaux : étiquettes à 34,1 là où le MNT donne 38,4-39,1 (dalle ou niveau haut au MNT) |
| Gare de Lyon RER D | 39,10 | 34,10 | **-5,00** | -4,25 | -0,70 | même lieu |
| Buttes Chaumont M7bis | 90,24 | 93,66 (92,68-94,61) | **+3,42** | -0,06 | +3,51 | centre dans le creux du parc ; rues autour à 93,7 (aucun point dans le parc) |
| Porte de Clichy RER C | 35,86 | 33,57 (32,88-34,45) | **-2,29** | +0,06 | -2,31 | centre sur un point haut du MNT (ouvrage) ; rues à 33,6 |
| Place des Fêtes M11 | 108,81 | 107,32 (106,50-109,22) | **-1,49** | +0,04 | -1,53 | dalle de la place des Fêtes |
| Champ de Mars RER C | 36,92 | 35,54 (35,07-36,87) | **-1,38** | 0,00 | -1,40 | bord de Seine, quai haut ou bas |
| Pré-Saint-Gervais M7bis | 99,44 | 100,51 | **+1,07** | +0,04 | +1,01 | pente |

- Sol à deux niveaux à moins de 50 m (étendue p10-p90 de plus de 3 m) : Invalides RER C, Musée d'Orsay RER C, Pont
  de l'Alma RER C, Pont Neuf M7 et Pont Marie M7. Les points des quais bas, vers 29,5-30,5 m, s'y mêlent à ceux de la
  rue, vers 35 m.
- Autres cas à deux niveaux : Gare de Lyon M1, Lamarck-Caulaincourt, Botzaris, Boulainvilliers, Porte de Bagnolet,
  Poissonnière, Cardinal Lemoine.
- La médiane suffit dans ces cas : leur écart reste sous 1 m. En revanche, pour une profondeur comptée « depuis le
  quai », le niveau de sol à employer change.
- La Défense : aucun point ; le jeu n'en dit rien.

**Contrôles à la main** (requête directe sur le Parquet brut, indépendante de `sol_par_station`). Les trois valeurs
d'exemple ont été retrouvées à l'identique dans le GeoJSON brut, avec leurs coordonnées.
- *Terrain plat*, Saint-Augustin M9 : sol du modèle 32,07 ; 87 points ; médiane 32,33 (31,81-32,60). Exemple :
  étiquette 354588 = 32,18.
- *Butte*, Abbesses M12 : 82,91 ; 168 points ; médiane 82,725 (81,46-83,99, la pente se voit). Exemple : étiquette
  1608020 = 82,67.
- *Près de la Seine*, Pont Marie M7 : 35,46 ; 274 points ; médiane 35,39. 114 points sont sous 32 m (quai bas,
  médiane 30,04) et 160 au-dessus (rue, médiane 35,72). Exemple : étiquette 121064 = 30,49, quai bas.
- Contrôle supplémentaire, République M5 : 36,94 ; médiane 36,625.

## 3. Accès piétons du métro

- **1 151 polygones**, tous valides. Ce que la notice dit de l'objet : « Il s'agit de représenter l'emprise de
  l'escalier ».
- Les murs et murets sont compris dans la surface. Métro et parkings sont confondus dans une même classe.
  **Aucun attribut** ne donne la station, le sens de descente ou la profondeur : les champs restants sont du style
  MicroStation.
- Taille : surface médiane 14,5 m² (6 à 36 m²) ; rectangle orienté de 5,5 x 2,7 m en médiane. 80 % des polygones
  sont allongés (rapport de plus de 1,5) : le grand axe donne **l'orientation de l'escalier, pas son sens**.
- **Appariement** avec les 1 766 accès OSM du modèle, dont 1 116 dans l'emprise du Plan de voirie :
  - 783 couples à moins de 15 m (un pour un). Dans 82 % des cas, le point OSM est **dans** le polygone (95e
    centile : 1,0 m).
  - 241 polygones ont plusieurs points OSM à moins de 15 m.
- **Nouveaux** (polygone sans accès OSM) : 240 à moins de 250 m d'un centre de quai (métro probable, parking
  possible) et 128 plus loin (parkings probables).
- **Manquants** (accès OSM sans polygone à 15 m, dans l'emprise couverte) : 333. Pour 118 d'entre eux, un polygone
  est à moins de 40 m.
- La couche **n'est pas exhaustive**, comme la notice le prévient. Des stations souterraines dans Paris n'ont aucun
  polygone : Saint-Georges, Vaneau, Volontaires, Lamarck-Caulaincourt, Avenue Foch, Hoche, Magenta…
- **Par station** : 240 stations ont au moins un polygone, dont 214 souterraines (sur 232 souterraines dans
  l'emprise). La médiane est de 3 polygones par station, le 90e centile de 9 et le maximum de 18. Il y a plus de
  polygones que d'accès OSM dans 70 stations et moins dans 92.
- **Orientation** : 457 escaliers du modèle ont une extrémité à moins de 10 m d'un polygone.
  - Pour les 363 escaliers OSM, l'écart entre leur direction et le grand axe du polygone est de 0,9 degré en
    médiane ; 88 % sont à moins de 15 degrés.
  - Pour les 74 escaliers supposés du modèle, l'écart est de 0,8 degré en médiane ; 84 % sont à moins de 15
    degrés.
- Réponse :
  - Les polygones **confirment** l'orientation des escaliers déjà dessinés. Ils peuvent **orienter** les 16 %
    d'escaliers supposés qui s'en écartent de plus de 15 degrés.
  - Ils peuvent aussi donner forme et largeur aux 783 accès appariés : les accès du modèle ne sont que des points,
    avec une largeur type.
  - Ils ne peuvent **pas remplacer** un accès sans dire de quelle station il dépend ni dans quel sens il descend.
    Les 240 « nouveaux » polygones proches d'une station doivent d'abord être triés entre métro et parking.
  - Les accès du modèle ne sont pas notés « supposés » (les 1 766 sont cités d'OSM). Ce sont 337 escaliers et
    escaliers mécaniques qui le sont.

## 4. Repères de nivellement dans des ouvrages souterrains ?

- **Aucun repère n'est décrit dans une station, un tunnel ferroviaire ou un égout.** Relecture à la main des champs
  `complement`.
- Les 3 mentions « égouts » désignent des bâtiments du service. Les 56 mentions « métropolitain » désignent des piles
  de viaduc et des murs bahut, en surface.
- **18 repères sur des accès de métro en surface** (bouches, édicules, sorties). Ils sont 0,3 à 1,0 m au-dessus du
  MNT, ce qui situe le sol de l'accès à quelques décimètres près. Exemples : République rn41105 = 37,415 ; Stalingrad
  rn73061 = 52,051 ; Rue de la Pompe rn63040 = 56,668 ; Concorde rn01002 = 34,216 ; Porte des Lilas rn78126 =
  117,176. Tous en NGF-IGN69 écrit.
- **19 repères liés à des passages souterrains**, piétons ou routiers. Pour 9 d'entre eux, l'altitude est plus d'1 m
  sous le MNT : ils sont **dans** l'ouvrage (déduit).
  - Rue de Chalon rn48167, rn48168 et rn48169 : 31,648, 29,104 et 29,014 m, soit 7,3 à 9,9 m sous le MNT. Passage
    sous les voies de la Gare de Lyon, à 186-290 m du quai RER.
  - Porte Brunet, 4 repères vers 67,3 m (-2,8 m), sous le boulevard périphérique.
  - Boulevard de la Guyane rn45086 (-1,9 m) et Porte de Pantin rn74074 (-1,6 m), sur une pile de pont.
- Aucun de ces repères n'est dans un ouvrage du modèle. Les trois de la rue de Chalon sont les seuls proches d'une
  station. Ils sont dans `reperes_souterrains.parquet` (72 lignes, avec les parkings et souterrains routiers).

## 5. Autres jeux

- **Emprises ferroviaires** : 343 polygones (4,37 km²), sans attribut. Selon la notice, « essentiellement » les
  emprises RATP et SNCF à l'air libre.
  - Dans Paris, 17,0 des 18,6 km de voies aériennes du modèle sont dedans, ainsi que 39,4 des 63,4 km de voies au
    sol.
  - Mais **28,4 km de voies que le modèle met à plus de 3 m sous le sol** ont leur milieu dans une emprise : RER C
    8,4 km, RER D 5,7, RER B 2,9, M14 2,4, M8 2,0, RER E 1,8…
  - Ce sont des candidats à vérifier : tranchée ouverte, ou tranchée couverte comprise dans l'emprise. Ce ne sont pas
    des erreurs établies.
  - Usage : contrôle de la classe surface, tranchée ou souterrain. Pas d'altitude.
- **Rampes de souterrains** : 77 trémies routières (pente de plus de 4 %), 9,3 ha au total. Elles n'ont ni
  profondeur ni nom. Le modèle n'a pas de tunnels routiers. Usage : dessin de surface tout au plus.
- **Carrières (plub_carriere) et gypse (plub_gypse)** : 23 et 11 polygones. Ils sont **identiques** aux 34 zones de
  `data/interim/quarries/zones.parquet` (GPU, même PLU) : même aire (30,246 et 20,985 km²), intersection de 100 %.
  Rien de neuf. Comme les zones actuelles, ce sont des secteurs de risque, pas des vides, et la notice les dit « sans
  valeur réglementaire ».
- **PPRI (plub_pprizone)** : 1 653 polygones. Surfaces par zonage : R 2,35 km², V 2,01, BC 3,65, BCH 4,88, BS
  3,08, BSH 0,14. 12 stations souterraines du modèle y sont. Usage : couche de contexte « risques ».
- **Caves inondées 1910** : 595 polygones, dont 50 dans Paris (21,6 km²) ; c'est une hypothèse de crue type 1910.
  66 stations souterraines du modèle sont dans ces secteurs. Usage : contexte ; aucune cote.
- **Voies d'eau** : 62 emprises (biefs, écluses, bassins, embranchements). Dessin de surface uniquement.
- **Priorité 3** :
  - chaussées : 20 971 polygones sans altitude ; sans usage.
  - `troncon_voie` : 25 096 objets, même jeu que `data/interim/roads/spans.parquet` (25 013), un peu plus
    récent ; déjà employé.
  - `track` : 6 664 lignes ; noms de rue seulement.
  - zonage pluvial : 5 zones ; sans usage.

## 6. Recommandation, par ordre

1. **Sol de référence des stations à profondeur publiée (étiquettes).** Pour les 8 stations du tableau, garder deux
   sols candidats : le MNT au centre, et la médiane des étiquettes à 50 m. Élargir le sigma du sol à leur écart
   (règle de la section 5) avant toute conversion profondeur → altitude.
   - Étiquette de preuve : `cited` pour la valeur ponctuelle (altitude écrite au cm) ; méthode « médiane à 50 m »,
     déduite. Système : « NGF-IGN69 déduit, non écrit ».
   - Priorité à Port-Royal, Pont Cardinet, Gare de Lyon et Buttes Chaumont. Le sigma actuel du sol
     (`_sigma_ground`, demi-étendue du MNT à 40 m) couvre peut-être déjà une partie de ces écarts : je ne l'ai pas
     vérifié.
2. **Polygones d'accès pour les 783 accès appariés** : forme, largeur et orientation de la trémie, avec l'étiquette
   « emprise de l'escalier, Plan de voirie ».
   - Le sens de descente reste supposé : par exemple, le haut de l'escalier du côté du point OSM.
   - Ensuite, réorienter les escaliers supposés qui s'écartent de plus de 15 degrés.
3. **Contrôle des voies souterraines dans une emprise ferroviaire** (28,4 km) : liste à relire par tronçon, sans
   changement automatique.
4. **Repères sur accès de métro** (18) : contrôle ponctuel du sol des accès. L'altitude est écrite en IGN69 au mm,
   mais c'est celle du repère scellé, pas celle du sol.
5. **Ne valent pas la peine** pour le sous-sol :
   - carrières et gypse (doublons) ;
   - chaussées, voie, zonage pluvial, rampes ;
   - le jeu « points de nivellement - repères », sauf pour placer les étiquettes, qui ont déjà la position.
   - PPRI et caves 1910 restent des couches de contexte, si l'affichage le veut.

## Doutes, choix, non vérifié

- **Choix** :
  - Station souterraine = profondeur du modèle de plus de 3 m et quai non aérien.
  - Rattachement d'un polygone à une station : par l'accès OSM apparié, sinon par la station la plus proche à moins
    de 250 m. Les identifiants OSM suffixés (`republique_8_9`) sont ramenés au préfixe présent dans rail_stations.
  - Classement des repères par mots du champ `complement`, relu à la main. Une première version prenait « Boucher »
    pour « bouche » ; c'est corrigé.
- **Non vérifié** :
  - Le système d'altitude des étiquettes, planche par planche : seule l'absence de décalage de -0,33 m est
    vérifiée.
  - Le niveau exact (dalle ou rue basse) à la Gare de Lyon.
  - Le tri métro / parking des 368 polygones non appariés.
  - La couverture (ouverte ou couverte) des 28,4 km de voies en emprise ferroviaire.
  - Si le sigma du sol du modèle absorbe déjà les écarts du tableau.
- La notice cite une adresse de contact pour obtenir les données PVP : rien n'a été demandé.
- **Volume** : `brut_parquet/` fait 123 Mo et n'est pas ignoré par git ; à exclure avant tout commit.
  `nivellement_stations.parquet` fait 22 Mo.
- Aucun texte des fichiers déposés ne s'adressait à l'agent.
