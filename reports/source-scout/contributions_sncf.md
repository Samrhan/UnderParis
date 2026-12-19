# Apports de l'utilisateur, groupe SNCF : ce que les jeux ouverts apportent au modèle

Éclaireur de sources, 2026-12-13. Lecture seule de `data/raw/apport_utilisateur/ressources.data.sncf.com__*.geojson`
(11 fichiers, tous inscrits au journal sous `apport_sncf_*`, licence ODbL) et des notices `data/raw/sncf_ods/*.information.html`.
Aucune requête réseau, aucun fichier modifié hors de `data/interim/contributions/sncf/`, `data/interim/source-scout/` et
ce rapport. Le modèle (`data/canonical/`, `z_rail.parquet`, `anchors.parquet`) a été lu, pas modifié.
Aucun texte des fichiers déposés ne s'adresse à l'agent.

Sorties : `data/interim/source-scout/contributions_sncf.jsonl` (11 lignes), `data/interim/contributions/sncf/` (extraits
Parquet, `LISEZMOI.md`, scripts dans `scripts/`).

## Couverture par jeu

| Jeu | Objets (total / emprise) | Ce qui sert | Verdict V0 |
|---|---|---|---|
| caracteristique-des-voies-et-declivite | 7889 / 298 | déclivité signée par tronçon et par PK, coordonnées des bornes | utile mais très lacunaire : 4 sections souterraines seulement |
| fichier-de-formes-des-voies-du-reseau-ferre-national | 9956 / 1227 | tracé voie par voie, PK de début et de fin | utile pour placer les PK ; ne remplace pas OSM en plan |
| formes-des-lignes-du-rfn | 1638 / 99 | statut des lignes, tracé décamétrique | marginal (statut de la Petite Ceinture, Eole ouest) |
| lignes-par-type | 3010 / 186 | type ligne / raccordement | sans intérêt pour la 3D |
| gares-de-voyageurs | 2792 / 122 | clé `id` des gares | table de jointure |
| liste-des-gares | 6469 / 220 | **PK de chaque gare sur chaque ligne** | indispensable au profil ; coordonnées peu fiables en souterrain |
| equipements-accessibilite-en-gare | 1717 / 46 (6 gares) | services déclarés | sans intérêt pour la 3D |
| etat-fonctionnement-elevatique-gare | 2580 / 790 (100 gares) | nombre d'ascenseurs et d'escaliers mécaniques, libellés des deux bouts | vérification du graphe piéton ; pas de positions |
| accessibilite_gares | 1 | lien vers un NeTEx non déposé | vide en l'état |
| particularite-dexploitation-des-voies | 2573 / 273 | voies banalisées, IPCS | sans intérêt |
| vitesse-maximale-nominale-sur-ligne | 2373 / 146 | vitesse nominale | sans intérêt |

## 1. Déclivités : champs, unités, sens, couverture

- **Champs** : `code_ligne`, `code_voie`, `type` (RAMPE, PENTE, ALIGNEMENT), `value`, `pkd`, `pkf`, et les coordonnées de
  début et de fin du tronçon en Lambert-93 (`x_d_l93`... `y_f_l93`). Unité : mm/m (notice).
- **Sens** : la notice dit « exprimée dans le sens des PK croissants », rampe positive, pente négative. Dans le fichier,
  `value` est presque toujours positive (3 exceptions sur la LGV Rhin-Rhône) et c'est `type` qui porte le sens. J'ai
  signé : RAMPE = monte quand le PK croît, PENTE = descend, ALIGNEMENT = 0 (toutes les valeurs ALIGNEMENT de l'emprise
  sont nulles ; ailleurs, sur la ligne 095000, certaines ne le sont pas : sens non élucidé).
- **Mise en garde** : sur le jeu national, 67 des 460 paires de voies parallèles décrites sur les mêmes PK ont des
  valeurs égales en module et de **signe opposé** : une des deux voies est alors notée dans son sens de circulation. Dans
  l'emprise, un seul cas : 830000 voies 1MS (RAMPE 29,8) et 2MS (PENTE 29,8) à la sortie souterraine de Gare de Lyon ;
  la 1MS est dans le sens des PK (la voie remonte vers Bercy). Toutes les voies utilisées plus bas sont des V1, dont le
  sens a été contrôlé (section « Contrôles »).
