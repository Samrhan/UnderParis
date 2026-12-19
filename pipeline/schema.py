"""Canonical schema (section 7). Lambert-93 in plan, NGF altitude in metres.

Files of data/canonical/:
  features.parquet        GeoParquet, EPSG:2154, 3D geometries
  z_values.parquet        one row per (feature_id, vertex_idx); vertex_idx = -1: whole object
  topology_nodes.parquet  nodes of the rail and pedestrian graphs
  topology_edges.parquet  edges of the rail and pedestrian graphs
  constraints.parquet     anchors and relations without coordinates
  facts.parquet           facts extracted from documents
  sources.parquet         copy of SOURCES.yaml
"""
EPSG = 2154
LAYERS = ["metro", "rer", "pedestrian", "quarries", "sewers", "catacombs"]   # catacombs: public route only
TYPES = ["track", "switch", "platform", "corridor", "stair", "escalator",
         "elevator", "hall", "access", "tunnel", "zone"]
METHODS = ["cited", "elevation_document", "floor_level_converted", "interpolated", "heuristic"]
FEATURES_COLS = ["id", "layer", "type", "geometry", "width", "height", "floor_level",
                 "station", "line", "ref_track", "entity", "source_id", "assumed",
                 "elevated", "method", "sigma"]
Z_COLS = ["feature_id", "vertex_idx", "z", "method", "sigma", "anchor", "source_id", "rule"]
NODE_COLS = ["id", "graph", "type", "x", "y", "z", "line", "station", "feature_id", "assumed"]
EDGE_COLS = ["id", "graph", "u", "v", "type", "line", "station", "ref_track",
             "feature_id", "length", "assumed"]
PILOT = "chatelet_les_halles"
TRACKS_PILOT = ["1A", "1B", "3", "Z", "4", "2B", "2A"]  # from east to west
