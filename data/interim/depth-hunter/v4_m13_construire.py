"""Batch v4_m13 (Depth Hunter, wave 4, line 13): writes and checks the anchors and the facts.
Usage: .venv/bin/python data/interim/depth-hunter/v4_m13_construire.py
Automatic check: each quote taken from a cached text or HTML file is searched for word for word
(normalized spaces); the quotes read from an image carry controle_citation = "lue sur l'image".
"""
import hashlib, html, json, re
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[3]
D = R / "data/interim/depth-hunter"
LINE = "M13"

ST = pd.read_parquet(R / "data/interim/model/rail_stations.parquet")
ST = ST[ST.line == LINE].set_index("station_id")


def sha(rel):
    p = R / rel
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() and p.is_file() else None


def wp(lg, title):
    return {"source_id": f"wikipedia_{lg}", "file": f"data/raw/wikipedia/{lg}/{title}.html",
            "source_url": f"https://{lg}.wikipedia.org/wiki/" + title.replace(" ", "_"), "language": lg,
            "republishable": "oui (CC BY-SA 4.0, attribution)"}


SOYER = {"source_id": "archiveorg_biostor-271366", "language": "fr", "republishable": "non (licence non indiquée)",
         "source_url": "https://archive.org/details/biostor-271366",
         "file": "data/raw/archiveorg_biostor-271366/biostor-271366_djvu.txt"}
RE16 = "archiveorg_la-revue-electrique-vol-16"
REVEL = {"source_id": RE16, "language": "fr", "republishable": "non (licence non indiquée)",
         "source_url": "https://archive.org/details/la-revue-electrique-vol-16"}
MSIC = {"source_id": "archiveorg_mmoires92frangoog", "language": "fr", "republishable": "non (licence non indiquée)",
        "source_url": "https://archive.org/details/mmoires92frangoog"}
LOTI = {"source_id": "vie_publique_cgedd_loti_m13", "language": "fr", "republishable": "non (licence non indiquée)",
        "source_url": "https://www.vie-publique.fr/files/rapport/pdf/184000454.pdf",
        "file": "data/raw/vie_publique_cgedd_loti_m13/184000454.pdf"}
DP98 = {"source_id": "commons_an_ratp_dp_m13_1998", "language": "fr", "republishable": "oui (CC0, Archives nationales)",
        "source_url": "https://commons.wikimedia.org/wiki/File:Prolongement_du_m%C3%A9tro_ligne_13_Saint-Denis-Basilique_%C3%A0_Saint-Denis-Universit%C3%A9.pdf",
        "file": "data/raw/commons_an_ratp_dp_m13_1998/Prolongement_ligne_13_SDB_SDU_1998.pdf"}
THU = {"source_id": "thuthuboutick_histmet", "language": "fr", "republishable": "non (licence non indiquée)",
       "source_url": "http://www.thuthuboutick.fr/histmet/metro13.htm",
       "file": "data/raw/thuthuboutick_histmet/metro13.htm"}


def ent(sid):
    return f"st_{sid}_m13"


# ---------------------------------------------------------------- ancrages
anchors = []


def anc(sid, object, *, depth=None, datum=None, res, sigma, quote, src, page=None, state="existing", bound=None,
        confidence=0.6, note="", method=None, check=None, evidence="text"):
    d = dict(id=f"v4_m13_{len(anchors) + 1:03d}", station_id=sid, station=ST.loc[sid, "display_name"], line=LINE,
             entity=ent(sid), measured_object=object, depth_m=depth, datum_depth=datum or "non précisé",
             state=state, resolution=res, sigma=sigma, evidence=evidence, quote=quote, page=page,
             source_id=src["source_id"], source_url=src["source_url"], file=src["file"], language=src["language"],
             republishable=src["republishable"], confidence=confidence, note=note,
             ground_ngf_m_model=round(float(ST.loc[sid, "ground"]), 2))
    if bound:
        d["bound"] = bound
    if method:
        d["method"] = method
    if check:
        d["check_quote"] = check
    anchors.append(d)


