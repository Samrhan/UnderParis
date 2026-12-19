# Vérification à l'aveugle : ordres écrits or_055 à or_062 (passage 1)

Vérificateur en contexte neuf, sans réseau ; documents relus dans `data/raw/`. Les pages PDF ont été rendues dans un
dossier temporaire hors du dépôt. Les verdicts sont dans `ancrages_ordres_ecrits_nuit.json`. Le lot a été relu au
moment d'écrire, après la reprise : mêmes identifiants, mêmes clés, mêmes lignes, mêmes rayons. Seul `or_062` porte un
champ `span`. Les motifs du Vérificateur précédent (or_001 à or_054) n'ont été lus qu'après.

Méthode. Pour chaque candidat, j'ai lu par script l'id, le lieu, la paire de lignes triée (sans le sens), les faits et
la source. J'ai ensuite lu le document. Pour chacun, j'ai contrôlé :
- le rayon, contre `data/interim/model/crossings.parquet` (toutes les paires des deux lignes à moins de 1,5 km) ;
- les appels de note dans le HTML en cache ;
- les cotes des lots du même lieu.

Limite de l'aveugle : les fiches des faits (champ `quantity`) et, pour `or_061`, le libellé du lieu donnent déjà le
sens. Je l'ai donc lu avant le document. La relecture des documents reste entière.

## Décompte

8 candidats : 8 accords sur la lecture, 0 désaccord, 0 invérifiable. Le taux de désaccord est de 0 %, donc le lot est
accepté. Mais `or_055` est contredit par les cotes à plus de 5 sigmas (dossier plus bas). Deux candidats appellent une
correction de leurs preuves : `or_060` (citation hors sujet) et `or_062` (portée plus large que la phrase).

## Par candidat

**or_055 (RER A au-dessus de la ligne 14, au sud de Saint-Lazare)**
- Lecture : Wikipédia, Ligne 14, révision 241090211. « Après avoir desservi cette station, la ligne passe sous les
  lignes 3 et 13 puis se dirige en pente vers le sud, en tréfonds d'immeubles, sous les tunnels de la ligne A du RER et
  de la ligne 9 du métro. »
- Ce que j'en tire : la ligne 14 passe sous le RER A, en état existant, entre Saint-Lazare et le virage vers Madeleine,
  donc au boulevard Haussmann. Le paragraphe n'a aucun appel de note.
- Comparaison : même sens, mêmes lignes, même lieu. Rayon de 250 m : 4 croisements à 163-168 m, aucun autre M14 × RER A
  à moins de 1,5 km.
- Verdict selon la règle commune : accord (le texte le dit). Mais les cotes le contredisent : voir le dossier.

**or_056 (ligne 9 au-dessus de la ligne 14)**
- Lecture : même phrase. La ligne 14 passe sous la ligne 9, au même point du boulevard Haussmann (2 croisements à
  166 m ; aucun autre).
- Cotes : M9 rail (23,00) sous Saint-Augustin, doc. 137 ; L14 entre 8 et 12,7. Cohérent.
- Accord. Seule réserve : la phrase est celle qui se trompe sur le RER A.

**or_057 (ligne 3 au-dessus de la ligne 14)**
- Lecture : « Après avoir desservi cette station, la ligne passe sous les lignes 3 et 13 ». La ligne 14 passe sous la
  ligne 3, en état existant.
- Lieu : le croisement est à 22-25 m du point, environ 27 m en deçà du bout sud des quais M14. « Après la station » est
  donc approximatif, mais c'est le seul croisement M3 × M14.
- Cotes : M3 25,6 ; L14 12,66 env.
- Accord.

**or_058 (ligne 13 au-dessus de la ligne 14)**
- Lecture : même phrase. La ligne 14 passe sous la ligne 13. Les 4 croisements sont à 84-89 m.
- Rayon : les croisements suivants sont à 375 m et plus, hors du rayon (vers Liège ; même sens dans la page).
- Seconde source indépendante : étude d'impact d'Eole, fig. 47, coupe « Chambre sous ligne 14 ». La voûte de la ligne 13
  est dessinée posée sur le tunnel de la ligne 14 (extrados M13 vers +17,6 ; rail L14 vers +12,3).
- Accord.

**or_059 (ligne 14 au-dessus du RER E)**
- Lecture : étude d'impact d'Eole 2018, PDF p. 26. « un passage à très faible distance sous le radier de la ligne
  14 » ; « une chambre de 38 m pour le passage sous la ligne 14 ».
