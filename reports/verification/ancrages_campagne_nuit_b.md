# Vérification : lot `campagne_nuit`, candidats hors lignes 4 et 5 (partie b)

Vérificateur, contexte neuf. Lot : `data/interim/depth-hunter/campagne_nuit.jsonl`, 29 candidats dont la ligne n'est ni M4 ni M5 (27 au départ, plus cn_091 et cn_092 ajoutés en cours de route). Contrôle à 100 %, sans échantillon. Chaque valeur a été relue d'abord à la source : couche texte quand la citation y est, sinon image rendue (300 à 1600 dpi, recadrée) dans le dossier temporaire de session. Aucune image dans le dépôt, aucune écriture hors de `reports/`. Verdicts : `reports/verification/ancrages_campagne_nuit_b.json`.

## Résultat

- 29 candidats : 27 accords (dont 8 avec correction), 2 désaccords, 0 invérifiable.
- **Erreurs de lecture : 0 sur 29 (0 %).** Toutes les valeurs citées se retrouvent dans le document, à la page dite (sauf cn_071 : « page 80 » est la page imprimée, PDF p. 103 ; cn_090 : champ `file` nul).
- Désaccords : 2 sur 29 (6,9 %). Ce sont des erreurs de référence (le « sol » de la différence n'est pas le terrain), pas des erreurs de lecture : cn_071 (Saint-Jacques, plancher du pavillon) et cn_088 (Passy, terrain haut d'une station adossée sur viaduc).
- **Lot accepté** : sous le seuil de 10 % de la section 12, qu'on compte les erreurs de lecture seules (0 %) ou tous les désaccords (6,9 %).
- Corrections : sigma élargi pour cn_006 (2,0), cn_081 (2,0), cn_084 (1,5), cn_086 (1,5), cn_089 (2,5) ; profondeur recalculée sur la moyenne des sols écrits pour cn_082 (9,37 m) et cn_092 (8,17 m).

## Tableau

