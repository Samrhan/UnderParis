"""Batch v4_m08_m10 (Depth Hunter, wave 4): writes and checks the anchors and the facts.
Usage: uv run python data/interim/depth-hunter/v4_m08_m10_construire.py
"""
import hashlib, html, json, re
from pathlib import Path

R = Path(__file__).resolve().parents[3]
D = R / "data/interim/depth-hunter"
TM = "archiveorg_la-technique-moderne-vol-3"
TM_URL = "https://archive.org/details/la-technique-moderne-vol-3"
TM_PL = f"data/raw/{TM}/page_n234.jpg"
TM_TXT = f"data/raw/{TM}/page_n232.jpg"
BU = "archiveorg_the-builder-london-100"
BU_URL = "https://archive.org/details/the-builder-london-100"
BU_P = f"data/raw/{BU}/page_n762.jpg"
REP = "nivellement de l'époque (non converti ; étiage de la Seine au pont Mirabeau = 27,00 sur la même figure)"

def wp(lg, title):
    return {"source_id": f"wikipedia_{lg}", "file": f"data/raw/wikipedia/{lg}/{title}.html",
            "source_url": f"https://{lg}.wikipedia.org/wiki/" + title.replace(" ", "_"), "language": lg,
            "republishable": "oui (CC BY-SA 4.0, attribution)"}

anchors = [
 dict(id="v4_m10_001", station_id="mirabeau", station="Mirabeau", line="M10", entity="st_mirabeau_m10",
      measured_object="rail", altitude_ngf_m=27.00, datum_altitude=REP, state="projected", resolution=0.005, sigma=1.0,
      evidence="elevation_on_plan", quote="Niveau du rail 27.00",
      page="t. III, n° 4 (avril 1911), pl. II, fig. 2 (vue n234 de archive.org)",
      source_id=TM, source_url=TM_URL, file=TM_PL, language="fr", republishable="non (licence non indiquée)", confidence=0.6,
      check_quote="lu sur l'image native (17249 x 7106 px), découpes agrandies ; libellé de ligne du tableau + cote",
      note=("Ligne 8 Auteuil-Opéra (tronçon repris par la ligne 10 en 1937), profil longitudinal du 3e lot. Palier à 0 ‰ "
            "de 72,40 m (50 + 22,40) à la cote 27,00, depuis K1.834,50 marqué « RUE MIRABEAU » (symbole d'axe) : interprété "
            "comme la station Mirabeau. Contrôle : 27,00 - 0,040 x 306,25 = 14,75 (point bas sous la Seine, écrit) puis "
            "14,75 + 0,040 x 263,75 = 25,30 (écrit) : chaîne exacte. Terrain naturel écrit 35,77 et 35,24 (sol du modèle "
            "33,60 au point de la station : écart de 2 m, position du palier par rapport à l'objet OSM non vérifiée). "
            "Sigma = projet 0,5 + attribution à la station 0,5 + repère ancien. La station est à voie unique "
            "(direction Austerlitz) ; The Builder 1911 dit les deux voies au même niveau côté Seine et décalées de 3 m à "
            "l'autre bout : la cote vaut pour le côté Seine.")),
 dict(id="v4_m10_002", station_id="javel_andre_citroen", station="Javel - André Citroën", line="M10",
      entity="st_javel_andre_citroen_m10", measured_object="rail", altitude_ngf_m=25.30, datum_altitude=REP, state="projected",
      resolution=0.005, sigma=1.0, evidence="elevation_on_plan", quote="Niveau du rail 25.30",
      page="t. III, n° 4 (avril 1911), pl. II, fig. 2 (vue n234 de archive.org)",
      source_id=TM, source_url=TM_URL, file=TM_PL, language="fr", republishable="non (licence non indiquée)", confidence=0.65,
      check_quote="lu sur l'image native, découpes agrandies ; cote écrite deux fois (début du palier et fin du 3e lot)",
      note=("Fin de la rampe de 40 ‰ (263,75 m) depuis le point bas 14,75 : palier à 0 ‰ à la cote 25,30 de 30 m jusqu'à "
            "« Fin du 3e lot K2.579,50 », puis palier 0 continué jusqu'à l'axe marqué « RUE DE JAVEL » à K2.618,50 "
            "(station « Rue de Javel » du texte, actuelle Javel - André Citroën). La cote est donc à 39 m de l'axe, sur le "
            "palier de la station. Terrain naturel écrit 31,25 et 31,89 (sol du modèle 32,33) : rail à 6-7 m sous le sol. "
            "Station construite à ciel ouvert (The Builder 1911, p. 515).")),
]
for a in anchors:
    a["ground_ngf_m_model"] = None

