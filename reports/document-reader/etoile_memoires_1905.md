# Lot etoile_memoires_1905 : ouvrages de la place de l'Étoile (Mémoires ICF 1905)

Source : `archiveorg_mmoires92frangoog` (Mémoires de la Société des ingénieurs civils de France, 1905, vol. 1 ;
domaine public selon archive.org). Sortie : `data/interim/document-reader/etoile_memoires_1905.jsonl` (44 faits,
`etm05_001` à `etm05_044`), entités proposées dans `etoile_memoires_1905_entites.yaml` (4 nouvelles, 15 réemployées).

Deux passages : (1) texte OCR et vue n419 seule ; (2) après mise en cache par l'agent principal des vues n410 à n418
et n420 à n424 (p. 399 à 413), lecture à l'image des figures 38 à 48 (faits `etm05_031` à `etm05_044`) et contrôle à
l'image des faits du premier passage pour les p. 402 à 411 (citations corrigées sur l'image, champ `file` renvoyant
à la vue).

## Ce qui a été lu

- Couche texte OCR (`mmoires92frangoog_djvu.txt`) : p. 367-368 (ouvrages types, profil en long), p. 388-392
  (géologie de la ligne 1, collecteurs), p. 402-412 (Alma, Étoile, Étoile-Trocadéro, Étoile-Dauphine, sous-station),
  p. 412-413 (ligne 2 Nord, géologie et renseignements généraux), p. 436-438 (ligne 2 Sud), annexes p. 449,
  compte rendu de séance p. 43-44. Recherche plein texte : Étoile, Kléber, Obligado, Argentine, Alma, George V,
  Ternes, Victor-Hugo, Dauphine, Wagram, boucle, raccordement, cote, profondeur, au-dessous.
- Images (pleine page puis zooms) : vues n413 à n422 et n424 (p. 402 à 411 et 413). Images de travail dans
  `data/interim/document-reader/etoile_memoirs_1905_work/` (ignoré par git). Vue = page imprimée + 11,
  vérifié sur chaque folio.
- Non disponibles : p. 391 (vue n402, fait `etm05_030` resté sur l'OCR) ; planches dépliantes 404 (profils en long
  des lignes 1, 2 Nord, 2 Sud) et 405 (profils géologiques), seules susceptibles de porter des cotes d'altitude.

## Figures (lues à l'image)

Aucune figure ne porte d'échelle écrite ni de cote d'altitude ou de profondeur ; seule la fig. 46 porte des nombres
(deux points kilométriques). Seule signature visible : celle du graveur.

| Fig. | Page (vue) | Titre écrit | Nature | Cotée | Contenu utile |
|---|---|---|---|---|---|
| 38 | 403 (n414) | « Fig. 38 », vignettes 1 à 8 | coupes transversales, phases de construction d'une station voûtée (Marbeuf / Alma) | non | aucun |
| 39 | 404 (n415) | « Fig. 39 » | plan d'ensemble de la place, légendes de lignes, d'avenues, « Station double », « Station », traits A et B | non | `etm05_031` à `034` |
| 40 | 405 (n416) | « Fig. 40. Plan » | plan de l'ouvrage de raccordement 1 / 2 Sud, points A, B, E, R, « Station » | non | `etm05_035` |
| 41 | 405 (n416) | « Fig. 41. Coupe AB » | coupe transversale : « Ligne 1 », « R », « Ligne 2 Sud », espaces « a » | non | `etm05_036` |
| 42 | 406 (n417) | « Fig. 42. Plan » | plan : « Ligne N° 1 », « Raccordement avec la ligne N° 2 Nord », « Vincennes », « Maillot », points A B C | non | `etm05_033` (orientation) |
| 43 | 406 (n417) | « Fig. 43. Coupe ABC » | coupe : « Vincennes Maillot » et « Étoile Dauphine » accolés | non | `etm05_037` |
| 44 | 407 (n418) | « Fig. 44. Plan » | plan du Télescope Kléber : « Étoile », « Trocadéro », « V.D. », « V.M. » | non | `etm05_038` |
| 45 | 407 (n418) | « Fig. 45. Coupe AB » | coupe : deux voûtes « V.M. » et « V.D. » | non | `etm05_038` |
| 46 | 409 (n420) | « Fig. 46 » | profil en long schématique Étoile - Victor-Hugo - Dauphine (sol, ligne 2 Nord, sections des lignes 1, 2 Sud, 2 Sud boucle) | points kilométriques seulement | `etm05_039` à `042` |
| 47 | 410 (n421) | « Fig. 47 », vignettes 1 à 8 (et bis) | coupes transversales, phases de construction de la station Victor-Hugo | non | aucun |
| 48 | 411 (n422) | « Fig. 48 » | plan de la sous-station : « Place de l'Étoile », « Ligne N° 2 Sud », « Ligne N° 1 », « Ligne N° 2 Nord », « Transformateurs et Commutatrices », « Accumulateurs », « Appareils hydrauliques », « V », « A », « Passerelle », « Avenue Hoche », « Avenue Wagram », « O O » | non | `etm05_043`, `044` |

