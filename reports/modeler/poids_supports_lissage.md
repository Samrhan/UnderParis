# Poids des points d'appui face aux termes souples (D-024)

Lot : `poids_supports_lissage` (Modélisateur, 2026-12-13). Critère : `DECISIONS.md`, D-024, écrit avant les essais.
Tous les calculs sont faits avec `--output` dans un dossier d'essais hors dépôt, sur une copie des appuis
(`--anchors`) ; rien n'est écrit dans `data/interim/model/`, `data/canonical/` ni dans les rapports du pipeline.

Fichier d'appuis (SHA-256), relevé au début du lot :
- `data/interim/anchors.parquet` : `fc0a6d2b2c9a3184971dbcbda7ca2443dc57cbb33a731227a6e606c1b2146858`
- `data/interim/anchors_points.parquet` : `f08f07e332c7d86e25b67eaced6399d2bf37fde8355006d530a369410c7efcb2`

Copie utilisée par tous les essais : mêmes empreintes. Empreinte des appuis vue par `run` : `56c6931414aa3b5a`
(170 appuis : 162 station x ligne, 8 points de pleine voie).

## 1. Décomposition (calcul sans validation, réglage actuel)

Méthode. Ajustement complet (`solve_with_withdrawals`, 4 retraits, violation dure max 4e-8 m). Pour chaque appui, on
prend le groupe de nœuds tenu avec le nœud d'appui `k0` par `quai_horizontal` et on fait le bilan des forces sur ce
groupe : pour chaque famille de termes, F = −somme sur le groupe de A^T W (Az − b) ; pour les inégalités, −G^T y
(multiplicateurs d'OSQP). La somme est nulle à l'équilibre ; `quai_horizontal` est interne au groupe et donne 0. Unité :
m⁻¹ (une force de 1 = un écart de 1 sigma sur un appui de sigma 1 m). On relève aussi le gain de l'appui
g = v/σ² (v : variance a posteriori exacte au nœud d'appui, équations seules ; l'altitude au nœud vaut à peu près
g·appui + (1 − g)·prédiction des termes souples) et les inégalités actives (multiplicateur > 1e-3) à moins de 600 m de
réseau.

### 1.1 Cas demandés

| Appui | Appui ± σ | Modèle k0 | Écart/σ | F ancrage | F a_priori | F profondeur_lente | F courbure | F inégalités | Gain |
|---|---|---|---|---|---|---|---|---|---|
| La Défense RER E | 24,76 ± 1,00 | 28,07 | +3,30 | −3,28 | −0,01 | −0,43 | **+3,73** | 0 (aucune active à 600 m) | 0,93 |
| Porte de Saint-Cloud M9 | 28,05 ± 1,80 | 26,08 | −1,09 | +0,60 | −0,00 | +0,66 | **−1,87** | +0,61 (hors 600 m) | 0,64 |
| Sevran-Beaudottes RER B | 49,00 ± 1,00 | 50,28 | +1,28 | −1,28 | +0,02 | +0,40 | **+1,46** | −0,59 (`under_ground` à 131 et 295 m) | 0,55 |

- **La Défense RER E** : la courbure l'emporte seule. L'a priori est *sous* l'appui (z naïf 21,1 ± 8,4 au droit de la
  station), il ne tire pas vers le haut. La station est au pied de la rampe qui descend depuis la tête de tunnel côté
  Nanterre (rail au relief, 48 m, 700 m à l'ouest) : la descendre à 24,76 demande un coude plus serré au pied de la
  rampe, que la courbure (0,006 par nœud) refuse. Aucune inégalité active à 600 m.
- **Porte de Saint-Cloud M9** : la courbure tire vers le bas (−1,87) ; profondeur lente (+0,66) et une inégalité
  éloignée tirent dans le sens de l'appui. Écart 1,1 sigma seulement (appui faible, ± 1,8).
- **Sevran-Beaudottes RER B : cause.** Le tunnel (2,1 km entre deux sections au sol) porte `level=-1` sur toute sa
  longueur : a priori `floor_level_converted` à 5,1 m sous le MNT (z naïf 50,69, ± 2 m, corrélé sur 1 500 m), au plancher
  de la couverture minimale du RER (5,0 m). L'appui dit 6,8 m sous le MNT (49,00). Le creux local de 1,3 m à la station
  est refusé par la courbure (+1,46) et la profondeur lente (+0,40) ; les seules inégalités actives (`under_ground`, à
  131 et 295 m) tirent vers le bas, dans le sens de l'appui. Cause : **a priori `level=-1` trop peu profond pour une
  station plus profonde que le tunnel courant, transmis par la courbure** ; aucune contrainte dure en cause.

### 1.2 Appuis à plus de 2 sigma (21 sur 170 au nœud d'appui ; 18 sur les 162 station x ligne)

| Appui | Écart/σ | F ancrage | F prof. lente | F courbure | F inégalités sur le groupe | Inégalités actives ≤ 600 m (distance, multiplicateur) | Tenu par une contrainte dure ? |
|---|---|---|---|---|---|---|---|
| Arts et Métiers M11 | −6,19 | +12,38 | −0,47 | −11,88 | 0 | croisement (32 m, 12,1) | oui (empilement transmis par la courbure) |
| Barbara M4 | +4,29 | −1,72 | +1,47 | +1,23 | −1,05 | escaliers_borne (0 m, 1,05) | oui (borne) ; a priori de famille en cause |
| Bd de Sébastopol (point) M1 | +4,02 | −8,04 | +0,24 | +7,79 | 0 | croisement (243 m, 3,74) | oui (croisement) + appui voisin Châtelet |
| Javel M10 | −3,74 | +3,74 | −0,60 | −3,14 | 0 | sous_l_eau (179 m, 4,87) | oui |
| Gare d'Austerlitz M5 | −3,71 | +2,62 | +1,06 | −3,74 | 0 | aucune | **non : courbure** |
| La Défense RER E | +3,30 | −3,28 | −0,43 | +3,73 | 0 | aucune | **non : courbure** |
| Glacière M6 | −3,18 | +3,18 | −2,02 | −1,19 | 0 | aucune | **non : profondeur lente, courbure** |
| Gare de Lyon RER D | +3,11 | −3,09 | +1,38 | +1,67 | 0 | croisements (307-419 m, ≤ 0,28) | **non** (multiplicateurs faibles) |
| Arts et Métiers M3 | +2,67 | −2,67 | −0,89 | −4,18 | +7,78 | croisement (12 m, 12,8) | oui |
| Pasteur M6 | +2,65 | −2,65 | +2,88 | −0,18 | 0 | croisement (18 m, 0,30) | **non : profondeur lente** |
| Saint-Lazare M14 | −2,55 | +1,06 | −0,34 | −0,71 | 0 | croisement (117 m, 0,95) | oui (RER A, D-023) |
| Quai de la Rapée M5 | −2,48 | +4,96 | −0,90 | −3,05 | 0 | sous_le_sol (299 m, 0,99) | **non pour l'essentiel : courbure** (F a_priori −1,01) |
| Concorde (point) M12 | −2,39 | +1,95 | −0,14 | −1,81 | 0 | sous_l_eau (350 m, 1,5) | oui |
| Montparnasse M6 | −2,35 | +2,35 | −0,73 | −1,62 | 0 | croisement (418 m, 1,75) | en partie |
| Canal Saint-Martin (point) M3 | +2,34 | −3,31 | +0,14 | +3,16 | 0 | 5 croisements (396-471 m) | oui |
| Saint-Marcel M5 | +2,23 | −2,23 | +1,66 | +0,57 | 0 | aucune | **non : profondeur lente** |
| Porte d'Orléans M4 | −2,21 | +1,56 | +0,03 | −1,57 | 0 | aucune | **non : courbure** |
| Villejuif - G. Roussy M14 | +2,20 | −0,49 | −0,40 | +0,86 | 0 | aucune | **non : courbure** (appui faible ± 4,45) |
| Place d'Italie M6 | +2,19 | −2,19 | +1,85 | +0,35 | 0 | aérien au-dessus du sol (406 m, 0,13) | **non : profondeur lente** |
| Blanche M2 | −2,12 | +2,12 | −0,61 | −1,51 | 0 | croisement (506 m, 2,28) | en partie |
| Sèvres - Lecourbe M6 | −2,00 | +2,00 | −1,04 | −0,96 | 0 | croisement (359 m, 0,11) | **non : profondeur lente et courbure** |

Bilan sur les 11 appuis qu'aucune contrainte dure ne tient (en gras) : la courbure domine dans 6 (Austerlitz, La
Défense RER E, Gare de Lyon RER D à égalité, Quai de la Rapée, Porte d'Orléans, Villejuif), la profondeur lente dans 5
(Glacière, Pasteur, Saint-Marcel, Place d'Italie, Sèvres - Lecourbe). **Le terme `a_priori` posé sur les nœuds de la
station ne l'emporte nulle part** : sa force sur le groupe est sous 0,1 sauf à Quai de la Rapée (−1,0, voie au sol
voisine). L'a priori agit à distance, transmis par la profondeur lente et la courbure.

### 1.3 Pose de l'appui : un nœud face à combien d'a priori ?

- Un appui pèse 1/σ² sur un seul nœud, mais `quai_horizontal` (± 3 mm) solidarise tout le groupe : l'appui agit sur
  la station entière. Médiane : 10 nœuds par groupe (1 à 109).
- La précision a priori du groupe, somme des 1/s_noeud², vaut **0,8 % de celle de l'appui en médiane** (10e centile
  0,1 %, 90e centile 9 %) ; écart-type équivalent médian de l'a priori du groupe : 16 m. Seule exception : Saint-Jacques
  M6 (voie au sol, a priori « observation directe » du MNT), 2,3 fois l'appui.
