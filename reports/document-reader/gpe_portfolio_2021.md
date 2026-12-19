# Lecteur de documents : lot gpe_portfolio_2021

Document : `data/raw/apport_utilisateur/SGP_PORTFOLIO-DES-GARES L18_2021.pdf`, source_id
`apport_sgp_portfolio_gares_2021` (SHA-256 `58a4c3b5…acc141`, vérifié). Portfolio des gares du Grand Paris Express,
édition 2, septembre 2021, Société du Grand Paris. Fourni par l'utilisateur (D-020) : lecture seule, faits cités,
rien publié. Déjà déclaré dans `data/interim/new_sources/apport_utilisateur.yaml` : aucune source nouvelle.

## Ce que contient le fichier

Le PDF de 20 pages n'est **pas le portfolio entier**, seulement son **extrait « ligne 18 »** (folios imprimés 101 à
121, plus introduction, annexes et couverture) :
- p. 1 couverture ; p. 2-3 introduction générale (carte, dimensionnement et coût des gares) ;
- p. 4 chiffres de la ligne 18 ; p. 5-13 fiches des 9 gares de la ligne 18 (Antonypole, Massy Opéra,
  Massy - Palaiseau, Palaiseau, Orsay - Gif, CEA Saint-Aubin, Saint-Quentin Est, Satory, Versailles Chantiers) ;
  p. 14 centre d'exploitation de Palaiseau ;
- p. 15-20 annexes : carte des architectes, notices d'agences, artistes, index « de A à Z » (folios du portfolio
  complet), designers, quatrième de couverture.

Les fiches des gares des lignes 14, 15, 16 et 17, dont Villejuif - Gustave Roussy, Saint-Denis Pleyel et Aéroport
d'Orly, sont dans le portfolio complet (folios 18 à 96 d'après l'index p. 18) et **absentes de ce fichier**.

Le champ `page` des faits est le numéro de page du PDF (1 à 20), pas le folio imprimé.

## Ce qui a été fait

- Couche texte des 20 pages, rendu à 200 dpi de toutes les pages (dossier temporaire hors dépôt), relecture des
  fiches sur l'image. Les images des fiches sont des perspectives et des photographies, sans coupe ni cote : toutes les
  preuves sont `text`.
- Sortie : `data/interim/document-reader/gpe_portfolio_2021.jsonl`, 63 faits. Pas de fichier d'entités : les gares
  de la ligne 18 sont hors du modèle, rien n'est proposé à `ENTITIES.yaml` ; `entites: []` et le nom de la gare dans la
  note.
- Contrôle automatique identique au lot `gpe_plaquette_vgr` (citations retrouvées dans leur page, 12 mots au plus,
  sigma = résolution + 10 %).

## Volumes

| | Nombre |
|---|---|
| Faits | 63 : 7 généraux (p. 2 et 4), 56 sur les fiches de la ligne 18 (6 ou 7 par gare) |
| État | 63 projetés |
| Type | 26 dimensions, 20 liaisons (ascenseurs, escaliers mécaniques, correspondances), 9 accès, 8 profondeurs |
| Preuve | 63 texte |

## Faits généraux (p. 2)

- « les gares sont situées entre 25 et 50 mètres de profondeur » : fourchette pour tout le réseau, sans objet ni
  référence précis (deux faits, bornes 25 et 50 m).
- Longueur des trains, donc des quais : 120 m pour la ligne 14, 108 m pour la ligne 15, 54 m pour les lignes 16 et 17,
  45 m pour la ligne 18 (extensible à 60 m). Non rattaché à `clh_metro_m14` (énoncé sur la ligne entière).
- Ligne 18 : 35 km dont 14 km en aérien, 10 gares (p. 4).

## Ligne 18 (tableau à part, hors modèle)

| Gare (page) | Quais | Longueur des quais | Accès | Ascenseurs | Esc. méc. | Surface | Correspondance souterraine |
|---|---|---|---|---|---|---|---|
| Antonypole (5) | profondeur 20,1 m | 59,73 m | 3 | 4 | 8 | 1 734 m² | non |
| Massy Opéra (6) | profondeur 20,10 m | 59,83 m | 1 | 4 | 8 | 1 364 m² | non |
| Massy - Palaiseau (7) | profondeur 19,6 m | 60,63 m | 1 entrée au N2 (passerelle), 1 possible | 6 | 16 | 2 788 m² | RER B, RER C, TGV |
| Palaiseau (8) | hauteur 10,4 m (aérien) | 54 m | 2 | 4 | 4 | 1 172 m² | non |
| Orsay - Gif (9) | hauteur 10,4 m (aérien) | 54 m | 2 | 4 | 4 | 1 909 m² | non |
| CEA Saint-Aubin (10) | hauteur 10,4 m (aérien) | 54 m | 1 | 4 | 4 | 1 584 m² | non |
| Saint-Quentin Est (11) | profondeur 10,6 m | 59,9 m | 3 (dont 1 au niveau mezzanine) | 8 | 4 | 3 100 m² | non |
| Satory (12) | profondeur 22 m | 62,23 m | 1 | 6 | 0 | 1 253 m² | non |
| Versailles Chantiers (13) | profondeur 25 m | 60 m | 2 | 5 | 18 | 3 162 m² | RER C, Transilien U et N, TGV |

- « Profondeur des quais » et « hauteur des quais » sont écrites sans référence ; valeurs reprises telles quelles
  (20,1 et 20,10 m gardés avec leur résolution propre).
- Massy - Palaiseau et Versailles Chantiers sont en correspondance avec le RER B ou C, mais ces deux gares ne sont pas
  dans `data/interim/station_join.parquet` (hors emprise du modèle). Le document ne dit rien de la station existante.
- Lu mais non extrait : flux, services, commerces, catégories ERP/SSP, matériaux, artistes, vélos, bus, bassin de
  population, opérations d'aménagement, coût moyen d'une gare (150 M€, boîte souterraine = 90 %).

## Noms utiles pour les alias (carte p. 2 et annexes p. 15, anciens noms de projet)

Pont de Rungis = Thiais - Orly ; M.I.N. Porte de Thiais = Chevilly-Larue ; Chevilly Trois-Communes = L'Haÿ-les-Roses ;
Kremlin-Bicêtre Hôpital = Hôpital Bicêtre ; Maison-Blanche Paris XIIIe = Maison Blanche ; Villejuif Institut
Gustave-Roussy = Villejuif - Gustave Roussy. Ces équivalences viennent de la connaissance générale des renommages de
2021-2022, pas du document : à confirmer avant de les inscrire comme alias.

## Ce qui n'y est pas

Aucune donnée sur les gares de la ligne 14 (ni profondeur, ni niveau, ni intérieur), ni sur les lignes 15, 16 et 17 ;
aucune altitude NGF ; aucune coupe. Pour les gares de la ligne 14, il faudrait le portfolio complet (même titre, même
édition), dont ce fichier n'est qu'un extrait.