- Ce que j'en tire : le RER E (prolongement ouest) passe sous la ligne 14, en état projeté en 2018.
- Même document, p. 25 : 0,30 m entre la chambre RER E (rail +3,426) et le tunnel de la ligne 14.
- Lieu : 4 croisements à 59-64 m, au bout sud des quais M14. Deux d'entre eux ont un `layer` OSM contraire.
- Accord. La mise en service n'a pas été vérifiée.

**or_060 (RER C au-dessus de la ligne 1, Porte Maillot)**
- Lecture : Wikipédia, Porte Maillot, paragraphe 1937, sans note. « De nouvelles voies plongent donc en ligne droite
  juste après les accès à la boucle sous son tunnel qui est conservé, puis sous l'ancienne Petite Ceinture, où
  circulent les trains de la ligne C du RER, pour rejoindre la nouvelle station à une centaine de mètres. »
- Ce que j'en tire : la ligne 1 passe sous le RER C, en état existant.
- Lieu : 4 croisements à environ 100 m du bout est des quais M1. Aucun autre croisement. L'ancienne boucle, au même
  niveau que la Ceinture, ne la croise pas.
- Cotes : M1 27,16 ; RER C vers 33.
- Accord, avec une correction : la citation du fait (« il est à la même profondeur que la ligne de Petite Ceinture »)
  parle de la boucle et ne porte pas l'ordre. Il faut citer la phrase des nouvelles voies.

**or_061 (RER C au-dessus de la ligne 14, Porte de Clichy)**
- Lecture : Travaux n° 916 (2015), p. 1. « Sa profondeur est imposée par le passage du tunnel sous les ouvrages de la
  ligne du RER C au sud, et sous la boucle de la ligne 13 et les pieux du boulevard périphérique au nord. »
- Ce que j'en tire : la ligne 14 passe sous le RER C, au sud de la station, en état projeté.
- Seconde source : Wikipédia, Ligne 14 (« repasse une nouvelle fois sous le tunnel de la ligne 13 et sous celui du RER
  C », sans note).
- Lieu : 4 croisements à 66-71 m ; le suivant est à 1,3 km. Le rayon de 300 m est sans effet de bord.
- Accord.

**or_062 (ligne 13 au-dessus de la ligne 14, Porte de Clichy)**
- Lecture : même phrase. La ligne 14 passe « sous la boucle de la ligne 13 », au nord.
- Comparaison : l'ordre est juste et physiquement sûr (environ 17 m d'écart). Mais sur les 8 croisements du rayon :
  - seuls 327 et 328 (187 m, voie de la boucle) relèvent de la boucle ;
  - 225 à 228 sont sur la voie directe direction Asnières ;
  - 330 et 450 sont sur la voie vers Paris, après la jonction.
- Ces six-là sont couverts par Wikipédia, Ligne 14 (sans note) et par les cotes, pas par la phrase citée.
- Le champ `span` (« passe sous plusieurs de ses voies ») est une glose de l'auteur.
- Accord sur l'ordre, avec une correction : ajouter le fait Wikipédia et citer la source dans `span`.

## Dossier or_055 : contrôle indépendant par les cotes

Ce contrôle a été fait sans lire `reports/modeler/`.

**Cotes relues sur les documents**

1. Étude d'impact d'Eole 2018, PDF p. 25, fig. 47, coupe en long « Chambre sous ligne 14 » (rendue à 500 dpi) :
   - « Station Saint Lazare », « +12,66env » pointe le tireté de la voie : c'est le rail ;
   - « Quai+13,62 env », 0,96 m au-dessus : la lecture « rail » est donc sûre ;
   - terrain naturel « +31,83 env ».
   - Repère non écrit. Les valeurs sont des altitudes, pas des profondeurs (le quai est au-dessus du rail).
   - Netteté moyenne : chiffres lisibles mais flous, « env ».
   - La même coupe montre, à la sortie sud du quai :
     - le tunnel L14 « vers Madeleine », haut de 6,13 m ;
     - posé 0,30 m au-dessus de la chambre du RER E (rail +3,426) ;
     - la voûte de la ligne 13 juste au-dessus.
   - D'où un rail L14 vers +12,0 à +12,4 à cet endroit. Remarque : « +13,15env » sur la voûte M13 ne peut pas être une
     altitude d'après les cotes voisines (14,44 et 4,59). C'est vraisemblablement une hauteur sous le terrain, mal
     préfixée. Ce n'est pas utilisé ici.