for sid in ("garibaldi", "mairie_de_saint_ouen", "carrefour_pleyel"):
    anc(sid, "invert", depth=15.0, datum="surface (« de la surface »)", res=0.5, sigma=1.0, bound="max",
        quote="n'étant nulle part à plus de 15 m de la surface", src=SOYER,
        page="Bull. Muséum 2e s. t. XXVII n° 2 (1955), p. 179 (vue PDF 1)", confidence=0.8,
        note=("BORNE SUPÉRIEURE, pas une mesure : « le radier des plus bas ouvrages n'étant nulle part à plus de 15 m "
              "de la surface », valable pour tout le prolongement Porte de Saint-Ouen - Carrefour Pleyel (1941-1952, "
              "3 001,86 m), stations Garibaldi, Mairie de Saint-Ouen et Carrefour Pleyel comprises. Le rail est "
              "au-dessus du radier (environ 0,6 à 1 m en station), le quai environ 1 m au-dessus du rail : quai à moins "
              "de 14 m environ (déduit, non cité). Valeur déjà relevée par le documentaliste (v3_f010), reprise ici "
              "comme borne par station. Remblais de 5 m au thalweg de Carrefour Pleyel (même notice, voir faits)."))

anc("saint_denis_universite", "platform", depth=0.0, datum="sol (« à fleur de sol »)", res=1.0, sigma=2.0,
    quote="quais encadrant les deux voies sont établis à fleur de sol",
    src=wp("fr", "Saint-Denis - Université (métro de Paris)"), confidence=0.5, method="inferred_text_qualitative",
    note=("VALEUR DÉDUITE d'une expression qualitative (« à fleur de sol »), pas d'un nombre écrit : profondeur du quai "
          "prise à 0 m, sigma 2 m. La même page ajoute « Il n'y a donc pas de niveau intermédiaire entre la surface et "
          "les quais » ; quais « sous une dalle sur laquelle est construit un vaste hall d'accueil ». L'infobox classe "
          "pourtant la station « Souterraine » ; une référence de la page (Farray, RGCF n° 10, 1997) la qualifie de "
          "« station de métro aérienne ». Le rail est environ 1 m sous le quai. Aucune source chiffrée trouvée."))

# ---------------------------------------------------------------- faits
facts = []


def fact(src, *, type_, quantity, value, unit, res, sigma, quote, stations=(), entities=None, page=None,
         state="existing", evidence="text", confidence=0.6, note="", de=None, to=None, means=None, file=None,
         check=None, **extra):
    d = dict(id=f"v4_m13_f{len(facts) + 1:03d}", source_id=src["source_id"], source_url=src["source_url"],
             language=src["language"], republishable=src["republishable"], page=page, file=file or src["file"],
             state=state, type=type_,
             entities=entities if entities is not None else [ent(s) for s in stations],
             lines=[LINE], station_id=stations[0] if len(stations) == 1 else None,
             stations_concerned=list(stations), quantity=quantity, value=value, unit=unit, resolution=res,
             sigma=sigma, evidence=evidence, quote=quote, means=means, de=de, to=to, confidence=confidence,
             note=note)
    if check:
        d["check_quote"] = check
    d.update(extra)
    facts.append(d)


LINE_B = ["saint_lazare", "liege", "place_de_clichy", "la_fourche", "guy_moquet", "porte_de_saint_ouen",
           "brochant", "porte_de_clichy"]
P79 = dict(file=f"data/raw/{RE16}/page_n86.jpg", page="t. XVI, n° 182 (28 juillet 1911), p. 79 (vue n86)",
           check="lue sur l'image de la page (OCR concordant)")
P82 = dict(file=f"data/raw/{RE16}/page_n89.jpg", page="t. XVI, n° 182 (28 juillet 1911), p. 82 (vue n89)",
           check="lue sur l'image de la page (OCR concordant)")

fact(REVEL, type_="depth", quantity="seuil de profondeur des quais au-delà duquel la Ville impose des ascenseurs",
     value=12.0, unit="m", res=0.5, sigma=0.5, quote="imposés par la Ville lorsque la profondeur des quais dépasse 12 m",
     stations=LINE_B, confidence=0.4, inferred_bound="max", **P79,
     note=("Règle de 1911. Le Nord-Sud a renoncé aux tubes profonds « pour ne pas avoir à installer à toutes les stations "
           "des ascenseurs ». En 1911 seules Abbesses et Lamarck (ligne A) étaient prévues avec ascenseur : les stations de "
           "la ligne B (Saint-Lazare à Porte de Saint-Ouen et Porte de Clichy) avaient donc probablement leurs quais à "
           "12 m au plus sous le sol. Borne DÉDUITE, non citée pour chaque station ; confiance faible."))
