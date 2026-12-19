# Vérification du lot apports_agy (lecture d’Antigravity, D-031)

Vérificateur à contexte neuf, 2026-12-14, sans accès réseau. Chaque fait est relu sur `text.txt` à la page dite. Les 10 faits lus sur une image ont été contrôlés sur la page rendue avec pymupdf (dossier `scratchpad/verif_agy/`, hors dépôt). Le détail fait par fait est dans `reports/verification/agy_contributions.json` (verdict, motif, correction).

## Verdict du lot : accepté, avec corrections

| périmètre | n | accord | imprécis | désaccord |
|---|---|---|---|---|
| périmètre complet (voir ci-dessous) | 196 | 142 | 46 | 8 (4,1 %) |
| échantillon liaison/disposition | 64 | 61 | 2 | 1 (1,6 %) |
| total contrôlé | 260 sur 566 | 203 | 48 | 9 (3,5 %) |

- **Périmètre complet (196 faits)** : les 99 faits à `value` non nulle, les 46 `order_vertical`, les 27 `floor_level`, les 7 `to_reread` et les 10 lus sur une image. J’y ai ajouté tous les `depth`, `height_difference` et autres dimensions sans valeur (31 de plus), parce que les catégories de profondeur des livrets d’accessibilité servent aux altitudes.
- **Échantillon** : 64 faits tirés parmi les 370 `link` et `layout` restants, avec la graine 20261214. Le tirage est stratifié par document : les documents sont mélangés, puis on prend un fait par document à tour de rôle, ce qui couvre 61 documents. **Taux d’erreur : 1/64 = 1,6 %** (4,7 % en comptant les imprécis), sous le seuil de 10 %. Ces faits peuvent être pris en bloc, sous les réserves listées plus bas (doublons, faits issus d’avis d’usagers).
- **Le désaccord dépasse 10 % pour une seule famille : les `floor_level`** (4 sur 27). Ce sont toutes des numérotations d’ascenseur lues comme des niveaux absolus (voir l’erreur 2).
- **Imprécis veut dire** que le fait est juste mais qu’il faut appliquer la correction avant de l’utiliser : borne au lieu de valeur, état, objet mesuré, station_id.
- **Les 8 citations « non vérifiées » sont toutes résolues.**
  - Les 7 `to_reread` : 6 sorties de Nation et 2 de Porte de Saint-Ouen. Leur texte est dispersé dans le PDF, mais elles sont confirmées sur l’image.
  - agy_ap_0053 : la citation est bien p12, coupée par une césure (« nomi-/nale »).

| type | n | accord | imprécis | désaccord |
|---|---|---|---|---|
| ordre_vertical | 46 | 28 | 18 | 0 |
| liaison | 45 | 44 | 0 | 1 |
| disposition | 33 | 31 | 2 | 0 |
| profondeur | 31 | 22 | 9 | 0 |
| longueur | 30 | 24 | 6 | 0 |
| niveau | 27 | 21 | 2 | 4 |
| largeur | 20 | 13 | 7 | 0 |
| denivelee | 20 | 16 | 2 | 2 |
| hauteur | 8 | 4 | 2 | 2 |

## Faits à retirer (désaccord)

- **agy_ap_0241 et 0242** (Denfert, quais RER B « Etage 0 ») et **agy_ap_0557** (Madeleine, « Etage 0 » après les portiques) : ce sont des étages numérotés par l’ascenseur. Le 0 n’y désigne pas la rue.
- **agy_ap_0183** (Val de Fontenay, parking « même niveau ») et **agy_ap_0182** (escaliers entre le RER A et le RER E) : ces faits sont tirés de questions ou de demandes de participants à la concertation, pas d’un énoncé établi.
- **agy_ap_0244 et 0338** (M5 « à plus de 20 m » au-dessus des voies) et **agy_ap_0247 et 0342** (« dénivelé de 30 m » entre M5 et M10) à Gare d’Austerlitz. Ce sont des pages RATP de vulgarisation, et elles contredisent l’ancrage vérifié : le rail de M5 est à environ 7,9 m au-dessus du sol (cote du Génie civil, cn_063 « 41.35 / 33.49 »).

## Erreurs typiques d’Antigravity