2. Notice RATP de 1965, PDF p. 15, doc. 137 « sous la station Saint-Augustin », coupe transversale (rendue à 400 dpi) :
   - ligne 9 « Rail (23,00) », écrit deux fois ;
   - tunnel RER dessous, « Rail (6.40) », net (la couche texte lit à tort « 6.00 ») ;
   - sol (31,67) ;
   - radier du RER 1,50 + 0,64 m sous le rail ; tunnel intérieur 7,53 m.
   - Repère : cotes entre parenthèses de la RATP. Le sol, 31,67, est voisin des +31,83 d'Eole : les deux repères
     concordent à environ 0,5 m.
   - État : projet en 1965, en cours d'exécution en 1967.
   - Remarque : le doc. 136 (« Parking Haussmann », rail (16,40)) est plus à l'ouest, où le sol monte vers 38,7. Ce
     n'est pas le lieu du croisement.
3. Autres valeurs, non rerendues :
   - Madeleine M14 : « quais enterrés à 26 mètres », Mérimée ACR0000727 ; ancrage z_rail 8,05.
   - Auber RER A : « quais à 31,40 m sous le niveau de la rue », 1971 ; ancrage 2,36.
   - `ec_004` (lot `ecarts_entre_lignes`) : M9 − RER A = 16,60 m sous Saint-Augustin, verdict « accord ». Je retrouve
     moi-même 23,00 − 6,40 sur le document.
   - `data/interim/anchors.parquet` : Saint-Lazare M14 13,82 ± 2,4 (ap_006, Eole), soit 12,66 ramené au sol du MNT,
     environ 1,2 m plus haut ; Saint-Augustin M9 23,40.

**Géométrie (OSM, `data/canonical/features.parquet`)**
- Bout sud des quais M14 de Saint-Lazare → croisement avec le RER A : 122 m le long de la voie.
- Croisement → centre de la station M9 Saint-Augustin : 112 m.
- Croisement → Auber : environ 650 m.
- Saint-Lazare → Madeleine : environ 530 à 560 m.

**La phrase et les cotes peuvent-elles être vraies ensemble ?**

Ligne 14 au croisement :
- partant de 12,66 au bout du quai, à 40 ‰ au plus : entre 7,8 et 12,7 ;
- au milieu, environ 11,6 (pente moyenne vers Madeleine, environ 8 ‰).

RER A au croisement :
- 6,40 sous Saint-Augustin, lieu de la coupe inconnu à ± 37 m, à 75-149 m de distance, 30 ‰ au plus : entre 1,9 et
  10,9 ;
- au milieu, environ 5,7 (vers Auber).

Garde nécessaire pour que la ligne 14 passe sous le RER A :
- radier du RER A à rail − 2,14 ;
- voûte de la ligne 14 à rail + environ 5,3 ;
- donc il faut L14 − RER A ≤ −7,4 m.

Ce que donnent les cotes :
- aux bornes dures, L14 − RER A ≥ 7,8 − 10,9 = −3,1 m. **Impossible** ;
- même avec 2 m d'erreur de repère, il manque plus de 2 m ;
- pour passer dessous, la ligne 14 devrait descendre d'environ 16 m en 122 m (environ 130 ‰).

**Sigmas**
- Écart central : +5,9 m. Sigma 2,5 m (L14 1,5 ; RER A 2,0, avec position, pente, état projeté et repère).
- La phrase est à (5,9 + 7,4) / 2,5 = **5,3 sigmas**.
- Une simple inversion des rails est à 2,4 sigmas.

**Le sens inverse (RER A dessous)**
- Il demande L14 − RER A ≥ environ 7,7 m. L'écart central (5,9) est à 0,7 sigma de ce seuil.
- C'est compatible, mais serré : il faut que le RER A descende vers Auber plus vite que la moyenne, ou que la ligne 14
  reste presque à plat en sortant du quai.
- Les cotes rendent la phrase impossible. Elles ne prouvent pas finement la configuration réelle.