- **Elle dépend de la longueur dessinée, pas du nombre de nœuds** : s_noeud = s_naif · √(2 L_CORR / w), w = demi-longueur
  des segments incidents ; donc somme des 1/s_noeud² = longueur / (2 L_CORR s_naif²). Vérifié : le rapport vaut 1,000
  pour la médiane et les quartiles des 162 stations (écarts seulement sur les voies au sol). La profondeur lente
  (σ ∝ √longueur) est aussi indépendante de la discrétisation. Pas de défaut de discrétisation sur ces deux termes.
- **La courbure n'est pas indépendante de la discrétisation** (σ fixe par nœud, quelle que soit la longueur des
  segments) ; mais les segments sont homogènes (médiane 17,2 m ; 5e et 95e centiles 8,5 et 19,8 m) : effet faible,
  pas retenu comme candidat.
- **Défaut de pose trouvé : les termes souples sont comptés une fois par voie dessinée.** OSM dessine les deux voies
  d'un tunnel à double voie comme deux ways ; l'a priori, la profondeur lente et la courbure sont posés sur chacun,
  alors que les deux voies partagent un ouvrage et donc un profil, et que l'appui, lui, est posé une fois pour le
  groupe. Mesure (`multiplicity_tracks` : voie parallèle d'un autre way de la même ligne, entre 1,5 et 6 m) : 32,6 %
  de la longueur à 1 voie, 63,0 % à 2, 4,2 % à 3, 0,2 % à 4. Sur 63 % du réseau, le profil est donc tenu par des
  termes souples comptés deux fois face à un appui compté une fois.
- Gain de l'appui (g = v/σ²) : médiane 0,53 (10e centile 0,26, 90e 0,93). L'appui n'emporte en médiane qu'un peu plus
  de la moitié de la valeur au nœud.

## 2. Candidats (décrits avant leur validation croisée complète)

Choisis à l'aide de calculs sans validation (D-024, point 1 : ils servent à choisir, pas à juger). L'incertitude
écrite des appuis n'est touchée par aucun. Valeur par défaut de chaque réglage = comportement actuel : vérifié au bit
près (`z_rail.parquet` d'un calcul sans validation avant et après le changement de code : SHA-256 identiques,
`5ba4273e…f600a`, `cross_validation.json` identique).

| Nom | Option | Ce qui change |
|---|---|---|
| C1 `apriori_1_5` | `--apriori 1.5` | écarts-types de `a_priori` et `profondeur_lente` × 1,5 ; courbure inchangée |
| C2 `apriori_2` | `--apriori 2` | mêmes termes × 2 ; courbure inchangée |
| C3 `souples_1_5` | `--apriori 1.5 --curvature 0.009` | tous les termes souples déduits × 1,5 (a priori, profondeur lente, courbure 0,006 → 0,009) |
| C4 `multiplicity` | `--multiplicity` | correction du défaut de pose : écarts-types de `a_priori`, `profondeur_lente` et `curvature` × √m, m = nombre de voies dessinées côte à côte pour la même ligne (1 à 4) |

Pré-calcul sans validation (au nœud d'appui, 170 appuis ; ne juge rien) :

| Réglage | > 2 m | > 2 σ | Médiane de l'écart absolu (m) |
|---|---|---|---|
| actuel | 45 | 21 | 1,09 |
| C1 | 32 | 13 | 0,88 |
| C2 | 28 | 11 | 0,79 |
| C3 | 24 | 10 | 0,72 |
| C4 | 30 | 13 | 0,88 |

## 3. Résultats de la validation croisée

Cinq validations croisées complètes (station entière retirée, 170 points), lancées en parallèle, chacune dans son
dossier d'essais hors dépôt, sur la même copie des appuis. Le réglage actuel a été rejoué avec le code modifié : il
redonne au chiffre près la référence de D-024 (médiane 2,0907, moyenne 2,9040, biais +0,0410, facteur sigma 1,6643).
Contrôles rejoués sur chaque sortie : `pipeline.checks.crossings` et `pipeline.checks.ground_and_water` (dossier du modèle
redirigé vers la sortie de l'essai), et pente maximale par segment recalculée sur `z_rail.parquet`. « > 2 σ » et
« > 2 m » sont mesurés au nœud d'appui sur le calcul final de chaque essai (toutes stations présentes).

| | Actuel | C1 `--apriori 1.5` | C2 `--apriori 2` | C3 `--apriori 1.5 --curvature 0.009` | C4 `--multiplicity` |
|---|---|---|---|---|---|
| Erreur médiane ajustée (m) | 2,091 | 2,312 | 2,436 | 2,184 | **2,063** |
| Erreur moyenne ajustée (m) | 2,904 | 3,086 | 3,267 | 2,870 | **2,900** |
| Biais (m) | +0,041 | −0,340 | −0,636 | +0,025 | **+0,016** |
| Facteur sigma | 1,664 | 1,470 | 1,378 | 1,285 | **1,428** |
| Croisements retirés | 4 (222, 410, 412, 413) | 4 (mêmes) | 4 (mêmes) | 4 (mêmes) | 4 (mêmes) |
| Violation dure max (m) | 4e-8 | 3e-7 | 1e-7 | 8e-8 | 6e-8 |
| Contrôles rejoués violés | 0 | 0 | 0 | 0 | 0 |
| Appuis > 2 m (170 / 162 stations) | 45 / 43 | 32 / 31 | 28 / 27 | 24 / 24 | 30 / 29 |
| Appuis > 2 σ (170 / 162 stations) | 21 / 18 | 13 / 11 | 11 / 9 | 10 / 9 | 13 / 11 |
| Des 21 écarts, retirés / nouveaux | — | — | — | 11 / 0 | 8 / 0 |
| La Défense RER E (appui 24,76) | 28,07 | 27,54 | 27,08 | 27,08 | 27,61 |
| La Défense RER A (36,91) | 36,72 | 36,61 | 36,58 | 36,82 | 36,81 |
| Porte de Saint-Cloud M9 (28,05) | 26,08 | 26,48 | 26,69 | 26,83 | 26,57 |
| Sevran-Beaudottes RER B (49,00) | 50,28 | 50,22 | 50,09 | 50,06 | 50,13 |
| Saint-Lazare M14 (13,82) | 7,66 | 8,12 | 8,30 | 8,81 | 8,70 |
| Saint-Denis Pleyel M14 (8,65) | 9,15 | 8,93 | 8,85 | 8,89 | 8,92 |
| Porte Maillot RER E (10,85) | 10,84 | 10,86 | 10,86 | 10,85 | 10,85 |
| Saint-Maur - Créteil RER A (43,30) | 42,52 | 42,84 | 43,00 | 42,83 | 42,79 |

Altitudes : valeur au nœud d'appui du calcul final, en m NGF.

Écarts restant à plus de 2 σ avec C4 (13) : Arts et Métiers M11 (−5,26) et M3 (+2,67), Barbara M4 (+4,15), Javel M10
(−3,71), La Défense RER E (+2,84), Gare d'Austerlitz M5 (−2,78), Gare de Lyon RER D (+2,70), Bd de Sébastopol (point,
+2,44), Concorde (point, −2,46), Quai de la Rapée M5 (−2,36), Glacière M6 (−2,24), Saint-Lazare M14 (−2,12), Pasteur
M6 (+2,04). Retirés : Blanche, Canal Saint-Martin (point), Montparnasse M6, Place d'Italie, Porte d'Orléans,
Saint-Marcel, Sèvres - Lecourbe, Villejuif - Gustave Roussy.

## 4. Verdict selon D-024

Point 2 (recevabilité, par rapport à médiane 2,091, moyenne 2,904, biais +0,04, facteur 1,66, 4 retraits) :
- **C1 non recevable** : médiane +0,221 m (> 0,05), moyenne +0,182 m, biais −0,34 m (> 0,30 en valeur absolue).
- **C2 non recevable** : médiane +0,345 m, moyenne +0,363 m, biais −0,64 m.
- **C3 non recevable** : médiane +0,093 m (> 0,05). Les autres conditions sont tenues (moyenne −0,034, biais +0,025,
  facteur 1,29, 0 contrôle violé, mêmes 4 retraits).
- **C4 recevable** : médiane −0,027 m, moyenne −0,004 m, biais +0,016 m, facteur sigma 1,43 (≤ 1,72), 0 contrôle
  rejoué violé, violation dure max 6e-8 m, mêmes 4 croisements retirés.

Point 3 : un seul recevable, C4, 13 appuis à plus de 2 σ au lieu de 21.
Point 4 : C4 retire 8 des 21 écarts (≥ 3), sans en créer.
Point 5 : sans objet.

**Retenu : C4, option `--multiplicity`** (`run(multiplicity=True)`). La valeur par défaut du code n'est pas
changée ; c'est à l'agent principal de l'appliquer et de rejouer la chaîne.

Remarques, sans effet sur le verdict :
- Élargir l'a priori seul (C1, C2) dégrade la prédiction et tire le biais vers le bas : le modèle prédit les stations
  retirées trop profond. Le gain sur les écarts au nœud d'appui (13 et 11) ne se retrouve pas en validation croisée.
- C4 a le même effet qu'un facteur √2 sur tous les termes souples là où la voie est dessinée deux fois, et aucun
  effet là où elle l'est une fois ; C3 (× 1,5 partout) va plus loin sur les écarts mais perd 0,09 m de médiane.
- La Défense RER E reste à +2,84 σ avec C4 (27,61) : la courbure au pied de la rampe y domine toujours. Saint-Lazare
  M14 monte de 7,66 à 8,70 (question D-023 point 5, toujours ouverte).
- Avec C4 le facteur sigma passe de 1,66 à 1,43 : les incertitudes publiées des nœuds sans appui seront plus
  étroites qu'aujourd'hui (sigma médian souterrain du calcul final : 2,98 m actuel, 3,12 m avec C4, l'incertitude
  a posteriori brute étant plus large).

## 5. Code et tests

- `pipeline/inference/altitudes.py` : `multiplicite_voies(nd, seg)` (nombre de voies dessinées côte à côte pour une
  même ligne, 1 à 4) ; paramètres `f_apriori=None` et `multiplicity=False` dans `system`, `solve_with_withdrawals`
  et `run` ; options `--apriori F` et `--multiplicity` (ajoutées au dictionnaire d'options seulement si elles
  sont passées : `options([])` inchangé) ; `cross_validation.json` note `f_apriori` et `multiplicity` seulement
  s'ils sont actifs, et un calcul sans validation ne reprend une validation précédente que si ces réglages sont les
  mêmes. La multiplicité est calculée une fois par réseau (mémoire `_MEMO`).
- Défaut inchangé au bit près : `z_rail.parquet` et `cross_validation.json` d'un calcul sans validation identiques
  avant et après le changement de code (SHA-256 `5ba4273e…f600a`) ; la validation croisée complète du réglage
  actuel redonne la référence au chiffre près.
- Tests : `tests/test_altitudes_weights.py`, 10 tests, écrits avant le code et lancés en échec (facteur a priori : 4 sur
  5 en échec, le cinquième vérifie seulement l'absence de nouvelle clé par défaut et passait déjà ; multiplicité :
  5 sur 5 en échec). Aucun test existant modifié. Suite complète : 109 tests passent.

## 6. Ce qui n'est pas vérifié

- Les contrôles de réalisme qui lisent `data/canonical/` (quais horizontaux, pentes et relief des objets exportés,
  profondeurs, étiquettes) n'ont pas été rejoués : la chaîne d'export n'a pas été relancée. Seuls les contrôles qui
  lisent le modèle (croisements, sol et eau) et la pente maximale l'ont été.
- La détection des voies parallèles n'a été relue que sur un échantillon de segments (6 cas à 3 voies, cohérents :
  deux voies voisines à 1,7-5,6 m) ; aucune revue par le Cartographe. Les seuils (1,5 à 6 m, |cos| > 0,9) sont des
  choix du Modélisateur. Les ouvrages à double voie en deux tubes séparés de moins de 6 m seraient comptés à tort
  comme un seul profil ; aucun cas cherché.
- La discrétisation de la courbure (σ fixe par nœud) n'a pas été corrigée ni testée en validation croisée.
- Sevran-Beaudottes : la cause (a priori `level=-1` à 5,1 m sous le MNT) est établie par le bilan des forces et le
  profil ; aucun document n'a été lu sur la profondeur du tunnel courant.
- Aucun profil en dents de scie n'a été recherché sur des captures de coupe.