1. **Borne lue comme valeur.** « plus de 36 m », « plus de 30 m », « plus de 50 m », « plus de 20 m », « plus de 5 m », « plus de 10 m » sont encodés comme 36, 30, 50, 20, 5 et 10 (10 faits). Antigravity le signale souvent dans `quantity` ou `note`, mais pas dans `value`. Il faut ajouter `borne: minimum`.
2. **Numérotation d’ascenseur lue comme niveau absolu** : 3 désaccords et 2 imprécis. Les seules numérotations fiables par rapport à la rue sont celles où l’étage 0 est explicitement la rue : Saint-Lazare M14 (« Niveau 0 Cour de Rome ») et Pont Cardinet (« Étage 0 : sortie 1 »).
3. **État mal choisi.**
   - Des documents de 2010 (débat public, étude monotube/bitube) décrivent comme « projet » des ouvrages ouverts depuis : la gare RER E de La Défense (2024, ce que confirment la fiche architizer « Built 2024 » et groupe-sncf) et les prolongements de M4 et M12.
   - Les variantes non retenues (bitube, 9 emplacements de gare du Grand Paris à La Défense) sont simplement étiquetées « projet ». J’ai proposé `variante_kept_non`.
4. **Objet mesuré flou.** Une hauteur de couverture a été prise pour une profondeur (0053), une emprise pour une largeur (0066 et 0067), un fond de fouille pour une profondeur (0413). Une légende fausse a été recopiée telle quelle : « au dessus du Pavillon de l’Arsenal » (0324, 0345), alors que M1 franchit le bassin de l’Arsenal.
5. **Appariement de station du script, pas d’Antigravity.** « Neuilly-Porte Maillot » est rattaché à neuilly_porte_maillot (RER C) au lieu de porte_maillot (RER E), pour 0147 à 0149. val_de_fontenay (RER E seul) reçoit des faits du RER A : il faut val_de_fontenay_rer_a. Quand station_id manquait, j’en ai proposé un dans 12 cas ; 8 station_id faux sont corrigés.
6. **Doublons** : 23 faits sont des doublons, parce que la même page RATP est publiée sous deux adresses (Austerlitz, Stalingrad, Montparnasse, Saint-Lazare M14, La Défense via AREP). Ils sont marqués « Doublon » dans les motifs ; il ne faut pas les compter comme deux sources.
7. **Omissions.**
   - Le livret d’accessibilité combiné L4/L5/L7/L11/L12/L13 a 6 pages qui donnent une catégorie de profondeur (Saint-Georges, Rennes et 4 stations de M12), et Antigravity n’en a tiré aucun fait.
   - Sur 116 documents lus, 69 seulement ont donné des faits.

## Faits utiles aux altitudes du rail (existant)

| fait | station, ligne | contenu | recommandation |
|---|---|---|---|
| 0246 / 0341 | Gare d’Austerlitz M10 | « en souterrain à 10 m de profondeur » (correspondance et station) | profondeur 10 m, **sigma 3 m**, objet station (quai ou rail non dit). Aujourd’hui le modèle met 9,6 ± 6,8 m par heuristique. |
| 0369 | Quai de la Rapée M5 | « très peu profonde (dénivelé 1,3 m) » | **sigma 0,3 m**, mais compté depuis la rue d’accès (place Mazas). Le rail vérifié est à 35,7 NGF, au-dessus du sol du modèle (34,7) : ne pas convertir en profondeur sous le sol du modèle. |
| 0043 | Porte Maillot RER E | boîte à ciel ouvert de 35 m de profondeur | borne maximale du rail (fond de boîte), pas un ancrage. Compatible avec l’ancrage de 28,95 m. |
| 0147 | Porte Maillot RER E | « more than 30 m » | borne minimale « gare », pas un ancrage : écart de 1 m avec le rail à 28,95 ± 1,0. Si on l’utilise, sigma ≥ 3 m. station_id porte_maillot. |
| 0012 / 0017 | La Défense RER E | « more than 36 m below ground » | borne minimale, comptée depuis la dalle. Elle est compatible avec le rail du modèle (27,6 NGF) si la dalle est vers 62 NGF. Pas un ancrage. |
| 0413 | Gare de Lyon | fouille de l’ouvrage commun jusqu’à 23 m | borne maximale du rail RER D (ancrage vérifié 18,9 m), cohérente. |
| 0098 | Auber RER A | « 30 m » sous la ville | redondant avec l’ancrage vérifié (31,8 m) ; référence inconnue, sigma 5 m s’il sert. |
| 0267 / 0357 | Stalingrad M2 | viaduc « à plus de 5 m » | borne minimale de la hauteur du rail au-dessus de la rue. Le modèle met +3,1 m (heuristique) : trop bas. |
| 31 faits des livrets d’accessibilité (L5, L6, L7, L8) | voir le JSON | catégories de dénivelé rue-quai | **contraintes de plage sur le quai, pas des ancrages** : peu profonde ≤ 6 m, moyenne 6 à 7,5 m, très profonde > 7,5 m. Pour une station moyenne, quai à 6,75 m, sigma 1,0 m (demi-plage plus 0,25 m pour la rue d’accès). Pour le rail, ajouter la hauteur de quai, étiquetée heuristique. Corvisart est exclue : station aérienne. |

