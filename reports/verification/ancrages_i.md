# Vérification I : lots v4_rer_a et v4_m13 (vague 4), 2026-12-12

Vérificateur, contexte neuf. Contrôle à 100 % des deux lots (14 lignes). Chaque source a été relue en cache avant la
lecture du chasseur, et toutes les empreintes SHA-256 sont conformes. Aucun accès réseau n'a été nécessaire.
Verdicts : `reports/verification/ancrages_v4_rer_a.json`, `reports/verification/ancrages_v4_m13.json`.
`pytest` : `38 passed, 2 warnings in 3.09s`. `tests/acceptance` n'a été modifié qu'une fois depuis sa création
(a1b733f : `features.type` → `features["type"]`, une réécriture de forme) : aucun seuil relevé, aucune assertion retirée, aucun skip ni xfail.

## Résultats

| Lot | Accord | Désaccord | Invérifiable | Taux de désaccord | Verdict (section 12) |
|---|---|---|---|---|---|
| v4_rer_a | 4 | 2 | 4 | 20 % | rejeté (> 10 %) |
| v4_m13 | 0 | 1 | 3 | 25 % | rejeté (> 10 %) |

Toutes les citations sont exactes. Les désaccords tiennent à l'usage des valeurs, pas à leur lecture.

- **Accord** : Auber 30 m (objet inconnu, sigma 5 m honnête). Nation 25 m et 26 m (les deux valeurs se recoupent :
  rail 25,8 et 24,9 NGF ; le modèle, à 21,1, est 4 m trop bas). Saint-Maur - Créteil, quais à 44,40 NGF : la note de
  Wikipédia cite l'avant-projet SGP L15 Sud, livret 2, p. 64, et donne pour objet les quais ; recoupement interne
  44,40 − 5,80 = 38,60 contre 38,50 au sol IGN. Le sigma est porté de 0,3 à 0,5 (seconde main). Le modèle y est
  2,8 m trop bas, car il classe en surface une gare sur remblai.
- **Inventaire des tunnels** (« altitude moyenne ») : jugé sur pièces, contre le fond des tranchées ouvertes voisines
  (MNT IGN au droit des voies). Ce jugement reste cohérent avec le lot `rer`, où ces valeurs sont des faits et pas des
  ancrages :
  - Nogent (53 contre environ 58) et Vincennes (43 contre 46 à 48) : désaccord. Traitée en quai, la valeur placerait
    le rail 4 à 6 m sous le fond de tranchée.
  - Fontenay (55, compatible) et La Varenne (41, à la fois le sol et le rail) : invérifiable. La concordance ne dit pas
    l'objet, et le MNT donne mieux.
- **Hors modèle** : Saint-Germain-en-Laye 82 m et 78 m sont invérifiables (pas de station_id). À garder en faits.

## Étiquettes fausses

- v4_m13_004 (Saint-Denis - Université, « à fleur de sol » → 0 m) : preuve « texte » pour une valeur déduite, ce qui
  fait un désaccord. Le fond est juste : quais au niveau du sol sous une dalle (Farray, RGCF 1997 : « station de métro
  aérienne »).
  **À corriger dans le modèle** : la station est classée souterraine (level OSM −1 × 4,2 m), avec un rail à 29,56,
  soit 5,9 m sous le sol. Il faut la classer « couvert » et appliquer la règle de la voie au sol (rail ≈ MNT − 0,85 m).
- Note v4_m13 : les travaux ont eu lieu « de 1941 à 1948 » selon Soyer, et non de 1941 à 1952.

## Bornes à porter en inégalités

Pour Garibaldi, Mairie de Saint-Ouen et Carrefour Pleyel (M13), Soyer (1955, p. 179) écrit : « le radier des plus bas
ouvrages n'étant nulle part à plus de 15 m de la surface ». La phrase est bien lue et vaut pour tout le prolongement.
C'est une borne supérieure exacte, à porter comme contrainte d'inégalité : rail ≥ sol − 14,3 (`min_z`).

Le pipeline ne sait pas la porter. `anchors.py` ignore le champ `bound` : en cas d'accord, il prendrait la ligne pour
un radier à 15 m ± 1. Les seules bornes publiées que traite `altitudes.py` sont celles des escaliers (`max_z`). Le
verdict est donc « invérifiable » comme ancrage. Le modèle actuel (8,5 à 9,1 m sous le sol) respecte déjà la borne.

## Point de tunnel « ligne 4 » (Mémoires ICF 1904, p. 907, vue n922)

Phrase relue sur l'image : « La cote du rail est à 13,05 m dans la partie la plus profonde en palier, et le fond du
fleuve est à 22,25 m environ, soit 9,20 m au-dessus du niveau du rail. La partie supérieure des tubes sera ainsi à
4,85 m environ au-dessous du fond du fleuve (fig. 12). »

- **Ce n'est pas la ligne 4.** La section est celle de la ligne Montmartre-Montparnasse, c'est-à-dire le Nord-Sud, la
  ligne A, aujourd'hui M12 (p. 903 : liste des lignes ; p. 907 : « La ligne qui suit le boulevard Saint-Germain traverse
  très obliquement sous le quai d'Orsay … sous la place de la Concorde »).
- Il s'agit de deux tubes jumelés de 5 m, entre Assemblée nationale et Concorde. Le fleuve n'a ici qu'un bras : ni
  grand ni petit bras.
- **Objet** : le rail, au palier de 100 m.
- **État** : projet de 1904 (« sera de 600 m »). Il n'a pas été exécuté tel quel. Les rampes du projet (29,6 ‰ et
  24,6 ‰) diffèrent de celles de la ligne construite (40 ‰ et 35,1 ‰, faits cp_m10m14_f090 et f091). Le lot
  `v4_rer_bd_m7_m12`, en attente de vérification, porte le profil exécuté au même point bas : radier à 11,07, rail
  déduit à 12,29 (v4_x_002 et v4_x_005), plus le dessous du tube à 16 m sous l'étiage 27,20 (v4_f_002).
- **Doublon** : pas avec `DATUMS` de `tunnel_points.py`, dont la seule entrée Seine est M4 Châtelet - Cité, à 16,05
  (m01_m04_a040). Mais il fait doublon avec v4_x_005, qui est meilleur parce qu'il décrit l'exécuté.
- **Avis** : ne pas en faire un point de tunnel. À garder en fait (état projeté) pour recouper v4_x_005 ; l'écart de
  0,76 m est cohérent avec un approfondissement à l'exécution. Si v4_x_005 était rejeté, ce point ne pourrait servir
  qu'en dernier recours, état projeté, sigma d'au moins 1,5 m.
