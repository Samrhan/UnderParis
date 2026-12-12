# Lecteur de documents : lot clh_b00e

Document : `data/raw/docs_clh/b00e6026168c414fa2d943f90143e906.pdf` (SHA-256 `9b1200e3…5d86`, vérifié), « Conclusions et avis » de la commission d'enquêtes sur le réaménagement du pôle RER Châtelet-Les Halles, 19 juillet 2010, 27 pages A4. Source déjà connue (section 3 de la consigne) : aucune source nouvelle à déclarer, aucune source inaccessible.

## Ce qui a été fait

- Couche texte extraite pour les 27 pages (PyMuPDF). Les pages 21, 24 et 27 n'ont pas de couche texte : ce sont les trois avis signés, numérisés.
- Rendu à 200 dpi (1653 × 2339 px) des cinq pages portant un tableau, une image ou un scan : 11 (tableau des places du parking Berger), 13 (tableau des coûts, image incrustée), 21, 24, 27 (avis numérisés). Images dans `<dossier temporaire de session>/clh_b00e/`, scripts dans `<dossier temporaire de session>/scripts_clh_b00e/`, rien dans le dépôt.
- Le document ne contient ni plan, ni coupe, ni figure à l'échelle : toutes les preuves sont `text`. Le tableau de la page 11 est dans la couche texte et a été relu sur l'image.
- Sorties : `data/interim/document-reader/clh_b00e.jsonl` et `data/interim/document-reader/clh_b00e_entites.yaml`. `ENTITIES.yaml`, `SOURCES.yaml` et `data/canonical/` non modifiés. Aucun commit.

## Volumes