fact(REVEL, type_="depth", quantity="profondeur courante de la ligne sous le sol (réseau Nord-Sud, objet non dit)",
     value=4.0, unit="m", res=0.5, sigma=3.0, quote="suit de très près le niveau du sol, de 4 m au-dessous",
     stations=LINE_B, confidence=0.3, measured_object="unknown", **P79,
     note=("Phrase générale pour tout le réseau Nord-Sud, « sauf à la rencontre des lignes métropolitaines et de l'égout "
           "collecteur de Clichy sous lequel elle est obligée de s'enfoncer ». Objet non dit : ce ne peut être le rail "
           "(la voûte est à 4,52 m au-dessus du rail), plutôt l'extrados ou la couverture. Non retenu comme ancrage."))
fact(REVEL, type_="dimension", quantity="hauteur du sommet de la voûte au-dessus du rail (souterrain courant)",
     value=4.52, unit="m", res=0.005, sigma=0.005, quote="hauteur de 4,52 m au-dessus du niveau du rail",
     stations=LINE_B, confidence=0.8, **P79, note="Même gabarit que le Métropolitain (fig. 2 de l'article).")
fact(REVEL, type_="dimension", quantity="largeur du souterrain au niveau des rails", value=6.60, unit="m",
     res=0.005, sigma=0.005, quote="soit 6,60 m de largeur au niveau des rails", stations=LINE_B, confidence=0.8, **P79)
fact(REVEL, type_="link", quantity="position relative : ligne B sous la ligne 2 à Place de Clichy", value=None,
     unit=None, res=None, sigma=None, quote="A la place Clichy la ligne B passe sous la ligne 2",
     stations=["place_de_clichy"], de="place_de_clichy:M13", to="place_de_clichy:M2", confidence=0.8, **P82,
     note="La ligne 13 (ex-ligne B du Nord-Sud) est sous la ligne 2 au croisement de la place de Clichy.")
fact(REVEL, type_="dimension", quantity="pente sous la rue d'Amsterdam (Saint-Lazare vers Liège)", value=40, unit="‰",
     res=0.5, sigma=0.5, quote="par une pente rapide de 4 pour 100", stations=["saint_lazare", "liege"],
     confidence=0.8, **P82, note="« La ligne monte sous la rue d'Amsterdam par une pente rapide de 4 pour 100, puis plus "
     "douce pour atteindre la place Clichy ». Recoupe le 40 ‰ de Wikipédia (cp_m10m14_f102), source indépendante.")
fact(REVEL, type_="space", quantity="quais décalés à la station de la rue de Berlin (Liège)", value=None, unit=None,
     res=None, sigma=None, quote="décaler les quais des 2 voies l'un par rapport à l'autre", stations=["liege"],
     confidence=0.8, **P82, note="Décalage en plan (chaussée étroite), pas en niveau.")
fact(REVEL, type_="floor_level", quantity="position relative : ligne au-dessus du collecteur de Clichy, place de Clichy - La Fourche",
     value=None, unit=None, res=None, sigma=None,
     quote="monte légèrement l'avenue de Clichy au-dessus du collecteur de Clichy",
     stations=["place_de_clichy", "la_fourche"], confidence=0.8, **P82)
fact(REVEL, type_="floor_level", quantity="La Fourche : quai de retour de Saint-Ouen à un niveau inférieur", value=None,
     unit=None, res=None, sigma=None, quote="Saint-Ouen se trouve en Q4 à un niveau inférieur",
     stations=["la_fourche"], confidence=0.8, **P82,
     note="La voie venant de Saint-Ouen passe au-dessous des voies V'1 et V''3 (fig. 4, « quais doubles superposés "
          "pour St Lazare »). Écart de niveau non chiffré.")
fact(REVEL, type_="floor_level", quantity="La Fourche vers les portes : les deux branches descendent", value=None, unit=None,
     res=None, sigma=None, quote="descendent tous deux légèrement sous les avenues du même nom",
     stations=["la_fourche", "guy_moquet", "porte_de_saint_ouen", "brochant", "porte_de_clichy"], confidence=0.8, **P82)