facts = []
def fact(**k):
    k.setdefault("means", None); k.setdefault("from", None); k.setdefault("to", None)
    facts.append(k)

base_tm = dict(source_id=TM, source_url=TM_URL, language="fr", republishable="non (licence non indiquée)",
               page="t. III, n° 4 (avril 1911), pl. II, fig. 2 (vue n234)", file=TM_PL)
fact(id="v4_f001", **base_tm, state="projected", type="floor_level", entities=["ouv_m10_traversee_seine_mirabeau"], lines=["M10"],
     quantity="cote du rail au point bas sous la Seine (palier de 75 m)", value=14.75, unit="m", resolution=0.005, sigma=0.5,
     evidence="elevation_on_plan", quote="14.75", confidence=0.8, datum_altitude=REP,
     note="Palier 0 ‰ sur 75,00 m dans les caissons, sous le lit (terrain 20,85 à 23,15 écrit ; étiage 27,00). Vaut ancrage d'ouvrage entre Mirabeau et Javel.")
fact(id="v4_f002", **base_tm, state="projected", type="dimension", entities=["ouv_m10_traversee_seine_mirabeau"], lines=["M10"],
     quantity="pente de la descente Mirabeau -> Seine (longueur 306,25 m)", value=40, unit="‰", resolution=0.5, sigma=0.5,
     evidence="elevation_on_plan", quote="40 306.25", confidence=0.8, note="Ligne « Paliers, pentes et rampes » du tableau.")
fact(id="v4_f003", **base_tm, state="projected", type="dimension", entities=["ouv_m10_traversee_seine_mirabeau"], lines=["M10"],
     quantity="rampe Seine -> Javel (longueur 263,75 m)", value=40, unit="‰", resolution=0.5, sigma=0.5,
     evidence="elevation_on_plan", quote="40 263.75", confidence=0.8, note="Ligne « Paliers, pentes et rampes » du tableau.")
base_tmt = dict(base_tm, page="t. III, n° 4 (avril 1911), p. 215 (vue n232)", file=TM_TXT)
fact(id="v4_f004", **base_tmt, state="projected", type="floor_level", entities=["ouv_m10_traversee_seine_mirabeau"], lines=["M10"],
     quantity="cote de l'extrados du souterrain en tube sous la voie des Invalides à Versailles (RER C)", value=23.13, unit="m",
     resolution=0.005, sigma=0.5, evidence="text", quote="projeté respectivement à 23m,13 et 17m,37", confidence=0.8, datum_altitude=REP,
     note="À l'intersection de l'axe du métro et de l'axe de la voie ferrée, quai de Javel (rive gauche). Citation lue sur l'image (« 23m,13 » avec m en exposant).")
fact(id="v4_f005", **base_tmt, state="projected", type="floor_level", entities=["ouv_m10_traversee_seine_mirabeau"], lines=["M10"],
     quantity="cote du radier du souterrain en tube sous la voie des Invalides à Versailles (RER C)", value=17.37, unit="m",
     resolution=0.005, sigma=0.5, evidence="text", quote="projeté respectivement à 23m,13 et 17m,37", confidence=0.8, datum_altitude=REP,
     note="Même point que v4_f004. Le rail y est à environ 18 m (radier + 0,7 environ) : cohérent avec la rampe de 40 ‰ depuis 14,75.")
fact(id="v4_f006", **base_tmt, state="existing", type="floor_level", entities=[], lines=["M10"],
     quantity="cote des rails de la ligne des Invalides à Versailles (RER C) au croisement", value=28.90, unit="m",
     resolution=0.05, sigma=0.1, evidence="text", quote="les rails sont aux cotes 28,95 et 28,85", confidence=0.8, datum_altitude=REP,
     value_min=28.85, value_max=28.95, note="Milieu des deux cotes (voie en courbe). Garde au-dessus de l'extrados du métro : 5,8 m environ.")
fact(id="v4_f007", **base_tmt, state="existing", type="floor_level", entities=[], lines=["M10"],
     quantity="étiage de la Seine au pont Mirabeau", value=27.00, unit="m", resolution=0.5, sigma=0.5,
     evidence="text", quote="L'étiage de la Seine au pont Mirabeau est à la cote 27.00", confidence=0.7, datum_altitude=REP,
     note="« environ » dans le texte : résolution 0,5. Sert à rattacher le repère des cotes du profil.")
