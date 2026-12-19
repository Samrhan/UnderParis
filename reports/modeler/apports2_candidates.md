# Modélisateur, lot apports2_candidats : appuis du rail tirés de la deuxième vague d'apports (D-022)

Ce lot ne fait que préparer des candidats. Je n'ai lancé ni `pipeline.inference.anchors`, ni `pipeline.inference.altitudes`,
ni la chaîne d'export. Aucun candidat n'entre dans le modèle sans verdict d'un Vérificateur. J'ai lu
`data/interim/model/` et les ancrages sans y écrire.

## Ce qui a été fait

- J'ai lu les cinq lots de faits (295 faits) : `apport_avp_l14n_livret2_a`, `apport_avp_l14n_livret2_b`, `apport_avp_l14n_livret3`,
  `apport_avp_l15s_livret2` et `apport_navigateur_divers`. Le motif `apport_*.jsonl` de
  `pipeline/inference/campaign_anchors.py` les prenait déjà. Avant mon travail, il y avait 85 faits examinables non classés, et le
  test existant `test_nothing_of_non_class_and_contributions_classes` échouait. Il en reste **0**.
- J'ai ajouté 5 candidats à la `TABLE`, de `ap_008` à `ap_012`. Les autres faits examinables de ces lots sont rangés dans `DISCARDED` avec
  leur motif : 67 faits répartis en 11 groupes.
- Ces candidats sont écrits dans un **lot à part**, `data/interim/depth-hunter/campagne_apports2.jsonl` (lot
  `campagne_apports2`), au même format que les autres lots. La fonction `exit_of` choisit le lot :
  - `cn_` va dans `campagne_nuit` ;
  - `ap_001` à `ap_007` vont dans `campagne_apports` ;
  - `ap_008` et les suivants vont dans `campagne_apports2`.

  Tant qu'il n'a pas de verdict, `pipeline.inference.anchors` lit ce lot mais n'en retient aucune ligne.
- J'ai vérifié par SHA-256, avant et après `uv run python -m pipeline.inference.campaign_anchors`, que les lots existants n'ont pas
  changé d'un octet :
  - `campagne_nuit.jsonl` : `263eb8d0…5cf516` avant et après ;
  - `campagne_apports.jsonl` : `96d0a655…af63` avant et après.

  Le script a aussi réécrit `reports/campaign_anchors.md`, qui est son rapport rejouable.
- Tests : j'ai écrit `tests/test_anchors_contributions2.py` (17 tests) avant le code. Je n'ai modifié aucun test existant.
  Résultats de `uv run pytest tests -q` :
  - juste après l'écriture du lot : **88 passed** ;
  - au dernier passage : **1 failed, 87 passed**. L'échec est `tests/acceptance/test_v0.py::test_c4_realism` (7 violations
    `croisement_garde` dans `data/canonical/`). Ce test porte sur les sorties du modèle, que l'autre Modélisateur est en train de
    recalculer (`data/interim/model/crossings.parquet` modifié pendant ma session). Je n'ai touché ni au modèle ni à
    `data/canonical/`.
  - Mes 17 tests et les 13 tests de la première vague passent.
  - Avant mon travail : 1 failed (`test_nothing_of_non_class_and_contributions_classes`, faits de la vague 2 non classés), 70 passed.

## Candidats

Le rail implicite suit la conversion de `pipeline.inference.anchors` : on retire au quai la hauteur de quai du modèle (RER 1,10 ;
métro 0,85), avec une incertitude de 0,1 m. La note de chaque candidat de quai le dit. Le sigma vaut le plancher de la table, plus
0,5 pour un état projeté. Pour la référence « Modèle », j'ai pris le z_rail moyen des nœuds de quai de
`data/interim/model/z_rail.parquet`, tel qu'il était au moment de la lecture. Ce fichier est en cours de recalcul par un autre agent.

