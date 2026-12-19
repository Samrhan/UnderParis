# Station join (substitute reference ↔ OSM)

Produced by `uv run python -m pipeline.inference.station_join`. The IDFM reference is inaccessible (D-005);
the Apur + Wikidata reference replaces it (D-006).

- Reference stations in the footprint: 414; matched: 413 (99.8%).
- By method: {'wikidata': 404, 'display_name': 7, 'proximity': 2}.
- Median distance 29 m; beyond 200 m: 1.
- OSM stations without a reference station: 7.

## Not matched (reference)

- Les Saules (rer, lignes C,T9)

## OSM stations absent from the reference

- Les Baconnet (RER B)
- Les Saules (RER C)
- Paris Austerlitz RER (RER C)
- Paris Gare du Nord (RER B;RER D)
- Pierrefitte - Stains (RER D)
- Val de Fontenay (RER E)
- Villeneuve-le-Roi (RER C)