fact(REVEL, type_="floor_level", quantity="boucle de Porte de Clichy sous l'égout collecteur (près de la rue Brochant)",
     value=None, unit=None, res=None, sigma=None, quote="en une boucle passant sous l'égout",
     stations=["brochant", "porte_de_clichy"], confidence=0.8, **P82)

P905 = dict(file="data/raw/archiveorg_mmoires92frangoog/page_n920.jpg",
            page="Mémoires de la Société des ingénieurs civils, 1904, p. 905 (vue n920)",
            check="lue sur l'image de la page (mot coupé « métropo-litain »)")
P906 = dict(file="data/raw/archiveorg_mmoires92frangoog/page_n921.jpg",
            page="Mémoires de la Société des ingénieurs civils, 1904, p. 906 (vue n921)",
            check="lue sur l'image de la page")
P907 = dict(file="data/raw/archiveorg_mmoires92frangoog/page_n922.jpg",
            page="Mémoires de la Société des ingénieurs civils, 1904, p. 907 (vue n922)",
            check="lue sur l'image de la page")
fact(MSIC, type_="link", quantity="position relative (projet) : la ligne passe sous la ligne 2 place Clichy",
     value=None, unit=None, res=None, sigma=None, state="projected",
     quote="La ligne passe en-dessous des lignes concédées du métropolitain municipal",
     stations=["place_de_clichy"], de="place_de_clichy:M13", to="place_de_clichy:M2", confidence=0.7, **P905,
     note="Liste des croisements (p. 905-906) : « 6° Place Clichy, la ligne n° 2, circulaire nord, en exploitation ». "
          "Concorde avec la Revue électrique 1911.")
fact(MSIC, type_="floor_level", quantity="passage sous la Ceinture à la porte de Saint-Ouen en tranchée couverte (projet)",
     value=None, unit=None, res=None, sigma=None, state="projected",
     quote="sous le chemin de fer de Ceinture, à la porte de Saint-Ouen", stations=["porte_de_saint_ouen"],
     confidence=0.6, **P906, note="« ... qui est prévu en tranchée couverte » : faible profondeur au terminus de 1911.")
fact(MSIC, type_="dimension", quantity="pente maximale du projet Nord-Sud", value=40, unit="‰", res=0.5, sigma=0.5,
     state="projected", quote="Le maximum des pentes et rampes est de 0,04 m par mètre", stations=LINE_B,
     confidence=0.7, **P906, note="OCR « est J» » ; l'image porte « est de » (lettres coupées en marge).")
fact(MSIC, type_="dimension", quantity="longueur des stations (toutes en palier)", value=75, unit="m", res=0.5,
     sigma=0.5, state="projected", quote="Les stations, toutes en palier, ont une longueur uniforme de 75 m",
     stations=LINE_B, confidence=0.7, **P907, note="L'OCR lit « 73 m » ; l'image porte 75 m. Stations en palier.")

fact(SOYER, type_="dimension", quantity="épaisseur des remblais au thalweg de Carrefour Pleyel", value=5.0, unit="m",
     res=0.5, sigma=0.5, quote="En ce point, les remblais atteignent 5 m", stations=["carrefour_pleyel"],
     page="p. 179 (vue PDF 1)", confidence=0.8,
     note="Ancienne vallée dont le thalweg est reconnu dans la station Carrefour Pleyel ; ailleurs remblais d'au plus 1 m.")
fact(SOYER, type_="dimension", quantity="longueur du prolongement Porte de Saint-Ouen - Carrefour Pleyel",
     value=3001.86, unit="m", res=0.005, sigma=0.005, quote="Sa longueur atteint 3.001 m. 86",
     stations=["garibaldi", "mairie_de_saint_ouen", "carrefour_pleyel"], page="p. 179 (vue PDF 1)", confidence=0.8)

W = wp("fr", "Saint-Lazare (métro de Paris)")
fact(W, type_="floor_level", quantity="position relative : ligne 13 sous les quais de la ligne 3", value=None, unit=None,
     res=None, sigma=None, quote="à fleur de sol au-dessus du tunnel de la ligne 13", stations=["saint_lazare"],
     de="saint_lazare:M13", to="saint_lazare:M3", confidence=0.6,
     note="Les quais de la ligne 3 sont « en courbe sous la cour de Rome ... à fleur de sol au-dessus du tunnel de la ligne 13 ».")
