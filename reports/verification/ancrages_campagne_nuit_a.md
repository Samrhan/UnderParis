# Vérification : campagne de nuit, candidats M4 et M5 (`ancrages_campagne_nuit_a`)

Lot : les 24 candidats de `data/interim/depth-hunter/campagne_nuit.jsonl` dont la ligne est M4 (18) ou M5 (6).
Verdicts : `reports/verification/ancrages_campagne_nuit_a.json`. Contrôle à 100 % : tous les candidats ont été relus, pas d'échantillon.

## Méthode

- Sources relues dans `data/raw/` (aucun accès réseau) : Le Génie civil t. XLVIII (1906), pl. XXVI (vues n509 et n510, ligne 4)
  et pl. XXVII (vues n513 et n514, ligne 5), p. 415 (vue n494, fig. 8 et 10) ; t. XLII (1903), p. 382 (vue 462, fig. 16 à 18) ;
  Wikipédia FR « Bobigny - Pablo Picasso » (HTML en cache).
- Pour chaque station : rendu de la colonne (disque de station, trait d'axe, profil) et des lignes « Ordonnées du terrain /
  du rail » tournées et agrandies 3 à 8 fois (rendus dans le dossier temporaire de la session, aucune image dans le dépôt).
  J'ai lu le rail et le terrain écrits, situé chaque cote par rapport au trait d'axe de la station, vérifié que le rail est en palier
  sur la station (cotes écrites aux deux bouts, ligne des déclivités) et que la ligne rouge basse est bien le rail.
- Distances à l'axe : échelle des longueurs de la planche (1/12 500, étalonnée sur une distance entre stations écrite) ;
  ce sont des ordres de grandeur, jamais utilisés comme cotes (D-015).
- Interpolation du terrain à l'axe : donnée seulement pour juger le sigma, pas proposée comme correction (ce serait une
  déduction du dessin, pas une cote écrite).
- Confrontation au modèle : colonnes « Modèle (écart) » et « Sol IGN » de `reports/campaign_anchors.md`.

**Limite de méthode, à signaler.** La consigne demandait de lire les cotes avant de voir la valeur du candidat. Ma première
commande, qui listait les candidats, a affiché les valeurs (calcul) avant tout rendu. Les lectures n'ont donc pas été faites à
l'aveugle. Pour compenser, chaque cote a été relue sur l'image avec son voisinage (cotes avant et après, ligne des déclivités).
C'est ce contrôle qui a trouvé l'erreur d'Oberkampf : la lecture n'a pas simplement confirmé les valeurs du candidat.

## Tableau

