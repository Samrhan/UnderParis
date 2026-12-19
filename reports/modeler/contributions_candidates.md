# Modélisateur, lot apports_candidats : appuis du rail tirés des apports de l'utilisateur (D-022)

Préparation seulement : ni `pipeline.inference.anchors` ni `pipeline.inference.altitudes` n'ont été lancés. Rien
n'entre dans le modèle avant les verdicts d'un Vérificateur.

## Ce qui a été fait

- `pipeline/inference/campaign_anchors.py` lit maintenant `data/interim/document-reader/contribution_*.jsonl`
  (249 faits : 130 Eole 2018, 65 gares et pôles, 54 divers). 7 candidats `ap_001` à `ap_007` ont été ajoutés à la table.
  Tous les autres faits examinables sont classés dans `DISCARDED`, avec leur motif. Il reste **0 fait non classé**.
- Les candidats `ap_` sont écrits **à part**, dans `data/interim/depth-hunter/campagne_apports.jsonl` (lot
  `campagne_apports`, même format que `campagne_nuit`). Deux raisons à ce choix : le test existant
  `test_unique_ids` exige que le lot de nuit ne contienne que des `cn_`, et les verdicts déjà rendus sur ce lot
  restent ainsi intacts. Sans verdict, `pipeline.inference.anchors` lit ce lot mais n'en retient aucune ligne.
- Le lot `campagne_nuit.jsonl` est **identique octet pour octet** avant et après (comparaison `diff` : aucune
  différence). Aucun `cn_` n'a été renuméroté et aucune valeur n'a changé.
- **Correction nécessaire pour y arriver.** Depuis l'intégration du lot de nuit, chaque `cn_` est lui-même un appui
  retenu. Rejouer le script le comparait donc à lui-même : 46 lignes sortaient du lot comme « confirmations »
  (même source, accord à 1 m). `compare` calcule désormais l'appui actuel **sans le candidat** (médiane des autres
  valeurs retenues). Dans `reports/campaign_anchors.md`, les colonnes de comparaison des `cn_` ont bougé, parce que
  le modèle a été recalculé depuis le dernier rapport. Les valeurs des candidats n'ont pas bougé.
- Deux autres changements dans le code :
  - un fait marqué `duplicate_batch` est refusé dans un candidat ;
  - le champ `sigma` d'Eole 2018 (règle « +10 % pour un état projeté ») n'est pas lu pour une cote, seul
    `sigma_reading` l'est.
- `eole_coupes_002` (voie de la ligne 1 à 27,04 IGN 69, Ae 2015) quitte les écartés (« doute ») pour devenir le
  candidat `ap_003` (voir plus bas).
- Tests : `tests/test_anchors_contributions.py`, 13 tests écrits avant le code. Aucun test existant n'a été modifié.

## Candidats

Le rail implicite suit la conversion de `pipeline.inference.anchors` : quai RER A/B − 1,10 ; quai RER E − 0,92 ;
quai métro − 0,85 ; « inconnu » traité comme un quai. Les écarts sont calculés sur le rail.

| Id | Station x ligne | Objet, règle | Valeur | Sigma | Rail implicite | Appui actuel | Écart | Modèle (écart) |
|---|---|---|---|---|---|---|---|---|
| ap_001 | porte_maillot x RER E | rail, altitude NGF écrite (fig. 52 p. 29, projet 2018) | 10,85 NGF | 1,0 | 10,85 | 8,9 (3 profondeurs rondes : 30, 30, 35 m) | **+2,0** | 9,5 (+1,4) |
| ap_002 | porte_maillot x M1 | quai, altitude NGF écrite (même coupe, existant) | 28,13 NGF | 0,5 | 27,3 | aucun | — | 27,1 (+0,2) |
| ap_003 | porte_maillot x M1 | rail, 27,04 IGN 69 (Ae 2015, fig. 4) | 27,04 NGF | 2,0 | 27,0 | aucun | — | 27,1 (−0,1) |
| ap_004 | la_defense_grande_arche x RER E | quai, 25,92 IGN 69 (fig. 94 p. 58, projet 2018) | 25,92 NGF | 1,5 | 25,0 | 24,5 (cn_031, IESF 2020) | **+0,5** | 23,4 (+1,6) |
| ap_005 | la_defense_grande_arche x RER A | quai, « +38.01 m NGF – niveau fini » (p. 48, existant) | 38,01 NGF | 0,5 | 36,9 | aucun | — | 34,5 (+2,5) |
| ap_006 | saint_lazare x M14 | rail, différence sol − rail (fig. 47 p. 25) | 31,84 − 12,66 = 19,18 m | 2,0 | 13,8 | aucun | — | 5,6 (**+8,2**) |
| ap_007 | saint_lazare x M13 | inconnu, différence (fig. 47 p. 25) | 31,84 − 21,04 = 10,80 m | 2,0 | 20,1 | aucun | — | 21,8 (−1,7) |