| | Nombre |
|---|---|
| Faits | 80 (p. 3 : 2 ; p. 5 : 1 ; p. 6 : 7 ; p. 7 : 7 ; p. 8 : 23 ; p. 9 : 10 ; p. 10 : 13 ; p. 11 : 11 ; p. 12, 15, 16, 19 : 1 chacune ; p. 22 : 2) |
| État | 47 projetés, 31 existants, 2 inconnus |
| Type | 35 espaces, 16 liaisons, 14 accès, 8 dimensions, 7 niveaux, 0 profondeur |
| Preuve | 80 texte ; aucune légende, cote sur plan, observation ou mesure d'image |
| Faits chiffrés | 37 (surfaces, décomptes de places et d'appareils, numéros de niveau, flux, temps) |
| Entités proposées | 12, dont 10 reprises d'autres lots et 2 nouvelles (`clh_parking_rambuteau`, `clh_parking_saint_eustache`) ; 31 faits concernés |
| Alias proposés | pour 11 entités existantes ; 9 libellés groupés traités |

Contrôle automatique passé sur les 80 faits : énumérations, citation de 12 mots au plus, citation retrouvée mot pour mot dans la couche texte de sa page (espaces et retours à la ligne normalisés), entités et extrémités toutes présentes dans `ENTITIES.yaml`, sigma conforme à la règle, toute liaison dotée d'un moyen.

## Ce que le document n'apporte pas

- Aucune profondeur, aucune altitude NGF, aucune hauteur, aucune largeur, aucune longueur. Les seules grandeurs métriques sont des surfaces.
- Aucun plan ni coupe. Le texte renvoie aux pièces 3 (p. 14-15) et 5 du dossier d'enquête, et à l'étude d'impact (p. 264-274, phasage) : ces pièces contiennent les plans et coupes de l'accès Marguerite de Navarre et ne sont pas dans ce PDF. Piste pour le documentaliste.
- Pages sans contenu physique, non extraites : 1, 2, 4, 13, 14, 17, 18, 20, 21, 23 à 27 (procédure, table des matières, financement, déroulement, avis). Les pages 19, 23 et 25 répètent les pages 8 et 10 ; les répétitions sont signalées dans les notes.
- Lus mais non extraits : coûts (130 M€ HT dont 55 pour la salle d'échanges, 52 pour l'accès Marguerite de Navarre, 7,5 pour Berger, 4 pour Rambuteau ; tableau de la page 13 flou), calendrier (travaux au 2e semestre 2011, accès Marguerite de Navarre fin 2014, salle d'échanges fin 2015, fermeture du parking Berger de l'ordre de 4 ans), seuil légal de 10 000 m² SHON (p. 4), objectifs généraux sans objet localisable, hypothèse de croissance du trafic de 1 % par an.

## Apports principaux

- **Surfaces du niveau -4** (p. 8) : espaces publics intérieurs de la salle d'échanges de 5 500 m² (existant) à 6 700 m² (projeté) ; espaces publics de tout le niveau -4 de 7 200 à 11 600 m² ; extension de 4 000 m² « soit 50 % de la surface existante ». À rapprocher des 160 m × 68 m des acquis.
- **Parking Berger** (p. 8, 10, 11) : trois niveaux A, B, C ; 466 places en A+B et 282 en C (748 au total), 293 à terme ; le niveau C entier est repris par l'extension de la salle d'échanges ; des volumes du parc au niveau -3 deviennent le mail ; la salle d'échanges s'évacue aujourd'hui en partie vers ce parc. C'est le parc sud du Forum ; le parc Rambuteau est au nord.
- **Accès Marguerite de Navarre** (p. 8, 10, 11) : construit dans la trémie de parking existante de la place (qui dessert le parking Novotel depuis la rue des Halles et relie les niveaux du parking Berger) ; descend de la surface directement au niveau -3, puis au -4 ; 4 escaliers mécaniques ; démolition d'une partie d'un plancher du parking Berger et de sa rampe ; émergence en surface non arrêtée en 2010.
- **Autres liaisons** : accès Berger et Rambuteau prolongés du -3 au -4 ; ascenseur du -4 au -1 à la Porte Lescot ; un ascenseur et suppression du double contrôle à la Place Carrée ; galerie de circulation au -4 entre l'accès Marguerite de Navarre et la Place Carrée ; mail au -3 vers l'ancien forum ; issues de secours nouvelles entre la gare et le -3 ; escaliers vers la ligne 4 élargis.
- **Flux** : 550 000 voyageurs et plus de 1 500 trains par jour (gare), 750 000 par jour (pôle), 520 000 par jour (salle d'échanges), 131 millions de voyageurs par an (base du bilan socio-économique).

## Doutes

1. **Surfaces incohérentes entre elles.** « 4 000 m² soit 50 % » donne une surface existante d'environ 8 000 m², alors que les espaces publics existants sont de 5 500 m² (salle) ou 7 200 m² (niveau -4) et que le gain d'espace public est de 4 400 m² (+61 %). Les périmètres diffèrent (surface totale contre espace public) ; le document ne les définit pas. Les cinq valeurs sont gardées telles quelles, la valeur de 8 000 m² n'est pas extraite.
2. **Flux.** 550 000 (p. 7), 520 000 et 750 000 (p. 22), 131 millions par an soit environ 359 000 par jour (p. 9) : quatre périmètres, aucun daté. Gardés séparément.
3. **« Temps de transit dans la gare estimé en moyenne à 6 secondes »** (p. 9) : sans doute un gain de temps pour les voyageurs en transit. Fait gardé avec l'état « inconnu » et une confiance de 0,4.
4. **Niveau C du parking Berger au niveau -4** : déduction (l'extension de la salle en reprend les surfaces), étiquetée comme telle dans la note, sans valeur, confiance 0,65. Les niveaux A et B ne sont pas situés ; le niveau -3 est occupé par « le stationnement Berger » (p. 8).
5. **« Place carrée au niveau -4 »** (p. 8) : le niveau qualifie la galerie, pas la place, qui reste au -3 dans le socle.
6. **Puits de lumière** (p. 16) : son abandon est rapporté comme propos d'une association en réunion publique, non comme décision du maître d'ouvrage ; confiance 0,6.
7. **Ligne 4** (p. 9) : « escaliers d'accès à la ligne 4 » rattaché à `clh_metro_m4` par l'alias ; la station visée est probablement Les Halles.

## Choix d'ambiguïté

1. **Résolution des nombres ronds** : demi-unité du dernier chiffre significatif (60 000 m² : 5 000 ; 5 500 m² : 50 ; 4 000 m² : 500 ; 550 000 voyageurs : 5 000), non du dernier chiffre écrit.
2. **Sigma** : règle appliquée mécaniquement (résolution, plus 10 % si projeté ou inconnu), y compris aux numéros de niveau et aux décomptes, où il n'a pas de sens métrique. Pour les flux, sigma élargi à 5 % de la valeur par jugement, comme dans le lot clh_concertation2007 ; c'est dit dans chaque note.
3. **Place et accès Marguerite de Navarre** : tous deux rattachés à `clh_sortie_1_porte_saint_honore`, puisque « place Marguerite-de-Navarre » en est déjà un alias. Une entité propre à la place en surface serait plus juste.
4. **Entités proposées** : jamais dans `entities`, `from` ou `to` ; la note porte « entite_proposee=<id> ». Les faits du parking Berger sont rattachés à `clh_forum` (le parc en fait partie, p. 11) ou à l'entité voisine concernée. Les identifiants déjà proposés par d'autres lots sont repris. Deux rapprochements sont des interprétations : « seuil Marguerite de Navarre » avec `clh_seuil_saint_honore`, « émergence-manifeste » avec `clh_edicule_saint_honore`.
5. **Répétitions** : chaque fait est extrait une fois, à la page où la citation est la plus complète (prolongement Berger et Rambuteau en p. 10, ascenseur de la Place Carrée en p. 19 car la phrase est coupée entre les p. 8 et 9) ; les autres occurrences sont listées dans la note.
6. **Déductions** : l'arrêt actuel des accès Berger et Rambuteau au niveau -3 est tiré du mot « prolongement » (preuve `text`, déduction dite dans la note, confiance 0,8).
7. **Gains de temps** du bilan socio-économique (24 s, 10 s, 15 s) : gardés comme faits de type `access` ou `space` à confiance 0,6 ; ce sont des hypothèses de calcul, utiles seulement comme ordre de grandeur de parcours évité.
