# Jointure des stations (référentiel de substitution ↔ OSM)

Produit par `uv run python -m pipeline.inference.station_join`. Le référentiel IDFM est inaccessible (D-005) ;
le référentiel Apur + Wikidata le remplace (D-006).

- Stations du référentiel dans l'emprise : 414 ; appariées : 413 (99.8%).
- Par méthode : {'wikidata': 404, 'nom': 7, 'proximite': 2}.
- Distance médiane 29 m ; au-delà de 200 m : 1.
- Stations OSM sans station du référentiel : 7.

## Non appariées (référentiel)

- Les Saules (rer, lignes C,T9)

## Stations OSM absentes du référentiel

- Les Baconnet (RER B)
- Les Saules (RER C)
- Paris Austerlitz RER (RER C)
- Paris Gare du Nord (RER B;RER D)
- Pierrefitte - Stains (RER D)
- Val de Fontenay (RER E)
- Villeneuve-le-Roi (RER C)