**Fig. 46, « 0*998 » et « 1*611 » de l'OCR** : l'image porte « 0K998 » et « 1K611 », K en exposant, écrits au pied des
axes des stations Victor-Hugo et Dauphine sur la ligne de base. Ce sont des **points kilométriques** (0,998 km et
1,611 km), ni des pentes ni des cotes. L'origine n'est pas chiffrée ; un point marque la ligne de base à l'axe de la
station Étoile (origine présumée). Le profil n'a ni cote d'altitude, ni plan de comparaison, ni échelle verticale : on
n'en mesure rien (D-015).

## Cotes et profondeurs écrites

| Valeur | Objet | Repère | Fig. | Page | Lisibilité | Fait |
|---|---|---|---|---|---|---|
| 13 m | quais de « la plus basse » des stations de l'Étoile (ligne 2 Nord, sous l'avenue de Wagram) | « au-dessous de la chaussée » | aucune (texte) | 408 | nette sur l'image (« 13 », OCR « là ») | déjà relevé : `m01_m04_a023` (`chasseur-profondeurs/m01_m04.jsonl`), confirmé ; non recréé |
| sans valeur | Télescope Kléber | « à une faible profondeur » | texte (fig. 44-45 non cotées) | 407 | nette | `etm05_014` |
| sans valeur | voûte de la station Boissière | « à cause de la proximité du sol » | texte | 407 | nette | `etm05_017` |
| 0K998 | point kilométrique de la station Victor-Hugo | origine non chiffrée (axe Étoile présumé) | 46 | 409 | nette | `etm05_039` |
| 1K611 | point kilométrique de la station Dauphine | idem | 46 | 409 | nette | `etm05_040` |
| 1 m (règle générale) | extrados des ouvrages / sol, « descente d'environ 8 m » | sol | aucune | 368 | OCR | non relevé (règle de tout le réseau) |

Aucune cote de rail, de quai, de radier, de clé ou de chaussée n'est écrite, ni dans le texte ni sur les figures 38
à 48, pour les stations de l'Étoile (lignes 1, 2 Nord, 2 Sud) ni pour Argentine, George V, Kléber, Boissière,
Victor-Hugo, Dauphine. Les seules cotes de nivellement du passage concernent la nappe (Concorde 23,42 ; Sébastopol
26,58 ; Gare de Lyon 25,90 ; Seine 27,20, p. 388 ; 26,60 et 26,90 entre les chemins de fer du Nord et de l'Est,
p. 413) et Opéra (p. 426, `m01_m04_f043` à `f046`).

## Disposition

Texte :
- Station jumelle 1 / 2 Sud à culée centrale commune (`etm05_007`) ; ligne 1 à deux quais latéraux (`etm05_008`) ;
  2 Sud à un seul quai, déjà `etoile_int_f038`.
- Boucle 2 Sud tangente à la station de la ligne 1, autour de la place, branches réunies à l'entrée de l'avenue
  Kléber par le Télescope Kléber, portée jusqu'à 16,40 m (`etm05_012`, `013`) ; 604 m déjà `etoile_int_f039` ;
  raccordement à voie unique en courbe en tête du télescope (`etm05_015`).