base_bu = dict(source_id=BU, source_url=BU_URL, language="en", republishable="non (licence non indiquée)",
               page="The Builder, 28 avril 1911, p. 515 (vue n762)", file=BU_P)
fact(id="v4_f008", **base_bu, state="existing", type="floor_level", entities=["st_mirabeau_m10", "st_eglise_d_auteuil_m10"], lines=["M10"],
     quantity="décalage vertical des deux voies à l'extrémité de la station Mirabeau côté Auteuil", value=3, unit="m",
     resolution=0.5, sigma=0.5, evidence="text", quote="are 3 metres apart vertically at the other end", confidence=0.7,
     note="Les deux voies sont au même niveau côté Seine ; la voie de droite (vers Église d'Auteuil) est remontée près de la surface pour ménager les fondations de l'église.")
fact(id="v4_f009", **base_bu, state="existing", type="dimension", entities=[], lines=["M8", "M10"],
     quantity="hauteur des naissances de voûte au-dessus du rail (station type à deux voies, ligne Auteuil-Opéra)", value=2, unit="m",
     resolution=0.5, sigma=0.5, evidence="text", quote="at the springings, which are 2 metres above rail level", confidence=0.7,
     note="Même texte : largeur 12,50 m aux naissances, flèche 3,40 m, voûte de 0,65 m à la clé : sous-face de la clé à environ 5,4 m et extrados à environ 6,05 m au-dessus du rail.")
fact(id="v4_f010", **base_bu, state="existing", type="dimension", entities=[], lines=["M8", "M10"],
     quantity="profondeur de la face supérieure du radier sous le rail (station type, ligne Auteuil-Opéra)", value=0.70, unit="m",
     resolution=0.005, sigma=0.05, evidence="text", quote="the invert, 0·70 metres below rail level, is 0·60 metres thick", confidence=0.7,
     note="Radier de 0,60 m : sous-face à 1,30 m sous le rail. Sert à passer d'une cote de radier à une cote de rail.")

