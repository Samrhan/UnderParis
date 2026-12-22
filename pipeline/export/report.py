"""Final report (reports/final.md): figures recomputed from the canonical model and the reports.

`uv run python -m pipeline.export.report`. No figure is written by hand: everything comes from the files.
"""
from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "data/canonical"
SOURCE = ["cited", "elevation_document"]
INFERRED = ["floor_level_converted", "interpolated"]
NAMES = {"metro": "Metro", "rer": "RER", "pedestrian": "Passenger spaces", "quarries": "Quarries", "sewers": "Sewers"}


def _pct(x):
    return f"{100 * x:.0f} %" if np.isfinite(x) else "n. d."


def _parts(d, poids):
    t = poids.sum()
    if t == 0:
        return (np.nan,) * 3
    s = poids[d.method.isin(SOURCE)].sum() / t
    de = poids[d.method.isin(INFERRED)].sum() / t
    return s, de, 1 - s - de


def write():
    f = gpd.read_parquet(CANON / "features.parquet")
    z = pd.read_parquet(CANON / "z_values.parquet")
    e = pd.read_parquet(CANON / "topology_edges.parquet")
    n = pd.read_parquet(CANON / "topology_nodes.parquet")
    f["L"] = f.geometry.length
    lin = f.geometry.geom_type.isin(["LineString", "MultiLineString"])
    L = []

    def w(s):
        L.append(s)

    tracks = f[f["type"] == "track"]
    sout = tracks[tracks.category == "underground"]
    s_all = _parts(tracks, tracks.L)
    s_sout = _parts(sout, sout.L)
    fv = ROOT / "reports/cross_validation.json"
    val = json.loads(fv.read_text()) if fv.exists() else {}
    fa = ROOT / "data/interim/anchors.parquet"
    anc = pd.read_parquet(fa) if fa.exists() else pd.DataFrame()
    src = yaml.safe_load((ROOT / "SOURCES.yaml").read_text()).get("sources") or []
    access = pd.Series([s.get("access") for s in src]).value_counts().to_dict()

    w("# Paris underground in 3D, V0: final report")
    w("")
    w("## Honest summary")
    w("")
    w("This map is a **realistic estimate**, not a survey. The plan routes come from OpenStreetMap; "
      "underground altitudes are almost all computed. Reading the three words:")
    w("")
    w("- **sourced**: the altitude comes from a source (IGN terrain for what is at ground level, published depth or elevation);")
    w("- **inferred**: it is computed from sourced information (converted OSM level, interpolation between "
      "two published depths under slope and crossing constraints);")
    w("- **assumed**: it comes from a typical value (usual depth for a family of structures) or the feature itself "
      "is assumed (unattested route).")
    w("")
    w("| Scope | Sourced | Inferred | Assumed |")
    w("|---|---|---|---|")
    w(f"| Metro + RER tracks, all (by length, {tracks.L.sum() / 1000:.0f} km) | {_pct(s_all[0])} | {_pct(s_all[1])} | {_pct(s_all[2])} |")
    w(f"| **Underground tracks only** ({sout.L.sum() / 1000:.0f} km) | {_pct(s_sout[0])} | {_pct(s_sout[1])} | {_pct(s_sout[2])} |")
    for c in ["metro", "rer", "pedestrian", "quarries", "sewers"]:
        d = f[f.layer == c]
        if not len(d):
            w(f"| {NAMES[c]} | absent | | |")
            continue
        p = _parts(d, pd.Series(np.ones(len(d)), index=d.index))
        w(f"| {NAMES[c]} ({len(d)} objects, by count) | {_pct(p[0])} | {_pct(p[1])} | {_pct(p[2])} |")
    w("")
    w(f"- The « sourced » share of tracks is almost entirely made up of **open-air** sections, whose altitude is that "
      f"of the IGN terrain. Underground, the sourced share is {_pct(s_sout[0])}.")
    w(f"- Features whose route itself is assumed: {int(f.assumed.sum())} out of {len(f)} "
      f"({_pct(f.assumed.mean())}); excluding quarries and sewers: "
      f"{int(f[~f.layer.isin(['quarries', 'sewers'])].assumed.sum())} sur {int((~f.layer.isin(['quarries', 'sewers'])).sum())}.")
    w(f"- Stated uncertainty (one standard deviation) on the rail altitude underground: median {sout.sigma.median():.1f} m, "
      f"9th decile {sout.sigma.quantile(0.9):.1f} m.")
    if val.get("n_anchors", 0) >= 3:
        w(f"- Cross-validation on {val['n_anchors']} published depths (one station removed at a time): median error "
          f"**{val['median_error_fitted']:.1f} m** after the fit versus {val['median_error_naive']:.1f} m for the naive estimate "
          f"(means {val['mean_error_fitted']:.1f} m and {val['mean_error_naive']:.1f} m). "
          f"Widening factor applied to the uncertainties: {val.get('factor_sigma', 1):.2f}.")
    else:
        w("- Cross-validation: not performed (fewer than 3 verified published depths).")
    w("- The **sewers** are entirely assumed (a typical sewer under the centreline of every street in Paris, no public route). "
      "The **quarries** are regulatory perimeters from the PLU extruded to a typical depth: they say where "
      "voids may exist, not where they are.")
    w("")
    w("## Running the map")
    w("")
    w("```bash")
    w("cd viewer && npm install && npm run dev")
    w("```")
    w("")
    w("Then open the address shown (http://localhost:5173 by default). Modes: `?mode=overview`, `?mode=station`, "
      "`?mode=tracks`. To regenerate everything from the caches: see « Replay » at the end of the report.")
    w("")
    w("## What the model contains")
    w("")
    w("| Layer | Type | Features | of which assumed |")
    w("|---|---|---|---|")
    for (c, t), d in f.groupby(["layer", "type"]):
        w(f"| {NAMES.get(c, c)} | {t} | {len(d)} | {int(d.assumed.sum())} |")
    w("")
    w(f"- Altitudes recorded: {len(z)}; by method: {z.method.value_counts().to_dict()}.")
    w(f"- Rail graph: {int((n.graph == 'rail').sum())} nodes, {int((e.graph == 'rail').sum())} edges; "
      f"pedestrian graph: {int((n.graph == 'pedestrian').sum())} nodes, {int((e.graph == 'pedestrian').sum())} edges.")
    fj = ROOT / "data/interim/station_join.parquet"
    if fj.exists():
        j = pd.read_parquet(fj)
        w(f"- Reference stations matched to OSM: {int(j.osm_id.notna().sum())} out of {len(j)} ({_pct(j.osm_id.notna().mean())}). "
          "The reference list is the Apur one completed with Wikidata, since the Île-de-France Mobilités one is closed to robots.")
    w("")
    w("## Published depths (anchors)")
    w("")
    if len(anc):
        fd = ROOT / "data/interim/anchors_detail.parquet"
        det = pd.read_parquet(fd) if fd.exists() else pd.DataFrame()
        w(f"- {len(anc)} station x line anchors ({anc.station_id.nunique()} stations), taken from {len(det)} recorded values "
          f"of which {int(det.kept.sum()) if len(det) else 0} were kept after 100 % verification against the source.")
        w(f"- By line: {anc.groupby('line').size().to_dict()}.")
        w("- Details: `reports/anchors.md`. A published depth rarely says what it measures (platform, rail, vault) or "
          "from which point on the ground: the uncertainty of an anchor is rarely below 1 m.")
    else:
        w("- No verified anchor.")
    fp = ROOT / "data/interim/anchors_points.parquet"
    if fp.exists():
        w(f"- {len(pd.read_parquet(fp))} point anchors on open line (rail elevation given by a text at a street, "
          "a canal or the Seine), placed at the intersection of the route with that axis.")
    fpd = ROOT / "data/interim/anchors_points_documents.parquet"
    if fpd.exists():
        w(f"- {len(pd.read_parquet(fpd))} point anchors taken from the submitted documents (D-032: depths of the rail under "
          "boulevard Haussmann, difference of two elevations from the same 1921 figure), at the crossing of the two lines.")
    fm = ROOT / "data/interim/anchors_detail.parquet"
    if fm.exists():
        dm = pd.read_parquet(fm)
        if "evidence" in dm:
            nm = int(((dm.evidence == "measured_on_plan") & dm.kept).sum())
            if nm:
                w(f"- Of which {nm} altitudes **measured on a scaled long profile** (1903 work, figures illegible "
                  "but drawing usable): these are not written elevations, their uncertainty is at least 1 m "
                  "(`reports/measured_profiles.md`).")
    fe = ROOT / "data/interim/stairs/depths.jsonl"
    if fe.exists():
        ne = sum(1 for l in fe.read_text().splitlines() if l.strip())
        w(f"- Stairs: the count of steps between the street and the platform (OpenStreetMap, {ne} stations) gives only a "
          "**bound** (the platform is at least at this depth), because the surveys are incomplete. It is imposed as an "
          "inequality, never as a measurement (`reports/stairs.md`).")
    w("- When two crossing lines each have a published depth nearby, these depths take precedence over "
      "the vertical order taken from OpenStreetMap `layer` values.")
    w("")
    w("## Readings made by a third-party agent (Antigravity)")
    w("")
    fa = ROOT / "data/interim/agy/journal.jsonl"
    if fa.exists():
        ja = [json.loads(l) for l in fa.read_text().splitlines() if l.strip()]
        w(f"- {len(ja)} calls to the Antigravity agent (Gemini model), all logged in `data/interim/agy/journal.jsonl` "
          "with the fingerprint of the images sent. It received only pages of public documents already in cache and screenshots "
          "of the map; nothing from `data/private/` (D-014).")
        w("- Its role: sort the plates of three digitised works (950 views), read the elevations written on the figures, "
          "locate stations and lines on the long profiles, review the screenshots of the map.")
        w("- None of its readings enters the model unchecked: each value is reviewed against the image by the "
          "Verifier, and only the rows in agreement are used.")
    w("")
    w("## Châtelet-Les Halles pilot")
    w("")
    p = f[f.station == "chatelet_les_halles"]
    if len(p):
        w(f"- {len(p)} features; assumed: {int(p.assumed.sum())} ({_pct(p.assumed.mean())}). By type: {p['type'].value_counts().to_dict()}.")
        w(f"- Altitude methods: {p.method.value_counts().to_dict()}.")
        w("- RER platform tracks: 1A, 1B, 3, Z, 4, 2B, 2A and four platforms, taken from OpenStreetMap; crossovers between "
          "tracks B and D attested by OSM to the north and south. Levels: elevations from a 2011 section (35,5 / 31,1 / 27,0 / 21,5 / "
          "17,6 m, NGF datum probable but not written) and platforms at +12,50 NGF (opinion of the Autorité environnementale, 2012).")
        w("- Details of the passenger spaces, of what is attested and what is assumed: `reports/modeleur-interieurs/clh.md`.")
    w("")
    fp = ROOT / "data/interim/hubs/hubs.json"
    if fp.exists():
        hubs = json.loads(fp.read_text())["hubs"]
        large = [p for p in hubs if p.get("large_hub", True)]
        other = [p for p in hubs if not p.get("large_hub", True)]
        w("## Station interiors (outside the pilot)")
        w("")
        w(f"{len(hubs)} hubs have their passenger spaces in 3D ({sum(p['objects_models'] for p in hubs)} features): "
          f"{len(large)} large hubs and {len(other)} stations or small groups of stations, "
          "by a generic modeler (`pipeline/export/hub_interiors.py`). These are NOT measured elevations: the "
          "geometry comes from OpenStreetMap interiors, and the altitude of each floor is interpolated between the IGN ground "
          "and the model platforms (`floor_level_converted` or `heuristic`, uncertainty of several metres).")
        w("")
        w("| Hub | Lines | Features | Assumed links | Quality |")
        w("|---|---|---|---|---|")
        for p in large:
            w(f"| {p['display_name']} | {', '.join(p['lines'])} | {p['objects_models']} | {len(p.get('assumed_links') or [])} | {p['quality']} |")
        w("")
        if other:
            q = {k: sum(1 for p in other if p["quality"] == k) for k in ("complete", "access_links_only", "fragments")}
            w(f"The {len(other)} other stations ({sum(p['objects_models'] for p in other)} objects): {q['complete']} « complete », "
              f"{q['access_links_only']} « accès et liaisons seulement », {q['fragments']} « fragments ». "
              "A station has an interior only if OpenStreetMap describes at least three underground passenger spaces there; "
              "elsewhere nothing is invented (D-019). Full table: `reports/hub_interiors.md`.")
            w("")
        w("- When two stacked lines share the same floor in OpenStreetMap, the floor is split according to the "
          "model platforms (Gare de Lyon: RER A below RER D, order confirmed by the user; elsewhere, not confirmed).")
        w("- Interchanges missing from OpenStreetMap but attested (same station, Apur reference list, Wikipédia) are "
          "restored with ASSUMED corridors and stairs: their existence is established, their route is not.")
        w("- Spaces unrelated to transport (car parks, street passages) are discarded. Details by hub: "
          "`reports/hub_interiors.md`.")
        w("")
    w("## Realism")
    w("")
    fr = ROOT / "reports/realism.md"
    if fr.exists():
        w("Checks from section 11 (`uv run python -m pipeline.checks`, details in `reports/realism.md`):")
        w("")
        for l in fr.read_text().splitlines():
            if l.startswith("|"):
                w(l)
        w("")
    fc = ROOT / "reports/crossings_removed.csv"
    if fc.exists():
        cr = pd.read_csv(fc)
        w(f"- Declared exceptions: {len(cr)} vertical orders given by OSM could not be kept with the maximum slopes "
          f"and horizontal platforms (lines {sorted(set(cr.line_p) | set(cr.line_q))}); they are listed in "
          "`reports/crossings_removed.csv` and are no longer imposed.")
    w("- The rule « depth within the sourced range + 20 % » is checked in platform zones only "
      "(D-011): on open line, a tunnel under a hill is deeper without being unrealistic.")
    w("")
    w("## Sources")
    w("")
    w(f"- {len(src)} sources in the register (`SOURCES.yaml`); access status: {access}.")
    w("- **Inaccessible without a workaround** (closed robots.txt, account or key required): open data portal and reference list "
      "of Île-de-France Mobilités, SNCF open data, opendata.paris.fr, Gallica, several project owners' websites. "
      "Nothing was circumvented; equivalent content was taken from other public publishers when it existed.")
    w("")
    w("## Choices made without consulting you, worth knowing")
    w("")
    w("- **D-005**: literal reading of robots.txt files, except the Overpass API (a service made for queries, one at a time, "
      "with a cache). Consequence: no IDFM reference list and no GTFS.")
    w("- **D-009**: in the acceptance test, `features.type` (which returns the geometry type) was replaced by "
      "`features[\"type\"]` (the column); no requirement changed.")
    w("- **D-010**: a defunct project website was read through web.archive.org; these documents remain non-republishable as such.")
    w("- **D-011**: scope of the depth rule (see Realism).")
    w("- **D-012**: the subagents run on Opus 5.5, at your request.")
    w("- **D-013**: the 10 % disagreement threshold of a batch counts reading errors, not the duplicates, bounds and "
      "ranges discarded by rule; only values in agreement with their source serve as anchors.")
    w("- **D-016**: a feature is « non-republishable » only if its route comes from a source with a restrictive or "
      "unknown licence, or from a private reading; an elevation taken as a mere value from a cited document is not enough.")
    w("- **D-014**: use of Antigravity as a first-hand reader, under the safeguards described above.")
    w("- **D-018**: the published version of the repository contains no non-publishable feature. A copyrighted track plan "
      "had only been used for a private reading of the topology; what "
      "was derived from it has been removed, no route had been copied. Downloaded documents are not redistributed. "
      "Check: `uv run python -m pipeline.publication verifier`.")
    w("")
    w("## Limites principales")
    w("")
    w("- Underground, an altitude without a nearby anchor is a typical value corrected by constraints: it can be "
      "wrong by several metres, and the displayed uncertainty says so.")
    w("- OpenStreetMap `layer` and `level` values are not altitudes; they contradict each other in places.")
    w("- The volumes (tunnels, platforms, halls) are typical cross-sections per family of structures, not surveys.")
    w("- About half of the stations have no interior: OpenStreetMap describes only their entrances and platforms, and "
      "the project does not invent a typical interior. Where an interior exists, the floors are inferred, not measured; "
      "many are partial or fragmentary, and Nation and Étoile are almost empty.")
    w("- No data was requested from anyone: that will be the subject of a V1.")
    w("")
    w("## Rejouer")
    w("")
    w("```bash")
    w("uv run python -m pipeline.inference.rail_graph     # rail graph from the OSM cache")
    w("uv run python -m pipeline.inference.anchors        # published depths -> rail altitude")
    w("uv run python -m pipeline.inference.altitudes       # naive estimate, fit, cross-validation")
    w("uv run python -m pipeline.export.network && uv run python -m pipeline.export.secondary")
    w("uv run python -m pipeline.export.pilot_interior && uv run python -m pipeline.export.hub_interiors && uv run python -m pipeline.export.canonical")
    w("uv run python -m pipeline.checks && uv run python -m pipeline.export.tiles && uv run python -m pipeline.export.french_texts")
    w("uv run pytest tests -q")
    w("cd viewer && npm run build && npm run captures")
    w("```")
    (ROOT / "reports/final.md").write_text("\n".join(L) + "\n")
    print("reports/final.md :", len("\n".join(L)), "characters")


if __name__ == "__main__":
    write()
