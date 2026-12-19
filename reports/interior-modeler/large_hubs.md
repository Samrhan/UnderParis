# Modeleur d'intérieurs : Étoile (reprise), Gare de Lyon, Montparnasse, Gare du Nord, La Défense

Produit le 2026-12-13. Rejouable : `uv run python -m pipeline.export.hub_interiors`. Aucun accès réseau. Rien écrit dans
`data/raw/`, `data/canonical/`, `pipeline/inference/`, `SOURCES.yaml` ni les lots de faits. Aucune source nouvelle : tous les
faits cités existaient. **Rien n'a été vu à l'écran** : la chaîne (canonique, tuiles, captures) n'a pas été rejouée.

## Mécanismes ajoutés

1. **Annotation d'objets OSM par des textes** (`data/interim/hubs/documented_annotations.yaml`, fonction `annotate_doc`).
   Pour un objet qu'OSM dessine déjà : nom écrit (seulement si OSM n'en a pas), texte court, rubrique « écrit / supposé »,
   faits. Rien n'est ajouté ni déplacé. Le rapprochement objet OSM / objet du texte est dit supposé. Contrôles rapportés,
   jamais imposés : `checks_dz` (écart de deux cotes d'une même figure, ou dénivelée écrite d'escalier, comparé au modèle ;
   option `vertex` pour le haut d'une volée) et longueur écrite comparée à l'objet (tracé OSM, ou grand côté du rectangle
   minimal pour une surface). Sortie : `documented_annotations` dans `poles.json`, section « Objets OSM annotés par des
   textes » dans `reports/hub_interiors.md`.
2. **Bout `osm`** dans la table des correspondances : un couloir documenté peut aboutir au nœud central d'un espace OSM.
3. **« Descente d'abord »** (bout de départ = salle documentée, niveau non écrit) : volée dans l'emprise de la salle, le long
   de son grand axe, pied au droit de l'arrivée, puis palier au niveau de l'arrivée. Essayée en dernier recours ; gardes
   inchangées. Correction liée : un couloir dont un bout est une salle documentée part de la salle elle-même, jamais d'un autre
   nœud de sa composante.
4. **Échelle des niveaux : non modifiée.** Dans les quatre pôles, les hauteurs écrites contredisent des points fixes tenus par
   des quais du modèle (qu'on ne déplace pas) ou demandent une cote absolue (refusée). Aucune correction n'était propre :
   écarts rapportés.

## 0. Charles de Gaulle - Étoile

- Objets : 36 -> 39 (supposés 28 -> 31). Qualité : fragments (inchangée). Composantes : 3 -> 2.
- `etoile_carnot_rer_proche` **tracée** (descente d'abord) : volée de 18,7 m de dénivelée dans l'emprise de la salle Carnot
  (52,0 m -> quai RER A 33,3 m), palier de 18 m au niveau du quai, raccord de 97 m le long du quai. La nature de la liaison
  n'est pas écrite (« escaliers puis couloir », fixes ou mécaniques non dit, `etnav_009`) : objet `stair`, emplacement,
  sens et pente supposés. La salle Carnot est maintenant reliée au RER A.
- Toujours refusées par les gardes : `etoile_carnot_rer_oppose` (le palier au niveau du quai coupe les voies RER A à
  +1,1 m ; dessus ou dessous non écrit), `etoile_carnot_m1` (palier au niveau du quai M1 coupant les voies M1 et M6 à moins
  de 1,3 m), `etoile_friedland_rer_oppose`, `etoile_rer_m1_m6`. Pas de solution propre : il faudrait savoir si l'on passe
  dessus ou dessous les voies.

## 1. Gare de Lyon

- Objets : 230 -> 230 (supposés 30 -> 30) ; 1 objet OSM annoté ; qualité complet (inchangée).
- **Ajouté** : `gdl_m14_passerelle` (`gdl_eq_026`, `rer_a_gdl_vdf_008`, `apport_gares_poles_gdl_006`) : escalier de
  7,1 m depuis l'appui de la ligne 14 (voie du modèle, OSM n'a pas le quai), puis passerelle de 44 m au niveau de la salle
  vers la zone d'accès M14 décrite par OSM. Tracé et niveau supposés. Elle remplace la liaison générique M1/RER - M14.
- **Annoté** : salle OSM « Espace de correspondance RER & Métro » (`gdl_salle_echanges`), rapprochement supposé.
- **Hauteurs écrites (coupe de 1977, p. 18), contrôle sans correction** :
  - salle - quai RER A : 11,20 m écrits (`hlra_051`, `hlra_053`), 12,11 m au modèle (+0,91) ;
  - salle - quai RER D : 5,00 m écrits (`hlra_052`, `hlra_053`), 3,10 m au modèle (-1,90) ;
  - quai RER D - quai RER A : 6,20 m écrits, 9,01 m au modèle (+2,81).
  Les deux premiers écarts ne peuvent pas être tenus ensemble : les quais du modèle sont à 9,0 m l'un de l'autre contre
  6,2 m écrits. Le level -2 est aussi tenu par le quai M1. Corriger demanderait de déplacer un quai : refusé.
- **Mis à jour** : `gare_de_lyon_rer_m1` passe en `existing` (couloirs sous le fond de gare, maquette de 1977, `gdl_eq_024`).
  Le trottoir roulant (70 ou 80 m) n'est plus une longueur d'objet : c'est un projet, gardé en désaccord. L'écart de
  -73 % disparaît.
- Non fait : le **hall 3**. Aucun placement écrit en mots n'est utilisable (pas de quai ni de sortie de référence) ; et la
  « Connexion espace RER - Métro ligne 1 » n'est pas rapprochée de la mezzanine M1 (rapprochement trop faible).

## 2. Montparnasse - Bienvenüe

- Objets : 193 -> 193 (supposés 7 -> 7) ; 3 objets OSM annotés ; rien n'est doublé.
- `mpb_galerie_trottoirs` : la surface de couloir OSM du level -3 et le trottoir roulant OSM (rapprochement supposé).
  - Longueurs : trottoir OSM 186 m contre 183 m (médiane de 185 / 183 / 180 m : +2 %).
  - Surface : 281 m au rectangle minimal contre 210 m écrits (+34 %). La surface OSM déborde sans doute la galerie seule.
- `mpb_salle_echange_gare` : aire OSM « Métro » rapprochée de la salle de contrôle de 1969. Hauteur des trois escaliers
  vers la galerie : 4,50 m écrits (`mpb_eq_011`), 3,98 m au modèle (-0,52). Désaccord gardé avec « 1,50 m » (`mpb_eq_015`).
- `montparnasse_nord_sud` mis à jour : faits `mpb_eq_*`, trottoirs 183 m (180-185), dates 25 ou 27 juillet 1968.
- Non faits : salles Bienvenüe et 18-Juin. Aucune salle OSM nommée, et un rapprochement demanderait de lire un plan.
  La galerie Raoul-Dautry est désaffectée : non tracée.

## 3. Gare du Nord - Magenta - La Chapelle

- Objets : 597 -> 597 (supposés 13 -> 13) ; 3 objets OSM annotés.
- `gdn_mezzanine_rer` = salle OSM « Hall 4 » (345 m sur 52 m, contre 320 m sur 50 m écrits ; rapprochement supposé).
  - Hauteur au-dessus des quais RER : 5,00 m écrits (`hl_096`, `hl_097`), 4,85 m au modèle (-0,15).
- `gdn_salles_acces_sud` : deux salles OSM superposées au sud des quais RER (levels -2 et -1 ; 90 x 39 m et 89 x 18 m, contre
  70 x 24 m écrits).
  - Salle des billets au-dessus de la salle des échanges : 3,64 m écrits (`gdn_eq_012`, `gdn_eq_013`), 2,78 m au modèle
    (-0,86).
  - Non corrigé : le level -1 est réparti entre le sol et le level -2.
- `gare_du_nord_la_chapelle` mis à jour (`gdn_eq_025` à `028`, `033` à `035`, `066`). Désaccords gardés :
  - longueur 170 / 140 m, et 120 m pour la seule partie souterraine ;
  - largeur 3,50 / 6,25 / 6 m ;
  - ouverture en 1981 ou « depuis 1993 ».
  Le tracé reste de 61 m contre 155 m (-61 %, signalé). Il n'est pas allongé, car le parcours réel n'est pas écrit.
- Trottoirs de la mezzanine (74 et 80 m, 1976) : projet, non tracés. Tunnel Magenta - Gare de l'Est (ouverture 2027) : non
  tracé. Projets Gare du Nord 2024 et Mass Transit : rien.

## 4. La Défense

- Objets : 575 -> 575 (supposés 18 -> 18) ; 29 objets OSM annotés ; aucun objet ajouté.
- Contrôles (différences de deux cotes NGF d'une même page ou d'un même tableau, étude d'impact Eole 2018) :
  - `ldf_faille`, 8 volées OSM autour de l'accès CNIT : 20,55 m écrits, 16,99 m au modèle (-3,56) ;
  - `ldf_emergence_grande_arche`, 3 escaliers mécaniques et 1 escalier au sud-ouest de la mezzanine : 24,73 m écrits,
    17,59 m au modèle (-7,14) ;
  - `ldf_corr_rer_a`, couloir sud-est, 4 escaliers mécaniques et 2 escaliers : 5,67 m écrits, 6,25 m au modèle (+0,58) ;
  - `ldf_corr_ouest`, deux volées de quatre escaliers mécaniques : 17,71 m écrits, 16,99 m au modèle (-0,72) ;
  - `ldf_salle_echanges`, surface OSM du level -2 : grand côté 264 m contre 225 m écrits (+18 %).
- **Écart rapporté, non corrigé** : les levels -1 à -3 sont tassés entre le sol IGN de référence (52,6 m) et les quais M1
  (48,6 m).
  - Aucun écart écrit ne relie la salle à un quai : la cote (51,50) de 1965 n'a pas de repère, et l'écart de 1,35 m au
    niveau C du CNIT n'a pas de sens écrit.
  - Les dénivelées de la Faille et de l'émergence montrent que le haut réel est au-dessus du sol IGN de référence
    (niveau C +53,14, cour anglaise +57,47).
  - Le quai RER E du modèle (28,53 m) est 2,6 m au-dessus de la cote écrite +25,92 NGF. Un point fixe « mezzanine = quai
    RER E + 6,67 m » placerait la mezzanine à 35,2 m, plus loin encore de +32,59 écrit. Ce n'est pas propre : non fait.
    C'est à revoir dans les ancrages, hors de mon périmètre.
- Non faits :
  - le balcon : aucune surface OSM identifiable ;
  - la sortie Gambetta : valeurs « de l'ordre de » ;
  - la liaison CNIT C - salle : sens de l'écart non écrit ;
  - la gare routière : état non confirmé.

## Remarques d'affichage (message du coordinateur)

1. **Méthode d'une salle au plancher relatif au quai.**
   - Nouvelle colonne `method_caption`, exportée en clé `ml` par `pipeline/export/tiles.py`. La fiche l'affiche à la
     place du libellé générique (`viewer/src/main.ts`).
   - Texte : « écart écrit (différence de deux cotes d'une même coupe) ajouté à l'altitude des quais du modèle : valeur
     déduite, pas une cote ».
   - La valeur de méthode reste `floor_level_converted` (trait en tirets, « valeur convertie ou interpolée ») : `pipeline.checks`
     et les légendes sont inchangés.
2. **Texte publié et Écrit / supposé** : sans `dimensions.text`, le texte publié reprend la règle des dimensions. Pour la
   mezzanine centrale d'Auber, il dit donc « largeur 17 m écrite (hlra_025) ; longueur supposée… », comme l'autre rubrique.
3. **Fiche du pôle** (`viewer/src/panel.ts`, `viewer/src/data.ts`).
   - `quality_detail` porte maintenant `assumed_documented`, `assumed_generic` et `texts` ; `_hub_map` les exporte.
   - La fiche compte les tracés d'OpenStreetMap, ceux attestés par des textes et les liaisons génériques.
   - Elle cite les textes à côté d'OpenStreetMap.
   - En plus : « Texte publié » d'un objet OSM annoté ne dit plus « tracé supposé » (seulement pour un objet `assumed`).

## Tests et contrôles

- Tests écrits avant le code et vus en échec :
  - `tests/test_documented_labels.py` : 4 échecs ;
  - `tests/test_etoile_descent.py` : 1 échec. Mon test, corrigé avant le code : un statut « tracé documenté refusé »
    commençait aussi par « tracé ». J'ai resserré l'assertion ;
  - `tests/test_gare_de_lyon_documented.py` : 4 échecs, 1 erreur ;
  - `tests/test_documented_montparnasse.py` : 3 échecs ;
  - `tests/test_gare_du_nord_documented.py` : 3 échecs ;
  - `tests/test_la_defense_documented.py` : 2 échecs.
- Aucun test existant modifié.
- `uv run pytest tests -q` : 199 passed, 2 warnings. Pendant le travail, `tests/test_street_profile.py` (autre agent)
  échouait à l'import, puis il est passé.
- `uv run python -m pipeline.checks` : 0 violations. Il lit `data/canonical/`, non régénéré : il ne voit pas encore ces
  changements.
- `npx tsc --noEmit` (viewer) : sans erreur.

## Pas vérifié

- Aucun rendu à l'écran : canonique, tuiles et captures non rejoués.
- Les rapprochements objets OSM / objets des textes sont supposés : contrôlés seulement par niveau, position en mots et
  dimensions du modèle.
- Les citations n'ont pas été relues sur les documents : les faits ont déjà été contrôlés par leurs lots.

## Correctif : niveau des paliers d'arrivée

- Défaut : un couloir ou un palier tracé à la hauteur d'arrivée d'une liaison documentée portait le niveau de la salle de départ. À l'Étoile, quatre paliers au niveau des quais du RER A (33,30 m) portaient le level -1 de la salle. Le contrôle `floor_levels_ordered` signalait donc une violation.
- Règle : un couloir ou un palier prend le niveau du bout dont il partage l'altitude. C'est la salle de départ s'il est à sa hauteur, sinon l'arrivée (quais ou espace rejoint). Les jonctions suivent la même règle. Les volées gardent la règle des escaliers.
- Effet : Étoile, quatre paliers RER A passent de -1 à -5, et le palier d'arrivée de `etoile_m2_m1_m6` passe de -3 à -2. Auber, Gare de Lyon et Haussmann ne changent pas : leurs couloirs sont déjà au niveau du nœud de même altitude, ou sans niveau.
- Test : `tests/test_floor_level_documented_landings.py`, écrit avant le code. Ses trois tests échouaient avec l'ancienne règle.
- Reste signalé : le couloir de départ de `gare_de_lyon_rer_m1` est à 34,53 m, avec le level 0 du nœud RER A d'où il part. Les objets OSM de level 0 du pôle sont vers 38,6 m. C'est un écart de l'échelle d'OSM, pas de cette règle.