| Id | Station x ligne | Objet, règle | Valeur | Sigma | Rail implicite | Appui actuel (écart) | Modèle (écart) |
|---|---|---|---|---|---|---|---|
| ap_008 | saint_denis_pleyel x M14 | quai, altitude NGF écrite (AVP 2017, livret 2, p. 154 du fichier) | 9,50 NGF | 1,0 (projet) | 8,65 | 9,23 (−0,58) | 10,06 (−1,41) |
| ap_009 | sevran_beaudottes x RER B | rail (objet interprété), altitude NGF écrite (livret 2, p. 152) | 49,0 NGF | 1,0 | 49,0 | aucun | 50,28 (−1,28) |
| ap_010 | sevran_livry x RER B | quai, milieu de la fourchette NGF écrite 56,25-57,67 (p. 122) | 56,96 NGF | 1,0 | 55,86 | aucun | 56,23 (−0,37) |
| ap_011 | saint_maur_creteil x RER A | quai, altitude NGF écrite (AVP L15 Sud 2016, livret 2, p. 64) | 44,40 NGF | 0,5 | 43,30 | 43,30 (0,00) | 41,26 (+2,04) |
| ap_012 | porte_de_saint_cloud x M9 | rail, différence sol − rail de la fig. 5 (Génie civil 1921, projet) | 36,20 − 27,48 = 8,72 m | 1,5 (projet) | 28,05 | aucun | 23,91 (**+4,14**) |

### Saint-Denis Pleyel, ligne 14

- **L'appui actuel (9,2) n'est pas une cote de quai.** C'est la médiane de deux profondeurs publiées, appliquées au sol IGN du
  modèle (37,16) :
  - Wikipédia, 27 m, prise comme profondeur du rail, donne un rail à 10,16 ;
  - sortiraparis, 28 m, prise comme profondeur du quai, donne un rail à 8,31.

  Le 9,2 ressemble au quai écrit (9,50), mais ce n'est qu'une coïncidence de la médiane. Le Lecteur pensait plutôt que le 9,2 était
  une cote de quai : ce n'est pas le cas.
- Quai écrit à +9,50 NGF : avec la hauteur de quai de la ligne 14 (0,85), le rail est à **8,65 NGF**.
- Profondeur écrite de 28,0 m sous le terrain : elle se compte depuis le rez-de-chaussée de l'AVP (37,50 − 28,00 = 9,50). Elle ne dit
  donc rien de plus que la cote, et je l'ai mise en recoupement :
  - appliquée au sol IGN (37,16), elle donne un quai à 9,16 et un rail à 8,31 ;
  - les 28 m de sortiraparis viennent très probablement du même chiffre de la Société du Grand Paris.
- Recoupement par la mesure sur le profil (livret 3, p. 29) : rail à 8,3. C'est une mesure sur un dessin (D-015), elle ne fait pas un
  appui. Elle est à 0,35 m du rail implicite.
- **Avis.** La cote NGF écrite devrait passer avant les deux profondeurs publiées, comme à Porte Maillot (addendum D-022). Si
  ap_008 entre seul avec elles, la médiane des trois valeurs (10,16 ; 8,31 ; 8,65) reste 8,65. L'effet est de −0,6 m sur l'appui.

### Sevran-Beaudottes, RER B : le « 49,0 » est-il le quai ou le rail ?

Je retiens le **rail**, avec un sigma de 1,0 et le motif écrit.

- La p. 152 nomme ce niveau avec les quais (« deux quais du RER B (Niveau S1 – 49,0 m NGF) »).
- La p. 177 place le radier du passage sous voies à 42.38, à 7.72 m sous les quais et à 6,57 m du Z rail. On en déduit un quai à
  50,10 et un rail à 48,95.
- Le repère de la p. 177 n'est pas écrit. Il est du même ordre que le passage SNCF, à 42,54 NGF (p. 158).
- La différence entre les deux distances (1,15 m) est la hauteur de quai écrite p. 175.

Le 49,0 est donc à 0,05 m du rail et à 1,1 m du dessus de quai. Lu comme un quai, il mettrait le rail à 47,9, à 1,1 m de mon choix :
le sigma de 1,0 couvre en partie cet écart. Le modèle actuel (interpolé) est à 50,3, soit 1,3 m au-dessus. La profondeur du rail
sous l'entrée (56,30 NGF) serait de 7,3 m.

### Les autres

- **Sevran-Livry.** Gare de surface. Les trois quais n'ont pas la même hauteur (de 0,55 à 1,15 m, p. 140). La règle du modèle (1,10)
  donne un rail à 55,86, alors que les hauteurs écrites donneraient plutôt 56,2 à 56,5. D'où le sigma de 1,0.
