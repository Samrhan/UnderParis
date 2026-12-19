# Nom de la rue dans l'info-bulle du profil en long (lot rues_profil)

## Ce qui a été fait
- Règle unique : `pipeline/export/street_profile.py`, classe `Rule`. Tests : `tests/test_street_profile.py`.
- Export : `uv run python -m pipeline.export.street_profile`, à lancer juste après `uv run python -m pipeline.export.tiles`.
  Il écrit `viewer/public/data/streets.json` et ajoute l'entrée `street_profile` au manifeste (avec `rep`, méthode,
  attributions, et la taille dans `files`).
- Carte : l'info-bulle du profil affiche par exemple « km 9,57 · sous la rue de Rivoli · près de Châtelet ».
  La légende du profil dit « nom de rue : déduit du plan, Paris seulement » ; le survol de cette mention donne la
  méthode. Le pied du panneau donne les attributions de la Ville de Paris, sous celles des accès.

## Entrées
- `apport_paris_voie` (Filaire de voies, ODbL) : axes nommés, champs `l_longmin` et `c_desi`.
- `apport_paris_plan-de-voirie-chaussees` (Plan de voirie, Chaussées, ODbL) : polygones des chaussées. Il sert à
  savoir si le rail est sous la voie publique ou sous les immeubles qui la bordent.
- Fichiers de `data/raw/apport_utilisateur/` lus seulement. Empreinte SHA-256 contrôlée contre le registre avant
  lecture : si elle diffère ou si un fichier manque, rien n'est écrit et le manifeste dit `rues_profil: null`.
- Sommets des voies : `viewer/public/data/layers/{metro,rer}.json`, tels que la carte les a. Les indices de sommet
  du fichier exporté sont donc ceux du profil.
- Aucune source nouvelle. Aucun accès réseau.

## La règle (déduction géométrique, jamais une mesure)
Pour chaque sommet d'une voie souterraine, couverte ou aérienne, dans Paris :
1. « sous » (souterrain, couvert) ou « au-dessus de » (aérien) la voie V si :
   - l'axe de V est à 25 m au plus du sommet ;
   - l'écart d'angle est d'au plus 25° (pas de condition d'angle pour une place) ;
   - tout le segment du sommet à l'axe de V reste à 6 m au plus d'une chaussée (12 m pour un viaduc).
   S'il y a plusieurs voies, la plus proche.
2. « croise » la voie W si l'axe de W coupe la cellule du sommet (du milieu du segment précédent au milieu du
   suivant) avec un angle d'au moins 45°. Ni place, ni la voie de la règle 1. Deux noms au plus, les plus proches.
3. Sinon, rien.

Hors de Paris : rien. L'emprise de Paris est l'enveloppe concave des axes de la Ville (bois compris).
Voies en surface, en tranchée ou en rampe : rien. Voies écartées : sans nom (« Voie AB/12 »), souterrains routiers,
ponts, passerelles, ports, autoroutes, échangeurs, galeries, péristyles, arcades, jardins, parcs, bassins, grilles.

Articles d'après `c_desi` : la rue, le boulevard, l'avenue, la place, le quai, l'allée, le passage, la voie… Type
inconnu (ou nom qui ne commence pas par le type) : nom tel quel après « sous ». Le nom est celui du fichier : la Ville
écrit « Avenue des Champs Élysées » sans trait d'union.

## Seuils et justification (mesures sur les cas connus)
| Cas | Distance rail - axe | Distance rail - chaussée |
| --- | --- | --- |
| Ligne 1, rue de Rivoli (Louvre - Rivoli à Hôtel de Ville) | 0 à 3,6 m | 0 m |
| Ligne 1, Champs-Élysées (George V à Franklin D. Roosevelt) | 0,6 à 2,4 m | 0 m |
| Ligne 4, boulevard de Sébastopol | 2 à 8,5 m | 0 m |
| Ligne 6, viaduc du boulevard de Grenelle (Dupleix à La Motte-Picquet) | 10 à 16 m (deux axes latéraux) | 4 à 12 m (terre-plein) |
| Ligne 7 sous le campus de Jussieu | 65 m (toute voie) | 62 m |

- 25 m d'axe : demi-largeur des grands boulevards (40 à 50 m). Les cas connus sont tous sous 16 m.
- 6 m de chaussée : un trottoir (2 à 6 m) plus l'écart du tracé OSM (quelques mètres). 12 m pour un viaduc : le
  terre-plein central du boulevard de Grenelle est à 4 à 12 m des chaussées.
- 25° : laisse passer les courbes douces (tangente prise entre les sommets voisins). 45° pour un croisement net.
- Sensibilité (part des sommets souterrains de Paris avec mention) : 69,5 % avec les seuils retenus ; 65,8 % avec
  une marge de 4 m, 71,8 % avec 8 m ; 68,9 % avec 20 m d'axe, 69,9 % avec 30 m ; 67,5 % avec 15°, 70,5 % avec 35°.
  Le résultat dépend peu des seuils.

