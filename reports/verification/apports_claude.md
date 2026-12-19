# Vérification du lot apports_claude (second lecteur, Claude Opus 5.5 par l’API, D-031)

Vérificateur à contexte neuf, 2026-12-14. Pas d’accès réseau. Chaque fait est relu dans `text.txt` (dossier `agy_contributions/<source>/`), à la page indiquée. Les 33 faits lus sur une image, et les 7 citations absentes de la couche texte, ont été contrôlés sur la page rendue avec pymupdf, hors du dépôt (`scratchpad/verif_claude/img/`). Le détail fait par fait est dans `reports/verification/claude_contributions.json` :
- verdicts ;
- `sample` ;
- `synthese.ranking`, qui classe les 493 faits.

## Verdict : lot accepté, avec corrections

| | n | accord | imprécis | désaccord |
|---|---|---|---|---|
| **faits nouveaux (tous contrôlés)** | **80** | 61 | 17 | **2 (2,5 %)** |
| autres faits contrôlés : a_relire, image, faits repris d’Antigravity déjà retirés, pages du livret L8, échantillon de doublons | 75 | 48 | 23 | 4 |
| total contrôlé | 155 sur 493 | 109 | 40 | 6 (3,9 %) |

- **Erreurs de lecture** (au sens de D-013 et D-017 : valeur, unité, objet, citation) sur les faits nouveaux : **4 sur 80, soit 5 %**, sous le seuil de 10 %.
  - cl_ap_0124 : valeur et objet ;
  - cl_ap_0139 : unité ;
  - cl_ap_0138 : objet ;
  - cl_ap_0058 : page.
- **Les 17 imprécis des faits nouveaux** se répartissent ainsi :
  - 9 viennent du script et non du lecteur : appariement de station, val_de_fontenay au lieu de val_de_fontenay_rer_a ×8, et bagneux, qui est la gare du RER B ;
  - 6 sont des états à corriger (`variante_kept_non`, `hypothese_etude`) ;
  - 1 est une page fausse ;
  - 1 est un objet en trop.
- **Échantillon** :
  - Il n’y a que 57 faits nouveaux de type liaison ou disposition, moins que les 50 demandés une fois ôtés ceux déjà contrôlés. Je les ai donc tous contrôlés, sans tirage.
    - Résultat : 0 désaccord, 12 imprécis (9 dus au script).
    - Erreurs de lecture : 2 sur 57, soit 3,5 %.
  - J’ai aussi tiré 30 doublons de type liaison ou disposition, graine 20261214 (random.Random(graine).sample).
    - Résultat : 27 accords, 3 imprécis, 0 désaccord, soit **0 % d’erreur** ; avec les imprécis, 10 %.
  - Aucune des deux mesures ne dépasse 10 %.