- **Saint-Maur - Créteil.** Même valeur que l'appui actuel (Wikipédia, 44,4). C'est une source primaire indépendante, et rien ne
  change si elle entre. L'écart de +2,0 m avec le modèle vient du modèle lui-même : l'appui actuel est déjà à 43,3.
- **Porte de Saint-Cloud.** C'est un projet de 1921 (cinq voies et trois quais dessinés), pour une station ouverte ensuite. Deux sols
  sont écrits sur la coupe : 36,200 et 36,100 (recoupement : 8,62 m). La profondeur de 8,7 m met le rail 4,1 m au-dessus du modèle.
  C'est le plus gros écart du lot, à relire en premier.

## Écartés (67 faits des cinq lots), avec motif

- **Point de ligne (9)** : tunnel de la ligne 14 hors de la gare. Il s'agit du rail à l'OA 631 (−1,690 NGF) et du point bas du profil
  (−1,685), du rail et du « QUAI » technique du puits OA 332 (5,680 et 6,780 NGF), du puits Cachin (rail 6,40, TN 35,72, sans repère,
  différence 29,3 m) et des profondeurs de puits du texte (32,7 m ; 29,5 m, confiance 0,4).
- **Station absente (27)** : gares des lignes 15, 16 et 17 (absentes du modèle), rail de la ligne 15 à l'OA 631, profil des lignes
  16 et 17.
- **Objet hors liste (13)** : passages et couloirs, passerelles aériennes vers le RER D, fondations du viaduc de Saint-Maur, radier
  d'égout à Montreuil, rail de la ligne d'Auteuil à la Muette (autre ligne).
- **Sol seul (7)** : rues projetées de Saint-Denis Pleyel ; terrains du Bourget, de Saint-Maur, de Créteil - L'Échat et du Vert de
  Maisons ; sol de Saint-Augustin (1921), sans rail sur la figure.
- **Repère non écrit (5)** :
  - Les Ardoines : « voies » 34,89 et 34,12, objet interprété, confiance 0,5 à 0,55. En recoupement, mezzanine (28,32) + 7,28 donne
    un quai vers 35,6 et un rail vers 34,5, contre 34,8 au modèle.
  - Alma-Marceau : rail « (20,03) » sans sol ; « 6m45 » sous l'étiage de la Seine (cette référence n'est pas le sol).
  - Seuil de « cote 26,50 » du tronçon Trocadéro - Opéra.
- **Doute (3)** :
  - deux coquilles signalées par les Lecteurs : 59,92 à Sevran-Livry ; sous-quais à +13,20 à Saint-Denis Pleyel ;
  - Croix de Chavaux (coupe de 1937, confiance 0,4, légende du cartouche absente).
- **Borne (2)** : « moins de 30 mètres » ; « plus de 2 mètres » sous la nappe.
- **Objet et référence inconnus (1)** : profondeur moyenne de 27,5 m des gares du Grand Paris Express.
- **Créteil - L'Échat (ligne 8) et Le Vert de Maisons (RER D)** : aucune cote de rail ou de quai écrite pour la ligne du modèle, donc
  pas de candidat.
- **Recoupements (22 faits)** : ils sont listés dans le champ `cross_check` de chaque candidat et ne comptent pas.

## Tunnel de la ligne 14 au nord de Saint-Denis Pleyel : peut-on en faire des appuis ?

Oui, en principe. Le modèle sait déjà prendre des appuis de pleine voie : `pipeline/inference/tunnel_points.py` écrit
`data/interim/anchors_points.parquet` (ligne, repère, nœud, z_rail, sigma), que `anchors_rail` d'`altitudes.py` lit comme un appui
sur un seul nœud. Il le fait déjà pour les lignes 1, 3, 4 et 12. Pour l'OA 631 (rail −1,690 NGF, écrit) et l'OA 332 (rail 5,680 NGF,
écrit), il faudrait :

