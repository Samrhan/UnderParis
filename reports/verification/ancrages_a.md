# Vérification des ancrages de profondeur, lots m05_m09 et m10_m14

Vérificateur, contexte neuf, 2026-12-12. J'ai contrôlé 100 % des ancrages (11 + 65), sur le cache uniquement, sans aucun nouveau téléchargement.
Verdicts ligne par ligne : `reports/verification/ancrages_m05_m09.json` et `reports/verification/ancrages_m10_m14.json`.

## Méthode

- **Citations.** Chaque citation est cherchée mot pour mot dans le fichier source (HTML Wikipédia débarrassé de ses balises, JSON Wikidata, texte des PDF, OCR djvu d'archive.org). Pour le passage de Biette 1906, p. 57, j'ai relu l'image de la page.
- **Profil en long de la ligne 11** (RGCF 1935, fig. 2, p. 6). La page a été rendue à 300 dpi avec PyMuPDF, puis découpée et tournée. Images dans `<dossier temporaire de session>/verif_anc/`. J'ai relu les 12 cotes de rail et les cotes de terrain de chaque palier. Chaque cote est recoupée par pente × longueur depuis la cote voisine.
- **Stations.** Tous les couples `station_id` × `line` existent dans `data/interim/model/rail_stations.parquet`.
- **Sigmas.** Tous les sigmas sont au moins égaux à la résolution. Les valeurs projetées portent bien la majoration de 10 %.
- **Tests.** `pytest` donne « 2 failed, 36 passed » : `test_c5_cross_validation` (assert 0 >= 20) et `test_c6_linked_hall`. Depuis leur création (b0fb43e), les tests d'acceptation n'ont reçu qu'un changement cosmétique (`features.type` devenu `features["type"]`). Aucun test n'a été affaibli.

## Taux de désaccord

Le taux de rejet ne compte ni les doublons ni les bornes. En revanche, une ligne qui est à la fois un doublon et fausse sur le fond compte comme désaccord.

| Lot | Ancrages | Accord | Désaccord (total) | dont doublons | dont bornes | Indécidable | Désaccords de fond | Taux | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| m05_m09 | 11 | 7 | 3 | 0 | 1 | 1 | 2 (a002, a003) | 18,2 % | **rejeté** |
| m10_m14 | 65 | 41 | 24 | 21 (+ 3 avec motif de fond) | 0 | 0 | 5 (019, 021, 034, 061, 062) | 7,7 % | accepté |

Pour m05_m09, le rejet porte sur deux lignes seulement. Les 7 accords restent sûrs. Au second rejet, la règle ne garderait que les preuves « texte » et « cote_sur_plan », ce qui n'élimine aucun de ces 7 accords. a003 (Wikidata) disparaît de toute façon.

## Erreurs types

1. **Déclaration Wikidata sans texte, présentée comme ancrage** : m05_m09_a003, cp_m10m14_019, 034, 062. Pas de citation, pas d'ancrage.
2. **Valeur détournée** : Place des Fêtes à « 22.45 m underground » (en.wikipedia, sans référence ; m05_m09_a002 et cp_m10m14_021). C'est exactement la hauteur d'élévation des escaliers mécaniques MH de Place des Fêtes dans le tableau RGCF 1935, p. 18 (« Place des Fêtes 2 22,45 »). Ce n'est pas une profondeur de quai.
3. **Doublons** : 21 lignes de m10_m14 répètent une information déjà comptée :
   - page EN traduite de la page FR ;
   - infobox EN qui cite le même chiffre ;
   - deuxième occurrence dans la même page ;
   - page « Ligne N » de la même Wikipédia ;
   - presse qui reprend entre guillemets le chiffre de la SGP.

   Le chasseur m10_m14 l'avait souvent noté (« pas une confirmation indépendante ») sans retirer la ligne.
4. **Borne prise pour un ancrage** : Opéra M8, « à plus de 16 mètres » (m05_m09_a007).
5. **Ligne attribuée sans appui** : Place des Fêtes à 27 m (fr.wikipedia). La phrase porte sur les escaliers mécaniques d'une station à deux lignes. La rattacher à M7bis (a004) ou à M11 (cp_020) est une inférence : verdict indécidable pour a004, doublon pour cp_020.
6. **État mal étiqueté** : cp_m10m14_061 (Villejuif) vient d'un texte écrit avant l'inauguration, au futur, mais il est marqué « existant ». Remarque voisine pour Soyer 1941 (a010, a011) : ouverture en 1942, mais la construction est achevée et le texte est au présent. Je les ai acceptés, la note doit le dire.
7. **Erreurs de note, sans effet sur la valeur** :
   - Quai de la Rapée (a008) : la note dit « sans appel de note », mais la phrase porte [Anm. 2][6] (Tricoire, p. 196 ; « au-dessus du niveau de la mer »).
   - Rambuteau (cp_003) : la note donne un terrain de 35,43, je relis 35,93.
   - Télégraphe (cp_015) : la citation n'inclut pas le mot « Télégraphe ».

## Cas signalés

- **Place des Fêtes** : 27 / 24 / 22,45 m.
  - 27 m : seul l'ancrage RGCF (rail M11, texte p. 5, cp_014) est retenu.
  - 24 m : Wikidata sans texte, rejeté. de.wikipedia dit « Station der Linie 11 in 24 m Tiefe » (fait non ancré, candidat M11 objet inconnu).
  - 22,45 m : hauteur d'escalier, rejeté.
  - La 7 bis n'a aucun ancrage valable.
- **Villejuif - Gustave Roussy** : 36,7 m pour les quais M14 (cp_060). Le 42,75 de `data/interim/wikidata/stations.parquet` est la moyenne de 36,7 (M14) et 48,8 (M15) : à exclure partout où il serait utilisé.
- **Lamarck - Caulaincourt** : 25 m sous l'entrée rue Lamarck. Le MNT à l'entrée OSM (14 m du point station) donne 85,17 m, contre 86,37 m au sol modèle. L'écart de 1,2 m dépasse un peu le sigma de 1,0. À utiliser de préférence comme altitude, environ 60,2 m (85,17 − 25).
- **Opéra M7 / M8** : valeurs de projet (1903-1906) au point de croisement sous la place de l'Opéra. M7 (11 m, rail) est accepté avec etat projete et sigma 2. M8 est une borne.
- **Gare d'Austerlitz M5** : 40,30 m est la sous-face des poutres du pont-station. Classement « radier » accepté parce que la note le dit. Le rail est plus haut : ne jamais l'utiliser comme cote de rail.

## Ancrages retenus (accord), par station × ligne

| Station | Ligne | Ancrages retenus (id : valeur, objet) |
|---|---|---|
| buttes_chaumont | M7bis | a001 : 31 m, quai |
| maison_blanche | M7 | a005 : 14 m, inconnu |
| opera | M7 | a006 : 11 m, rail, projeté (croisement) |
| quai_de_la_rapee | M5 | a008 : alt. 35,71, rail |
| gare_d_austerlitz | M5 | a009 : alt. 40,30, sous-face des poutres (« radier ») |
| gare_du_nord | M5 | a010 : alt. 38,25, rail (origine du prolongement) |
| eglise_de_pantin | M5 | a011 : alt. 41,34, rail |
| chatelet | M11 | cp_001 : alt. 23,36, rail |
| hotel_de_ville | M11 | cp_002 : alt. 23,24, rail |
| rambuteau | M11 | cp_003 : alt. 25,85, rail |
| arts_et_metiers | M11 | cp_004 : alt. 22,50, rail |
| republique | M11 | cp_005 : alt. 20,26, rail |
| goncourt | M11 | cp_006 : alt. 30,04, rail |
| belleville | M11 | cp_007 : alt. 42,50, rail |
| pyrenees | M11 | cp_008 : alt. 65,91, rail ; cp_013 : 24 m, rail |
| jourdain | M11 | cp_009 : alt. 76,06, rail ; cp_018 : 20 m, inconnu |
| place_des_fetes | M11 | cp_010 : alt. 82,54, rail ; cp_014 : 27 m, rail |
| telegraphe | M11 | cp_011 : alt. 95,23, rail ; cp_015 : 27 m, rail ; cp_016 : alt. 96, rail ; cp_017 : 20 m, inconnu |
| porte_des_lilas | M11 | cp_012 : alt. 97,49, rail |
| montreuil_hopital | M11 | cp_022 : 20 m, quai |
| serge_gainsbourg | M11 | cp_023 : 20 m, quai |
| romainville_carnot | M11 | cp_024 : 26 m, quai ; cp_026 : 25 m, quai, projeté |
| la_dhuys | M11 | cp_027 : 25 m, quai, projeté |
| abbesses | M12 | cp_029 : 36 m, quai |
| lamarck_caulaincourt | M12 | cp_035 : 25 m, quai (repère : entrée) |
| front_populaire | M12 | cp_039 : 20 m, inconnu |
| aime_cesaire | M12 | cp_041 : 22 m, quai |
| mairie_d_aubervilliers | M12 | cp_043 : 26 m, inconnu |
| saint_denis_pleyel | M14 | cp_044 : 27 m, rail ; cp_047 : 28 m, quai |
| mairie_de_saint_ouen | M14 | cp_048 : 21 m, quai |
| saint_ouen | M14 | cp_049 : 18,3 m, quai |
| porte_de_clichy | M14 | cp_051 : 26 m, quai |
| pont_cardinet | M14 | cp_053 : 20 m, quai |
| madeleine | M14 | cp_055 : 26 m, quai |
| maison_blanche | M14 | cp_056 : 21 m, inconnu |
| hopital_bicetre | M14 | cp_058 : 26 m, quai ; cp_059 : 22 m, inconnu |
| villejuif_gustave_roussy | M14 | cp_060 : 36,7 m, quai |
| chevilly_larue | M14 | cp_063 : 20 m, quai, projeté |
| thiais_orly | M14 | cp_064 : 26 m, quai |

## Avis sur le profil RGCF 1935 de la ligne 11

**Lecture.** Les 12 cotes de rail des paliers de station sont exactes. Chacune se retrouve par pente × longueur depuis la précédente à 0,02 m près, sauf deux écarts d'impression : 0,06 m avant Châtelet, et 0,03 m sur la pente de 4 ‰ × 330 m après Arts et Métiers. La seule ambiguïté de lecture, le début du palier de Jourdain (« 76,00 » / « 76,06 »), est levée par le calcul (66,05 + 40 ‰ × 249,91 = 76,05). Les déclivités sont dans les règles (palier 0, 4 ‰ aux têtes de station, 40 à 42 ‰ en rampe).

**Référentiel altimétrique.** J'ai comparé les cotes de terrain du profil (moyenne des cotes lues au droit du palier) au champ `ground` de `rail_stations.parquet` :

| Station | Terrain profil | Sol modèle | Écart |
|---|---|---|---|
| Châtelet | 35,94 | 36,14 | −0,20 |
| Hôtel de Ville | 36,40 | 35,41 | +0,99 |
| Rambuteau | 35,25 | 35,57 | −0,31 |
| Arts et Métiers | 33,81 | 34,22 | −0,40 |
| République | 35,59 | 35,16 | +0,43 |
| Goncourt | 43,31 | 45,58 | −2,27 |
| Belleville | 52,67 | 52,80 | −0,12 |
| Pyrénées | 91,62 | 89,95 | +1,67 |
| Jourdain | 97,33 | 97,24 | +0,09 |
| Place des Fêtes | 107,87 | 108,81 | −0,94 |
| Télégraphe | 121,19 | 122,53 | −1,34 |
| Porte des Lilas | 114,09 | 113,88 | +0,21 |

- Sur les 12 stations, l'écart médian est de −0,16 m (moyenne −0,18, écart-type 1,03).
- Sur les 8 stations en terrain peu pentu, l'écart médian est de −0,01 m (moyenne +0,09).
- Les grands écarts (Goncourt, Pyrénées, Télégraphe, Hôtel de Ville) tombent sur des rues en pente. Ils viennent de la position du point station par rapport au palier, pas du référentiel.

Je ne détecte aucun décalage systématique supérieur à environ 0,2 m entre le nivellement du profil et celui du modèle. Le sigma de 0,5 m des chasseurs couvre l'incertitude de référentiel.

**Recoupements indépendants.**
- Le texte du même article donne 24 m à Pyrénées et 27 m à Place des Fêtes et à Télégraphe. Le sol modèle moins le rail du profil donne 24,0, 26,3 et 27,3 m.
- fr.wikipedia donne les voies de Télégraphe à 96 m, contre 95,23 au profil.

**Avis.** Le profil est fiable : source primaire, cotes cohérentes entre elles et avec le relief actuel. Ce sont les meilleurs ancrages des deux lots. On peut les utiliser en altitude (methode `elevation_document`, sigma 0,5) plutôt qu'en profondeur dérivée.

## Doutes et choix d'ambiguïté

- **a004** (Place des Fêtes, 27 m, fr.wikipedia) : verdict indécidable plutôt que correction de ligne vers M11, pour ne pas faire passer une inférence pour un fait. L'information est déjà portée par cp_014.
- **cp_061** : traité comme doublon de cp_060, car c'est le même chiffre de la SGP.
- **Plusieurs pages d'une même Wikipédia** (station et ligne) qui répètent un chiffre sont traitées comme non indépendantes.
- **Stations construites mais non encore ouvertes à la date du texte** (Soyer 1941, 20 Minutes 2022, Sortir à Paris 20 juin 2024) : acceptées quand le texte est au présent et décrit l'ouvrage achevé. Elles ne sont pas assimilées à des valeurs projetées.