| Id | Station / ligne | Ce que j'ai lu | Verdict | Motif court |
|---|---|---|---|---|
| cn_001 | Auber RER A | « ces quais sont à 31,40 m sous le niveau de la rue » (texte p. 7) | accord | quai, rue ; la coupe en repère local ne sert pas |
| cn_003 | Étoile RER A | « le niveau du rail étant à 25 m sous le sol » (p. 24) | accord | rail, sol, sigma 2 |
| cn_004 | Mabillon M10 | « quais à 11,56 m sous le niveau du sol » ; 3,04 + 8,52 sous trottoir | accord | cohérent |
| cn_005 | Champs-Élysées-Clemenceau M13 | « quai de la ligne n° 13, à 12,80 environ sous le niveau du sol » ; quai niveau 20,05 | accord | 33,0 − 20,05 = 12,95 recoupe |
| cn_006 | Abbesses M12 | « quais étant situés à 29 m au-dessous du niveau du sol » ; ascenseurs 23,50 + salle à 6 m | accord, sigma 2 | voir désaccords forts |
| cn_007 | Porte de Vanves M13 | « Les quais de la station sont à 10,50 m au-dessous du niveau du sol » | accord | ancienne ligne 14 = 13 |
| cn_009 / cn_010 | Richelieu-Drouot M8 / M9 | « 10 m de profondeur moyenne au-dessous de la voie publique, les deux stations étant au même niveau » | accord | 3 + 7,21 recoupe |
| cn_020 | Serge Gainsbourg M11 | « 20,37 » terrain → trait mixte | accord | trait = rail, échelle cohérente |
| cn_021 | Romainville-Carnot M11 | « 26,71 » (flou ; 28,71 exclu par l'échelle) | accord | |
| cn_022 | Montreuil-Hôpital M11 | « 20,26 » | accord | |
| cn_023 | Rosny-Bois-Perrier M11 | « 11,8(0) » | accord | le modèle (5,5 m) est faux |
| cn_030 | Gare de Lyon RER A | texte radier 12,64 NGF, rue 33,60 NGF ; coupe 12.64, quais 14.90, hall 33.75 | accord | coupe en NGF |
| cn_032 | Gare de Lyon RER D | texte plancher SNCF 19,70 NGF ; coupe 19.70 au plancher de la gare SNCF, quais 21.10 | accord | identité plancher = dalle vérifiée |
| cn_031 | La Défense RER E | « Niveau L +25.460 », « +25.401 » ×2 ; « Eaux basses +26.2 NGF » sur la coupe | accord | Niveau L = quai (nez à 1,6525 m de l'axe) |
| cn_070 | Gare de Lyon M1 | « Rails 28.25 », chaussée « (34.80) » | accord | dessin ~5,9 m, dans le sigma |
| cn_071 | Saint-Jacques M6 | « Quai (52,31) », « (56,47) » en tête d'escalier (PDF p. 103) | **désaccord** | 56,47 = plancher du pavillon (56,45 au GC), terrain 54,96 |
| cn_080 | Musée d'Orsay RER C | « Rail 28.20 », quai d'Orsay (34.20), rue de Lille (32.00), trottoir (29.08) | accord | |
| cn_081 | Saint-Michel RER C | « Rails (28.17) », « (33.85) » sur le mur côté Seine | accord, sigma 2 | sol IGN 1,6 m plus haut |
| cn_082 | Boulainvilliers RER C | rails (41.11)/(41.17), murs (49.72) et (51.30) | accord, profondeur 9,37 | moyenne des deux murs |
| cn_083 | Nation RER A | place (49,38) ENV., RAIL (24,09), quais (25,19) ; texte 25 m | accord | différence seule |
| cn_084 | Nation M2 | caisson ligne 2 RAIL (43,58), place (49,38) | accord, sigma 1,5 | section des quais non dite |
| cn_085 | Opéra M3 | « Sol (36,22) », « Rail (29,73) » au niveau supérieur | accord | |
| cn_086 | Réaumur-Sébastopol M3 | Sol (35,63), rail (24,28) fig. 18, (24,08) fig. 17 | accord, sigma 1,5 | croisement à 110 m du nœud |
| cn_088 | Passy M6 | Rail (43,00), Quai (43,85), (48,30) haut d'escalier, (36,65) pied du viaduc | **désaccord** | station adossée sur viaduc, pas une profondeur |
| cn_089 | Saint-Jacques M6 | Rail (51,46), Quai (52,31), terrain (54,96), pavillon (56,45) | accord, sigma 2,5 | sol IGN du nœud dans la tranchée |
| cn_090 | Villejuif-Gustave Roussy M14 | « QUAIS LIGNE 14 –36,77 m », 0 m au sol ; texte « 36,7 m » | accord | `file` nul (PlaquetteGare_VLA.pdf) |
| cn_091 | Gabriel Péri M13 | Rail (20,58), sols (28,48), (28,78), (28,55) ; plan Asnières-Gennevilliers I | accord | sol = voirie ; sol IGN 29,08 |
| cn_092 | Mairie de Clichy M13 | quais (22,50), débouchés (30,30) à (31,00) ; plan Clichy-Centre | accord, profondeur 8,17 | moyenne des 5 débouchés |

## Désaccords forts, un par un

- **La Défense RER E (cn_031)** : la lecture est exacte et le repère NGF est écrit sur la même coupe. Rail ≈ 24,4 NGF, à 1 m du modèle. C'est l'ancrage existant `chasseur_rer_a05+a06` (Wikipédia, « 32 ou 36 m de profondeur » sans repère, appliqué au sol IGN 50,7) qui est faux de 8,7 m : ces profondeurs se comprennent depuis la dalle du parvis. **Je recommande de retirer ou de recalculer cet ancrage existant.**
- **Abbesses M12 (cn_006)** : 29 m (RATP 1971, cohérent dans le texte même : 23,50 m d'ascenseur + salle à 6 m) contre 36 m (Wikipédia, sans source). La source d'exploitant est la meilleure, mais l'écart n'est pas expliqué (le sol de référence n'est pas dit). Accord avec sigma 2 ; on garde les deux valeurs, médiane et sigma élargi (section 5).
- **Passy M6 (cn_088)** : le sol écrit (48,30) est bien la rue haute (terrain de la colline au débouché de l'escalier). Sous la partie sur viaduc, le terrain est à 36,65, 6,35 m sous le rail. Désaccord ; l'ancrage existant en cote (43,0) reste le bon.
- **Rosny-Bois-Perrier M11 (cn_023)** : lecture « 11,8 » sûre, même trait qu'aux trois autres stations, dont les valeurs recoupent les ancrages existants à moins de 0,6 m. C'est le modèle qui se trompe : 5,5 m sous le sol, une valeur par défaut.
- **Auber RER A (cn_001)** : la valeur est une profondeur écrite sous la rue ; la coupe en repère local du même bulletin ne sert pas. Rail 1,7 NGF contre 3,1 pour l'ancrage existant v4_ra_001 : compatible.
- **Gare de Lyon RER A et RER D (cn_030, cn_032)** : sur la coupe p. 18, la dalle de fond porte « 12.64 » (dessous à 10.64), le hall « 33.75 » (rue à 33,60 NGF dans le texte) et le plancher de la gare SNCF « 19.70 ». La coupe reprend donc le repère NGF du texte, et le « plancher 19,70 » est bien le plancher des voies SNCF (actuel RER D). Les deux candidats sont admis.
- **Nation RER A et M2 (cn_083, cn_084)** : seule la différence place − rail est utilisée, ce qui est conforme. Pour le RER, le texte de la même page (25 m) recoupe la différence (25,29 m).
- **Villejuif-Gustave Roussy M14 (cn_090)** : le « 0 m » est dessiné au sol, et le texte dit « 36,7 m de profondeur ». Le candidat concorde avec l'ancrage existant ; c'est le modèle qui a 9,8 m d'écart.
- **Prolongement de la ligne 11 (cn_020 à cn_023)** : le trait rouge mixte passe dans le quart inférieur du tunnel (entre ses deux traits doubles), là où se trouve le rail. Les longueurs des cotes sont proportionnelles à leurs valeurs (même échelle). L'interprétation n'est pas légendée : le sigma de 2,5 m convient.

## Erreurs systématiques relevées

1. **Le « sol » d'une différence de deux cotes n'est pas toujours le terrain** (cn_071 : plancher de pavillon ; cn_088 : terrain haut d'une station à flanc de coteau). La règle « différence » suppose que la cote du haut est la voirie au droit de la station. Il faut le vérifier sur la figure, surtout pour les stations en tranchée, sur viaduc ou à flanc de coteau.
2. **Quand plusieurs sols sont écrits, le candidat en prend un seul**, sans raison donnée (cn_082 : mur gauche ; cn_092 : débouché le plus bas). La moyenne des sols écrits est plus juste (corrigé).
3. **Sol IGN du nœud éloigné du sol écrit** (Saint-Jacques −2,3 m : le MNT tombe dans la tranchée ; Saint-Michel +1,6 m ; Réaumur L3 +1,5 m). Dans ces cas, une profondeur exacte mal rapportée déplace le rail. C'est un défaut du modèle (sol des stations en tranchée), à traiter hors de ce lot.
4. Défauts de forme sans effet : `page` donnée en page imprimée (cn_071), `file` nul (cn_090).

## Écartés : avis sans verdict

- **Porte Maillot M1, « 27.04 IGN 69 »** (rer_de_002 et eole_coupes_002) : le repère NGF est écrit. L'objet est le niveau de la voie, d'après la correction du Lecteur (trait entre les deux quais), pas le quai. Le seul point faible est l'attribution de l'ouvrage à double voûte à la ligne 1 : elle est déduite de sa position, non écrite (confiance 0,55). Avec le sol IGN de 39,4, le rail serait à 12,4 m de profondeur. L'écart est prudent, mais pas injustifié. À mon avis, le candidat pourrait revenir comme rail à 27,04 NGF avec un sigma de 2 m, si un Lecteur confirme l'attribution (fig. 4 de l'avis Ae, p. 8). Je n'ai pas pu relire l'image dans le temps imparti : j'ai rendu la mauvaise image de la page.
- **Le Kremlin-Bicêtre M7** (hm7_001, rail 55,53, repère non dit ; hm7_006 hauteur sous mezzanine ; hm7_007 tunnel de garage) : sans sol écrit sur la même figure, aucune différence n'est possible. Le motif d'écart (« repère non écrit », « point de ligne », « niveau intérieur ») est juste selon les règles. Avec le sol IGN de 65,6, une profondeur d'environ 10 m serait plausible, mais elle ne peut pas être établie. L'écart est à bon droit ; ce sont des faits à garder.