W = wp("fr", "Miromesnil (métro de Paris)")
fact(W, type_="floor_level", quantity="position relative : ligne 13 sous la ligne 9", value=None, unit=None, res=None,
     sigma=None, quote="en dessous du point d'arrêt de la ligne 9", stations=["miromesnil"],
     de="miromesnil:M13", to="miromesnil:M9", confidence=0.6)
W = wp("fr", "Montparnasse - Bienvenüe (métro de Paris)")
fact(W, type_="floor_level", quantity="position relative : ligne 6 au-dessus de la ligne 13", value=None, unit=None,
     res=None, sigma=None, quote="ligne 6 passant au-dessus de celui de la ligne 13",
     stations=["montparnasse_bienvenue"], de="montparnasse_bienvenue:M13", to="montparnasse_bienvenue:M6", confidence=0.6)
W = wp("fr", "Mairie de Saint-Ouen (métro de Paris)")
fact(W, type_="floor_level", quantity="position relative : tunnel de la ligne 13 au-dessus de celui de la ligne 14",
     value=None, unit=None, res=None, sigma=None,
     quote="se situe parallèlement et au-dessus de celui de la ligne 14", stations=["mairie_de_saint_ouen"],
     de="mairie_de_saint_ouen:M13", to="mairie_de_saint_ouen:M14", confidence=0.6,
     note="Quais de la ligne 14 à 21 m (même page, ancrage cp_m10m14) : ligne 13 donc à moins de 21 m (déduit). "
          "Cohérent avec la borne de Soyer (radier à 15 m au plus).")
W = wp("de", "Porte de Clichy (Métro Paris)")
fact(W, type_="floor_level", quantity="position relative : quais de la ligne 14 (26 m) sous le niveau de la ligne 13",
     value=None, unit=None, res=None, sigma=None,
     quote="liegt in 26 m Tiefe unterhalb der Ebene der Linie 13", stations=["porte_de_clichy"],
     de="porte_de_clichy:M13", to="porte_de_clichy:M14", confidence=0.6,
     note="Station de la ligne 14 dans la boucle de retournement de la ligne 13 : ligne 13 à moins de 26 m (déduit).")
W = wp("fr", "Champs-Élysées - Clemenceau (métro de Paris)")
fact(W, type_="floor_level", quantity="position relative : ligne 13 plus profonde que la ligne 1", value=None, unit=None,
     res=None, sigma=None, quote="La station de la ligne 13, plus profonde",
     stations=["champs_elysees_clemenceau"], de="champs_elysees_clemenceau:M13", to="champs_elysees_clemenceau:M1",
     confidence=0.6)
W = wp("fr", "Saint-Denis - Université (métro de Paris)")
fact(W, type_="floor_level", quantity="aucun niveau intermédiaire entre la surface et les quais", value=None, unit=None,
     res=None, sigma=None, quote="pas de niveau intermédiaire entre la surface et les quais",
     stations=["saint_denis_universite"], confidence=0.6, note="Voir l'ancrage « à fleur de sol » de la même page.")
W = wp("fr", "Châtillon - Montrouge (métro de Paris)")
fact(W, type_="floor_level", quantity="quais aériens", value=None, unit=None, res=None, sigma=None,
     quote="les quais sont aériens", stations=["chatillon_montrouge"], confidence=0.7,
     note="Infobox : position par rapport au sol « Aérienne ». Hauteur non chiffrée.")
W = wp("fr", "Malakoff - Rue Étienne-Dolet (métro de Paris)")
fact(W, type_="floor_level", quantity="station sur section aérienne", value=None, unit=None, res=None, sigma=None,
     quote="établie sur une section aérienne", stations=["malakoff_rue_etienne_dolet"], confidence=0.7,
     note="Entre Malakoff - Plateau de Vanves (« dernière station souterraine ») et le terminus aérien.")
W = wp("fr", "Malakoff - Plateau de Vanves (métro de Paris)")
fact(W, type_="floor_level", quantity="station en tranchée couverte (station-cage), dernière souterraine vers Châtillon",
     value=None, unit=None, res=None, sigma=None, quote="Édifiée selon la méthode de la tranchée couverte",
     stations=["malakoff_plateau_de_vanves"], confidence=0.6, note="Méthode qui suppose une faible profondeur ; non chiffrée.")
