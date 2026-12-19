# Appuis directs de Saint-Michel - Notre-Dame et Cluny - La Sorbonne (lot `saint_michel_1987`)

Produit par `uv run python -m pipeline.inference.saint_michel_anchors` (rejouable). Le lot attend les verdicts du Vérificateur ; sans verdict, `pipeline.inference.anchors` ne retient rien.

## Candidats

| Id | Station | Ligne | Objet | Cote écrite (m) | Rail (m) | Sigma (m) | Modèle actuel (m) | Appuis actuels | Fait |
|---|---|---|---|---|---|---|---|---|---|
| sm_001 | saint_michel_notre_dame | RER C | rail | 27.85 | 27.85 | 0.71 | 27.73 | cn_081 29.73 ± 4.7 | smn_eq_053 |
| sm_002 | saint_michel_notre_dame | RER B | quai (déduit) | 8.90 | 7.80 | 1.16 | 7.89 | aucun | smn_eq_047 |
| sm_003 | cluny_la_sorbonne | M10 | rail (déduit) | 25.15 | 25.15 | 1.12 | 22.34 | aucun | smn_eq_043 |

Rail = cote écrite pour un rail ; cote − hauteur type du quai pour un quai (RER B : 1,10 m, + 0,1 de sigma ajouté par le pipeline).

### Détail

- **sm_001** — Études-Projets n° 1 de 1987 (revue RATP), PDF p. 38, fig. 42 « Accès est "Petit Pont" : coupe longitudinale » : « Rail (27.85) » et « Quai (28.25) » sous le train de la ligne C. Gare de la ligne C en service depuis 1979 : état existant. Recoupements : « (28.00) » non légendée dans la gare C (fig. 12) ; salle des échanges (21.50) + gaine mécanisée vers le quai C de 6,70 m (article de 1988) = 28,20, contre quai 28.25. Sigma 0.71 : cote nette, « Rail » écrit à côté (0,5) ; repère tenu pour NGF par recoupement (0.5). Remplace l'appui cn_081 (table `REPLACEMENTS` de `pipeline/inference/anchors.py`, effective seulement si ce candidat est retenu).
- **sm_002** — Études-Projets n° 1 de 1987 (revue RATP), PDF p. 22-24, fig. 11 et 12 : « (8.90) » au pied des deux gaines, dans le couloir horizontal qui longe la gare B ; le texte (p. 22) dit que les gaines débouchent « dans un couloir horizontal relié au niveau des quais par des pénétrations de 3,50 m » : le couloir est au niveau des quais. Gare ouverte en 1988 : l'article de 1988 confirme la gaine « de 12,50 m d'élévation » (21.50 − 12,50 = 9,00) et la profondeur « de 26 m » (35.15 − 26 = 9,15, référence non écrite). Le fond du puits en Seine « jusqu'à la cote 9,00 environ » (p. 28) est un autre objet. Sigma 1.16 : objet déduit du texte : la cote est dans le couloir horizontal bas où débouchent les gaines, « relié au niveau des quais par des pénétrations » (1) ; repère tenu pour NGF par recoupement (0.5) ; passage du quai au rail : hauteur du quai non écrite (0,3).
- **sm_003** — Études-Projets n° 1 de 1987 (revue RATP), PDF p. 40, fig. 46 « Salle des billets "Cluny" - Schéma de principe : plan et coupe » : « (25.15) » sur le trait mixte légendé « Voie 2 » et « Voie 1 » dans le tunnel de la ligne 10, sous la salle des billets (31.70) et le boulevard Saint-Germain (35.75). Tunnel de la ligne 10 existant (station rouverte en 1988) : état existant. Le texte situe la salle et la coupe à l'extrémité de la station, dans l'avant-gare à trois voies (ouvrage d'avant-gare de Cluny), pas entre les quais : la cote centrée peut porter sur la voie de raccordement (verdict : sigma relevé à 1,5). Rail à 10,6 m sous le sol écrit, 6,5 m sous la cote de la salle : cohérent avec une salle posée sur la voûte du tunnel (texte p. 38). Sigma 1.12 : objet déduit d'une convention de dessin nommée : la cote est sur le trait mixte qui porte les légendes « Voie 1 » et « Voie 2 » (plan de roulement), « Rail » non écrit (1) ; repère tenu pour NGF par recoupement (0.5).

## Repère

Tenu pour NGF par recoupement : chaînage écrit : étiage « 26,50 NGF » (texte, p. 22) et « (26.50) » sur la Seine (fig. 11 et 12) ; cotes partagées entre figures (sol 35.15, salle des échanges 21.50, gare B 8.90 sur les fig. 11 et 12) ; salle 21.50 + 6,70 m de gaine vers le quai C (article de 1988) = 28,20 contre « Quai (28.25) » (fig. 42). Incertitude de repère portée au sigma (0,5).

## Verdicts (2026-12-14)

sm_001 accord ; sm_002 accord ; sm_003 accord avec sigma relevé à 1,5 (cote dans l'avant-gare à trois voies). La correction de sigma d'un verdict est appliquée par `pipeline.inference.anchors` (champ `correction.sigma`, jamais en baisse ; testé). Après les verdicts : étiquettes sans mention du relief IGN ; sm_002 porte « objet déduit du texte » et un terme propre de 0,3 m pour la hauteur de quai non écrite (sigma 1,12 → 1,16, en hausse seulement).

## Écartés ou non retenus

| Objet | Raison |
|---|---|
| saint_michel M4 | quais « à près de 15 m sous le niveau du sol » (1976, smn_eq_084) et 15,50 m sous la chaussée (1905, smn_eq_105) : profondeurs rondes déjà prises par les appuis m01_m04_a008 à a010 (même valeur de 1905) ; gardées comme recoupement, pas un nouvel appui |
| salle des échanges (21.50), palier (20.50), couloir nord (13.40), couloirs et salles (28.00, 29.70, 31.70, 32.70) | objets absents du modèle des voies (espaces voyageurs) ; pour le Modeleur d'intérieurs |
| (28.00) de la gare C (fig. 12) | non légendée, entre le rail (27.85) et le quai (28.25) de la fig. 42 : recoupement de sm_001 seulement |
| écarts entre lignes | RER C − RER B et M10 − RER B : les cotes sont déjà des altitudes directes du même document ; un écart les compterait deux fois. Aucun écart écrit |
| lot bastille | aucune cote d'altitude ni de profondeur (largeurs et longueurs de quais seulement) |
| lot place_d_italie | couloir CR 218 à +47,85 NGF et escaliers de « 5 m » sans rattachement écrit (voir le lot ecarts_entre_lignes) |