| Id | Station (planche) | Rail lu | Sol lu (position) | Prof. candidat | Verdict | Motif court |
|---|---|---|---|---|---|---|
| cn_040 | Porte de Clignancourt (n509) | 40.32 (palier) | 50.90 (à l'axe) | 10.58 | accord | cotes et axe justes ; écart modèle −3.9 m expliqué (palier sous la Ceinture) |
| cn_041 | Château Rouge (n509) | 58.19 (palier) | 66.09 (~25 m) ; 64.71 de l'autre côté | 7.90 | accord | point haut de la ligne sur la planche ; sol écrit = IGN ; écart modèle +6 m dû au modèle lissé |
| cn_042 | Barbès-Rochechouart (n509) | 52.49 | 60.56 (axe) | 8.07 | accord | juste |
| cn_043 | Gare du Nord M4 (n510) | 45.00 | 52.98 (~20 m) | 7.98 | accord | juste |
| cn_044 | Gare de l'Est M4 (n510) | 31.00 | 44.20 / 44.32 (axe) | 13.20 | accord | juste |
| cn_045 | Château d'Eau (n510) | 28.93 | 37.11 (début de station), 35.45 après | 8.18 | accord | terrain en pente, ~7.5 m à l'axe : couvert par sigma 1.5 |
| cn_046 | Réaumur-Sébastopol (n510) | 28.78 | 35.37 (~60 m, terrain plat) | 6.59 | accord | juste |
| cn_047 | Étienne Marcel (n510) | 27.32 | 34.75 (~30 m) | 7.43 | accord | juste |
| cn_048 | Châtelet M4 (n509) | 22.68 → 22.58 | 36.26 (~33 m) | 13.58 | accord | juste (pente de 0.1 m sur le palier) |
| cn_051 | Odéon M4 (n509) | 23.28 | 35.76 (~32 m) | 12.48 | accord | juste |
| cn_052 | Saint-Sulpice (n509) | 28.32 (K.7.1 à K.7.5) | 36.51 (~39 m) | 8.19 | accord | juste, ~8.5 à l'axe |
| cn_053 | Saint-Placide, « R. de Vaugirard » (n509) | 32.22 | 40.84 (~37 m) | 8.62 | accord | juste, ~8.2 à l'axe |
| cn_054 | Vavin (n510) | 43.08 | 53.19 (~40 m) | 10.11 | accord | juste, ~9.7 à l'axe |
| cn_055 | Raspail M4 (n510) | 47.54 | 55.04 (~31 m) | 7.50 | accord | juste |
| cn_056 | Denfert-Rochereau M4 (n510) | 55.60 | 62.89 (~15 m) | 7.29 | accord | juste |
| cn_057 | Alésia (n510) | 56.47 | 66.11 (~42 m) | 9.64 | accord | juste, ~9.3 à l'axe |
| cn_058 | Porte d'Orléans (n510) | 62.44 (après 62.59) | 66.97 (~33 m) | 4.53 | accord | station sous tablier, très peu profonde ; écart modèle +6 m dû au modèle |
| cn_060 | Oberkampf (n514) | **25.68** (candidat 26.68) | **36.37** (candidat 36.32) | 9.64 → **10.69** | accord + correction | erreur de lecture du rail, corrigée par la ligne des déclivités |
| cn_061 | Bréguet-Sabin, « Rue St Sabin » (n514) | 29.48 | 35.90 (axe) | 6.42 | accord | juste ; station sous tablier |
| cn_062 | Quai de la Rapée, « Place Mazas » (n513) | 35.61 | 36.05 (axe, bord du bassin) | 0.44 | accord + sigma 1.5 | cotes justes, terrain variable de 1.5 m sur la station |
| cn_063 | Gare d'Austerlitz M5, « Gare d'Orléans » (n513) | 41.35 (fig. 2 : Rail 41.39) | 33.49 (~28 m) | −7.86 | accord | viaduc confirmé ; c'est le modèle qui se trompe (+7.8 m) |
| cn_064 | Gare du Nord M5 (n494, fig. 10) | 39.17 | 52.94 | 13.77 | **desaccord** | coupe prise sur la boucle de 1906 sous la station M4, pas sur les quais actuels de la ligne 5 (station déplacée en 1942) |
| cn_087 | Réaumur-Sébastopol (1903, vue 462) | 28.78 | 35.63 | 6.85 | accord | juste, mais même rail de projet que cn_046 : pas indépendant |
| cn_011 | Bobigny-Pablo Picasso (Wikipédia) | — | — | 8 (texte) | accord | citation exacte, objet inconnu, sigma 2 adapté |

## Points à regarder en premier (écarts au modèle de plus de 3 m)

- **Gare d'Austerlitz (cn_063, +7.8 m)** : la ligne 5 traverse la halle en viaduc. La planche donne un rail vers 41.35 à 41.39
  et un quai à 42.24 (fig. 2 de la pl. XXVII), pour un sol à 33.5 à 34.4. Le candidat est juste. C'est le modèle qui met le rail
  au niveau du sol (34.1).
- **Château Rouge (cn_041, +6.0 m)** et **Porte d'Orléans (cn_058, +6.0 m)** : les deux cotes sont nettes et le sol écrit vaut le sol
  IGN à 0.1 m près. Château Rouge est au point haut du profil (rail 58.19, contre 52.49 à Barbès, à 345 m). Porte d'Orléans est une
  station couverte d'un tablier au ras de la chaussée. Dans les deux cas, le modèle sans ancrage lisse entre ses voisines. Aucun
  signe d'une station déplacée ou reconstruite.
- **Gare du Nord M5 (cn_064, +4.6 m contre l'ancrage existant)** : la coupe n'est pas prise dans une station de la ligne 5 actuelle (voir le tableau).
- **Porte de Clignancourt (−3.9 m)**, **Bréguet-Sabin (+3.8 m)**, **Oberkampf (+3.6 m, +2.6 m après correction)**, **Bobigny (−3.8 m)** :
  les lectures tiennent. Ce sont des écarts à un modèle qui n'avait pas d'ancrage sur ces stations.

## Taux de désaccord et verdict du lot

- Verdicts « desaccord » : 1 sur 24 (cn_064), soit **4.2 %**.
- Erreurs de lecture d'une cote : 1 sur 24 (cn_060, rail lu 26.68 au lieu de 25.68 : 1.05 m sur la profondeur ; le terrain 36.32
  au lieu de 36.37 est négligeable), soit **4.2 %**.
- Éléments fautifs de toute nature (lecture, rattachement, sigma) : 3 sur 24 (cn_060, cn_064, cn_062), soit 12.5 %. Choix
  consigné : la section 12 compte les désaccords. Un sigma élargi alors que les cotes sont justes (cn_062) n'est pas un désaccord.
  En comptant lecture et rattachement, on a 2 sur 24, soit 8.3 %.
- **Lot accepté** (moins de 10 % de désaccord, et moins de 10 % d'erreurs de lecture). Fait à retirer : cn_064. Correction à
  appliquer : cn_060 (profondeur 10.69 m). Sigma à élargir : cn_062 (1.5 m).

## Erreurs systématiques relevées

1. **Chiffres rouges petits sur la pl. XXVII (ligne 5)** : dans la grille de la planche, les cotes du rail sont écrites en
   rouge, serrées sous les cotes du terrain, et le 5 et le 6 s'y confondent (cas d'Oberkampf). Le candidat le disait (« 26 ou
   25 ») mais n'a pas tranché. On peut trancher avec la ligne « Paliers, pentes et rampes » : un palier ou une pente en ‰ sur une
   longueur écrite relie deux rails écrits. Il faut faire ce contrôle sur toute cote rouge douteuse.
2. **Terrain pris au profil le plus proche, pas à l'axe** : c'est le choix de construction pour tous les candidats (bon choix :
   pas d'interpolation sur le dessin). L'écart à l'axe va jusqu'à 0.6 m (Château d'Eau, Saint-Placide, Vavin, Château Rouge) et
   reste dans les sigmas donnés. Aucun sol n'est pris au droit de la station voisine.
3. **Rattachement des coupes de détail** : une coupe d'ouvrage (fig. 10, AA'B) prise sur une boucle ou un croisement n'est pas une
   station. Il faut aussi vérifier que la station de 1906 est celle d'aujourd'hui pour la ligne visée. La ligne 5 de 1906 à Gare
   du Nord (boucle du boulevard de Denain) n'est plus la station de la ligne 5. Toutes les autres stations des pl. XXVI et XXVII
   relues sont les stations actuelles, sous l'ancien nom pour quatre d'entre elles : « R. de Vaugirard » = Saint-Placide,
   « Rue St Sabin » = Bréguet-Sabin, « Place Mazas » = Quai de la Rapée, « Gare d'Orléans » = Gare d'Austerlitz. Le tronçon
   Austerlitz–Bastille–Oberkampf de la ligne 5 de 1906 est toujours la ligne 5. Aucun tronçon de ce lot n'est passé à une autre ligne.
4. **Doublon non indépendant** : cn_046 et cn_087 reposent sur le même rail de projet 28.78 à Réaumur-Sébastopol, avec deux sols
   écrits (35.37 en 1906, 35.63 en 1903). Les deux sont justes, mais les compter comme deux ancrages double leur poids.

## Tests

`uv run pytest -q` : `44 passed, 2 warnings in 3.30s` (DeprecationWarning et PendingDeprecationWarning d'osqp dans
`tests/test_adjustment.py::test_chaine_ancree_avec_pente_max`). `tests/acceptance` : une seule révision dans l'historique
(commit c9f18e5) et aucune différence avec HEAD. Aucun test d'acceptation modifié, sauté ni assoupli. Le fichier
`tests/test_campaign_anchors.py` est nouveau et pas encore suivi par Git.
