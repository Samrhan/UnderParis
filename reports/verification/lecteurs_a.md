# Vérification des lecteurs de documents, lots clh_8e95 et clh_3e0e

Vérificateur à contexte neuf, 12 décembre 2026. Détail par fait : `clh_8e95.json` et `clh_3e0e.json` dans ce dossier.

## Résultat

| Lot | Faits du lot | Contrôlés | Désaccords | Taux | Verdict |
|---|---|---|---|---|---|
| clh_8e95 | 89 | 41 (29 obligatoires + 12 tirés) | 0 | 0,0 % | accepté |
| clh_3e0e | 121 | 33 (10 obligatoires + 23 tirés) | 3 | 9,1 % | accepté, de justesse |

Aucun lot n'est rejeté. Pour clh_3e0e, les trois désaccords sont tous dans la strate contrôlée à 100 % (3 sur 10) ; l'échantillon à 20 % n'en contient aucun (0 sur 23). Aucun fait n'est classé « indécidable ».

Faits à retirer avant intégration : `clh_3e0e_p27_6`, `clh_3e0e_p27_7`, `clh_3e0e_p27_8`.

## Point tranché : les altitudes de la coupe p. 27 (clh_3e0e)

Les cinq valeurs sont exactes : R0 35.5, S1 31.1, S2 27.0, S3 21.5, S4 17.6, relues à 600 dpi. La colonne porte aussi « 44.5 » et « +9m » au sommet de l'émergence.

Ce sont des repères de niveau (triangle et trait) alignés dans la marge droite. Leurs traits sont à l'échelle entre eux au centimètre près, ce qui permet de dire à quoi chacun correspond sur le dessin :

| Cote | Attachée à | Nature |
|---|---|---|
| R0 35.5 | ligne de sol de la place, mot « place » écrit dessous | sol fini de la voirie |
| S1 31.1 | rien de dessiné : aucun trait à cette hauteur, la coupe ne traverse pas le niveau -1 | repère en marge |
| S2 27.0 | rien de dessiné : le dessus du volume du palier est 0,8 m plus bas, le plafond lumineux encore dessous | repère en marge, pas une cote de plafond |
| S3 21.5 | trait de marche du palier intermédiaire, légendé « Niveau Forum -3 » p. 32 | plancher |
| S4 17.6 | trait de marche de la salle, légendé « Niveau salle d'échanges RER » p. 32 | plancher |

Aucune cote n'est attachée à un plafond ni à une sous-face de dalle. Le dessin ne dit pas s'il s'agit du sol fini ou du dessus de la dalle brute.

Référentiel : aucun n'est écrit. « NGF » n'apparaît ni sur la page 27, ni sur la page 26 qui répète trois des cotes, ni dans la couche texte des 38 pages. Les images des pages hors contrôle n'ont pas été relues. La valeur R0 35,5 est à 0,52 m du relief du projet (34,98 m place Marguerite-de-Navarre, `reports/audit_terrain.md`) : compatible avec le NGF, sans le prouver.

« Existant » : le mot n'est pas écrit sur cette coupe, que les pages 32 et 33 titrent « coupe de l'accès projeté ». L'état est donc une déduction du lecteur. Elle tient pour S4 (sol de la salle existante, que le projet ne déplace pas), pour R0 (sol de la voirie) et pour S3 en tant que niveau du Forum, le palier lui-même étant projeté. Pour S1 et S2 elle ne repose que sur le nom du niveau.

Verdict : accord sur les cinq faits, avec trois corrections demandées.
- Écrire dans la note « référentiel non écrit, NGF supposé ».
- Porter le sigma de 0,2 à 0,5 m pour tout usage en altitude absolue, soit l'écart constaté avec le relief. Les différences entre niveaux peuvent garder 0,1 à 0,2 m.
- Noter pour S1 et S2 « repère en marge, plancher non dessiné ».

Les hauteurs que j'ai lues au pixel pour établir ces attaches (dessus du volume du palier vers 26,2) ont servi au contrôle seulement ; ce ne sont pas des faits.

## Étiquettes de preuve fausses

- `clh_3e0e_p27_6` (17,9 m), `p27_7` (14,0 m), `p27_8` (3,9 m) : différences calculées par le lecteur entre deux cotes, étiquetées « cote_sur_plan » alors qu'aucune de ces valeurs n'est écrite sur le dessin. La citation ne porte qu'un des deux opérandes. Le lecteur a nommé ces grandeurs « déduites » et l'arithmétique est juste, mais le champ `evidence` est celui que lit la règle du second rejet : ces faits y survivraient à tort. Intégrés avec les cinq altitudes, ils compteraient aussi deux fois la même information.