Les livrets contredisent le modèle actuel, mais seulement là où il est estimé par heuristique ou interpolation ; aucun ancrage vérifié n’est contredit :

| station | catégorie du livret | rail du modèle | méthode du modèle |
|---|---|---|---|
| Bel-Air M6 | très peu profonde ; m6_001 « au niveau de la surface » | 10,1 m | heuristique |
| Picpus M6 | ≤ 6 m | 9,2 m | heuristique |
| Félix Faure M8 | 6 à 7,5 m | 14,5 m | interpolation |
| Chemin Vert M8 | 6 à 7,5 m | 12,1 m | heuristique |
| Ledru-Rollin M8 | 6 à 7,5 m | 13,1 m | heuristique |
| Montgallet M8 | 6 à 7,5 m | 18,6 m | heuristique |
| Pont Neuf M7 | 6 à 7,5 m | 12,9 m | heuristique |
| Pont Marie M7 | 6 à 7,5 m | 15,4 m | heuristique |
| Sully-Morland M7 | 6 à 7,5 m | 16,1 m | heuristique |
| Danube M7bis | 6 à 7,5 m | 21,1 m | interpolation |

Comparés aux ancrages vérifiés, les livrets sont compatibles à moins de 1 m près : Kléber, Boissière, Pasteur, Edgar Quinet, Raspail, Saint-Jacques, Oberkampf, Bréguet-Sabin, Saint-Marcel, Campo-Formio.

**Valeurs à ne pas utiliser pour le rail** :
- 0050 : Villejuif-Gustave Roussy « plus de 50 m ». L’ancrage vérifié de M14 est de 37,6 m (quais à 36,7 m) : les 50 m valent pour le fond de la gare ou pour la ligne 15.
- 0039 : Eole « jusqu’à 43 m ». C’est un maximum du tunnel, sans lieu précisé.
- 0144 : « some 30 meters ». Ordre de grandeur pour tout le chantier.
- 0053 : couverture de l’ordre de 30 m, dans l’étude de variantes de 2010.
- 0330 : M14 « plus de 20 m ».

## Contradictions entre sources (garder les deux, élargir sigma)

- **Verrière de Porte Maillot** : 110 m pour Bouygues (0049), 120 m pour SNCF (0149) et pour mcl_eq_022.
- **Tunnel piéton entre Gare de l’Est et Gare du Nord** : 60 m pour IDFM 2018 (0002), 50 m pour actu.fr 2025 (0007).
- **Tunnel d’Eole** : 6,1 km pour Bouygues (0038), 8 km pour SNCF (0145). Ce ne sont pas les mêmes tronçons.
- **Austerlitz M5** : voir les désaccords.

## Faits utiles aux pôles, par station (accord ou imprécis corrigé)

