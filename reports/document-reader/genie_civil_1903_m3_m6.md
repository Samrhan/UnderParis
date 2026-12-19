# Lecteur de documents : Le Génie civil t. XLII (1902-1903), lignes 3 et 6 (lot `genie_civil_1903_m3_m6`)

Date : 2026-12-13. Source : `archiveorg_geniecivil4219unse` (déjà au registre). J'ai lu deux articles :
- p. 363-364, la Circulaire Sud (actuelle ligne 6) ;
- p. 377-385, la ligne n° 3, article signé A. Dumas.

J'ai d'abord lu la couche texte OCR, puis les images de pages en découpes agrandies (x1 à x6).

## Livrables
- `data/interim/document-reader/genie_civil_1903_m3_m6.jsonl` : 36 faits.
  - 31 cotes ou dimensions : 28 écrites sur une figure, 3 dans le texte.
  - 2 cotes écrites mais illisibles ou groupées, laissées sans valeur.
  - 3 observations d'image, sans valeur.
- `data/interim/document-reader/genie_civil_1903_m3_m6_entites.yaml` : 5 entités proposées. `ENTITIES.yaml` n'est pas modifié.
- `data/interim/new_sources/genie_civil_1903_m3_m6.yaml` : 9 vues ajoutées. Elles sont dans `data/raw/archiveorg_geniecivil4219unse/`, avec leur SHA-256 et leur fichier meta.