1. **Situer chaque ouvrage sur la voie.** Les repères actuels sont une rue, la Seine, ou `from:A:B:distance` entre deux stations.
   Au-delà du terminus, il n'existe pas de station B. Il faut donc une nouvelle forme de repère :
   - soit une distance le long de la voie depuis le terminus, tirée du point kilométrique du profil (p. 29, « PB: 5110+464.601 ») et du
     point kilométrique de la gare ;
   - soit des coordonnées en plan relevées sur une carte cotée. Les cartes des p. 12 et 27-28 n'ont pas d'échelle relevée. Mesurer sur
     ces cartes serait une mesure sur un dessin (D-015).
2. **Vérifier que le modèle a des nœuds à cet endroit.** Les nœuds de la ligne 14 s'arrêtent à environ 1,08 km au nord de la gare.
   L'arrière-gare fait 1 160 m : l'OA 332, à son extrémité, risque d'être juste hors du graphe.
3. **Faire relire les deux cotes par un Vérificateur.** Elles ont été lues sur des images floues : le dernier chiffre est incertain,
   et le `sigma_reading` vaut 0,02.
4. **Puits Cachin, côté sud.** Le repère n'est pas écrit : seule la différence de 29,3 m peut servir, appliquée au sol IGN au droit
   du puits. Cela demande une ligne `depth` dans `tunnel_points`, comme pour les cotes « radier » ou « dessous du tube ». C'est
   l'ouvrage de la RATP (prolongement Saint-Lazare - Mairie de Saint-Ouen) : sa position doit être confirmée.

Ces points contraindraient la pente du tunnel : descente à 20 ‰ sous le Landy, point bas, remontée à 5 ‰. Ils ne touchent pas la
gare. Je ne l'ai pas codé.

## Questions pour le Vérificateur (relecture à l'aveugle, sans la valeur)

1. AVP 2017, lignes 14 Nord, 16 et 17 Sud, livret 2, fichier des pages 195-388, p. 154 du fichier (p. 348 du livret) : quelle cote
   est écrite pour le niveau N-4 des quais, et dans quel repère ? Ce niveau vaut-il pour les quais de la ligne 14 ? Même fichier :
   quelle cote du rez-de-chaussée p. 153, et quelle profondeur relative des quais p. 155 ?
2. Même livret 2, fichier des pages 1-194, p. 152 : quel niveau, quelle cote et quel repère sont écrits pour les quais du RER B de
   Sevran-Beaudottes ? P. 177 : quelle cote pour le radier du passage sous voies, et quelles distances aux quais et au « Z rail » ?
   P. 175 : quelle hauteur de quai ?
3. Même fichier, p. 122 : quelle fourchette d'altitudes pour les quais du RER B de Sevran-Livry, et dans quel repère ? P. 140 :
   quelles hauteurs de quai ?
4. AVP ligne 15 Sud (2016), livret 2, p. 64 et p. 62 : quelle altitude est écrite pour les quais du RER A de Saint-Maur - Créteil,
   et dans quel repère ?
5. Le Génie civil du 19 mars 1921, p. 248, fig. 5 (coupe transversale de la station Porte de Saint-Cloud) : quelles cotes de rail et
   de sol sont écrites sur la même figure ? La coupe passe-t-elle par la station voyageurs (et non par le tiroir) ?
6. Facultatif. Livret 3, p. 90 et p. 75 : quelles cotes « Z Rail L14 » et « ZR » sont écrites, et avec quel repère ? À ne relire que
   si l'on veut des appuis de tunnel (voir plus haut).

## Choix d'ambiguïté et doutes

- Pour Sevran-Beaudottes, j'ai retenu le rail plutôt que le quai, à cause de la coupe p. 177 (voir plus haut). C'est le choix le plus
  fragile du lot.
- Pour Porte de Saint-Cloud, j'ai pris le sol de gauche (36,200), et celui de droite en recoupement. L'écart entre les deux est de
  0,1 m.
- Pour Sevran-Livry, j'ai pris le milieu de la fourchette, avec la règle de hauteur de quai du modèle, alors qu'une hauteur réelle est
  écrite. La règle du lot impose la même conversion pour tous, et le sigma de 1,0 couvre l'écart.
- `batch_origin` reste « apports de l'utilisateur (D-022) » pour la deuxième vague : un test existant l'exige pour tout `ap_`. C'est le
  nom du fichier qui distingue les deux vagues.
- Je n'ai rouvert aucun document. Les valeurs sont celles des Lecteurs.
