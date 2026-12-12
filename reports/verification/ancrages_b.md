# Vérification : ancrages du chasseur de profondeurs, lot RER (`data/interim/depth-hunter/rer.jsonl`)

Vérificateur, contexte neuf, 2026-12-12. Verdicts ligne par ligne : `reports/verification/ancrages_rer.json`.

## Ce qui a été fait

- Contrôle à 100 % (26/26) comme le veut la section 12 ; pas d'échantillonnage, donc pas de graine.
- Sources relues dans le cache seulement : 17 pages Wikipédia (`data/raw/wikipedia/fr|de/*.html`) et 4 PDF
  (`data/raw/docs/…` : avis Ae 2015, AFGC 2020, Travaux n° 956, dossier de presse EOLE 2018). Rien n'a été retéléchargé.
  Aucune source inaccessible.
- Pour chaque ligne : la citation est cherchée mot pour mot dans le texte tiré du HTML ou du PDF, et la note de bas de
  page qui porte la phrase est relue. `station_id` et `line` sont comparés à `data/interim/model/rail_stations.parquet`.
  La valeur est comparée au sol IGN (colonne `ground`) et au rail du modèle (`z_rail.parquet`, médiane des `nodes` de la station).
- `pytest` : `2 failed, 36 passed` (`test_c5_cross_validation` : `assert 0 >= 20` ; `test_c6_linked_hall`).
  Ces deux échecs ne viennent pas de ce lot. Historique de `tests/acceptance` : une seule modification après la création
  (a1b733f). Elle remplace `p.type` par `p["type"]` : syntaxe équivalente, aucun seuil changé, aucun skip ni xfail.

## Résultat

| verdict | nombre |
|---|---|
| accord | 18 |
| desaccord | 4 (a02, a03, a07 : doublons ; a08 : borne) |
| indecidable | 4 (a20 Musée d'Orsay, a21 BFM, a25 Viroflay, a26 Antony) |

**Taux de désaccord : 4/26 = 15,4 % > 10 % : lot rejeté** (section 12). Si l'on compte aussi les indécidables, 8/26 = 31 %.

Aucune valeur n'est mal lue et aucune citation n'est absente. Le rejet tient à la structure du lot : trois doublons et une
borne. Pour le refaire, il suffit de retirer ces 4 lignes. Aucune `correction` de valeur, d'objet, de station ou de ligne
n'est nécessaire.

Écarts mineurs de citation, acceptés : a05/a06 omettent l'appel de note « [3] » entre « 32 mètres » et « ou » ;
a07 écrit « m2 » quand le HTML a « m » suivi d'un 2 en exposant.

## Erreurs types

1. **Doublons comptés comme recoupements** (3) : Magenta, 30 m, répété trois fois (FR, traduction DE, article Paris-Nord non sourcé).
   La Défense, 32 m, répété deux fois (article de la gare, article du prolongement). Le chasseur les avait repérés
   dans ses notes, mais les avait gardés comme ancrages.
2. **Borne prise pour un ancrage** (1) : a08, « plus de 36 mètres sous le parvis ». La valeur ponctuelle du même avis Ae
   est à la page 11 (« corps de gare … à une profondeur de 36 m par rapport au niveau du parvis ») et elle est déjà dans
   les faits du documentaliste.
3. **Provenance non remontée** : le chasseur écrit pour toutes les altitudes « objet non dit (rail ou quai probable) »,
   sans lire les notes. Or ces notes tranchent la plupart des cas (voir plus bas).

## Avis sur les altitudes d'infobox (16 lignes : 14 RER C, a04 RER E, a26 RER B)

Aucune n'est une altitude de surface. Toutes les gares en tunnel ou en tranchée couverte ont une valeur de 4,7 à 31 m
sous le sol IGN. Le critère « à moins de 2 m du sol » ne se déclenche donc jamais. La provenance, lue dans les notes,
désigne le plus souvent le niveau des voies :

- **Profil de ligne de R. Douté** (*Les 400 profils de lignes voyageurs*, vol. 2 p. 207 ; profil en long, donc voies) :
  Haussmann - Saint-Lazare (2 m), Boulainvilliers (40), Avenue Foch (40), Henri-Martin (46), Neuilly - Porte Maillot (34),
  Kennedy (37). Verdict : accord.
- **P. Bouchez, *Ligne des Moulineaux*, p. 94** (valeurs au décimètre avec PK, donc table de profil) : Invalides 28,0,
  Pont de l'Alma 28,5, Champ de Mars 30,8, Garigliano 36,9. Verdict : accord. Les infobox arrondissent (28, 31, 37).
- **Contexte suffisant** : Saint-Ouen (22 m, infobox sans source), 9 m sous le sol dans une tranchée de 12 m (Travaux
  n° 956) ; Austerlitz (« Grandes lignes : 33 m, Banlieue : 28 m »), où la distinction par groupe de voies désigne les voies.
  Verdict : accord.
- **Indécidable** : Musée d'Orsay (27 m, sans source, gare au bord de la Seine), Viroflay RG (111 m, sans source,
  2,6 m sous le MNT IGN mesuré dans la tranchée, qui vaut mieux), Antony (52 m, sans source).
  BFM (« environ 35 m », source « Géoportail » : outil d'altitude du terrain, pas des voies ; contredit l'inventaire
  des tunnels, 28 m).