- Ouvrage de raccordement 1 / 2 Sud : voûtes de 12,50 m et **7,45 m** (lu à l'image ; 7,43 possible, voir doutes),
  interverties, baie ogivale R pour la voie ligne 1 vers la boucle (`etm05_003` à `006`).
- Ligne 2 Nord : station sous l'avenue de Wagram (`etoile_int_f040`), sous les ouvrages 1 et 2 Sud
  (`etoile_int_f042`), couloirs et escaliers intérieurs (`etoile_int_f041`) ; piédroits montés jusqu'aux
  maçonneries des ouvrages supérieurs (`etm05_021`) ; raccordement à une voie 1 / 2 Nord sous la boucle, par
  cheminement sous le radier (`etm05_009`, `020`, `022`).
- Ligne 1 au-dessus du collecteur Marceau (`etm05_030`, OCR seul).
- Sous-station souterraine au nord-est de la place (`etm05_025` à `029`).
- Longueurs : Télescope-Trocadéro 1 097 m, Trocadéro-rue Franklin 137 m, Étoile-Dauphine 1 085 m (depuis l'avenue
  de Wagram), Victor-Hugo-Dauphine 508 m ; voûte en tête de la boucle Dauphine 18,20 m.

Figures (observation_image, sans valeur) :
- Fig. 39 : station double sous la place côté avenue de Wagram, entre les débouchés Champs-Élysées et Grande-Armée ;
  voie 2 Sud côté Arc, ligne 1 côté avenues (`etm05_031`). Station 2 Nord sous l'avenue de Wagram, perpendiculaire à
  la station double, son extrémité contre elle ; la 2 Nord traverse la place en diagonale vers l'avenue Victor-Hugo
  (`etm05_032`). Raccordement 1 / 2 Nord : de la ligne 1 près de la Grande-Armée vers l'avenue Victor-Hugo
  (`etm05_033`). Boucle autour de l'Arc, branches réunies vers Kléber ; l'ouvrage de raccordement 1 / 2 Sud (trait AB)
  est à l'extrémité de la station double côté Champs-Élysées (`etm05_034`).
- Fig. 40-41 : l'ouvrage de raccordement est accolé à la station double ; ligne 1, baie R et 2 Sud côte à côte au
  même niveau (`etm05_035`, `036`).
- Fig. 43 : à la coupe ABC, le raccordement à une voie est accolé au souterrain Vincennes - Maillot, au même niveau
  (`etm05_037`).
- Fig. 46 : à l'Étoile, les ouvrages 1, 2 Sud et boucle sont dessinés posés sur l'extrados de la 2 Nord
  (`etm05_041`) ; la 2 Nord est en palier à l'Étoile, monte jusqu'à Victor-Hugo (point haut), descend vers Dauphine
  (`etm05_042`).
- Fig. 48 : 2 Sud côté place, ligne 1 côté avenue Hoche, mur commun percé d'ouvertures (`etm05_043`) ; station 2 Nord
  avec une « Passerelle » sur les voies côté sous-station, reliée à celle-ci par un couloir (`etm05_044`).

## Ce que les figures ne contiennent pas

Aucune cote (rail, quai, radier, clé, chaussée), aucune profondeur, aucune échelle écrite ; aucun escalier, accès
voyageurs, édicule ni salle de distribution légendé (la fig. 48 montre seulement une « Passerelle » et des locaux
non légendés « V », « A », « O ») ; aucune largeur ni longueur de quai.

## Choix et doutes

- État `existing` (ouvrages construits en 1900) ; sigma = résolution.
- `etm05_004` : l'image montre « 7.45 » (point pour virgule ; dernier chiffre à barre supérieure plate, comme un 5) ;
  l'OCR lit « 7.43 ». Valeur portée 7,45, lecture 7,43 consignée dans la note, confiance 0,7.
- Points kilométriques `etm05_039`-`040` : preuve `elevation_on_plan`, unité km ; l'origine (axe de la station Étoile)
  est présumée d'après le point marqué sur la ligne de base, non écrite.
- `V.M.` / `V.OF.` (fig. 44-45) et `V`, `A`, `O` (fig. 48) ne sont pas expliqués dans le document : aucune
  interprétation n'est retenue.
- `etm05_002` est classé `access` bien qu'il s'agisse d'un puits de chantier.
- Aucune mesure sur dessin ; aucun tracé recopié.