- **Saint-Lazare M14** : quais au niveau -5, salle au niveau -4 au-dessus des quais, Cour de Rome au niveau 0 (cohérent avec slo_eq_054 « cinq niveaux ») ; ascenseurs entre -5, -4 et 0 ; rotonde au croisement de M12 et M13.
- **Pont Cardinet M14** : salle des échanges à l’étage -1, quais à -3, rue Cardinet à 0 ; ascenseurs entre -1 et 0 et entre -1 et -3.
- **Pyramides M14** : salle d’échange au-dessus des quais (étage 1 de l’ascenseur, quais à 0).
- **Madeleine M14** : ascenseurs depuis le palier de M12 (étage -2) ; puits de correspondance ; église juste au-dessus. Ne pas reprendre l’étage 0 (agy_ap_0557).
- **Auber RER A** : RER A sous le quai de M3 à Opéra ; quai sous la salle d’échange ; salle des billets superposée à la salle des trains ; culées avec escaliers mécaniques ; salle des trains de 225 × 24 m ; cavité de 40 × 20 × 250 m ; entrée par ascenseur au 6 rue Auber ; couloirs vers Opéra et Saint-Lazare. L’étage 1 « Rue Auber » est imprécis.
- **Haussmann-Saint-Lazare RER E** : niveau -5, point d’accueil et escalators d’accès aux quais.
- **Gare de Lyon** :
  - RER au sous-sol ; « niveau -2, Gare RER » (plan SNCF) ;
  - ascenseurs de la salle d’échange vers les voies 1 et 3 et vers les voies 2 et 4 du RER A et du RER D ;
  - escalier mécanique vers la tête de quai direction Paris ;
  - M1 sous le boulevard Diderot, à fleur de sol, 23,90 m de large, voie sud de raccordement entre M1 et M5 ;
  - ouvrage commun sous la gare SNCF ;
  - projet Côté Seine : liaisons entre la surface et la salle d’échange.
- **La Défense** :
  - salle d’échanges sous la dalle ;
  - RER E sous le CNIT, l’A14, M1 et le RER A (existant depuis 2024) ;
  - escalier mécanique de 25 m de dénivelée ;
  - volume réservé sous les 4 Temps ;
  - ascenseur entre T2 et la salle d’échange ;
  - ascenseurs aux extrémités des quais du RER A ;
  - accès Jules Verne vers le pôle bus.
- **Porte Maillot RER E** : quais de 225 m ; partie souterraine de 70 × 15 × 14 m ; hall de correspondance entre M1, le RER C et T3 ; station_id porte_maillot.
- **Nation** : 6 sorties positionnées. La sortie 4 a un escalier mécanique, la sortie 6 un ascenseur (vers le RER). La salle d’échange avec toilettes porte les pastilles M1, M2 et M6, pas M9.
- **Porte de Saint-Ouen M13** : 3 sorties ; escalier mécanique du quai direction Saint-Denis vers la sortie 3, rue Leibniz.
- **Montparnasse-Bienvenüe** : couloir de 10 m de large entre les deux groupes, avec 3 trottoirs roulants de 185 m ; M6 sous le boulevard de Vaugirard.
- **Gare d’Austerlitz** : M5 sur un viaduc au-dessus des voies SNCF (deux viaducs de 50 m de portée) ; M10 souterraine, vers 10 m.
- **Stalingrad** : quais de M2 aériens, avec un escalier central qui bifurque vers chaque quai ; M5 et M7 souterraines sous une voûte elliptique.
- **Denfert-Rochereau RER B** : 3 quais ; ascenseur du quai Nord vers la sortie 4 ; sorties 2 et 3.
- **Châtelet-Les Halles** : le quai 2 sert le RER A Ouest et le RER B Nord.
- **Cluny-La Sorbonne M10** : sous le boulevard Saint-Germain ; troisième voie de raccordement vers M4.
- **Projets** :
  - Val de Fontenay : passages sous le RER A et le RER E ; il faut l’id val_de_fontenay_rer_a.
  - liaison Gare de l’Est – Gare du Nord ;
  - Créteil-Pointe du Lac : passerelle au-dessus de M8 et de la RD1.

## Doutes et choix

- **Désaccord ou imprécis.** Désaccord : le fait est faux, déduit, ou contredit un ancrage vérifié. Imprécis : le fait est juste mais une clé est à corriger (borne, état, objet, station_id). Un mauvais station_id venu de l’appariement du script est classé imprécis, avec la correction.
- **Connaissances extérieures au corpus**, signalées dans les motifs :
  - prolongements de M4 et de M12 en service ;
  - Eole construit en monotube ;
  - emplacement du Pavillon de l’Arsenal ;
  - boulevard Ney à l’est de la Porte de Saint-Ouen.
- **Contradictions vérifiées** dans `data/interim/anchors.parquet` et dans les fichiers `*.jsonl` de `data/interim` (documentaliste, chasseur-profondeurs, lecteur-documents). Aucun fait vérifié (accord) de `data/canonical/facts.parquet` ne portait de valeur pour ces stations.
