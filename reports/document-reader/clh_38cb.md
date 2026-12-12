# Lecteur de documents : lot clh_38cb

Document : `data/raw/docs_clh/38cb9e38b3cd0e0f6e540b5a3b548474.pdf` (SHA-256 `de4668be…33d1`), « Projet de réaménagement du pôle RER Châtelet-les-Halles, enquêtes publiques conjointes, rapport d'enquêtes », commission d'enquêtes, 19 juillet 2010, 117 pages A4. Source déjà connue (section 3 de la consigne) : aucune source nouvelle à déclarer, aucune source inaccessible.

## Ce qui a été fait

- Couche texte extraite pour les 117 pages (PyMuPDF). Lecture intégrale des pages 1 à 8, 19 à 29, 47 à 106 ; lecture filtrée par mots-clés (niveaux, cotes, liaisons, accès, flux) des pages 9 à 18, 30 à 46 et 107 à 115, qui sont de la procédure, des indemnisations et des redites.
- Le document ne contient aucun plan, aucune coupe, aucune figure. Rendu à 200 dpi limité aux 11 pages portant un tableau ou une image (23, 25, 34, 42, 45, 46, 61, 104, 107, 116, 117). Les pages 104, 116 et 117 sont des pages scannées sans couche texte, lues sur l'image ; le tableau des places du parking Berger (p. 23, repris p. 107) a été contrôlé sur l'image. Images et scripts dans `<dossier temporaire de session>/clh_38cb/` et `<dossier temporaire de session>/scripts_clh_38cb/`, hors dépôt.
- Sorties : `data/interim/document-reader/clh_38cb.jsonl` et `data/interim/document-reader/clh_38cb_entites.yaml`. `ENTITIES.yaml`, `SOURCES.yaml` et `data/canonical/` non modifiés. Aucun commit.

## Volumes

| | Nombre |
|---|---|
| Faits | 196, sur 55 pages |
| État | 103 existants, 91 projetés, 2 inconnus |
| Type | 64 liaisons, 63 espaces, 32 accès, 15 dimensions, 13 niveaux, 9 profondeurs |
| Preuve | 196 texte (dont 5 faits tirés du tableau de la p. 23) ; aucune `measured_image`, `elevation_on_plan` ni `observation_image` |
| Faits chiffrés | 106 |
| Entités proposées | 37, dont 20 nouvelles et 17 reprises d'autres lots ; 93 faits concernés ; alias proposés pour 12 entités existantes |

Contrôle automatique passé sur les 196 faits (script indépendant du générateur) : 18 champs dans l'ordre, identifiants uniques, énumérations, citation de 12 mots au plus, entités toutes présentes dans `ENTITIES.yaml`, sigma conforme. 193 citations sont retrouvées mot pour mot dans la couche texte de leur page ; les 3 autres viennent de la page 104 scannée.

## Apports principaux