- **Les 24 faits « a_relire » sont tous résolus.**
  - 17 venaient seulement de l’apostrophe typographique (’ contre ').
  - 7 sont des libellés présents sur l’image et absents de la couche texte : 5 sorties de Nation, 2 de Porte de Saint-Ouen. Ils sont confirmés sur l’image ; il faut écrire `inside=image`.

## Doublon ou nouveau

- **413 doublons et 80 faits nouveaux.**
- 237 citations ne figurent pas mot pour mot dans le lot Antigravity. Mais en jugeant le sens, 159 d’entre elles disent la même chose qu’un fait d’Antigravity, reformulé ou découpé. Exemples :
  - les catégories des livrets, écrites par Claude en deux bornes (6 et 7,5 m) au lieu d’une plage ;
  - un même ascenseur décrit avec une autre citation.
- Les 78 autres donnent des faits nouveaux. Les 2 derniers faits nouveaux reprennent une citation d’Antigravity pour en tirer un autre fait.
- Cas particuliers :
  - 39 doublons pointent vers un fait d’Antigravity qui n’est pas dans `apports_agy_retenus.jsonl`. Le plus souvent, ce fait en a été écarté comme doublon, parce que la même page est publiée sous deux adresses.
  - Parmi ces 39, 4 reprennent un fait d’Antigravity retiré par le Vérificateur (Austerlitz). Pour Madeleine « Étage 0 » (cl_ap_0486), Claude a écrit une liaison et non un niveau : c’est le doublon d’agy_ap_0558, qui a été retenu.
- **Pour l’usage** : ne prendre du lot Claude que les faits dont `duplicate_of` est null, avec les corrections. Pour les doublons, le fait d’Antigravity retenu reste la référence. Attention : la fonction `kept()` de `agy_contributions.py` garderait les doublons de type liaison ou disposition « par échantillon ».

## Ce que Claude a trouvé et qu’Antigravity avait manqué, document par document

Les 80 faits nouveaux viennent de 36 documents ; 9 de ces documents n’avaient donné aucun fait à Antigravity.

| document | faits nouveaux |
|---|---|
| Gare de l’Est – gare du Nord, IDFM 2018 (p2, plan) | 9 éléments de programme lus sur l’image : souterrain Château-Landon au nord des quais, remontée Entre-Deux, hall du 50 Alsace, cours rez-de-quai, nouvel ouvrage souterrain et connexion Magenta, escalier monumental, passerelle du Balcon Vert |
| Fiche du pôle GDN–GDE 2018 | le tunnel de Château-Landon existe (6 000 utilisateurs par jour) ; tracé du prolongement, escaliers mécaniques et ascenseurs lus sur la photo |
| Concertation RER A Val de Fontenay 2018 | quai Sud = trains venant de Marne-la-Vallée ; sortie Ouest au 10, avenue du Val-de-Fontenay, en entrée et en sortie ; plan des voies ; passage Est sous le RER A depuis l’allée des Sablons, vers M1 et M15 |
| Lettre d’info Val de Fontenay | bâtiment Nord-Est vers M1, M15 et T1 ; bâtiment Sud-Est vers le passage souterrain Nord-Sud |
| Comités travaux RER C 2019 (p41-42, coupes) | coupe type du tunnel rive gauche : largeur 9,00 m entre piédroits ; hauteur rail–caténaire « env. 5.00 », mal lue 6,00 ; colonnes de jet grouting de 3,50 m ; tunnel sous la chaussée, égout côté riverains |
| CPDP Grand Paris (La Défense) | distances des 5 emplacements étudiés en 2010 (300 à 600 m), qui sont des variantes ; emplacement de la ligne Rouge selon le modèle RATP |
| Fiches IDFM M14 nord et Saint-Ouen, fiche M4 (aucun fait chez Antigravity) | longueurs de voies (5,8, 1,9 et 1,7 km) ; correspondances à Porte de Clichy, Clichy Saint-Ouen, Mairie de Saint-Ouen, Pont Cardinet, Saint-Denis Pleyel, Bagneux |
| Rénovation de Saint-Michel Notre-Dame (aucun fait chez Antigravity) | 1 ascenseur et 2 escaliers mécaniques ajoutés ; quai du RER C côté Seine avec 28 baies anti-crues ; passerelles vitrées |
| Plan des voies de Châtelet-Les Halles, Commons (aucun fait chez Antigravity) | 4 quais, 7 voies. L’ordre sur le dessin (1A, 1B, 3, Z, 4, 2B, 2A ; quais 1, 3, 4, 2) confirme le critère 6 du pilote |
| Livrets L6, L7, L8 | définitions des catégories rue-quai (6 et 7,5 m) ; ascenseurs de M11 à Porte des Lilas et à Mairie des Lilas (livret L11) |
| Notice APD de Pyramides (aucun fait chez Antigravity) | 4 niveaux nommés : salle des billets, niveau de correspondance, palier intermédiaire, quai. Leur ordre n’est pas écrit |
| Pages RATP (patrimoine et histoire) | M5 traverse la contrescarpe à Bastille ; M14 passe sous la Seine en amont du pont de Tolbiac ; fourche à La Fourche ; partie aérienne de M13 vers Châtillon ; Sèvres-Babylone, station commune ; raccordement de Cluny en tête de quai côté Odéon ; liaison La Motte-Picquet – Duroc ; terminus provisoire de M5 à Gare de Lyon en 1906 ; salle de distribution de M4 à Montparnasse |
| Divers | Nation : gare du RER A sous voûte ; Denfert-Rochereau : ascenseur du quai Sud, sans « Étage 0 » pris pour un niveau ; correspondance RER B – M4/M6 ; Auber : escaliers mécaniques et trottoirs roulants ; Saint-Michel : ouvrages de correspondance RER B, RER C et M10 (titre de publication) ; poche d’air à 13 m à Choisy-le-Roi (hors objet) |

Claude n’a lu ni le livret combiné L4/L5/L7/L11/L12/L13 (catégories de Saint-Georges, de Rennes et de 4 stations de M12, omises par Antigravity), ni le livret de M4. Ces deux documents ne font pas partie des 117 documents de son lot. Cette lacune reste ouverte.

## Erreurs typiques de Claude

1. **Folio imprimé au lieu de la page du PDF.** Cela touche 17 faits du livret L8 (Félix Faure en p10 au lieu de p6, etc.) et 2 faits de l’étude du tunnel d’Eole (p8 au lieu de p25, p10 au lieu de p14). Les citations sont justes, mais « non vérifiées » à cause de la page. Les corrections de page sont dans le JSON.
2. **Cote mal lue sur un dessin raster** : « env. 5.00 » lu 6.00, et l’objet confondu (rail–caténaire pris pour la hauteur intérieure du tunnel). **Unité oubliée** : 8 km encodé 8 avec l’unité m.
3. **État** : Claude applique sa règle « ouvert depuis = existant », mais pas partout.
   - cl_ap_0060 est marqué « projet » alors que sa note dit la gare ouverte.
   - Les variantes de 2010 sont marquées « projet ».
   - Les dates de sa propre note sont fausses : Eole est ouvert en mai 2024, et non en 2022.
4. **Reprise sans recul des pages de vulgarisation déjà rejetées.** Austerlitz « dénivelé de 30 m » et « plus de 20 m au-dessus des voies » sont repris quatre fois, avec une note qui les déclare « cohérents ».
5. **Déduction ajoutée à la description d’un dessin** : « sous l’A86 » (Val de Fontenay) ; « uniquement » (Porte de Saint-Ouen) ; « d’un côté, de l’autre » (Magenta).
6. **Ce qu’il corrige par rapport à Antigravity** :
   - les bornes sont encodées (`bound`) ;
   - « Étage 0 » n’est plus pris pour un niveau (Denfert-Rochereau, Madeleine) ;
   - Corvisart et Austerlitz sont mieux situés par rapport aux voies SNCF.

## Contradictions entre Claude et Antigravity sur un même fait (tranchées contre la page)

| fait | Claude | Antigravity (retenu) | tranché |
|---|---|---|---|
| La Défense RER E « sous le CNIT » (0060 / agy 0083) | projet | existant | existant : ouvert en 2024 |
| Gare Carpeaux, couloir sous le RER A (0063, 0070 / agy 0080, 0086) | projet | variante_non_retenue, hypothese_etude | Antigravity corrigé |
| Voie des finances (0218 / agy 0256) | historique | existant | existant : « qui permet de rejoindre », au présent |
| Villejuif – Gustave Roussy, plus de 50 m (0053 / agy 0050) | existant, M15 | projet | projet pour la partie M15 : son ouverture n’est pas attestée dans le corpus |
| Station de Neuilly – Porte Maillot (0096 à 0099) | neuilly_porte_maillot | porte_maillot | porte_maillot (gare RER E) |
| Val de Fontenay, RER A (0117, 0121, 0131 à 0149) | val_de_fontenay | val_de_fontenay_rer_a | val_de_fontenay_rer_a |
| Austerlitz : 30 m et plus de 20 m (0206, 0208, 0298, 0300) | gardés | retirés | **retirés** |

Il n’y a pas de contradiction de valeur sur les doublons. Les 45 différences de « borne » avec les faits retenus viennent d’un codage différent : deux bornes chez Claude, une plage chez Antigravity.

## Faits nouveaux qui contredisent le modèle ou un fait vérifié

- **Aucun fait nouveau ne contredit le modèle de plus de 2 m.** Les faits nouveaux chiffrés sont des longueurs, des définitions, des distances de variantes et une coupe type. Aucun ne porte une profondeur de station.
- **Doublons qui contredisent le modèle** :
  - Austerlitz (4 faits, désaccord) : rail de M5 à 38,0 NGF et rail de M10 à 24,7 NGF, soit 13 m d’écart et non 30 m (cn_063).
  - Corvisart (0246, imprécis) : « peu profonde » pour une station en viaduc, dont le rail est 1,6 m au-dessus du sol.
- **Stalingrad M2, « plus de 5 m » (doublon)** : déjà signalé contre le modèle, qui met le rail à +3,1 m par heuristique.

## Faits utiles aux altitudes du rail

- Aucun nouvel appui.
- Utiles comme gabarit ou comme contrainte :
  - coupe type du RER C rive gauche (0123, 0126) : largeur de 9,00 m entre piédroits ; tunnel juste sous la chaussée, quai et mur poids côté Seine ;
  - rail–caténaire « env. 5.00 », après correction de 0124.
- Recoupement : les définitions des catégories rue-quai des livrets L6, L7 et L8 (0234 à 0236, 0273, 0338 à 0340) confirment les seuils de 6 et 7,5 m déjà utilisés.

## Faits utiles aux pôles, par station

- **Châtelet-Les Halles** : 4 quais et 7 voies, dans l’ordre 1A, 1B, 3, Z, 4, 2B, 2A (Commons, licence à vérifier avant republication).
- **Gare de l’Est et Magenta** : souterrain Château-Landon existant ; programme du nouveau lien en projet (souterrain le long des quais, remontée Entre-Deux, hall du 50 Alsace, connexion Magenta).
- **Val de Fontenay (RER A)** : quai Sud direction Paris ; sortie Ouest au 10, avenue du Val-de-Fontenay, en entrée et en sortie ; passage Est sous le RER A depuis l’allée des Sablons vers M1 et M15 ; bâtiments Nord-Est et Sud-Est (projet).
- **Saint-Michel Notre-Dame, RER C** : quai côté Seine ; un ascenseur et deux escaliers mécaniques ajoutés ; ouvrages de correspondance avec le RER B et M10.
- **Pyramides M14** : 4 niveaux nommés (salle des billets, correspondance, palier intermédiaire, quai).
- **Nation** : gare du RER A sous voûte ; 6 sorties confirmées sur l’image.
- **Denfert-Rochereau, RER B** : ascenseur du quai Sud ; correspondance avec M4 et M6.
- **Porte de Clichy, Pont Cardinet, Clichy Saint-Ouen, Mairie de Saint-Ouen, Saint-Denis Pleyel (M14)** : correspondances.
- **Porte des Lilas et Mairie des Lilas (M11)** : ascenseurs.
- **Bastille M5** (contrescarpe), **Cluny-La Sorbonne** (raccordement en tête de quai côté Odéon), **Sèvres-Babylone** (station commune), **Auber** (escaliers mécaniques et trottoirs roulants), **Montparnasse** (salle de distribution de M4).

## Doutes et choix

- **Câble C1 et gare de l’Est (projets de 2023 et 2018)** : l’état « projet » est laissé. Je sais par ailleurs que le C1 est ouvert depuis fin 2025, mais le corpus ne le dit pas.
- **Livret L8, pages** : j’ai vérifié que la page du PDF (celle de `text.txt`) contient bien la citation et le nom de la station.
- **SVG de Châtelet** : pymupdf le rend mal. L’ordre a été lu à partir des coordonnées des libellés dans le fichier : c’est une lecture du dessin, et non une cote.