Aucune autre étiquette fausse dans les 74 faits contrôlés : aucune valeur lue sur un dessin sans cote n'est marquée « texte » ou « cote_sur_plan », aucun fait « observation_image » n'est chiffré, aucun « mesure_image » n'existe dans les deux lots.

Un cas limite, laissé en accord : `clh_8e95_p15_7` (« 7 min », étiqueté « legende »). Le texte est lu sur une signalétique fictive dans une image d'ambiance, en caractères d'environ 8 pixels. La lecture est confirmée, mais ce n'est pas une légende d'auteur. À ne pas convertir en contrainte de longueur de couloir ; vaut pour les quatre faits p15_5 à p15_8.

## Erreurs types et réserves

- Valeur déduite rangée parmi les faits (clh_3e0e, p. 27) : seule erreur franche.
- Extrémité d'une liaison prise sur une autre page que celle de la citation : `clh_8e95_p9_4` (« vers surface » vient de la p. 8), `clh_8e95_p11_1` (niveau S3 vient de la p. 9). Laissés en accord, à marquer comme déduction.
- Rattachement d'entité non écrit sur la page : `clh_8e95_p3_2` (salle d'échanges, couloir M4-M7), `clh_8e95_p6_2` (hall de 7 m rattaché à toute la salle d'échanges alors que le texte dit « dans la gare »). Confiances basses, adaptées.
- Cotes de hauteur du bâti riverain (`clh_8e95_p8_24`, `p8_25`, `p9_9`, `p9_10`) : valeurs exactes, repère haut non nommé, sans usage pour le souterrain.
- `clh_3e0e_p12_2` : fait de type « dimension » sans valeur (« faible hauteur sous plafond »), correct mais inutilisable comme contrainte.

Ce qui est bien fait dans les deux lots : toutes les cotes de clh_8e95 (pages 8 et 9) sont exactes et attachées aux bons objets, les chaînes de cotes sont sommées, les deux désaccords entre pages (68,4 contre 72 m, 7,4 contre 7,6 m) sont traités selon la règle, et les libellés groupés sont éclatés.

## Méthode

- Strate à 100 % : faits de type dimension ou profondeur, plus tout fait chiffré en mètres. Strate à 20 % : tirage `random.Random(42).sample` sur les autres faits dans l'ordre du fichier, arrondi au supérieur.
- Chaque page concernée rendue à 200 dpi avec PyMuPDF, texte extrait, image relue ; recadrages à 300-1000 dpi pour les cotes, vignettes et pictogrammes. Images hors dépôt.
- Contrôles mécaniques sur les 74 faits : citation de 12 mots au plus, citation « texte » présente dans la couche texte, sigma au moins égal à la résolution plus 10 % si projeté, entités présentes dans `ENTITIES.yaml`. Aucun écart.
- Empreintes SHA-256 des deux PDF conformes aux fichiers `.sha256`.

Ids tirés, clh_8e95 (12 sur 60) : p3_2, p4_4, p4_5, p4_6, p5_7, p5_8, p5_10, p9_4, p11_1, p15_3, p15_7, p17_3.

Ids tirés, clh_3e0e (23 sur 111) : p5_3, p5_4, p8_7, p9_1, p9_2, p9_5, p10_7, p10_8, p10_9, p10_11, p10_15, p20_2, p32_3, p33_2, p30_1, p30_3, p30_7, p34_1, p35_3, p35_6, p36_2, p36_7, p36_8.

## Choix d'ambiguïté

- Fait « observation_image » : la citation est admise comme simple repère de planche (titre) ; le jugement porte sur ce que montre l'image.
- État « existant » d'un niveau du Forum lu sur une coupe de projet : admis quand une autre page du document le nomme comme niveau existant, avec réserve écrite.
- Valeur calculée étiquetée « cote_sur_plan » : comptée en désaccord même quand la note l'avoue, parce que c'est le champ `evidence` qui décide du sort du fait.
- Taux calculé sur l'ensemble des faits contrôlés du lot, strates confondues.

## Limites

- 80 % des faits non chiffrés ne sont pas contrôlés : 48 dans clh_8e95, 88 dans clh_3e0e.
- `pytest` n'a pas été rejoué, ce n'était pas dans la mission de ce passage.
- Constat annexe : `tests/acceptance/test_v0.py` a été modifié par le commit a1b733f (cinq lignes, `p.type` remplacé par `p["type"]`). Aucune assertion retirée ni seuil changé.