Recoupements notés, mais non comptés :
- ap_001 : quai 11,77 (0,92 au-dessus du rail, cohérent) ; « Quais à -29.23 environ du TN », qui donne un terrain
  vers 41,0 contre 39,8 IGN ;
- ap_004 : parvis 62,48 IGN 69 et « 36 m par rapport au niveau du parvis » (62,48 − 36 = 26,5, à 0,6 m du quai écrit) ;
- ap_006 : quai M14 à 13,62 env, soit 0,96 au-dessus du rail.

Sigma : plancher de la table, plus 0,5 pour un état projeté, et au moins le `sigma_reading`. Les motifs sont écrits
dans la table du script.

## Désaccords et avis

1. **Porte Maillot RER E (+2,0 m).** C'est la première cote de rail écrite. L'appui actuel vient de profondeurs
   rondes (30 m deux fois, 35 m). Attention : l'appui est une médiane. Si ap_001 entre tel quel, la médiane des
   quatre valeurs (8,88 ; 8,88 ; 3,88 ; 10,85) reste à 8,88 et la cote écrite ne change rien. **Avis :** comme pour
   cn_031 contre les profondeurs comptées depuis le parvis, faire passer la cote NGF écrite avant les profondeurs
   rondes de la même station. Concrètement, ces profondeurs deviendraient des recoupements, par une entrée de
   `pipeline/inference/anchors.py`, à décider avec le verdict. Le document date de 2018 et la gare a ouvert en 2024 :
   la cote est un projet, d'où le sigma de 1,0.
2. **Porte Maillot ligne 1.** La coupe de 2018 écrit « Quai Métro » dans la voûte de la station existante. Le quai
   est à 28,13, soit 1,09 m au-dessus de la voie à 27,04 de l'avis Ae 2015. L'attribution de l'ouvrage à double voûte
   à la ligne 1, laissée de côté la nuit (`ancrages_campagne_nuit_b.md`), est donc confirmée par un second document.
   Les deux rails implicites diffèrent de 0,24 m. Je propose les deux. ap_003 garde le sigma de 2 m proposé par le
   Vérificateur de la nuit ; si ap_002 est accepté, ap_003 peut n'être qu'un recoupement. Accord avec le modèle à
   0,2 m près.
3. **La Défense RER E : 25,92 (2018) contre 25,46 et 25,40 (2020).** Le document de 2020 est **le plus proche de
   l'ouvrage construit** : il est plus récent (pendant les travaux) et ses deux coupes de l'avant-gare Est
   concordent. Le tableau de 2018 est un schéma du gestionnaire du CNIT qui contient deux erreurs internes (niveau D,
   écart G-H). **Traitement proposé :** garder les deux, selon la règle du projet. Avec la médiane de deux valeurs,
   le rail passe de 24,51 à 24,76, et le sigma s'élargit à au moins 0,25. ap_004 a un sigma de 1,5 contre 1,0 pour
   cn_031. Si le Vérificateur préfère l'ouvrage construit seul, ap_004 devient un recoupement : l'effet est de 0,25 m.
4. **Parvis de La Défense (62,48 IGN 69) et `FALSE_REFERENCE`.** Le principe ne change pas : le sol du modèle est le
   relief IGN (50,7 au point de la station RER E), pas la dalle. Ces profondeurs comptent bien depuis le parvis : elles
   ne sont pas « fausses », elles ont une autre référence. Avec le parvis écrit, on peut les convertir
   (62,48 − profondeur) :
   - 36 m donne 26,5, cohérent avec le quai écrit ;
   - 32 m donne 30,5, soit 5 m au-dessus du quai écrit, ce qui reste incohérent.

   Elles ne doivent pas compter, puisque la cote du quai est écrite : ce sont au mieux des recoupements. Rien ne change
   dans le modèle. Seul le libellé « contredite de 8,7 m » mériterait d'être réécrit (non fait :
   `pipeline/inference/anchors.py` est hors de ma mission ici).
5. **La Défense RER A (+2,5 m sur le modèle).** C'est le premier appui de cette station x ligne. Le quai est écrit en
   NGF, l'ouvrage existe : la valeur est solide. Le modèle actuel est interpolé.
