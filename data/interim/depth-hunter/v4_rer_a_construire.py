"""Batch v4_rer_a (Depth Hunter, wave 4): writes v4_rer_a.jsonl and v4_rer_a_faits.jsonl.

Each quote is checked word for word against the cached file (HTML page or PDF page).
Run with: .venv/bin/python -I data/interim/depth-hunter/v4_rer_a_construire.py
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "data" / "interim" / "depth-hunter"


def _norm(s: str) -> str:
    s = s.replace(" ", " ").replace(" ", " ").replace("’", "'").replace("‑", "-")
    return re.sub(r"\s+", " ", s).strip()


def text(file: str, page: int | None) -> str:
    p = ROOT / file
    if p.suffix.lower() == ".pdf":
        import pymupdf
        d = pymupdf.open(p)
        pages = [page] if page else range(1, len(d) + 1)
        return _norm(" ".join(d[i - 1].get_text() for i in pages))
    t = p.read_text(errors="replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"data-mw='[^']*'", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return _norm(t)


def sha(file: str) -> str:
    return hashlib.sha256((ROOT / file).read_bytes()).hexdigest()


def grounds() -> dict:
    import pandas as pd
    d = pd.read_parquet(ROOT / "data/interim/model/rail_stations.parquet")
    d = d[d.line == "RER A"]
    return {r.station_id: round(float(r.ground), 1) for r in d.itertuples()}


# ---------------------------------------------------------------- sources
WP_AUBER_2021 = dict(
    source_id="web_archive_wpen_auber_2016",
    source_url="https://web.archive.org/web/20210708085016/https://en.wikipedia.org/wiki/Gare_d'Auber",
    file="data/raw/docs/web_archive_wpen_auber_2016/Gare_d_Auber_2016.html", language="en", republishable="yes")
WP_NATION_2016 = dict(
    source_id="web_archive_wp_v4ra:fr_nation_2016",
    source_url="https://web.archive.org/web/20160330045928/https://fr.wikipedia.org/wiki/Gare_de_Nation",
    file="data/raw/docs/web_archive_wp_v4ra/fr_nation_2012.html", language="fr", republishable="yes")
HAL_NATION = dict(
    source_id="hal_craup_3334_rer_a",
    source_url="https://halshs.archives-ouvertes.fr/halshs-02557524v1/file/craup-3334.pdf",
    file="data/raw/docs/hal_craup_3334_rer_a/craup-3334.pdf", language="fr", republishable="non")
WP_SAINT_MAUR = dict(
    source_id="wikipedia_fr:Gare de Saint-Maur - Créteil",
    source_url="https://fr.wikipedia.org/wiki/Gare_de_Saint-Maur_-_Créteil",
    file="data/raw/wikipedia/fr/Gare de Saint-Maur - Créteil.html", language="fr", republishable="yes")
WP_SGL = dict(
    source_id="wikipedia_fr:Gare de Saint-Germain-en-Laye",
    source_url="https://fr.wikipedia.org/wiki/Gare_de_Saint-Germain-en-Laye",
    file="data/raw/wikipedia/fr/Gare de Saint-Germain-en-Laye.html", language="fr", republishable="yes")
WP_LINE_A = dict(
    source_id="wikipedia_fr:Ligne A du RER d'Île-de-France",
    source_url="https://fr.wikipedia.org/wiki/Ligne_A_du_RER_d'Île-de-France",
    file="data/raw/wikipedia/fr/Ligne A du RER d'Île-de-France.html", language="fr", republishable="yes")
WP_VDF_FR = dict(
    source_id="wikipedia_fr:Gare du Val de Fontenay",
    source_url="https://fr.wikipedia.org/wiki/Gare_du_Val_de_Fontenay",
    file="data/raw/wikipedia/fr/Gare du Val de Fontenay.html", language="fr", republishable="yes")
WP_VDF_OF = dict(
    source_id="wikipedia_de:Bahnhof Val de Fontenay",
    source_url="https://de.wikipedia.org/wiki/Bahnhof_Val_de_Fontenay",
    file="data/raw/wikipedia/de/Bahnhof Val de Fontenay.html", language="de", republishable="yes")
D92 = dict(
    source_id="defense92_rer_a_50ans",
    source_url="https://defense-92.fr/transports/il-y-a-cinquante-ans-la-ratp-mettait-la-defense-a-quatre-minutes-de-letoile-63804",
    file="data/raw/docs/defense92_rer_a_50ans/defense92_63804.html", language="fr", republishable="non")
AFGC_CNIT = dict(
    source_id="afgc_gare_cnit_2017",
    source_url="https://afgc.asso.fr/app/uploads/2017/04/5-3-Le-projet-de-gare-RER-sous-le-CNIT.pdf",
    file="data/raw/docs/afgc_gare_cnit_2017/afgc_5-3_gare_cnit.pdf", language="fr", republishable="non")


def tf(num: str) -> dict:
    d = num[:2]
    return dict(source_id="tunnels_ferroviaires_fiches_v4ra",
                source_url=f"https://www.tunnels-ferroviaires.org/fiches/tu{d}/{num}.pdf",
                file=f"data/raw/docs/tunnels_ferroviaires_fiches/{num}.pdf", language="fr", republishable="non")


NOTE_TF = ("« Altitude moyenne » d'ouvrage d'un inventaire d'amateurs (CC BY-NC-ND), arrondie au mètre, objet et "
           "référentiel non dits (rail probable). Le lot rer a relevé deux fiches du même site en désaccord d'environ "
           "10 m avec Wikipédia (Austerlitz, Bibliothèque F. Mitterrand) : sigma porté à 5 m, confiance 0,4.")

# ---------------------------------------------------------------- ancrages
ANCHORS = [
    dict(station="Auber", station_id="auber", proposed_entity="auber_gare_rer_a", measured_object="unknown",
         depth_m=30, datum="rue (« centre-ville »)", state="existing", resolution=0.5, sigma=5.0, evidence="text",
         quote="this 30-metre underneath the busy city centre", page=None, confidence=0.5, src=WP_AUBER_2021,
         note=("Version de juillet 2021 de l'article anglais (instantané Wayback) ; la phrase a disparu de la version "
               "actuelle. Elle porte sur la cavité excavée (40 m de large, 20 m de haut, 250 m de long) : on ne sait "
               "pas si les 30 m désignent le radier, la clé ou le niveau des voies. Sigma 5 m (hauteur de la cavité). "
               "Référence de l'article : Gérondeau, La saga du RER, p. 33 (non consulté).")),
    dict(station="Nation", station_id="nation", proposed_entity="nation_gare_rer_a", measured_object="unknown",
         depth_m=25, datum="place de la Nation", state="existing", resolution=0.5, sigma=2.5, evidence="text",
         quote="Elle se situe à 25 m de profondeur", page=None, confidence=0.6, src=WP_NATION_2016,
         note=("Version de mars 2016 de l'article français (instantané Wayback) ; absente de la version de 2011 et de la "
               "version actuelle. « Elle » = la gare. Objet non dit.")),
    dict(station="Nation", station_id="nation", proposed_entity="nation_gare_rer_a", measured_object="platform",
         depth_m=26, datum="street", state="existing", resolution=0.5, sigma=1.0, evidence="text",
         quote="26 mètres de dénivelé à franchir entre la rue et les quais", page=11, confidence=0.8, src=HAL_NATION,
         note=("Article de recherche (Labrunye et Lescure, 2020), page 11 du PDF. Même phrase déjà relevée en fait par le "
               "documentaliste (hal_craup_3334_rer_a_p11_1) ; promue ici en ancrage car objet (quais) et repère (rue) "
               "sont dits. Cohérent avec les 25 m de l'ancrage précédent.")),
    dict(station="Saint-Maur - Créteil", station_id="saint_maur_creteil", proposed_entity="saint_maur_creteil_quais_rer_a",
         measured_object="platform", altitude_ngf_m=44.40, datum="NGF", state="existing", resolution=0.005, sigma=0.3,
         evidence="text", quote="le RER A dont ses quais se situent à 44.40NGF", page=None, confidence=0.8, src=WP_SAINT_MAUR,
         note=("Citation, dans une note de Wikipédia, de l'avant-projet du maître d'ouvrage de la ligne 15 Sud (SGP, livret 2, "
               "gares de Noisy-Champs à Vitry Centre), qui ajoute « soit + 5m80 par rapport au niveau RDC » : quais "
               "au-dessus du sol (remblai), pas en souterrain. Le document original est sur iledefrance-mobilites.fr, "
               "fermé aux automates (robots.txt en 403) : non vérifié à la source, sigma 0,3. L'infobox « Quai : 44 m » "
               "a la même origine et n'est pas comptée.")),
    dict(station="Saint-Germain-en-Laye", station_id=None, proposed_entity="saint_germain_en_laye_gare_rer_a",
         measured_object="unknown", altitude_ngf_m=82, datum="altitude (référentiel non dit)", state="existing",
         resolution=0.5, sigma=2.5, evidence="text",
         quote="Établie à 82 mètres d'altitude, la gare en impasse et souterraine", page=None, confidence=0.5, src=WP_SGL,
         note=("Phrase type « Situation ferroviaire » de Wikipédia FR ; Wikidata P2044 (Q2582793) porte 82 m, même origine. "
               "Objet non dit (rail, quai ou sol de la gare). Gare hors de l'emprise du modèle (pas de station_id dans "
               "rail_stations.parquet).")),
    dict(station="Saint-Germain-en-Laye", station_id=None, proposed_entity="saint_germain_en_laye_gare_rer_a",
         measured_object="unknown", altitude_ngf_m=78, datum="altitude moyenne d'ouvrage", state="existing",
         resolution=0.5, sigma=5.0, evidence="text", quote="Altitude moyenne : 78 m", page=1, confidence=0.4,
         src=tf("78551.6"),
         note="Fiche 78551.6 « Galerie de la Gare » (faux tunnel de 400 m = gare souterraine). Diverge de 4 m avec la ligne précédente (82 m) : les deux sont gardées. " + NOTE_TF),
    dict(station="Vincennes", station_id="vincennes", proposed_entity="vincennes_gare_rer_a", measured_object="unknown",
         altitude_ngf_m=43, datum="altitude moyenne d'ouvrage", state="existing", resolution=0.5, sigma=5.0,
         evidence="text", quote="Altitude moyenne : 43 m", page=1, confidence=0.4, src=tf("94080.1"),
         note="Fiche 94080.1 « Galerie de Vincennes » : faux tunnel anti-bruit puis la gare souterraine de Vincennes. " + NOTE_TF),
    dict(station="Fontenay-sous-Bois", station_id="fontenay_sous_bois", proposed_entity="fontenay_sous_bois_gare_rer_a",
         measured_object="unknown", altitude_ngf_m=55, datum="altitude moyenne d'ouvrage", state="existing",
         resolution=0.5, sigma=5.0, evidence="text", quote="Altitude moyenne : 55 m", page=1, confidence=0.4,
         src=tf("94033.3"),
         note="Fiche 94033.3 « Galerie de Fontenay Gare » : dessous du bâtiment de la gare et d'un parking. " + NOTE_TF),
    dict(station="Nogent-sur-Marne", station_id="nogent_sur_marne", proposed_entity="nogent_sur_marne_gare_rer_a",
         measured_object="unknown", altitude_ngf_m=53, datum="altitude moyenne d'ouvrage", state="existing",
         resolution=0.5, sigma=5.0, evidence="text", quote="Altitude moyenne : 53 m", page=1, confidence=0.4,
         src=tf("94052.1"),
         note="Fiche 94052.1 « Galerie de Nogent » : dessous du bâtiment de la gare et ses accès. " + NOTE_TF),
    dict(station="La Varenne - Chennevières", station_id="la_varenne_chennevieres",
         proposed_entity="la_varenne_chennevieres_gare_rer_a", measured_object="unknown", altitude_ngf_m=41,
         datum="altitude moyenne d'ouvrage", state="existing", resolution=0.5, sigma=5.0, evidence="text",
         quote="Altitude moyenne : 41 m", page=1, confidence=0.4, src=tf("94068.2"),
         note="Fiche 94068.2 « Galerie de la Varenne Saint Hilaire » : dessous du bâtiment de la gare et d'un parking. " + NOTE_TF),
]

# ---------------------------------------------------------------- faits
FACTS = [
    dict(src=WP_AUBER_2021, type="dimension", quantity="width_cavity_excavated", value=40, resolution=0.5, sigma=0.5,
         quote="excavate a cavity 40-metre wide, 20-metre high and 250-metre long", confidence=0.6,
         note="Auber (RER A) : cavité excavée pour la gare (version 2021 de l'article anglais). Entité proposée : auber_gare_rer_a."),
    dict(src=WP_AUBER_2021, type="dimension", quantity="height_cavity_excavated", value=20, resolution=0.5, sigma=0.5,
         quote="excavate a cavity 40-metre wide, 20-metre high and 250-metre long", confidence=0.6,
         note="Auber : hauteur de la cavité ; donne l'ordre de grandeur de l'incertitude sur l'objet des « 30 m » (ancrage v4_ra_001)."),
    dict(src=WP_AUBER_2021, type="dimension", quantity="length_cavity_excavated", value=250, resolution=0.5, sigma=0.5,
         quote="excavate a cavity 40-metre wide, 20-metre high and 250-metre long", confidence=0.6, note="Auber."),
    dict(src=WP_AUBER_2021, type="dimension", quantity="width_hall_of_trains", value=24, resolution=0.5, sigma=0.5,
         quote="To build the 225-metre long, 24-metre wide train hall", confidence=0.6,
         note="Auber : salle des trains de 225 m sur 24 m, surmontée d'une salle des billets plus grande."),
    dict(src=WP_AUBER_2021, type="dimension", quantity="height_abutments_escalators", value=10, resolution=0.5,
         sigma=0.5, quote="a 7-metre thick, 10-metre high abutment of concrete", confidence=0.6,
         note="Auber : culées de béton latérales qui contiennent les escaliers mécaniques entre les deux niveaux (dénivelé quai - salle de l'ordre de 10 m, déduit, non cité)."),
    dict(src=WP_NATION_2016, type="dimension", quantity="width_at_floor_level_of_platforms", value=36.4, resolution=0.05,
         sigma=0.05, quote="pour une largeur au niveau des quais de 36,4 m", confidence=0.6,
         note="Nation (RER A), version 2016 de l'article français ; quais de 228 m."),
    dict(src=D92, type="dimension", quantity="height_rail_station_five_floor_levels", value=27, resolution=0.5, sigma=0.5,
         quote="une hauteur de 27 mètres pour cinq niveaux", confidence=0.6,
         note="La Défense, gare RATP du RER A (Vicariot) : 225 m x 65 m x 27 m, cinq niveaux, quais au niveau le plus bas. Hauteur de l'ouvrage, pas une profondeur sous la dalle. Entité proposée : def_gare_rer_a."),
    dict(src=D92, type="floor_level", quantity="floor_level_platforms", value=None, unit=None, resolution=None, sigma=None,
         quote="Au niveau le plus bas on retrouve les deux quais centraux", confidence=0.7,
         note="La Défense (RER A) : quais au plus bas des cinq niveaux."),
    dict(src=D92, type="depth", quantity="depth_shaft_worksite", value=24, resolution=0.5, sigma=2.5,
         quote="est réalisé un puits profond de vingt-quatre mètres", confidence=0.5,
         note="La Défense : puits de descente du bouclier (1962). Wikipédia FR dit 23 m (fait chasseur_rer_f14) : deux valeurs gardées. Entité proposée : def_puits_chantier_rer_a."),
    dict(src=D92, type="depth", quantity="depth_shaft_visite_1965", value=30, resolution=0.5, sigma=5,
         quote="descendre dans le puits de trente mètres par un ascenseur", confidence=0.3,
         note="Visite du général de Gaulle, 9 janvier 1965, chantier côté Défense : puits non identifié (peut-être le même que le précédent)."),
    dict(src=D92, type="dimension", quantity="opening_vault", value=21, resolution=0.5, sigma=0.5,
         quote="une grande voûte mince de vingt-et-un mètres d'ouverture", confidence=0.7,
         note="Charles de Gaulle - Étoile (RER A, Dufau) : voûte de 21 m, gare de 225 m, deux quais de 7 m. Entité proposée : etoile_gare_rer_a."),
    dict(src=D92, type="dimension", quantity="inner_section_caissons_seine", value=8.9, resolution=0.005, sigma=0.005,
         quote="8,90 mètres sur 6,20 mètres de section intérieure", confidence=0.6,
         note="Traversée de la Seine à Neuilly : sept caissons immergés (21 à 35 m de long), foncés jusqu'au toit des sables du Cuisien ; aucune cote publiée. Entité proposée : rer_a_traversee_seine_neuilly."),
    dict(src=WP_LINE_A, type="floor_level", quantity="floor_level_platforms_rer_a", value=None, unit=None, resolution=None, sigma=None,
         quote="cinq niveaux, le plus bas accueillant les deux voies", confidence=0.7,
         note="Gare de Lyon (gare souterraine RATP/SNCF sous la cour de Bercy, 315 m x 41 m) : voies et quai central du RER A au plus bas des cinq niveaux. Entité proposée : gdl_gare_souterraine_rer."),
    dict(src=WP_VDF_FR, type="depth", quantity="altitude_platforms_rer_e", value=62, resolution=0.5, sigma=2.5,
         quote="Établis à 62 m d'altitude, les quais de la gare SNCF", confidence=0.5,
         note="Val de Fontenay : quais du RER E (pas du RER A). Utile avec le fait suivant (RER A un niveau plus bas)."),
    dict(src=WP_VDF_OF, type="floor_level", quantity="relative_floor_level_rer_a_rer_e", value=None, unit=None, resolution=None,
         sigma=None, quote="haben ihre Bahnsteige eine Etage höher", confidence=0.6,
         note="Val de Fontenay : les quais du RER E (branche E4) sont un étage au-dessus de ceux du RER A."),
    dict(src=AFGC_CNIT, page=12, type="floor_level", quantity="section_rail_station_rer_a_and_eole", value=None, unit=None,
         resolution=None, sigma=None, evidence="observation_image", quote="Gare RER A existante", confidence=0.5,
         note="La Défense : coupe longitudinale sans cote ; la gare RER A existante est à gauche, ses quais nettement au-dessus du niveau des quais d'Eole sous le CNIT. Aucune valeur chiffrée."),
]
for num, display_name, ent in [("94033.2", "Val de Fontenay (tunnel puis gare)", "val_de_fontenay_rer_a"),
                      ("93051.1", "Noisy-le-Grand - Mont d'Est (tunnel puis gare)", "noisy_le_grand_mont_dest"),
                      ("94067.1", "Saint-Mandé (faux tunnel)", None),
                      ("94033.1", "Galerie des Charmes, Fontenay-sous-Bois", None),
                      ("94068.1", "Parc de Saint-Maur (passage supérieur)", "le_parc_de_saint_maur"),
                      ("94017.3", "Tunnel de Champigny", None),
                      ("94015.2", "Tunnel de la Garenne, Bry-sur-Marne", None),
                      ("78481.1", "Tunnel de Saint-Germain (Le Pecq)", None),
                      ("78551.4", "Galerie des Parterres Ouest, Saint-Germain-en-Laye", None),
                      ("92050.1", "Galerie de la Folie, Nanterre", None),
                      ("77337.1", "Galerie de la gare souterraine de Noisiel", None)]:
    alt = re.search(r"Altitude moyenne :\s*(\d+) m", text(f"data/raw/docs/tunnels_ferroviaires_fiches/{num}.pdf", 1)).group(1)
    FACTS.append(dict(src=tf(num), page=1, type="depth", quantity="mean_altitude_structure", value=int(alt),
                      resolution=0.5, sigma=5, quote=f"Altitude moyenne : {alt} m", confidence=0.3,
                      note=f"RER A, fiche {num} : {display_name}." + (f" Station du modèle : {ent}." if ent else "") +
                      " Altitude moyenne arrondie, objet non dit ; gardée en fait (ouvrage, pas gare, ou gare dans un ouvrage plus long)."))


def main() -> int:
    s = grounds()
    errors = 0
    lines = []
    for i, a in enumerate(ANCHORS, 1):
        src = a.pop("src")
        cit = a["quote"]
        if len(cit.split()) > 12 or _norm(cit) not in text(src["file"], a.get("page")):
            print("CITATION ABSENTE", i, cit); errors += 1
        r = {"id": f"v4_ra_{i:03d}", "station": a["station"], "station_id": a["station_id"], "line": "RER A",
             "entity": None, "proposed_entity": a["proposed_entity"], "measured_object": a["measured_object"]}
        for k in ("depth_m", "altitude_ngf_m"):
            if k in a:
                r[k] = a[k]
        r.update({k: a[k] for k in ("datum", "state", "resolution", "sigma", "evidence", "quote")})
        r.update(source_url=src["source_url"], source_id=src["source_id"], file=src["file"],
                 sha256_file=sha(src["file"]), page=a["page"], language=src["language"],
                 republishable=src["republishable"], ground_ign_ngf_m=s.get(a["station_id"]), confidence=a["confidence"],
                 note=a["note"])
        lines.append(r)
    facts = []
    for i, f in enumerate(FACTS, 1):
        src = f.pop("src")
        cit = f["quote"]
        if len(cit.split()) > 12 or _norm(cit) not in text(src["file"], f.get("page")):
            print("CITATION ABSENTE fait", i, cit); errors += 1
        facts.append({"id": f"v4_ra_f{i:03d}", "source_id": src["source_id"], "source_url": src["source_url"],
                      "file": src["file"], "page": f.get("page"), "state": "existing", "type": f["type"],
                      "entities": [], "quantity": f["quantity"], "value": f["value"], "unit": f.get("unit", "m"),
                      "resolution": f["resolution"], "sigma": f["sigma"], "evidence": f.get("evidence", "text"),
                      "quote": cit, "language": src["language"], "republishable": src["republishable"],
                      "confidence": f["confidence"], "note": f["note"]})
    if errors:
        print(errors, "erreur(s) : rien n'est écrit"); return 1
    with open(OUTPUT / "v4_rer_a.jsonl", "w") as fh:
        for r in lines:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(OUTPUT / "v4_rer_a_faits.jsonl", "w") as fh:
        for r in facts:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(lines), "ancrages,", len(facts), "faits, 0 erreur de citation")
    return 0


if __name__ == "__main__":
    sys.exit(main())