- **PK à lettres** : sur 983000 et 984000 le kilomètre s'écrit avec une lettre (`D+841`). D = 0, E = 1, ... H = 4 :
  vérifié par le fichier de formes (984000 V1 commence à `0+841`, finit à `4+566` = `H+566`, PK d'Austerlitz-Souterrain)
  et par les longueurs en plan (E+298 à E+389 : 91 m de PK, 90,9 m en plan).
- **Volume** : 7889 tronçons en France (18 sans coordonnées), 298 dans l'emprise, la plupart en surface (lignes de
  Saint-Lazare, Montparnasse, Grande Ceinture). La notice prévient : seules les « portions mesurées » sont présentes ; une
  absence n'est pas un palier.

Couverture des lignes souterraines demandées :

| Section | Ligne SNCF | Couvert ? |
|---|---|---|
| RER C Invalides - Musée d'Orsay | 983000 | 124 m seulement (D+717 à D+841, rampe 8,8-10 mm/m vers Orsay) |
| RER C Musée d'Orsay - Saint-Michel - Austerlitz | 984000 | **oui, voie V1 seule** : 82 % puis 88 % de l'intervalle ; lacunes E+022-E+298 (276 m) et H+041-H+241 (200 m) |
| RER C Invalides - Champ de Mars - Javel | 977000 | non (seulement Javel - Garigliano, PK 4+100-4+615, en grande partie au sol) |
| RER C branche de Pereire (VMI) | 962000 | Kennedy - Boulainvilliers - Henri-Martin (PK 3+498-4+371) ; **rien** de Henri-Martin à Saint-Ouen (Foch, Porte Maillot, Pereire, Porte de Clichy) |
| RER D et B Gare du Nord - Châtelet - Gare de Lyon | 981000 | **non** : deux tronçons de 17 m (35 mm/m) au sud de Gare du Nord et un palier à Gare de Lyon |
| RER D sortie de Gare de Lyon vers Bercy | 830000 | rampe de 29,8 mm/m sur 265 m (1MS) ; quais non couverts |
| RER E Haussmann - Magenta | 979000 | **non** (aucun enregistrement sur 979000) |
| RER E à Magenta | 001379 | 258 m (PK 0+229-0+487, pente 2 mm/m sur V1 et V2) |
| RER E tunnel ouest (Porte Maillot, La Défense, Nanterre) | 979000 | **non** ; absent aussi du fichier voie par voie |
| Ligne de Sceaux, RER A central, RER B sud, tunnels RATP | - | **non** (hors réseau ferré national) |
| Petite Ceinture | 955000, 980000, 971000 | **non** (aucune déclivité ; lignes fermées ou neutralisées) |

## 2. Profil en long déduit

**Méthode.** Pour chaque voie, les tronçons sont triés par PK et la différence d'altitude est la somme
déclivité x longueur de PK. Les gares sont placées par le champ `pk` de `liste-des-gares` (c'est un champ du jeu, pas
une interpolation). Pour les comparer au modèle, j'ai placé les PK sur la géométrie : bornes de tronçon par leurs
coordonnées publiées ; PK des gares par interpolation linéaire le long de la voie V1 du fichier de formes (mon
interpolation). Le rail du modèle au droit d'un point est la médiane des nœuds `z_rail` de la même ligne RER à moins
de 40 m (80 m à Austerlitz, où la voie du modèle est décalée de 40 à 60 m en plan).

**Incertitude.** Arrondi des valeurs au dixième (0,05 mm/m, loi uniforme) : moins de 1 cm par kilomètre. Écart possible
entre longueur PK et longueur réelle : 1 % de la différence. Rattachement d'une gare à son PK : 100 m (demi-quai) x la
déclivité locale. Lacunes : déclivité supposée égale à la moyenne des tronçons voisins, avec sigma = L x (max |voisins|
+ 2 mm/m) / racine(3) ; c'est une hypothèse, la table donne aussi `dz_mesure_seule_m` sans elle. Au-delà de 300 m de
lacune, le profil est coupé et rien n'est déduit. Ces sigmas ne couvrent ni une erreur de signe du producteur, ni les
raccordements verticaux arrondis par des tronçons moyens.