W = wp("fr", "Mairie de Clichy (métro de Paris)")
fact(W, type_="floor_level", quantity="station-boîte en tranchée couverte", value=None, unit=None, res=None, sigma=None,
     quote="Édifiée selon la méthode de la tranchée couverte", stations=["mairie_de_clichy"], confidence=0.6)
W = wp("fr", "Viaduc métro de Clichy")
fact(W, type_="dimension", quantity="longueur du viaduc de Clichy (dont partie au-dessus de la Seine)", value=616,
     unit="m", res=0.5, sigma=0.5, quote="longueur totale de 616 mètres dont 411,70 mètres au-dessus de la Seine",
     stations=[], entities=[], confidence=0.8, proposed_structure="ouv_m13_viaduc_clichy", secondary_value=411.70,
     note="Entre Mairie de Clichy et Gabriel Péri. Passage aérien : profondeur négative, hauteur non chiffrée.")
fact(W, type_="depth", quantity="profondeur atteinte par certaines fondations du viaduc de Clichy", value=42,
     unit="m", res=0.5, sigma=0.5, quote="dont certaines atteignent 42 mètres", stations=[], entities=[],
     confidence=0.7, proposed_structure="ouv_m13_viaduc_clichy", note="Fondations, pas la voie.")
fact(LOTI, type_="floor_level", quantity="approfondissement de la station Les Agnettes (cause de surcoût)", value=None,
     unit=None, res=None, sigma=None, quote="approfondissement de la station Les Agnettes (11 % du surcoût)",
     stations=["les_agnettes"], page=14, confidence=0.6,
     note="Avis CGEDD sur le bilan LOTI du prolongement Asnières-Gennevilliers (2008) : la station a été approfondie "
          "par rapport au dossier de DUP ; profondeur non donnée.")
fact(DP98, type_="dimension", quantity="longueur du prolongement Basilique de Saint-Denis - Saint-Denis - Université",
     value=1.3, unit="km", res=0.05, sigma=0.05, quote="Long de 1,3 km, le prolongement de la ligne 13",
     stations=["basilique_de_saint_denis", "saint_denis_universite"], page=1, confidence=0.8, evidence="text",
     check="lue sur l'image de la page (PDF numérisé sans couche texte)",
     note="Dossier de presse RATP 1998 (Archives nationales 20144800/10). Aucune profondeur dans les deux pages.")
fact(THU, type_="floor_level", quantity="La Fourche : retour de Saint-Denis en dessous de la station", value=None, unit=None,
     res=None, sigma=None, quote="le retour Saint Denis s'effectuant en dessous de la station",
     stations=["la_fourche"], confidence=0.5, note="Site d'amateur, recoupe la Revue électrique 1911 et Wikipédia.")


# ---------------------------------------------------------------- quote check
def text(rel):
    p = R / rel
    if p.suffix in (".jpg", ".png") or not p.exists():
        return None
    if p.suffix == ".pdf":
        import pymupdf
        return " ".join(pg.get_text() for pg in pymupdf.open(p))
    b = p.read_bytes()
    t = b.decode("utf-8", errors="replace") if p.suffix != ".htm" else b.decode("latin-1")
    if p.suffix in (".html", ".htm"):
        t = re.sub(r"<(script|style)\b.*?</\1>", " ", t, flags=re.S)
        t = re.sub(r"<sup[^>]*class=\"[^\"]*reference[^\"]*\".*?</sup>", "", t, flags=re.S)
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return t


def norm(s):
    s = s.replace("’", "'").replace(" ", " ").replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()


bad = []
for r in anchors + facts:
    assert len(r["quote"].split()) <= 12, (r["id"], r["quote"])
    t = text(r["file"])
    if t is not None:
        if norm(r["quote"]) in norm(t):
            r["check_quote"] = "citation retrouvée mot pour mot dans le fichier en cache"
        elif "check_quote" not in r:
            bad.append((r["id"], r["quote"]))
    r["sha256_file"] = sha(r["file"])
    assert r["sha256_file"], r["file"]
if bad:
    raise SystemExit(f"citations introuvables : {bad}")

with open(D / "v4_m13.jsonl", "w") as f:
    for r in anchors:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
with open(D / "v4_m13_faits.jsonl", "w") as f:
    for r in facts:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(anchors), "ancrages ;", len(facts), "facts")