- L'objet reste « inconnu » partout : même un profil de ligne ne dit pas rail ou quai (écart d'environ 1 m, couvert par le sigma).

**Kennedy et Garigliano, au-dessus du sol IGN.** Les deux valeurs viennent de profils de ligne et décrivent donc les voies.
Elles montrent que ces gares ne sont pas en tunnel. Kennedy (37 m, sol 34,0) est une gare « semi-souterraine » adossée au
coteau de Passy, avec les voies au niveau du quai ou un peu au-dessus, sur la rampe qui monte vers le viaduc Rouelle.
Garigliano (36,9 m, sol 35,6) est une gare de plain-pied « sous l'esplanade Henri-de-France », couverte par une dalle ;
le MNT donne le terrain sous la dalle. Aucune des deux n'est sur viaduc. C'est le modèle qui se trompe : il les classe
`underground` avec un z heuristique (33,4 et 35,2). Il faut les reclasser (couvert ou transition) et laisser l'ancrage
remonter le rail.

## Écarts au modèle à signaler (pas des erreurs du lot)

- La Défense RER E : modèle 44,4 m NGF, soit 6 m sous le sol 50,7, alors que les sources disent 32 à 36 m de profondeur.
  Écart d'environ 26 à 30 m.
- Haussmann - Saint-Lazare : modèle -2,4, ancrage 2 (4,4 m). Saint-Ouen : modèle 26,1, ancrage 22 (4,1 m).
  Henri-Martin : modèle 42,3, ancrage 46 (3,7 m).

## Porte Maillot : 30 m ou 35 m

a09 (Wikipédia, « quais … 30 mètres sous terre », réf. [10], presse et site RER E 2022-2024) et a10 (AFGC 2020,
« l'ouvrage a une profondeur de 30 m ») sont indépendants entre eux. Ils sont aussi indépendants du dossier de presse
préfecture 2018 (p. 10, « située à 35 mètres de profondeur », projeté, fait documentaliste `pref_idf_eole_dp_tunnelier_p10_1`).
Les objets diffèrent (quais, ouvrage, « gare »). Il faut garder les trois valeurs distinctes : médiane, sigma élargi à l'écart.

## Ancrages retenus, par station et ligne (verdict accord)

| station_id | ligne | ancrages | valeur |
|---|---|---|---|
| magenta | RER E | a01 | 30 m de profondeur (gare) |
| haussmann_saint_lazare | RER E | a04 | 2 m NGF (profil) |
| la_defense_grande_arche | RER E | a05, a06 | 32 m et 36 m de profondeur (deux sources, à concilier) |
| porte_maillot | RER E | a09, a10 | 30 m (quais), 30 m (ouvrage, projeté) |
| saint_ouen | RER C | a11, a12 | 22 m NGF ; tranchée de 12 m |
| boulainvilliers | RER C | a13 | 40 m NGF |
| avenue_foch | RER C | a14 | 40 m NGF |
| avenue_henri_martin | RER C | a15 | 46 m NGF |
| neuilly_porte_maillot | RER C | a16 | 34 m NGF |
| invalides | RER C | a17 | 28,0 m NGF |
| pont_de_l_alma | RER C | a18 | 28,5 m NGF |
| champ_de_mars_tour_eiffel | RER C | a19 | 30,8 m NGF |
| paris_austerlitz_rer | RER C | a22 | 28 m NGF |
| avenue_du_president_kennedy_maison_de_radio_france | RER C | a23 | 37 m NGF |
| pont_du_garigliano | RER C | a24 | 36,9 m NGF |

Faits à retirer : a02, a03, a07, a08. À mettre en attente (indécidables) : a20, a21, a25, a26.

## Choix d'ambiguïté consignés

- a03 (Paris-Nord) est classé doublon, bien que la phrase n'ait pas de référence : même encyclopédie, même valeur, aucune indépendance démontrée.
- a07 est classé doublon de a05 : même valeur et même origine probable (communication EOLE), sans référence propre.
- Garigliano : la règle des 2 m n'est pas appliquée, car ce n'est pas une tranchée couverte sous la rue mais une gare de
  plain-pied sous dalle. La même source (Bouchez p. 94) donne pour trois autres gares des valeurs franchement souterraines.