**Résultats où c'est exploitable** (différence B moins A, en m) :

| A -> B | Déduit SNCF | Mesuré seul | Couverture | Modèle (`z_rail`) | Points d'appui |
|---|---|---|---|---|---|
| Musée d'Orsay -> Saint-Michel (984000) | +0,15 ± 0,86 | +0,47 | 82 % | -0,58 | +1,98 ± 6,1 (27,75 -> 29,73) |
| Saint-Michel -> Austerlitz-Souterrain (984000) | **+5,28 ± 1,27** | +3,64 | 88 % | **-2,21** | **-2,65 ± 5,3** (29,73 -> 27,08) |
| Boulainvilliers -> Henri-Martin (962000) | +9,24 ± 1,65 | +6,82 | 82 % | +3,38 | +4,77 ± 3,5 (40,31 -> 45,08) |
| Kennedy -> Boulainvilliers (962000) | insuffisant (22 %) | +0,58 | 22 % | +6,22 | +4,23 ± 3,5 |

**Continuité dans les données, intervalle par intervalle** (profil découpé en tronçons continus : lacunes de 300 m au
plus pontées par hypothèse, au-delà coupure ; 91 tronçons continus dans l'emprise) :

- Orsay -> Saint-Michel : **un trou** de 276 m (PK 1+022 à 1+298), ponté par hypothèse ; le reste est continu.
- Saint-Michel -> Austerlitz-Souterrain : **deux trous** : 200 m (4+041 à 4+241, ponté) et les 47 derniers mètres
  (4+519 à 4+566, extrapolés jusqu'au PK de la gare). Continu de 2+491 à 4+041 et de 4+241 à 4+519.
- Boulainvilliers -> Henri-Martin : continu de 3+618 à 4+371, **trou** de 162 m avant Henri-Martin (4+371 à 4+533,
  extrapolé à partir du seul voisin).
- Kennedy -> Boulainvilliers : trou de 436 m (3+062 à 3+498) : non déduit.
- Toutes les autres paires de gares de l'emprise : trou de plus de 300 m ou aucune donnée ; rien n'est déduit (les valeurs
  « insuffisant » de la table reposent surtout sur l'hypothèse de lacune et ne doivent pas servir).
- Seuls les intervalles sans gare listés au point 2 de la recommandation sont entièrement continus dans les données.

- **Orsay - Saint-Michel** : le tunnel est presque à plat (moins de 1 m sur 1,5 km) ; compatible avec le modèle et avec
  les points d'appui, dont l'écart (2 m) reste dans leur incertitude.
- **Saint-Michel - Austerlitz : désaccord net.** Les déclivités montent vers Austerlitz : +0,6 m jusqu'au PK G+991, puis
  une rampe de 8,5 à 12,8 mm/m sur 280 m (H+241 à H+519) juste avant la gare souterraine. Au PK H+519 le rail serait
  3,6 m (mesuré seul) à 4,8 m (avec la lacune) plus haut qu'à Saint-Michel. Le modèle met au contraire les quais
  d'Austerlitz RER C à 25,2 m, 2,2 m plus bas que Saint-Michel, et le point d'appui (Wikipédia, 27,1 m) aussi 2,65 m plus
  bas. L'écart, environ 7 m, dépasse toutes les incertitudes. Le sens a été contrôlé sur des voies V1 de la même ligne
  (ci-dessous) ; je ne tranche pas : il faut un document (profil en long de la ligne d'Orsay, 1900).
- **Boulainvilliers - Henri-Martin** : même signe que les points d'appui et le modèle (Henri-Martin plus haut), amplitude
  plus forte (+6,8 m mesurés sur 753 m, dont une rampe de 14,9 mm/m sur 354 m). La lacune de 162 m avant Henri-Martin est
  comptée à 14,9 mm/m (seul voisin), ce qui gonfle sans doute le total ; le mesuré seul (+6,8) est le chiffre sûr.
- **Sections sans gare aux deux bouts**, comparées point par point au modèle (même référence au premier point) : Javel -
  Garigliano (977000 V1, PK 4+100-4+500) +3,76 m contre +3,47 m au modèle ; Gennevilliers (962000 V1, au sol) -1,64 contre
  -1,73 ; 983000 à l'ouest d'Orsay +1,12 m sur 124 m ; Magenta (001379) -0,52 m sur 258 m : les quais de Magenta seraient
  en pente de 2 mm/m, alors que le modèle les veut horizontaux (0,3 m sur la longueur du quai : négligeable).
- **Données insuffisantes** : Henri-Martin -> Foch -> Porte Maillot -> Pereire -> Porte de Clichy -> Saint-Ouen (0 %),
  Invalides -> Alma -> Champ de Mars -> Javel (0 %), Haussmann -> Magenta et tout Eole ouest (0 %), Gare du Nord ->
  Châtelet -> Gare de Lyon (3 %). 70 intervalles entre gares sont « non couverts », 25 « insuffisants ».

## 3. Géométrie des voies

- Le fichier voie par voie couvre les tunnels SNCF : 984000, 983000, 977000, 962000, 981000, 001379 et 979000 jusqu'au
  PK 2+223 (Haussmann). Il ne couvre **pas** le prolongement d'Eole à l'ouest (Porte Maillot, La Défense : PK hors du
  fichier, alors que `formes-des-lignes` va jusqu'au PK 13+356) ni les tunnels RATP. Les voies de service en gare sont
  exclues par construction.
- Part des nœuds souterrains RER du modèle à moins de 15 m d'une voie SNCF : RER C 80 %, RER D 64 %, RER B 46 %, RER E
  30 %, RER A 9 %.
- **Écart en plan** (voies principales V1/V2, sommets tous les 10 m, distance à la voie de la même ligne RER du modèle,
  nœuds souterrains) : médiane 4,4 m, p90 49 m, maximum 190 m sur 5163 sommets. Par ligne : 983000 médiane 1,9 m (max
  8 m) ; 984000 1,7 m (max 61 m) ; 962000 2,8 m (max 82 m) ; 001379 3,5 m ; 977000 7,1 m ; 979000 27,5 m ; 981000 39 m
  (max 190 m). Les grands écarts tiennent au pas des sommets SNCF en tunnel : 25 à 45 m sur 962000, 977000, 001379,
  mais 64-94 m sur 983000/984000, 92-108 m sur 979000 et 981000 Châtelet - Gare de Lyon, 340-400 m sur 981000 Gare du
  Nord - Châtelet (cordes droites dans les courbes). Une partie de l'écart sur 977000 et à Austerlitz vient aussi du
  modèle (étiquettes de ligne, voies absentes) ; non démêlé.
- Si l'on accepte toute voie RER du modèle à moins de 30 m (`ecarts_plan_voies.parquet`) : médiane 2,6 m sur les voies
  principales souterraines.
- **Voies par gare** (transversale de 120 m au PK de la gare, SNCF / modèle) : Orsay 4/4, Saint-Michel 2/2, Invalides
  4/4, Alma 2/2, Champ de Mars 3/3, Kennedy 2/2, Boulainvilliers 2/2, Henri-Martin 3/3, Foch 2/2, Neuilly-Porte Maillot
  2/2, Pereire 3/2, Porte de Clichy 2/2, Haussmann 4/4, Magenta 4/4, Javel 2/2, Garigliano 2/2 ; Austerlitz-Souterrain
  4/1, Gare du Nord souterraine 11/4, Gare de Lyon souterraine 11/4, Bibliothèque 10/6 (la transversale y coupe aussi les
  voies de surface ou d'autres lignes, et le modèle n'a pas toutes les voies de surface) ; Châtelet 2/7 (le modèle compte
  aussi les voies des RER A et B). Conclusion : le nombre de voies à quai concorde partout où la gare est isolée.

## 4. Gares et équipements

- Le jeu « élévatique » donne 790 équipements dans 100 gares de l'emprise (291 ascenseurs, 490 escaliers mécaniques,
  9 trottoirs roulants), **sans position** (retirée le 07/10/2026 selon la notice ; elle n'est plus que dans le NeTEx
  d'`accessibilite_gares`, non déposé). Châtelet-Les Halles n'y figure pas (gare RATP).
- Gares souterraines de l'emprise (ascenseurs / escaliers mécaniques) : Haussmann-Saint-Lazare 7/56, Magenta 5/42,
  Gare de Lyon 10/42, Gare du Nord 16/41, Neuilly-Porte Maillot (Eole) 6/25, Porte de Clichy 2/13, Invalides 4/10,
  Bibliothèque 3/9, Austerlitz 3/6, Musée d'Orsay 3/6, Saint-Michel 1/2, Henri-Martin 2/2, Kennedy 2/2,
  Boulainvilliers 2/2, Pereire 2/1, Foch 1/1, Neuilly-Porte Maillot (RER C) 1/1, Alma 2/0, Champ de Mars 3/0, Javel 2/0.
  Les gares de Gare de Lyon et Gare du Nord comptent aussi les équipements des grandes lignes.
- **Libellés** : niveaux chiffrés seulement à Gare du Nord (55 sur 62, par exemple « Hall 4 - Niv-3 - Voies 41 et 43 /
  Hall 4 - Niv-2 - Mezzanine banlieue ») et à Montparnasse (hors modèle). Ailleurs, des relations : Gare de Lyon
  « Voies 2 et 4 accès RER D / Plateforme d'échange RATP SNCF » ; Austerlitz « Voies 1 et 3 RER C / Accès Quais Gare
  souterraine » ; RER C « Quai A Voie 2 », « Voie 1 / hall » ; Eole surtout des codes internes et des zones (« Hall
  Caumartin Niveau Quai », « passerelle supérieure », « Pôle Saint Denis », « Mezzanine - Quai côté Nord - Est »).
- **Exploitable ?** Pour compter et vérifier les liaisons verticales d'un pôle déjà modélisé, et pour nommer leurs deux
  bouts (quai -> mezzanine -> hall), oui. Pour les placer, non : pas de coordonnées, pas de hauteur. Le modèle en compte
  d'autres totaux (par exemple Gare du Nord 2 ascenseurs / 20 escaliers mécaniques, Haussmann 9/50, Magenta 9/29), car il
  mélange métro et RER : la comparaison demande une jointure par pôle, non faite ici.

## 5. Recommandation

1. **Arbitrer d'abord Saint-Michel - Austerlitz** (trouvaille qui peut changer le modèle) : les déclivités SNCF placent
   l'entrée de la gare souterraine d'Austerlitz 3,6 à 4,8 m au-dessus de Saint-Michel ; le modèle et le point d'appui la
   placent 2,2 à 2,65 m au-dessous. Avant toute intégration, relire la source des points d'appui d'Orsay et Saint-Michel
   (`archiveorg_geniecivil3418unse`, Génie civil, ligne d'Orsay) pour Austerlitz, et revoir le point d'appui Wikipédia
   d'Austerlitz (objet mesuré non précisé).
2. **Entrer comme contraintes de différence d'altitude entre deux points de voie** (pas entre gares) les tronçons
   continus mesurés, étiquetés `interpolated`, preuve « déclivités SNCF Réseau intégrées le long des PK », sigma = max(0,3 m,
   sigma calculé) pour couvrir le placement des PK en plan (10 m x pente) et les raccordements : 962000 V1 PK 3+498 ->
   4+371 (+7,40 m) ; 984000 V1 PK 2+491 -> 4+041 (+0,63 m) et 4+241 -> 4+519 (+3,01 m) ; 984000 V1 0+841 -> 1+022 et
   1+298 -> 2+491 ; 983000 V1 0+717 -> 0+841 (+1,12 m) ; 977000 V1 4+100 -> 4+615 ; 001379 V1 0+229 -> 0+487 (-0,52 m).
   Ordre : 962000 et 983000 (accord avec le modèle), puis 984000 après l'arbitrage du point 1.
3. **Ensuite seulement**, les différences entre gares « exploitables » (Orsay -> Saint-Michel +0,15 ± 0,9 ;
   Boulainvilliers -> Henri-Martin, de préférence la valeur mesurée seule +6,8 ± 1,7 jusqu'au PK 4+371).
4. **Pentes maximales** : les plus fortes valeurs de l'emprise (35 mm/m sur 17 m à 981000, 29,8 sur 830000 1MS, 25,1 sur
   un raccordement d'Eole, au plus 14,9 sur le RER C) restent sous les plafonds de `gauges.yaml` (RER C 35, RER D 37,9) :
   rien à changer.
5. **Liaisons verticales** : utiliser `equipements_gares.parquet` comme liste de contrôle des pôles (Gare du Nord, Gare
   de Lyon, Haussmann, Magenta, Invalides). Pour les positions, il faudrait le NeTEx d'accessibilité (lien dans
   `accessibilite_gares`) : à proposer à la liste de téléchargements de l'utilisateur.
6. **Ne vaut pas la peine** : remplacer la géométrie OSM par le fichier de formes ; vitesses, particularités
   d'exploitation, lignes par type, équipements d'accessibilité.

## Contrôles faits

- **Sens des pentes** sur un cas connu : Boulainvilliers (40,31 m) et Henri-Martin (45,08 m) d'après les points d'appui ;
  le PK croît de Boulainvilliers (3+618) vers Henri-Martin (4+533) et les tronçons sont des RAMPES : même signe. Deux
  contrôles indépendants sur des voies V1 au sol, où le modèle suit le relief IGN : Gennevilliers -1,64 m contre -1,73 m ;
  Javel - Garigliano +3,76 m contre +3,47 m.
- **Deux tronçons à la main** : 962000 V1 de Boulainvilliers (3+618) à 4+371 : 137 x 4,8 + 262 x 3,4 + 354 x 14,9 =
  0,658 + 0,891 + 5,275 = 6,82 m (script : 7,40 - 0,58 = 6,82). 984000 V1 de Saint-Michel (F+489) à F+791 : 2 x 1,2 +
  300 x 2,9 = 0,87 m (script : 1,12 - 0,25 = 0,87). Et Orsay -> Saint-Michel : 0,086 - 0,300 - 0,211 + 0,898 = +0,47 m
  mesurés, plus 276 m de lacune à -1,15 mm/m = -0,32 m, total +0,15 m (script : +0,15).
- PK à lettres contrôlés sur le fichier de formes (voir 1).
- Aucun chemin absolu dans les fichiers écrits (vérifié par recherche).

Tous les extraits ont été régénérés après le découpage du profil en tronçons continus ; les chiffres ci-dessus sont ceux
des fichiers finaux (`profil_deduit.parquet` 429 lignes, `differences_entre_gares.parquet` 103 lignes).

## Ce que je n'ai pas vérifié

- Que la voie V1 de 984000 suive bien la convention « sens des PK » : je l'ai vérifiée sur d'autres V1 du RER C (962000,
  977000), pas sur 984000 elle-même, faute de point de référence indépendant.
- La position réelle des quais d'Austerlitz-Souterrain sur les PK (le PK H+566 est la fin de la ligne 984000 ; les quais
  semblent se prolonger sur les voies 3S/4S de 570000, sans déclivité publiée).
- Le contenu du NeTEx d'accessibilité (non déposé). La date de mise à jour de `gares-de-voyageurs`.
- La jointure des équipements avec les liaisons verticales du modèle (`poles.json`).
- Les écarts en plan au-delà de 30 m ne sont pas attribués (voie SNCF grossière, voie absente du modèle, ou étiquette de
  ligne du modèle) ; les gares où la transversale coupe plusieurs lignes ne sont pas comparables.