- **Altitude** : une seule cote NGF, celle des plus hautes eaux connues, 33,5 m NGF IGN 69 (p. 77). Tous les accès de surface sont au-dessus : c'est une borne inférieure du sol, pas une mesure. Aucune profondeur de quai, aucune hauteur d'étage, aucune dimension en plan de la salle.
- **Empilement** : salle d'échanges au -4, quais au -5 sur radiers drainants, voirie souterraine au -2, deux niveaux de parking Rambuteau entre le -5 et le -2, barreau nord-sud de la voirie à l'aplomb des quais, place basse à dalle précontrainte au-dessus de la salle, niveau C du parking Berger de plain-pied avec la salle (0 cm au sud, jusqu'à 60 cm au nord).
- **Surfaces** : espaces publics de la salle 5 500 puis 6 700 m2 ; niveau -4 entier 7 200 puis 11 600 m2 ; extension de 4 000 m2 (2 700 m2 selon l'étude de faisabilité) ; 2 500 m2 de commerces pris sur le parking.
- **Liaisons verticales** : 4 ascenseurs salle-quais existants (3 verticaux, 1 incliné, 800 kg) ; 2 escaliers fixes neufs vers les quais 3 et 4 (hiver 2009-2010) ; accès Marguerite de Navarre à 4 escaliers mécaniques et 2 ascenseurs de 1 000 kg (niveaux 0, -3, -4) ; 1 ascenseur Place Carrée (-3/-4) ; prolongements Berger et Rambuteau du -3 au -4 sans ascenseur ; tours de sécurité 1 et 6 prolongées au -4 ; ascenseur Ferronnerie remplacé par un escalier pompiers ; escaliers pompiers EP 4 et EP 7 depuis la voirie souterraine.
- **Voies** : ligne A à l'extérieur, B au milieu, D au centre ; voie Z centrale à double sens avec un quai en extrémité inutilisé ; quai 2 = RER A vers l'ouest et RER B vers le nord.
- **Flux et temps** : 68 000 entrants et sortants par jour à Lescot, 44 000 à la Place Carrée, 24 000 attendus à Marguerite de Navarre ; 110 000 correspondances par la salle, 92 000 de quai à quai ; gains de 24 s par accès nouveau et de 3 min par rapport à Lescot ; débit d'évacuation de 3 425 à 5 533 personnes par minute.

## Choix d'ambiguïté

1. **Résolution.** Demi-unité du dernier chiffre significatif pour les grandeurs estimées (4 000 m2 : 500 ; 68 000 voyageurs : 500 ; 60 cm : 5) ; 0,5 pour les décomptes d'objets et les numéros de niveau.
2. **Sigma.** Résolution, plus 10 % de la valeur pour les états projeté et inconnu. Appliqué aussi aux numéros de niveau et aux décomptes : à ne pas convertir en mètres. Élargi à l'écart quand le document se contredit (effectif 23 880 ou 23 900 ; 19 700 ou 19 800 ; 282 ou 285 places) et à la demi-étendue pour une fourchette (rabattement de 5 à 9 m, valeur médiane 7).
3. **Types.** Le schéma n'a pas de type pour les flux et les temps : flux d'un accès en `access`, flux d'une salle en `space`, flux de correspondance en `link`, gains de temps selon l'objet. Cote NGF, nappe, radiers et dénivelés en `depth`.
4. **Entités proposées.** Jamais dans `entities`, `from` ou `to` ; la note porte `proposed_entity=<id>`. Les identifiants déjà proposés par d'autres lots sont repris tels quels.
5. **Rattachements par le socle.** Les lignes A, B, D sont rattachées aux voies 1A/2A, 1B/2B et 3/Z/4 d'après la section 3 de la consigne ; le document ne nomme que la voie Z. La note le dit.
6. **Redites.** Un seul fait par énoncé répété (p. 22 et 105, 23 et 107, 26 et 60, 84, 87 et 114), avec renvoi en note.
7. **État des deux escaliers vers les quais 3 et 4.** `existing` : travaux achevés en février 2010, avant la date du rapport.
8. **Libellés groupés éclatés** : cinq lignes de métro ; lignes 4 et 14 ; lignes 1, 7, 11 ; « les 4 quais » ; Berger et Rambuteau ; les trois nouveaux accès ; TS2 à TS5 ; EP 4 et 7 ; trois parkings.
9. **Citations.** Une césure conservée telle que dans la couche texte (« au- dessus », p. 51).

## Doutes

- **« Mail ».** Le mot désigne le mail du niveau -3 (p. 22, 105) mais aussi, p. 24 et 115, un ouvrage de plain-pied avec la salle d'échanges, qui semble être la galerie latérale du -4. Faits p24_2 et p115_1 à relire avec les plans.
- **Ascenseurs de la porte Lescot.** Un ascenseur du -4 au -1 (p. 22), ou deux du rez-de-chaussée au -4 (p. 63, 66). Les trois faits sont gardés.
- **Ascenseurs Marguerite de Navarre.** Ici arrêts aux niveaux 0, -3 et -4 ; le lot clh_8e95 les décrit de la surface au S3. À arbitrer.
- **Escaliers mécaniques Marguerite de Navarre.** 4 au total (p. 21), « deux en parallèle » (p. 96), « 3 nouveaux escalators » selon une riveraine (p. 84, non enregistré).
- **« 114 voyageurs »** en correspondance avec les lignes de Châtelet (p. 48) : faute probable pour 114 000 ; valeur enregistrée telle quelle, confiance 0,3.
- **« 10 000 entrants/sortants pour l'accès Rambuteau »** à l'état existant : peut désigner l'accès rue Rambuteau de la station Les Halles.
- **Débit d'évacuation** : le texte annonce +42 % alors que 5 533 / 3 425 donne +62 %.
- **Places publiques du parking Berger** : « de 673 à 293 » dans le texte, 391 dans le tableau ; le tableau est retenu.
- **Puits, trémie, cylindre et rampe** de la place Marguerite de Navarre : traités comme un seul objet (`clh_rampe_parkings_navarre`), sans preuve formelle.
- **Escalier pompiers de la Ferronnerie** : peut être le « puits pompiers » du lot clh_8e95 ; non fusionné.
- **Couloir à trottoirs roulants** rattaché à `clh_couloir_m4_m7` par l'alias « tapis roulants de Châtelet » : identité à confirmer ; le couloir de la Ferronnerie est proposé comme entité distincte.
- **Temps de transit de 6 secondes** (p. 26) : lu comme un gain, non comme une durée.

## Non extrait

Coûts et financement (dont le tableau image de la p. 25), bilan socio-économique hors temps de parcours, calendrier et phasage des travaux, matériel roulant (p. 49), procédure d'enquête, indemnisations, alimentation électrique, signalétique, noms de commerces, aménagements de voirie de surface hors place Marguerite de Navarre, parkings Sébastopol et Halles Garage (cités en note seulement).