# vertical order (Wikipedia text)
O = [
 ("v4_f011", "fr", "Ligne 8 du métro de Paris", ["M8", "M9"], ["st_richelieu_drouot_m8", "st_richelieu_drouot_m9"],
  "ligne 8 au-dessus de la ligne 9 dans l'ouvrage commun des Grands Boulevards", "où la ligne 8 se situe au-dessus de la ligne 9",
  "À partir de Richelieu - Drouot (vers l'est) jusqu'à République."),
 ("v4_f012", "fr", "Grands Boulevards (métro de Paris)", ["M8", "M9"], ["st_grands_boulevards_m8", "st_grands_boulevards_m9"],
  "quais de la ligne 9 sous ceux de la ligne 8", "ceux de la ligne 9, disposés en dessous", "Ligne 8 sous voûte elliptique, ligne 9 sous plafond horizontal en béton armé."),
 ("v4_f013", "de", "Bonne Nouvelle (Métro Paris)", ["M8", "M9"], ["st_bonne_nouvelle_m8", "st_bonne_nouvelle_m9"],
  "ligne 8 au niveau supérieur", "wobei die Linie 8 die obere Ebene nutzt", "Stations des lignes 8 et 9 superposées dans le même alignement."),
 ("v4_f014", "de", "Strasbourg – Saint-Denis (Métro Paris)", ["M8", "M9"], ["st_strasbourg_saint_denis_m8", "st_strasbourg_saint_denis_m9"],
  "ligne 9 au niveau le plus bas", "wobei die Linie 9 die unterste Ebene nutzt", "Ordre de haut en bas : ligne 4, ligne 8, ligne 9 (phrase voisine : « Linie 4 (oben) … (Mitte und unten) »)."),
 ("v4_f015", "fr", "Strasbourg - Saint-Denis (métro de Paris)", ["M8", "M9", "M4"], ["st_strasbourg_saint_denis_m8", "st_strasbourg_saint_denis_m9", "st_strasbourg_saint_denis_m4"],
  "lignes 8 et 9 sous la ligne 4", "franchissent la ligne 4 perpendiculairement et par en dessous", None),
 ("v4_f016", "de", "Grands Boulevards (Métro Paris)", ["M8", "M9"], ["st_grands_boulevards_m8", "st_grands_boulevards_m9"],
  "ligne 9 au niveau inférieur", "wobei die Linie 9 die untere Ebene nutzt", None),
 ("v4_f017", "fr", "Ligne 9 du métro de Paris", ["M9", "RERA"], [], "ligne 9 au-dessus du RER A sous le boulevard Haussmann",
  "au-dessus de la ligne A du RER", "Secteur Saint-Augustin - Havre-Caumartin - Chaussée d'Antin."),
 ("v4_f018", "fr", "Ligne 9 du métro de Paris", ["M9", "M12"], [], "ligne 9 au-dessus du tunnel de la ligne 12 (boulevard Haussmann)",
  "puis au-dessus du tunnel de la ligne 12", "Même phrase, juste avant : la ligne 9 « passe sous la ligne 3 » (ordre M3 > M9 > M12 sous le boulevard Haussmann, vers Havre-Caumartin)."),
 ("v4_f019", "fr", "Ligne 9 du métro de Paris", ["M9", "M3", "M11", "M5"], ["st_republique_m9"], "ligne 9 au-dessus des lignes 3 et 11, sous la ligne 5 à République",
  "La ligne passe au-dessus des lignes 3 et 11 , puis sous", "Suite de la phrase : « … puis sous la ligne 5 dont le tracé est parallèle »."),
 ("v4_f020", "fr", "Ligne 8 du métro de Paris", ["M8", "M12"], ["st_madeleine_m8"], "ligne 8 au-dessus de la ligne 12 avant Madeleine",
  "puis au-dessus de la ligne 12 , pour atteindre Madeleine", None),
 ("v4_f021", "fr", "Ligne 8 du métro de Paris", ["M8"], ["st_la_motte_picquet_grenelle_m8"], "quai direction Balard sous le quai direction Créteil",
  "le quai en direction de Balard se situe au-dessous", "La Motte-Picquet - Grenelle, quais décalés."),
 ("v4_f022", "en", "Paris Métro Line 10", ["M10", "M8"], ["st_la_motte_picquet_grenelle_m10"], "demi-station direction Boulogne au-dessus du quai direction Balard",
  "an adjacent half station located above the remaining platform", "La Motte-Picquet - Grenelle."),
 ("v4_f023", "en", "Paris Métro Line 10", ["M10", "M9"], ["st_michel_ange_auteuil_m10"], "voie 2 de la ligne 10 au-dessus des voies de la ligne 9",
  "tracks 2 of the line pass above tracks of line 9", "Avant Michel-Ange - Auteuil."),
 ("v4_f024", "de", "Métrolinie 8 (Paris)", ["M8"], ["st_commerce_m8"], "voies sur deux étages sous la rue du Commerce",
  "man behalf sich mit Gleisen auf 2 Etagen", "Au sud de La Motte-Picquet - Grenelle (rue large de 12 m)."),
]
TXT = {}
def text(f):
    if f not in TXT:
        x = (R / f).read_text(errors="ignore")
        x = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", x)
        x = html.unescape(re.sub(r"<[^>]+>", " ", x))
        TXT[f] = re.sub(r"\s+", " ", x)
    return TXT[f]
for i, lg, t, lines, ent, g, cit, note in O:
    s = wp(lg, t)
    fact(id=i, **s, page=None, state="existing", type="floor_level", entities=ent, lines=lines, quantity="ordre vertical : " + g,
         value=None, unit=None, resolution=None, sigma=None, evidence="text", quote=cit, confidence=0.8,
         note=note or "")

# checks
for r in anchors + facts:
    assert len(r["quote"].split()) <= 12, r["id"]
    assert (R / r["file"]).exists(), r["file"]
    if r.get("sigma") is not None and r.get("resolution") is not None:
        assert r["sigma"] >= r["resolution"], r["id"]
    if r["source_id"].startswith("wikipedia"):
        assert r["quote"] in text(r["file"]), (r["id"], r["quote"])
        r["check_quote"] = "citation retrouvée mot pour mot dans le fichier en cache"
    elif "controle_citation" not in r:
        r["check_quote"] = "citation lue sur l'image de la page"
    sh = (R / (r["file"] + ".sha256"))
    r["sha256_file"] = sh.read_text().split()[0] if sh.exists() else None
ids = [r["id"] for r in anchors + facts]
assert len(ids) == len(set(ids))
import pandas as pd
st = pd.read_parquet(R / "data/interim/model/rail_stations.parquet")
for a in anchors:
    m = st[(st.station_id == a["station_id"]) & (st.line == a["line"])]
    assert len(m) == 1, a["station_id"]
    a["ground_ngf_m_model"] = round(float(m.ground.iloc[0]), 2)
(D / "v4_m08_m10.jsonl").write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in anchors))
(D / "v4_m08_m10_faits.jsonl").write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in facts))
print(len(anchors), "ancrages ;", len(facts), "facts")
