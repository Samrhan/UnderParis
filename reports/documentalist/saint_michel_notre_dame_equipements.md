# Documentaliste : équipements du pôle Saint-Michel - Notre-Dame (lot saint_michel_notre_dame_equipements, 2026-12-14)

Pôle `saint_michel_notre_dame` : RER B, RER C, M4 (`saint_michel`), M10 (`cluny_la_sorbonne`), `odeon`. Préfixe : `smn_eq_`.

## Ce qui a été fait

1. **Inventaire.** 46 faits existaient. Ils ne sont pas refaits ; on les cite par identifiant :
   - Génie civil 1899 et 1906 : gc98_rerc_068, gc98_rerc_073 à 082, gc06_m4_028 à 034, gc06_m4_060 et 061 ;
   - gare de 1900 : rer_c_c_018 à 025, 037, 038 ; RER B : rer_b_c_026 à 028 ;
   - bulletins : hl_043, hl_099, hl_100 ; communiqué 2022 : apport_gares_poles_smn_001 à 004 ;
   - campagnes : campagne_m4_064 à 066, campagne_m4_075, campagne_m10_m11_086 et 087.
2. **Bulletins RATP d'Histolab déjà en cache.** Recherche de « Saint-Michel », « Cluny » et « Harpe » dans tout le texte.
   Pages nouvelles exploitées :
   - 1974 : sous le petit bras ;
   - 1975 : caissons, ascenseurs ;
   - 1976 : M4 Saint-Michel, projet d'escaliers mécaniques et de correspondance ;
   - 1977 : tunnels élargis ;
   - 1982 : projet de la gare.
3. **Recherche sur le portail Histolab.** Deux numéros de la revue « Études-Projets » obtenus :
   - 1er trim. 1987 : article de C. Selosse sur la construction de la gare, 25 pages, avec plans et coupes cotés ;
   - 1er trim. 1988 : inauguration.
   Le robots.txt de Histolab n'a aucune règle active. Les fichiers sont dans `data/raw/`, avec un SHA-256 conforme à l'adresse.
4. **Génie civil 1905 (A. Dumas, t. XLVIII).** Les pages 68-69 sont déjà en cache. L'OCR est illisible, donc tout a été lu sur l'image de la page.
5. **Wikipédia FR.** Pages déjà en cache : Saint-Michel, Gare de Saint-Michel - Notre-Dame, Odéon.
6. **114 faits écrits.**
   - 91 citations sont vérifiées par script sur la couche texte (deux lectures des coupures de ligne).
   - 23 sont vérifiées sur l'image de la page (`verification_citation: image_page`). Ce sont les cotes de figure absentes de la couche texte, et le Génie civil de 1905.
   - Script : `data/interim/documentalist/saint_michel_notre_dame_equipements_construire.py`.

Répartition : Études-Projets 1987 : 61 ; 1988 : 16 ; bulletin 1976 : 11 ; Génie civil 1905 : 9 ; bulletin 1982 : 6 ;
1975 : 4 ; 1977 : 1 ; 1974 : 1 ; Wikipédia : 5.

## Ce qui est écrit (principal)