## Ce qui a été fait, volumes
- **Téléchargé** (robots.txt respecté, une requête à la fois, délai d'au moins 4 s) : vues 431, 435, 436, 453, 454, 459, 463, 464 et 465.
  - Vue N = leafNum N archive.org.
  - La vue 431 est un verso blanc : je l'ai téléchargée parce que je m'étais trompé sur le feuillet. La p. 363 est la vue 435, la p. 364 la vue 436.
  - Les vues 460, 461 et 462 étaient déjà en cache.
- **Aucune source inaccessible.**
- **Images de travail** : uniquement dans le scratchpad de session. Aucune image dans le dépôt.

## Correspondance entre la commande et les figures réelles
La numérotation de la commande ne correspond pas toujours aux figures :
- **Fig. 3** (p. 378) : un plan de l'origine de la ligne et de la boucle Monceau, sans cote d'altitude.
- **Fig. 5 et 6** : un plan et une perspective, sans cote.
- **Les cotes de l'Opéra** se trouvent sur la fig. 8 (coupe ABCDEF, p. 380) et sur la fig. 7 (plan RS).
- **Fig. 10 et 12** (Villiers, p. 381) : des photographies du chantier, sans cote.
- **Fig. 23 et 24** (p. 384) : des plans sans cote d'altitude.
- **Réaumur** : les cotes sont sur les fig. 17 et 18 (p. 382). La fig. 16 est un plan qui ne porte que des largeurs.
- **J'ai lu en plus la fig. 15** (traversée du collecteur de Clichy, carrefour Auber - Scribe, p. 382). Elle porte un sol et un rail sur la même coupe.

## Repère altimétrique
Les pages lues ne nomment aucun repère : pas de « niveau de la mer », pas de nivellement nommé, pas de plan de comparaison dans ces figures. Les cotes sont des cotes de nivellement de l'époque, non converties.

Les rails écrits sur les coupes des stations sont identiques à ceux des profils en long pl. XXIII et XXV relevés par le Chasseur. Les coupes et les profils sont donc dans le même système. Je n'ai rien converti.

## Point d'appui : rail et sol écrits sur la même figure ?
« Oui » veut dire qu'une cote de rail et une cote de sol sont toutes deux écrites sur la même figure. L'écart entre les deux donne alors une profondeur indépendante du repère.

Aucune valeur n'est mesurée sur un dessin (D-015).

| Station | Ligne | Rail écrit (fig.) | Sol écrit, même fig. | Écart écrit-écrit | Point d'appui ? |
|---|---|---|---|---|---|
| Opéra | M3 | 29,73 (fig. 8) | Sol (36,22) (fig. 8) | 6,49 m | **oui** |
| Opéra | M7 | 25,23 (fig. 8, déjà gc42_b_016, confirmé) | 36,22 | 10,99 m | **oui** |
| Opéra | M8 | 20,13 (fig. 8, déjà gc42_b_017, confirmé) | 36,22 | 16,09 m (texte : « 16 mètres au-dessous du sol ») | **oui** |
| Réaumur - Sébastopol | M3 | 24,28 (fig. 18) ; 24,08 sur la fig. 17 (désaccord) | Sol (35,63) (fig. 17 et 18) | 11,35 m (11,55 m avec 24,08) | **oui** (retenir 24,28) |
| Réaumur - Sébastopol | M4 | 28,78 (fig. 17 et 18) | Sol (35,63) | 6,85 m | **oui** |
| Passy | M6 | 43,00 (fig. 6) ; quai 43,85 | (48,30), objet non nommé, sur la ligne de terrain au pied de l'escalier d'accès | 5,30 m | **oui, avec réserve** sur l'objet du « sol » |
| Saint-Jacques | M6 | 51,46 (fig. 11 et 12) ; quai 52,31 | (54,96), terrain de part et d'autre (fig. 12) ; (56,45), dessus de l'ouvrage | 3,50 m (sol) ; 4,99 m (dessus) | **oui, avec réserve** (deux niveaux de « sol » possibles) |
| Corvisart | M6 | 53,00 (fig. 13) ; quai 53,85 | aucun sol écrit ; (= 51,26) sous le radier, objet non nommé | – | **non** |
| Villiers | M2, M3 | aucune cote sur les fig. 3, 10 et 12 | – | – | **non** (pl. XXV : rail M3 39,06, terrain interpolé, déjà gc42_b_001) |
| Père Lachaise | M3, M2 | aucune cote sur la fig. 23 | – | – | **non** (pl. XXV : rails 51,28 et 45,07, déjà gc42_m3 ; quais M2 à 13 m sous le sol dans le texte) |
| Gambetta | M3 | aucune cote sur la fig. 24 | – | – | **non** |
| (Auber - Scribe, hors station) | M3 | 29,73 (fig. 15) | (35,94) | 6,21 m | oui, mais ce n'est pas une station |

Les cinq lignes « oui » sans réserve sont des coupes de projet de 1903, état `projected`.

## Opéra : à quelle ligne se rapporte chaque cote
- **Fig. 8.** De haut en bas :
  - Sol (36,22) ;
  - une horizontale tiret-point (32,16), objet non nommé ;
  - Rail (29,73) pour la ligne 3, avec 4,50 m de hauteur libre jusqu'au plancher ;
  - Rail (25,23) pour la ligne 7 ;
  - (24,10) : arase des massifs et toit des sables aquifères ;
  - Rail (20,13) pour la ligne 8 ;
  - (15,00) : base des massifs.

  L'ordre 3 / 7 / 8 depuis le sol est donné par le texte.
- **Intrados 33,00, 18,00 et 28,03.** Le texte (p. 381) les attribue aux voûtes qui portent les deux murs pignons des têtes de la ligne Auteuil - Opéra (ligne 8), entre les piliers b-c et e-f, « étagés en deux redans ».
  - Le texte ne dit pas quelle cote va à quelle voûte. Je n'ai pas fait d'attribution.
  - Ce ne sont pas des intrados de tunnel courant : 33,00 est 12,9 m au-dessus du rail M8.
  - La cote 18,00 est sous ce rail. Elle va avec les « murs pignons provisoires entre l'intrados de la voûte inférieure et le fond de la fouille ».
- **Intrados 33,18** : c'est la voûte unique des têtes de la ligne 7, entre les piliers a-b et d-e. Ce fait est déjà relevé (m3_131).
- **Chaussée.** La seule cote de surface est « Sol (36,22) », sur la fig. 8. Le texte la recoupe : 20,13 + 16 = 36,13, et la cote 15 est « à 20 mètres au-dessous du sol ».
- **Fig. 7 (plan).** Les piliers portent des cotes dont l'objet n'est pas nommé : b (27,66), c (32,16), e et f (29,43), et (24,03) aux massifs. Une cote se lit (24,03) ou (28,03), un chiffre étant barré.

## Position relative des lignes et des couloirs
- **Opéra.** Superposition 3 / 7 / 8 sous un même plancher métallique placé sous la chaussée. Un second plancher se trouve sous les rails de la ligne 3.
  - La ligne 7 croise sous la ligne 3 ; la ligne 8 est en dessous et suit la direction des deux grands massifs.
  - Aucun couloir de correspondance n'est dessiné. Le texte (p. 382) prévoit des ascenseurs vers la station inférieure, dont les quais sont à 15 m sous le sol, emplacement non désigné.
- **Réaumur - Sébastopol.** L'ouvrage de la ligne 4 (13,00 m de large, plancher métallique) passe au-dessus du tunnel de la ligne 3. On a 4,50 m de rail à rail, soit 2,07 + 2,43 sur la fig. 18. Pas de couloir dessiné.
- **Villiers.** Deux stations juxtaposées, la ligne 2 au nord et la ligne 3 au sud (fig. 3). Elles communiquent de quai à quai par des baies dans la culée commune (texte). Dans le souterrain à quatre voies, la ligne 3 est « beaucoup plus bas » que la ligne 2 (texte ; photographies fig. 10 et 12).
- **Père Lachaise.** La ligne 3 passe au-dessus de la Circulaire Nord (texte p. 383). La fig. 23 montre la station M3 « du boulevard de Ménilmontant » et un raccordement de service à voie unique. Les couloirs entre les deux stations sont annoncés dans le texte mais non dessinés.
- **Gambetta.** La fig. 24 montre deux stations, Arrivée (sous l'avenue Gambetta) et Départ (branche nord), et une boucle sous le square Tenon (r = 50 et 60 m). Aucune cote.
- **Passy, Saint-Jacques, Corvisart.** Ce sont des stations « presque à fleur de sol » (texte p. 363), à deux quais latéraux de 4,10 m et 5,30 m d'entrevoie. Le quai est 0,85 m au-dessus du rail dans les trois cas.

## Confirmations et corrections des lots antérieurs
- **Confirmé à l'identique sur des figures indépendantes des profils en long :**
  - gc42_a_002 (Passy 43,00) ;
  - gc42_a_014 (Saint-Jacques 51,46) ;
  - gc42_a_016 (Corvisart 53,00) ;
  - gc42_b_008 (Réaumur M3 24,28, fig. 18) ;
  - gc42_b_019 (Réaumur M4 28,78).

  Les faits correspondants portent un champ `confirmed`.
- **Confirmé sans nouveau fait** (même figure que le lot antérieur) : gc42_b_016 (Opéra M7 25,23) et gc42_b_017 (Opéra M8 20,13).
- **Aucune correction.**
- **Désaccord interne au document.** La fig. 17 donne 24,08 pour le rail M3 à Réaumur, contre 24,28 sur la fig. 18 et la pl. XXV.
  - J'ai gardé les deux (gc03_m3m6_027 et 028, ce dernier avec une confiance de 0,35).
  - Il faut retenir 24,28 : les cotes verticales de la fig. 18 (2,07 + 2,43) ferment exactement sur 28,78.

## Doutes et choix
- **Résolution et sigma.** `resolution` est 0,005, soit le dernier chiffre au centième. `sigma` suit la règle de la section 7 (état `projected`, + 10 % de la valeur), comme le lot gc06_m4 : il vaut plusieurs mètres pour une cote absolue. `sigma_reading` (0,005) garde l'incertitude de lecture seule.
- **Objets non nommés sur le dessin.** Le « sol » de Passy (48,30), les niveaux de Saint-Jacques (54,96 et 56,45), (51,26) à Corvisart, (23,08) à Réaumur et (32,16) à l'Opéra sont rattachés à leur position sur le dessin. Leur confiance est réduite (0,4 à 0,6) et la réserve est écrite dans `note`.
- **Cotes non chiffrées.** La cote du pavillon de Passy, (48,5?), est illisible : je l'ai laissée sans valeur. La cote d'angle du pilier f de la fig. 7 est ambiguë (24,03 ou 28,03).
- **Rattachement.** Les faits Auber - Scribe (fig. 15) ont `station_id: null` : cet ouvrage est en interstation.
- **Lignes.** Pour un sol commun à deux lignes (Opéra, Réaumur), `line` vaut M3, la ligne de l'article.
- **Incident de scratchpad.** Un fichier d'aide (`crop.py`) a pu écraser un fichier homonyme dans un sous-dossier du scratchpad partagé. Aucun fichier du dépôt n'est concerné.