**Confusion avec le RER E ?**
- Le RER E passe bien sous la ligne 14, 60 m plus au nord (Eole, 0,30 m sous le radier).
- Une confusion RER A / RER E ne produirait donc pas « ligne 14 sous le RER ».
- Hypothèse la plus simple : la phrase regroupe la ligne 9 et le RER A, superposés à ce point du boulevard Haussmann.
  La ligne 14 passe sous la ligne 9, ce qui est vrai, et au-dessus du RER A.

**Laquelle tenir pour la mieux établie**
- Les cotes : deux cotes d'ingénierie lisibles, de deux documents indépendants, dont les repères concordent par le sol,
  plus deux profondeurs écrites (Madeleine, Auber) et la borne de pente.
- Contre elles : une phrase de Wikipédia sans référence.
- Ce qui me ferait changer d'avis :
  - un document primaire (profil en long de Météor, article de la RGCF ou de Travaux sur le tronçon
    Saint-Lazare–Madeleine) plaçant la ligne 14 sous le RER A ;
  - une cote du RER A au carrefour Haussmann–Tronchet au-dessus d'environ 15 ;
  - une cote de la ligne 14 au croisement au-dessous d'environ −2 ;
  - la preuve que le RER A n'a pas été construit au niveau du doc. 137.

**Conséquence (constat, rien n'est changé)**
- `altitudes.read_orders` retient tout candidat « accord » et ne lit pas `contradicted_by_elevations`.
- Appliqué, `or_055` changera l'ordre `layer_osm` des croisements 237, 238, 648 et 649 en ordre « texte ».
- La levée prévue par D-027.3 (pour un ordre `layer_osm` seulement) ne pourrait plus s'y appliquer.

## Lecture des verdicts par le pipeline

- `pipeline.inference.written_orders` ne lit aucun verdict : il écrit le lot.
- Les verdicts sont lus par `pipeline.inference.altitudes.read_orders`, via `pipeline.inference.anchors._verdicts`,
  qui lit `reports/verification/ancrages_*.json`.
- Ce fichier est donc lu, comme `ancrages_ordres_ecrits.json`. Un script le confirme : 27 verdicts `or_` (19 + 8), et
  les 8 candidats or_055 à or_062 sont retenus.

## Tests

`uv run pytest tests/test_written_orders.py -q` :

```
................                                                         [100%]
16 passed in 0.98s
```

Le fichier `tests/test_written_orders.py` n'est pas suivi par Git (« ?? »). Aucun historique ne permet donc de voir
comment ces tests ont été durcis. Aucun `skip` ni `xfail`, sauf un `skip` conditionnel (lot absent) dans
`test_identifiers_stable`.

- `test_plugged_in_crossings_behavior` : vrai test de comportement, sur un réseau synthétique.
  - Le `layer` seul met M12 dessus.
  - L'ordre écrit l'inverse.
  - Hors du rayon, rien ne change.
  - Un ordre contraire du Topologue n'est pas écrasé.
  - L'option `--trial-orders` est désactivée par défaut.
  - Point faible : `garde == GARDE["metro"]` serait vrai quel que soit l'ordre (deux lignes de métro). Ce n'est pas la
    preuve d'un recalcul.
- `test_batch_only_contradicted_or_layer` : contrôle un invariant sur le lot réel. Il recopie la règle de
  `written_orders.candidate`, et passerait si les deux avaient la même erreur. La réciproque n'est pas vide (2 accords
  « texte » dans l'inventaire). En revanche, le cas « accord + ancrages » n'existe pas dans l'inventaire : il n'est
  jamais exercé.
- `test_place_honest_on_real_batch` : vérifie bien le bord du rayon (aucun croisement entre r et r + 50 m) et le nombre
  de croisements. Mais quand les croisements forment plusieurs groupes, il exige seulement un champ `span` non vide.
  Il ne vérifie pas que les croisements « restent dans le tronçon décrit », comme le promet sa docstring. N'importe
  quelle phrase le fait passer. C'est le cas de `or_062`, dont le `span` est une glose.

## Non vérifié

- Mise en service effective du RER E sous la ligne 14 et de la station Porte de Clichy : aucun document postérieur lu.
- Profil en long réel de la ligne 14 entre Saint-Lazare et Madeleine : aucun document dans le cache.
- Lieu exact de la coupe du doc. 137 le long de la station Saint-Augustin.
- Repère exact des cotes d'Eole : déduit de la concordance des sols, non écrit.
- Wikipédia anglaise (Porte Maillot) : non relue.