| Objet | Valeur | Source, page | Faits |
|---|---|---|---|
| Quais RER B | 2 demi-quais de 3,20 m × 225 m, 9 passages de 3,50 m | EP 1988 p. 8 | smn_eq_062-064 |
| Profondeur gare B | 26 m | EP 1988 p. 8 | smn_eq_065 |
| Salle des échanges B-C | 22 × 10 m, sous la gare C, à 13 m environ, > 200 m² | EP 1987 p. 24 ; 1988 p. 9 | smn_eq_010, 011, 066, 067 |
| Gaines B - salle | 2 gaines de 6,70 m, 12,50 m de dénivelée ; 1 escalier mécanique et 1 escalier fixe de 4,40 m (réservation d'un 2e) | EP 1987 p. 24 ; 1988 p. 9 | smn_eq_012, 015-017, 068 |
| Gaines salle - quai C Orsay | 6,70 m ; gaine de 4 m (fixe 2,10 m + mécanique) et gaine de 3,10 m (fixe) | EP 1987 p. 24 | smn_eq_018-020 |
| Gaines salle - quai C Austerlitz | 2 gaines de 3,20 m, 6,60 m ; couloir de 16 m vers le Petit Pont | EP 1987 p. 24 | smn_eq_021, 022 |
| Ouvrages nord | trémie 4,80 m, gaine 11,40 m, couloir 5 × 50 m, gaine 4,80 m | EP 1987 p. 25 | smn_eq_023-026 |
| Salle Petit Pont | 10,50 × 9,70 m ; escaliers de 4,60 et 4,80 m | EP 1987 p. 25 | smn_eq_027-030 |
| Accès sud | gaines de 9 et 11,30 m (1988 : 9,10 et 11,40 m), palier de 22 m | EP 1987 p. 25 ; 1988 p. 9 | smn_eq_031-033, 072, 073 |
| Couloir rue de la Harpe | 100 m environ × 6,10 m, trottoir roulant (posé à partir de mars 1987) | EP 1988 p. 9 ; 1987 p. 26, 43 | smn_eq_070, 071, 034, 061 |
| Salle des billets Cluny | 18,80 × 8,50 m, hauteur 2,70 m, abaissée à 2,10 m par endroits | EP 1987 p. 26, 40 | smn_eq_037-040 |
| Cotes NGF de figure | sol 35.15, gare C 28.00, salle 21.50, gare B 8.90, palier sud 20.50, quai C 28.25, rail C 27.85, billets Petit Pont 32.70, couloir Harpe 29.70, salle Cluny 31.70 | EP 1987 p. 24, 25, 38-40 | smn_eq_041-057 |
| Ascenseur handicapés | quai Saint-Michel - quai central B | EP 1988 p. 10 | smn_eq_075 |
| M4 Saint-Michel | quais à près de 15 m (1905 : 15,50 m) ; 12 m entre quais et salle des billets | Bull. 1976 p. 36 ; GC 1905 p. 69 | smn_eq_084, 086, 105 |
| M4, escaliers mécaniques (projet 1976) | palier à 5,40 m au-dessus des voies, puis 4,33 et 3,35 m | Bull. 1976 p. 37 | smn_eq_092-094 |
| M4, caissons | ensemble de 118 m ; caisson central de 68 m (1905) ou 66 m (1975) × 16,50 m ; puits de 18,50 × 26 m | GC 1905 p. 69 ; Bull. 1975 p. 25 | smn_eq_095, 096, 101-104 |

Les figures de 1987 écrivent leurs cotes entre parenthèses. L'article écrit « NGF » pour les cotes du texte (étiage 26,50 NGF) et la figure 12 porte la même cote (26.50) pour la Seine. Ces cotes sont donc tenues pour NGF, et la note de chaque fait le dit.
Les cotes non légendées ont une confiance de 0,35 à 0,6. Aucune n'est mesurée sur le dessin.

## Contradictions (gardées)

- Passages transversaux : 5 au projet de 1982, contre 9 réalisés (1987, 1988).
- Escaliers mécaniques par gaine B : 2 au projet de 1982 ; en 1987, 1 et une place réservée ; en 1988, nombre non écrit.
- Accès sud : 9 et 11,30 m (1987) contre 9,10 et 11,40 m (1988).
- Dénivelée vers le quai C Austerlitz : 6,60 m (1987) contre 6,70 m « pour chaque quai » (1988).
- Caisson central M4 : 66 m (1975) contre 68 m (1905). Longueur congelée : 64 m contre 62,27 m.
- « Quais de 118 m » (Wikipédia) contre « ensemble des trois caissons de 118 m » (Génie civil 1905).
- Premiers ascenseurs M4 : 1910 (bulletin 1976) contre 1911 (bulletin 1975).
- Quais M4 : 15,50 m sous la chaussée (1905) contre « près de 15 m » (1976).
- Baies du mur de quai RER C : 26 (1900), 27 (communiqué 2022), 28 (Wikipédia).
- Salle Cluny : 18,80 × 8,50 m (texte) contre 21.00 et 17.00 sur le plan.
- Ouvrages nord : (13.40) sur le profil et (28.00) sur la coupe, pour le même couloir. La somme des dénivelées écrites (21 m) n'atteint pas l'écart sol - quai B (26 m environ).
- Couloir rue de la Harpe : « 100 m environ » contre un couloir OSM de 155 m (qui inclut peut-être les gaines).

## Non trouvé

- La longueur du trottoir roulant.
- Le nombre de marches. Seul OSM en donne : escaliers de 92 et 61 marches, sans texte qui les confirme.
- Le nombre actuel d'escaliers mécaniques par gaine.
- La réalisation effective du projet M4 de 1976 (escaliers de 4,33 et 3,35 m).
- La date d'ouverture effective de l'accès nord.
- Les équipements posés lors de la rénovation 2022-2023 (au-delà du communiqué déjà au registre).
- Pour Odéon : seulement les longueurs de quai (Wikipédia).

## Documents non obtenus

Voir `data/interim/document_campaign/a_telecharger_saint_michel_notre_dame.jsonl`.

- AFTES, Journées de Lyon 1984 (Selosse, p. 143-150). Notice : https://structurae.net/en/literature/conference-paper/gare-saint-michel-du-rer-a-paris-la-construction-de-ses-acces-et-des-ouvrages-de-correspondance-entre-les-lignes-b-c. Pas de texte en ligne.
- Revue « Travaux » n° 613 (sept. 1986), p. 28-33 et p. 34-38. Référencée par https://structurae.net/en/structures/saint-michel-notre-dame-station. Pas de copie en ligne.
- https://www.ratp.fr/decouvrir/patrimoine/histoire-station-cluny-la-sorbonne : HTTP 403.
- https://www.ratp.fr/decouvrir/coulisses/au-quotidien/un-jour-une-station-cluny-la-sorbonne : HTTP 403.
- https://www.iledefrance-mobilites.fr/actualites/renovation-gare-saint-michel-notre-dame : page de blocage Cloudflare (403).
- Études-Projets 1989 (bilan « La RATP en 1988 ») : accessible, non téléchargé par choix (intérêt faible).

## Choix

- `entites: []` : ENTITES.yaml ne couvre que Châtelet. Les noms proposés sont dans `proposed_entities` (préfixe `smn_`).
- Génie civil 1905 : le texte dit que les quais n'ont « que 3 m 50 de longueur au lieu de 4 m 10 ». On a lu « largeur » ; c'est dit dans la note, avec une confiance de 0,7.
- Les cotes de 1899-1906 (ancien nivellement) ne sont jamais comparées aux NGF de 1987.
- Aucune image ni aucun tracé copiés dans le dépôt. Les deux PDF Histolab sont en droits réservés (`republiable: non`).