6. **Saint-Lazare ligne 14 (+8,2 m sur le modèle).** Le repère n'est pas écrit, d'où la différence sol − rail
   (19,2 m) et un sigma de 2 m. La lecture est floue (confiance du Lecteur 0,45). Plusieurs indices disent pourtant
   que le repère est le NGF :
   - le terrain de la figure (31,84) est égal au sol IGN (31,8) ;
   - les rails de l'entonnement (2,5 à 3,7) collent à l'appui d'HSL ;
   - un autre document écrit « ZTN +32.27 NGF » au même endroit.

   Le rail serait alors à 12,66, entre Madeleine (8,0) et Pont Cardinet (16,0). Le modèle actuel (5,6) paraît trop
   bas. À regarder en premier par le Vérificateur. Point faible : le terrain écrit est celui de la coupe de la
   chambre D, pas celui de la coupe de la ligne 14 (31,83 env d'après la note du Lecteur, non relevé en fait).
7. **Saint-Lazare ligne 13.** L'objet n'est pas dit (quai ou voie), et une autre coupe donne 20,47. J'ai mis un
   sigma de 2 m. Accord avec le modèle à 1,7 m.
8. **Haussmann - Saint-Lazare RER E : fait écarté** (« point de ligne »). Les chambres de l'entonnement ouest ne sont
   pas la gare : la voie descend de 3,72 à 2,48 vers l'est. Les compter comme profondeur de la gare remonterait
   l'appui à tort. Avec le sol IGN de la station (33,0), la chambre D donnerait un rail à 3,6 contre 1,1 : la
   différence vient de la pente et de la différence de sol. Comme recoupement, la chambre D (29,4 m sous le sol)
   reste au-dessus de l'appui actuel, ce qui est cohérent.
9. **Magenta « 27.47 » : écarté** (repère non écrit, aucun sol sur la figure). Si c'est du NGF, le rail serait à
   26,3-26,6, contre 26,0 ± 2,4 : recoupement seulement.
10. **Profondeurs rondes : écartées, sans en tirer de candidat.**
    - Bornes : « plus de 35 m sous le parvis », « plus de 30 mètres sous la voirie » (Auber).
    - Objet non net : « à 30 m au-dessous de la ville » (Magenta, HSL, déjà dans les appuis) ; « about 20 m below »
      (l'entonnement d'HSL, pas la gare).
    - « 36 m par rapport au parvis » : recoupement d'ap_004.

## Matière pour les intérieurs (niveaux écrits, pas des appuis du rail)

- **La Défense (fig. 94, IGN 69)** :
  - niveaux du CNIT : place Malraux 62,48 ; A 57,74 ; B 55,44 ; C 53,14 ; D 55,44 écrit (probablement 49,84) ;
    E 47,34 ; F 44,84 ;
  - niveaux de la gare : G dalle de transfert 44,04 ; H 39,54 ; I 36,24 ; J mezzanine 32,59 ; K 28,54 ; M 23,20 ;
    N 20,03 ;
  - mezzanine aussi à 32,34 (p. 48) et 32,74 (p. 50), niveau A aussi à 57,47 et 57,81 ;
  - correspondance ouest : 32,83, 32,97, 42,25, 42,52, 50,54 ;
  - divers : couloir sous les quais Transilien 50,70 ; quai non exploité du T2 55,70 ; ventilateurs 40,00.
- **Porte Maillot (fig. 52, NGF)** :
  - axe du tunnelier 13,01 ;
  - sols finis 14,96, 20,76, 24,957, coursives 29,803, 34,525 ;
  - dalle de couverture 39,00.
- **Magenta et gare de l'Est** :
  - N-2 de Magenta 43,83 NGF (apport_gares_poles bip_002, doublon apport_divers_050) ;
  - 50 rue d'Alsace 45,62 NGF ;
  - rez-de-quai du hall Alsace 45,75 NGF ;
  - niveau intermédiaire des gares d'Eole entre 10 et 15 m sous la surface.
- **Haussmann - Saint-Lazare** : terrain 32,27 NGF au-dessus de l'extrémité ouest.

## Choix d'ambiguïté

- Lot séparé `campagne_apports` plutôt qu'un ajout au lot de nuit : voir plus haut.
- Le terrain de la coupe de la chambre D sert aussi pour la coupe de la ligne 14. C'est la même figure, et les
  terrains écrits sur ses coupes vont de 31,83 à 31,92. Le sigma est porté à 2 m.
- Les doublons (`duplicate_batch`) sont classés « doublon » ; c'est le fait d'apport_gares_poles qui est classé à sa
  place.

## Ce que je n'ai pas vérifié

- Aucun document n'a été rouvert. Les valeurs sont celles des Lecteurs, notamment les cotes floues de la fig. 47 et
  de Magenta (citations non vérifiées dans la couche texte).
- Je n'ai pas vérifié si la coupe de Porte Maillot (2018) et le tableau de La Défense (2018) décrivent l'ouvrage
  construit.
- La position des coupes de la ligne 14 et de la ligne 13 par rapport aux quais de ces stations n'est pas vérifiée.
- Les hauteurs de quai utilisées par la conversion sont des gabarits (métro 0,85 ; à Porte Maillot, la ligne 1 donne
  1,09 entre quai et voie).
- `uv run pytest tests -q` (dernier passage) : 1 failed, 65 passed, 1 skipped. L'échec est
  `tests/test_contributed_accesses.py::test_acces_ajoute_sans_liaison_inventee`, fichier nouveau de l'autre agent, en cours
  d'écriture ; sans ce fichier : 62 passed. Mes 13 tests et les 6 du lot de nuit passent.