## Tests
Écrits avant le code et vus en échec (le module n'existait pas : erreur d'import à la collecte).
Cas construits : parallèle sous la chaussée, croisement donné à un seul sommet, croisement seul, viaduc, rue
parallèle à 20 m avec 14 m de bâti (rien), rue oblique (rien), surface et hors Paris (rien), 13 cas d'articles.
Cas connus : ligne 1 Rivoli (au moins 80 % des sommets), ligne 1 Champs-Élysées (80 %), ligne 4 Sébastopol (60 %, et
mention « sous » la plus fréquente), ligne 6 au-dessus du boulevard de Grenelle (80 %, aucun « sous »), ligne 1 à
La Défense (rien), ligne 7 sous le campus de Jussieu (rien).

Cas « sous des immeubles » : ligne 7 entre Sully - Morland et Jussieu, vers 2,3592 E, 48,8467 N. Le tunnel passe
sous le campus de Jussieu (ancienne Halle aux vins), à plus de 50 m de toute chaussée. Trouvé dans les données :
tronçons souterrains de Paris loin de toute chaussée et de tout axe.

Résultats :
- `uv run pytest tests/test_street_profile.py -q` : 26 passed.
- `uv run pytest tests -q` : 199 passed, 2 warnings (osqp, sans lien).
- `uv run python -m pipeline.checks` : 0 violations.
- `cd viewer && npx tsc --noEmit` : propre.
- `uv run python -m pipeline.publication verifier` : 13 problèmes, tous « capture antérieure au dernier export de la
  carte ». Le manifeste a été réécrit par l'export après les captures. Aucun autre problème. Ils disparaissent quand
  `npm run captures` est rejoué.

## Volumes
- `streets.json` : 254 335 octets ; 2 791 objets avec au moins une mention ; 2 321 phrases distinctes.
- Sommets souterrains ou couverts dans Paris : 31 002 ; avec mention : 21 539 (69 %).

| Ligne | Sommets | Avec mention | dont « sous » |
| --- | ---: | ---: | ---: |
| M1 | 1 787 | 83 % | 82 % |
| M2 | 1 715 | 85 % | 85 % |
| M3 | 1 304 | 87 % | 86 % |
| M3bis | 478 | 68 % | 66 % |
| M4 | 1 755 | 88 % | 87 % |
| M5 | 1 498 | 84 % | 83 % |
| M6 | 1 691 | 75 % | 74 % |
| M7 | 1 628 | 80 % | 79 % |
| M7bis | 700 | 69 % | 67 % |
| M8 | 1 482 | 81 % | 80 % |
| M9 | 1 764 | 91 % | 90 % |
| M10 | 1 360 | 83 % | 82 % |
| M11 | 918 | 88 % | 87 % |
| M12 | 1 285 | 88 % | 87 % |
| M13 | 1 851 | 82 % | 80 % |
| M14 | 1 607 | 39 % | 32 % |
| RER A | 1 517 | 60 % | 56 % |
| RER B | 1 313 | 39 % | 30 % |
| RER C | 2 905 | 42 % | 39 % |
| RER D | 1 334 | 27 % | 18 % |
| RER E | 1 110 | 26 % | 20 % |

Les lignes anciennes suivent les rues. La ligne 14 et les RER passent souvent sous les îlots : la règle se tait.
Un sommet peut compter pour deux lignes (voie partagée).

## Vérification à l'écran
Playwright, Chrome sans fenêtre, carte construite (`viewer/dist`), `?mode=ensemble&profil=M1`, curseur posé entre
Louvre - Rivoli et Châtelet. Texte relevé :
« ≈ 7,4 m sous le sol / rail 28,7 m NGF ± 0,7 m · sol 36,1 m / niveau OSM converti en mètres /
km 9,57 · sous la rue de Rivoli · près de Châtelet ». Aucune erreur de console. Capture de contrôle hors dépôt.

## Doutes et choix
- Les croisements portent sur des axes de rue. Une rue qui s'arrête sur l'axe d'une autre (en T) compte seulement si
  son axe atteint le rail.
- Les voies intérieures du Forum des Halles (« Grand Balcon », sans type) sont gardées : type inconnu, nom tel quel.
- Une voie très profonde (ligne 14, RER) « croise » aussi les rues en plan : c'est vrai en plan, quelle que soit la
  profondeur.
- L'export modifie le manifeste écrit par `tiles` : il doit donc toujours passer après lui.

## Non vérifié
- Les autres lignes à l'écran (seule la ligne 1 a été relevée).
- La justesse des mentions hors des six cas connus et d'un échantillon de 25 sommets relus à la main.
- La série complète `npm run captures` (non lancée, à rejouer).
