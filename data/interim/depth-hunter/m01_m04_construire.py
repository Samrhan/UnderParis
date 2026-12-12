# -*- coding: utf-8 -*-
"""Builds the outputs of the Depth Hunter, batch m01_m04.
Usage: uv run python m01_m04_construire.py   (from the project root)
The values and quotes below were collected by hand from the cached sources
(data/raw/); this script only puts them into the schema, checks them and writes the files."""
import json, os, re, sys, glob, hashlib, datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
import pandas as pd
from pipeline.adapters.wikipedia import _text_html

RAC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/'
RAW = RAC + 'data/raw/'
BATCH = 'm01_m04'
LINES = ['M1', 'M2', 'M3', 'M3bis', 'M4']

rs = pd.read_parquet(RAC + 'data/interim/model/rail_stations.parquet')
batch = rs[rs.line.isin(LINES)].copy()
GROUND = {(r.station_id, r.line): round(float(r.ground), 1) for r in batch.itertuples()}
NAME = {(r.station_id, r.line): r.display_name for r in batch.itertuples()}
ENT_EXIST = {('chatelet', 'M1'): 'clh_metro_m1', ('chatelet', 'M4'): 'clh_metro_m4', ('les_halles', 'M4'): 'clh_metro_m4_les_halles'}

# ---------------------------------------------------------------- sources
def sha_sidecar(path):
    p = RAW + path + '.sha256'
    if os.path.exists(p):
        return open(p).read().split()[0]
    if os.path.exists(RAW + path):
        return hashlib.sha256(open(RAW + path, 'rb').read()).hexdigest()
    return None

AO = 'https://archive.org/details/'
S = {
 'wikipedia_fr': dict(url='https://fr.wikipedia.org/wiki/', rep='yes', file='data/raw/wikipedia/fr/', language='fr'),
 'wikipedia_en': dict(url='https://en.wikipedia.org/wiki/', rep='yes', file='data/raw/wikipedia/en/', language='en'),
 'wikipedia_de': dict(url='https://de.wikipedia.org/wiki/', rep='yes', file='data/raw/wikipedia/de/', language='de'),
 'wikipedia_it': dict(url='https://it.wikipedia.org/wiki/', rep='yes', file='data/raw/wikipedia/it/', language='it'),
 'wikipedia_es': dict(url='https://es.wikipedia.org/wiki/', rep='yes', file='data/raw/wikipedia/es/', language='es'),
 'wikipedia_nl': dict(url='https://nl.wikipedia.org/wiki/', rep='yes', file='data/raw/wikipedia/nl/', language='nl'),
 'archiveorg_lechemindefermt01biengoog': dict(url=AO + 'lechemindefermt01biengoog', rep='yes', file='data/raw/archiveorg_lechemindefermt01biengoog/lechemindefermt01biengoog.pdf', language='fr'),
 'archiveorg_lechemindefermt00biengoog': dict(url=AO + 'lechemindefermt00biengoog', rep='yes', file='data/raw/archiveorg_lechemindefermt00biengoog/lechemindefermt00biengoog.pdf', language='fr'),
 'archiveorg_lemtropolitaind00bietgoog': dict(url=AO + 'lemtropolitaind00bietgoog', rep='yes', file='data/raw/archiveorg_lemtropolitaind00bietgoog/lemtropolitaind00bietgoog.pdf', language='fr'),
 'archiveorg_mmoires92frangoog': dict(url=AO + 'mmoires92frangoog', rep='yes', file='data/raw/archiveorg_mmoires92frangoog/', language='fr'),
 'archiveorg_comptesrendusde22sessgoog': dict(url=AO + 'comptesrendusde22sessgoog', rep='yes', file='data/raw/archiveorg_comptesrendusde22sessgoog/', language='fr'),
 'archiveorg_geniecivil4819unse': dict(url=AO + 'geniecivil4819unse', rep='non', file='data/raw/archiveorg_geniecivil4819unse/', language='fr'),
 'drieat_m4_dossier_presse': dict(url='https://www.drieat.ile-de-france.developpement-durable.gouv.fr/IMG/pdf/dossier_presse.pdf', rep='non', file='data/raw/docs/drieat_m4_dossier_presse/dossier_presse.pdf', language='fr'),
 'aftes_pl4_2022': dict(url='https://www.aftes.fr/wp-content/uploads/2022/10/presentation-pl4-aftes-2022.pdf', rep='non', file='data/raw/docs/aftes_pl4_2022/presentation-pl4-aftes-2022.pdf', language='fr'),
 'archiveorg_soyer_profil_geol_m1': dict(url='https://ia803104.us.archive.org/29/items/biostor-222836/biostor-222836.pdf', rep='non', file='data/raw/docs/archiveorg_soyer_profil_geol_m1/biostor-222836.pdf', language='fr'),
}
H03, H08, BIE = 'archiveorg_lechemindefermt01biengoog', 'archiveorg_lechemindefermt00biengoog', 'archiveorg_lemtropolitaind00bietgoog'
ICF, AFAS, GC = 'archiveorg_mmoires92frangoog', 'archiveorg_comptesrendusde22sessgoog', 'archiveorg_geniecivil4819unse'
DP, AFT, SOY = 'drieat_m4_dossier_presse', 'aftes_pl4_2022', 'archiveorg_soyer_profil_geol_m1'

_cache_txt = {}
def text_wiki(lg, title):
    k = (lg, title)
    if k not in _cache_txt:
        f = f'{RAW}wikipedia/{lg}/{title}.html'
        t = _text_html(open(f, encoding='utf-8').read())
        if not isinstance(t, str):
            t = ' '.join(map(str, t))
        _cache_txt[k] = re.sub(r'\s+', ' ', t.replace('\xa0', ' ').replace(' ', ' '))
    return _cache_txt[k]

def url_wiki(lg, title):
    m = f'{RAW}wikipedia/{lg}/{title}.html.meta.json'
    return json.load(open(m))['url'] if os.path.exists(m) else f'https://{lg}.wikipedia.org/wiki/' + title.replace(' ', '_')

_pdf = {}
def text_pdf(src, page):
    import fitz
    if src not in _pdf:
        _pdf[src] = fitz.open(RAC + S[src]['file'])
    return re.sub(r'\s+', ' ', _pdf[src][page - 1].get_text().replace('\xa0', ' ').replace('’', "'"))

def norm(c):
    return re.sub(r'\s+', ' ', c.replace('\xa0', ' ').replace('’', "'")).strip()

ALERTS = []
def check(src, loc, quote):
    """Returns the verification level of the quote."""
    n = len(quote.split())
    if n > 12:
        ALERTS.append(f'citation de {n} mots : {quote}')
    if src.startswith('wikipedia_'):
        lg = src.split('_')[1]
        if norm(quote) not in norm(text_wiki(lg, loc)):
            ALERTS.append(f'citation absente du texte en cache [{lg}|{loc}] : {quote}')
            return 'ECHEC'
        return 'text_page_cache'
    if src in (DP, AFT, SOY) and isinstance(loc, tuple):
        if norm(quote) not in norm(text_pdf(src, loc[1])):
            ALERTS.append(f'citation absente de la couche texte [{src} p.{loc[1]}] : {quote}')
            return 'ECHEC'
        return 'layer_text_pdf'
    return None

def source_url(src, loc):
    if src.startswith('wikipedia_'):
        return url_wiki(src.split('_')[1], loc)
    if isinstance(loc, dict) and loc.get('n') is not None and src.startswith('archiveorg_') and src != SOY:
        return f"{S[src]['url']}/page/n{loc['n']}"
    return S[src]['url']

def file(src, loc):
    if src.startswith('wikipedia_'):
        return f"data/raw/wikipedia/{src.split('_')[1]}/{loc}.html"
    if isinstance(loc, dict) and loc.get('img'):
        return S[src]['file'] + loc['img']
    return S[src]['file']

def page_of(loc):
    if isinstance(loc, dict):
        return loc.get('p')
    if isinstance(loc, tuple):
        return loc[0]
    return None

# locations: dict(p=printed page, n=archive.org leaf, img=cached page image, v=verification)
def L(p, n=None, img=None, v='image_page'):
    return dict(p=p, n=n, img=img, v=v)

# ---------------------------------------------------------------- ancrages
ANC = []
def anc(sid, line, object, quantity, value, res, sigma, state, quote, src, loc, datum, note, conf, carried='station', bound=None, **extra):
    v = check(src, loc, quote) or (loc.get('v') if isinstance(loc, dict) else 'text')
    if carried == 'station':
        assert (sid, line) in GROUND, (sid, line)
    d = {'id': f'{BATCH}_a{len(ANC)+1:03d}',
         'station_id': sid if carried == 'station' else None,
         'station': NAME.get((sid, line)) if carried == 'station' else None,
         'line': line,
         'carried': carried,
         'entity': ENT_EXIST.get((sid, line)) if carried == 'station' else None,
         'proposed_entity': (None if (sid, line) in ENT_EXIST else f'station:{sid}:{line}') if carried == 'station' else extra.pop('proposed_entity', None),
         'measured_object': object,
         quantity: value,
         'datum': datum,
         'datum_type': ('nivellement_era' if quantity == 'altitude_ngf_m' else ('plan_water_seine' if 'Seine' in datum else 'ground_or_roadway')),
         'bound': bound,
         'resolution': res, 'sigma': sigma, 'state': state,
         'evidence': 'text', 'quote': quote,
         'source_url': source_url(src, loc), 'source_id': src, 'file': file(src, loc), 'page': page_of(loc),
         'language': S[src]['language'], 'republishable': S[src]['rep'],
         'verification_quote': v, 'confidence': conf,
         'ground_ngf_model_m': GROUND.get((sid, line)) if carried == 'station' else None}
    d.update(extra)
    d['note'] = note
    ANC.append(d)

ERA = "cote dans le nivellement de l'époque (« nivellement général de la France » de 1900-1908, non convertie en NGF-IGN69 ; écart possible de quelques décimètres)"
CH = 'chaussée'

# ---- M4: Cité
anc('cited', 'M4', 'platform', 'depth_m', 25, 0.5, 0.5, 'existing', 'établis à une profondeur de 25 mètres sous le niveau du sol',
    'wikipedia_fr', 'Cité (métro de Paris)', 'niveau du sol',
    "Sujet de la phrase : les quais. Diverge de 5 à 6 m des autres valeurs publiées (19 m, 19,83 m, 20 m) : une ligne par valeur, aucune moyenne. Avec le sol du modèle (35,5), 25 m placerait les quais vers 10,5, soit sous le rail donné à 16,05 par les sources techniques de 1905 : valeur suspecte (peut-être le fond des caissons ou des puits d'accès).", 0.35)
anc('cited', 'M4', 'unknown', 'depth_m', 25, 0.5, 2.5, 'projected', 'qui passera ici à 25 mètres sous terre',
    'wikipedia_fr', 'Cité (métro de Paris)', 'sol (« sous terre »)',
    "Citation de Georges Cain (vers 1908) reprise par l'article ; objet = le métro (non précisé) : sigma élargi de 2 m. Texte littéraire antérieur à l'ouverture, faible valeur métrique.", 0.25)
anc('cited', 'M4', 'unknown', 'depth_m', 19.83, 0.005, 2.01, 'existing', 'mit 19,83 m unter der Straßenoberfläche',
    'wikipedia_de', 'Cité (Métro Paris)', 'surface de la rue (« Straßenoberfläche »)',
    "Sujet : la station (« liegt sie ») ; objet non dit, sigma élargi de 2 m. Remarque (déduction, non citée) : 19,83 m sous une chaussée à 35,88 donne exactement la cote du rail 16,05 des sources de 1905 ; la valeur désigne donc vraisemblablement le rail.", 0.6)
anc('cited', 'M4', 'unknown', 'depth_m', 20, 0.5, 2.5, 'existing', 'Si trova a 20 metri sotto il livello della strada',
    'wikipedia_it', 'Cité (metropolitana di Parigi)', 'niveau de la rue',
    "Sujet : la station ; objet non dit, sigma élargi de 2 m. Article vraisemblablement dérivé d'autres Wikipédia (pas une source indépendante).", 0.4)
anc('cited', 'M4', 'unknown', 'depth_m', 20, 0.5, 2.5, 'existing', 'se sitúa a más de 20 metros de profundidad',
    'wikipedia_es', 'Estación de Cité', 'non précisé', "Borne inférieure (« más de ») ; sujet : la ligne 4 en ce point ; objet non dit, sigma élargi de 2 m.", 0.35, bound='min')
anc('cited', 'M4', 'platform', 'depth_m', 19, 0.5, 2.4, 'projected', 'seront situés à environ 19 mètres au-dessous de la chaussée',
    GC, L(69, 90, 'page_n90.jpg'), CH,
    "Le Génie civil, t. XLVIII, p. 69 (A. Dumas, décembre 1905), ouvrage en construction : état projeté, sigma = 0,5 + 10 % de la valeur. « Environ ». Sujet : « Les quais de la station de la Cité ». Lu sur l'image de la page.", 0.7)
anc('cited', 'M4', 'rail', 'altitude_ngf_m', 16.05, 0.005, 1.6, 'projected', 'le rail étant à la cote (16,05)',
    ICF, L(912, 927, 'page_n927.jpg'), ERA,
    "Mémoires de la Société des ingénieurs civils de France, 1905, p. 912 : « La voie est en palier sous le grand bras de la Seine et l'île de la Cité », soit 11,15 m sous la cote normale (27,20) du fleuve. Projet adopté en cours d'exécution : état projeté ; sigma = 0,5 (système altimétrique) + 10 % de 11,15. Confirmé par Biette 1906 p. 53 (rail à 11,15 m sous le plan d'eau, image lue) et par Le Génie civil t. 48 (cote 16,05, lecture OCR). Lu sur l'image de la page.", 0.85)
# ---- M4 : Saint-Michel
anc('saint_michel', 'M4', 'unknown', 'depth_m', 15.4, 0.05, 2.05, 'existing', 'mit 15,4 m unter der Straßenoberfläche',
    'wikipedia_de', 'Saint-Michel (Métro Paris)', 'surface de la rue (« Straßenoberfläche »)',
    "Sujet : la station ; objet non dit, sigma élargi de 2 m.", 0.6)
anc('saint_michel', 'M4', 'platform', 'depth_m', 15.5, 0.05, 1.8, 'projected', 'ceux de la station Saint-Michel à 15m 50',
    GC, L(69, 90, 'page_n90.jpg'), CH,
    "Le Génie civil, t. XLVIII, p. 69 : « Les quais de la station de la Cité seront situés à environ 19 mètres au-dessous de la chaussée et ceux de la station Saint-Michel à 15m 50 » (le « m » est en exposant dans l'original). Lecture sur image : 15 m 50 ; l'OCR d'archive.org donnait « 30 » : doute de lecture 50/30, sigma = 0,05 + 10 % (projeté) + 0,2.", 0.65)
anc('saint_michel', 'M4', 'rail', 'altitude_ngf_m', 19.17, 0.005, 1.3, 'projected', 'où le rail est à la cote (19,17)',
    ICF, L(912, 927, 'page_n927.jpg'), ERA,
    "Mémoires ICF 1905, p. 912 : « l'on arrive en palier à la station de la place Saint-Michel où le rail est à la cote (19,17) ». État projeté ; sigma = 0,5 + 10 % de la profondeur sous le fleuve (8,03 m). Lu sur l'image de la page.", 0.8)
# ---- M4 : Barbara
anc('barbara', 'M4', 'platform', 'depth_m', 20, 0.5, 0.5, 'existing', '20 mètres de profondeur de quai',
    DP, (5, 5), 'non précisé (surface)', "Dossier de presse RATP du 13 janvier 2022 (mise en service), fiche de la station Barbara. Diverge des 25 m de l'AFTES et de Wikipédia : une ligne par valeur.", 0.75)
anc('barbara', 'M4', 'platform', 'depth_m', 25, 0.5, 0.5, 'existing', 'Quais situés à 25m de profondeur',
    AFT, (25, 25), 'non précisé (surface)', "Présentation AFTES 2022 du prolongement, diapositive du lot T1, station « Verdun Sud » (nom de projet de Barbara), boîte de 140 m × 15 m. Diverge des 20 m du dossier de presse RATP.", 0.7)
anc('barbara', 'M4', 'unknown', 'depth_m', 25, 0.5, 2.5, 'existing', 'Creusée à 25 mètres sous terre',
    'wikipedia_fr', 'Barbara (métro de Paris)', 'sol (« sous terre »)', "Sujet : la station ; objet non dit (fond de fouille, quai ?), sigma élargi de 2 m.", 0.5)
anc('barbara', 'M4', 'platform', 'depth_m', 25, 0.5, 0.5, 'existing', 'Het perron bevindt zich op een diepte van 25 meter',
    'wikipedia_nl', 'Barbara (metrostation)', 'sol (« ondergronds »)', "Article néerlandais, vraisemblablement dérivé (pas une source indépendante).", 0.4)
# ---- M4 : Bagneux
anc('bagneux_lucie_aubrac', 'M4', 'platform', 'depth_m', 8, 0.5, 0.5, 'existing', '8 mètres de profondeur de quai',
    DP, (5, 5), 'non précisé (surface)', "Dossier de presse RATP du 13 janvier 2022, fiche de la station Bagneux – Lucie Aubrac.", 0.8)
anc('bagneux_lucie_aubrac', 'M4', 'unknown', 'depth_m', 8, 0.5, 2.5, 'existing', 'La station est située à huit mètres de profondeur',
    'wikipedia_fr', 'Bagneux - Lucie Aubrac (métro de Paris)', 'non précisé', "Objet non dit (la station), sigma élargi de 2 m. Concorde avec le dossier de presse (quai à 8 m).", 0.6)
# ---- M3bis : fourchette commune
for sid in ('pelleport', 'saint_fargeau', 'porte_des_lilas'):
    anc(sid, 'M3bis', 'platform', 'depth_m', 22, 0.5, 3.0, 'existing', 'sont situés entre 19 et 25 mètres sous la surface',
        'wikipedia_fr', 'Ligne 3 bis du métro de Paris', 'surface',
        "Fourchette publiée commune aux quais de Pelleport, Saint-Fargeau et Porte des Lilas : profondeur_m = milieu de la fourchette (valeur de commodité, pas une mesure de cette station), bornes dans profondeur_min_m / profondeur_max_m, sigma = demi-étendue. Même phrase dans l'article anglais « Paris Métro Line 3bis » (traduction, non comptée).", 0.5,
        depth_min_m=19, depth_max_m=25, method='middle_of_published_range')
anc('porte_des_lilas', 'M3bis', 'unknown', 'depth_m', 22, 0.5, 5.0, 'existing', 'mit 19 bis 25 Meter unter der Oberfläche',
    'wikipedia_de', 'Porte des Lilas (Métro Paris)', 'surface (« Oberfläche »)',
    "« Stationen A und B » (stations des lignes 3 bis et 11 selon l'article) : objet et ligne non dits, sigma = demi-étendue + 2 m. Milieu de fourchette, pas une mesure.", 0.35,
    depth_min_m=19, depth_max_m=25, method='middle_of_published_range')
# ---- M2: Père Lachaise, Étoile
anc('pere_lachaise', 'M2', 'platform', 'depth_m', 13, 0.5, 1.0, 'existing', 'à plus de 13 mètres de profondeur au-dessous du sol',
    H03, L(183, 201, None), 'ground',
    "Hervieu 1903, t. I, p. 183 (page 202 du PDF) : « quais se trouvant à plus de 13 mètres de profondeur au-dessous du sol ». Borne inférieure (« plus de ») ; sigma porté à 1 m. Lu sur l'image de la page.", 0.8, bound='min')
anc('pere_lachaise', 'M2', 'unknown', 'depth_m', 13, 0.5, 2.5, 'existing', 'descend à 13 m au-dessous de la chaussée',
    ICF, L(420, 431, 'page_n431.jpg'), CH,
    "Mémoires ICF 1905, p. 420 : « la station du Père-Lachaise, où la ligne n° 2 Nord descend à 13 m au-dessous de la chaussée, pour laisser passer au-dessus d'elle la ligne n° 3 ». Objet non dit (la ligne) : sigma élargi de 2 m. Lu sur l'image de la page.", 0.75)
anc('charles_de_gaulle_etoile', 'M2', 'platform', 'depth_m', 13, 0.5, 0.5, 'existing', 'sont à 13 m au-dessous de la chaussée',
    ICF, L(408, 419, 'page_n419.jpg'), CH,
    "Mémoires ICF 1905, p. 408 : « Les quais de la plus basse sont à 13 m au-dessous de la chaussée » ; la plus basse des stations de l'Étoile est celle de la ligne n° 2 Nord sous l'avenue de Wagram (la ligne passe sous les ouvrages des lignes 1 et 2 Sud). Lu sur l'image de la page.", 0.85)
anc('charles_de_gaulle_etoile', 'M2', 'platform', 'depth_m', 13, 0.5, 0.5, 'existing', 'a ses quais à 13 mètres au-dessous du niveau du sol',
    GC, L(69, 90, 'page_n90.jpg'), 'niveau du sol',
    "Le Génie civil, t. XLVIII, p. 69 : « la station la plus basse située en ce point [place de l'Étoile], sur la ligne Place Dauphine-Place de la Nation ». Concorde avec les Mémoires ICF. Lu sur l'image de la page.", 0.85)
# ---- M3: Opéra
anc('opera', 'M3', 'rail', 'altitude_ngf_m', 29.73, 0.005, 0.5, 'existing', 'à la partie supérieure, à la cote 29,73',
    ICF, L(426, 437, 'page_n437.jpg'), ERA,
    "Mémoires ICF 1905, p. 426 : rails de la ligne n° 3 dans l'ouvrage commun de la place de l'Opéra (« ceux de la ligne n° 3 qui se trouve à la partie supérieure, à la cote 29,73 »). Cote au droit de l'ouvrage de croisement, contigu à la station. Même cote 29,73 donnée par Hervieu 1908 p. 346 au carrefour Auber/Scribe. sigma 0,5 (système altimétrique). Lu sur l'image de la page.", 0.8)
# ---- M1 : fourchette de la rue de Rivoli
for sid in ('hotel_de_ville', 'chatelet', 'louvre_rivoli', 'palais_royal_musee_du_louvre', 'tuileries'):
    anc(sid, 'M1', 'rail', 'altitude_ngf_m', 28, 0.5, 1.5, 'existing', 'sous la rue de Rivoli entre les cotes 27 et 29',
        AFAS, L(315, 329, 'page_n329.jpg'), ERA,
        "F. Bienvenüe, congrès AFAS de Paris (séance du 4 août 1900), p. 315 : « En dehors de ces abaissements exceptionnels, le rail se tient sous la rue de Rivoli entre les cotes 27 et 29 ». Fourchette de tronçon appliquée aux stations situées sous la rue de Rivoli (hors points bas Sébastopol et Concorde) : altitude_ngf_m = milieu de fourchette (pas une mesure de cette station), bornes dans altitude_min_m / altitude_max_m ; sigma = demi-étendue + 0,5 (système altimétrique). Concorde écartée (trop proche du point bas de la rue Royale).", 0.5,
        altitude_min_m=27, altitude_max_m=29, method='middle_of_published_range')

# ---- points de tunnel (portee = tunnel, station_id nul)
def tun(line, a, b, place, object, quantity, value, res, sigma, state, quote, src, loc, datum, note, conf, **extra):
    anc(a, line, object, quantity, value, res, sigma, state, quote, src, loc, datum, note, conf, carried='tunnel',
        proposed_entity=f'tunnel:{line}:{a}--{b}', between=[a, b], place=place, **extra)

tun('M1', 'reuilly_diderot', 'gare_de_lyon', 'boulevard Diderot, traversée de la rue Crozatier (sous le collecteur des Coteaux)', 'rail', 'altitude_ngf_m', 25.40, 0.005, 0.5, 'existing',
    'la cote du rail descend ainsi à 25,40 rue Crozatier', AFAS, L(315, 329, 'page_n329.jpg'), ERA,
    "Point bas du profil sous un collecteur ; point de tunnel, pas une station. Attribution à l'interstation Reuilly-Diderot / Gare de Lyon faite d'après le plan des rues (choix du chasseur). Lu sur l'image de la page.", 0.8)
tun('M1', 'gare_de_lyon', 'bastille', "rue de Lyon, traversée de l'avenue Ledru-Rollin (sous le collecteur secondaire)", 'rail', 'altitude_ngf_m', 23.96, 0.005, 0.5, 'existing',
    '23,96 avenue Ledru-Rollin', AFAS, L(315, 329, 'page_n329.jpg'), ERA,
    "Suite de la phrase « la cote du rail descend ainsi à 25,40 rue Crozatier, 23,96 avenue Ledru-Rollin, 22,69 boulevard Sébastopol, 21,73 place de la Concorde » (« Ledru- Rollin » coupé en fin de ligne dans l'original). Point de tunnel. Interstation attribuée d'après le plan des rues.", 0.8)
tun('M1', 'chatelet', 'hotel_de_ville', 'rue de Rivoli, alignement de la grille du square de la Tour Saint-Jacques (sous le collecteur de Sébastopol)', 'rail', 'altitude_ngf_m', 22.69, 0.005, 0.5, 'existing',
    '(cote du rail 22,69)', H03, L(90, 108, None), ERA,
    "Hervieu 1903, t. I, p. 90 (page 109 du PDF), lu sur l'image. Même valeur dans Bienvenüe (AFAS 1900, p. 315 : « 22,69 boulevard Sébastopol », image lue). Point de tunnel à l'est de la station Châtelet de la ligne 1, pas la station.", 0.9)
tun('M1', 'chatelet', 'hotel_de_ville', 'rue de Rivoli, alignement de la grille du square de la Tour Saint-Jacques', 'rail', 'depth_m', 13.70, 0.005, 0.3, 'existing',
    'descendu à 13 m. 70 en contre-bas de la chaussée', BIE, L(42, 51, None), CH,
    "Biette 1906, p. 42 (page 52 du PDF), lu sur l'image. Même point que la cote 22,69 (chaussée déduite : 36,39). sigma 0,3 (repère de chaussée imprécis).", 0.85)
tun('M1', 'concorde', 'champs_elysees_clemenceau', "place de la Concorde, traversée de la rue Royale (sous le collecteur d'Asnières)", 'rail', 'altitude_ngf_m', 21.73, 0.005, 0.5, 'existing',
    "le rail descend jusqu'à la cote 21,73", H03, L(90, 108, None), ERA,
    "Hervieu 1903, t. I, p. 90, lu sur l'image ; même valeur dans Bienvenüe (AFAS 1900, p. 315). Point de tunnel ; attribution au côté ouest de la station Concorde (entre Concorde et Champs-Élysées - Clemenceau) faite d'après le plan : doute sur le côté.", 0.8)
tun('M1', 'concorde', 'champs_elysees_clemenceau', 'place de la Concorde, traversée de la rue Royale', 'rail', 'depth_m', 11.43, 0.005, 0.3, 'existing',
    'profondeur de 11,43 m. au-dessous de la chaussée', H03, L(134, 152, None), CH,
    "Hervieu 1903, t. I, p. 134 (page 153 du PDF), lu sur l'image. Même point que la cote 21,73 (chaussée déduite : 33,16).", 0.85)
tun('M3', 'opera', 'havre_caumartin', 'carrefour des rues Auber et Scribe (au-dessus du collecteur de Clichy)', 'rail', 'altitude_ngf_m', 29.73, 0.005, 0.5, 'existing',
    'était prévu à la cote 29,73 m.', H08, L(346, 398, None), ERA,
    "Hervieu 1908, t. II, p. 346 (page 399 du PDF), lu sur l'image : rail prévu à 29,73, sol à 35,54 (soit 5,81 m, déduit). Ouvrage construit (ligne ouverte en 1904).", 0.85)
tun('M3', 'republique', 'parmentier', 'passage sous le canal Saint-Martin', 'invert', 'altitude_ngf_m', 16.52, 0.005, 0.5, 'existing',
    'le radier du souterrain est à la cote 16,52 m.', H08, L(354, 408, None), ERA,
    "Hervieu 1908, t. II, p. 354 (page 409 du PDF), valeur lue sur l'image agrandie (l'OCR donnait 46,32). Section spéciale : le point bas du radier est à 1,10 m sous le rail (voir faits), d'où un rail vers 17,6 (déduit).", 0.8)
tun('M3', 'republique', 'parmentier', 'passage sous le canal Saint-Martin', 'rail', 'depth_m', 19, 0.5, 0.5, 'existing',
    'le rail a été placé à 19 mètres au-dessous de la chaussée', BIE, L(43, 52, None), CH,
    "Biette 1906, p. 43 (page 53 du PDF), lu sur l'image. Point le plus profond de la ligne 3.", 0.8)
tun('M4', 'chatelet', 'cited', 'sous le grand bras de la Seine', 'rail', 'depth_m', 11.15, 0.005, 1.1, 'projected',
    'le rail se trouve placé à 11 m. 15', BIE, L(53, 62, None), 'plan d\'eau normal de la Seine (cote 27,20)',
    "Biette 1906, p. 53 (page 63 du PDF), lu sur l'image : rail à 11,15 m et extrados de la voûte à 5,62 m en contre-bas du plan d'eau normal. Profondeur comptée sous le niveau du fleuve, pas sous le sol. Ouvrage en cours de fonçage : état projeté, sigma = 10 % de la valeur.", 0.85)

# ---------------------------------------------------------------- faits
FACTS = []
def fact(src, loc, state, typ, quantity, value, unit, res, quote, conf, note, line=None, station_id=None, sigma=None, entities=None, ent_prop=None, de=None, to=None, means=None, evidence='text', **extra):
    v = check(src, loc, quote) or (loc.get('v') if isinstance(loc, dict) else 'text')
    if sigma is None and value is not None:
        sigma = res
        if state in ('projected', 'unknown'):
            sigma = round(res + 0.1 * abs(value), 3)
    if station_id is not None and line in LINES:
        assert (station_id, line) in GROUND, (station_id, line)
        if ent_prop is None and (station_id, line) not in ENT_EXIST:
            ent_prop = [f'station:{station_id}:{line}']
        if entities is None and (station_id, line) in ENT_EXIST:
            entities = [ENT_EXIST[(station_id, line)]]
    d = {'id': f'{BATCH}_f{len(FACTS)+1:03d}', 'source_id': src, 'page': page_of(loc), 'state': state, 'type': typ,
         'entities': entities or [], 'quantity': quantity, 'value': value, 'unit': unit, 'resolution': res, 'sigma': sigma,
         'evidence': evidence, 'quote': quote, 'means': means, 'from': de, 'to': to, 'confidence': conf,
         'line': line, 'station_id': station_id, 'proposed_entities': ent_prop or [],
         'source_url': source_url(src, loc), 'file': file(src, loc), 'language': S[src]['language'], 'republishable': S[src]['rep'],
         'verification_quote': v}
    d.update(extra)
    d['note'] = note
    FACTS.append(d)

P315 = L(315, 329, 'page_n329.jpg')
P319 = L(319, 333, 'page_n333.jpg')
OCR = lambda p: L(p, None, None, 'ocr_verified_non_on_image')
# -- ligne 1 : relief, pentes, nappes (Bienvenüe, AFAS 1900)
fact(AFAS, P315, 'existing', 'floor_level', 'altitude_ground', 44.5, 'm', 0.5, 'entre les cotes 44 et 45', 0.8, "Sol place de la Nation et cours de Vincennes ; fourchette 44-45, valeur = milieu. " + ERA, line='M1', station_id='nation', value_min=44, value_max=45)
fact(AFAS, P315, 'existing', 'floor_level', 'altitude_ground', 56.5, 'm', 0.5, 'entre les cotes 56 et 57', 0.8, "Sol place de l'Étoile ; fourchette 56-57, valeur = milieu. " + ERA, line='M1', station_id='charles_de_gaulle_etoile', value_min=56, value_max=57)
fact(AFAS, P315, 'existing', 'floor_level', 'altitude_ground', 42, 'm', 0.5, 'vers la porte Maillot à la cote 42', 0.8, "Sol à la porte Maillot. " + ERA, line='M1', station_id='porte_maillot')
fact(AFAS, P315, 'existing', 'floor_level', 'altitude_ground', 47, 'm', 0.5, 'vers la porte Dauphine à la cote 47', 0.8, "Sol à la porte Dauphine. " + ERA, line='M2', station_id='porte_dauphine')
fact(AFAS, P315, 'existing', 'floor_level', 'altitude_ground', 33, 'm', 0.5, 'La cote 33 marque le point bas', 0.8, "Point bas du sol sur le tracé de la ligne 1 : au pied des pentes, rue de Lyon d'une part, Champs-Élysées d'autre part ; entre les deux le sol varie de 33 à 37. " + ERA, line='M1')
fact(AFAS, P315, 'existing', 'dimension', 'slope', 20, '‰', 0.5, 'descente (de 0m,02 par mètre) le long du boulevard Diderot', 0.8, "Profil de la ligne 1 le long du boulevard Diderot (de Nation vers Gare de Lyon).", line='M1', de='nation', to='gare_de_lyon')
fact(AFAS, P315, 'existing', 'dimension', 'rampe', 38, '‰', 0.5, '(de 0m,026 à 0m,038 par mètre)', 0.8, "Montée sous l'avenue des Champs-Élysées : de 26 à 38 ‰ (valeur = maximum).", line='M1', de='champs_elysees_clemenceau', to='charles_de_gaulle_etoile', value_min=26, value_max=38)
fact(AFAS, P315, 'existing', 'dimension', 'maximum_gradient', 40, '‰', 0.5, 'pentes et contre-pentes atteignant le maximum de 0m,04', 0.85, "Déclivité maximale employée pour passer sous les collecteurs (Crozatier, Ledru-Rollin, Sébastopol, Asnières).", line='M1')
fact(AFAS, P315, 'existing', 'floor_level', 'altitude_plan_water_seine', 27.20, 'm', 0.005, 'peut être représentée par 27,20', 0.85, "Cote moyenne normale de la Seine dans Paris, référence des profondeurs « sous le fleuve ». " + ERA, sigma=0.3)
fact(AFAS, L(318, 332, 'page_n332.jpg'), 'existing', 'floor_level', 'altitude_water_table', 26, 'm', 0.5, 'aux environs de la cote 26', 0.8, "Nappe de la vallée de la Seine rencontrée par le souterrain de la ligne 1. " + ERA, line='M1')
fact(AFAS, P319, 'existing', 'depth', 'depth_rail_type', 7, 'm', 0.5, 'un peu moins de 7 mètres entre le rail et les chaussées', 0.85, "Assiette courante du souterrain (hors exceptions locales) : 7 m ou un peu moins entre rail et chaussée. Valeur type, pas un ancrage de station.", line='M1')
fact(AFAS, P319, 'existing', 'depth', 'descent_passengers_type', 6, 'm', 0.5, 'une descente de 6 mètres, coupée en deux escaliers', 0.85, "Descente imposée au public dans une station courante (rue vers quai), en deux volées.", line='M1')
fact(AFAS, OCR(None), 'existing', 'floor_level', 'altitude_water_table', 25.60, 'm', 0.005, 'la nappe a été rencontrée à la cote 25,60', 0.55, "Rue Crozatier (boulevard Diderot), nappe à 1,65 m au-dessus du point le plus bas de la fouille (soit fond de fouille vers 23,95, déduit). Lecture OCR seule ; Hervieu 1903 (OCR) porte 23,60 et 1,63 pour le même point : chiffres douteux au décimètre près.", line='M1', de='reuilly_diderot', to='gare_de_lyon', sigma=0.5)
fact(AFAS, OCR(None), 'existing', 'floor_level', 'altitude_water_table', 25.90, 'm', 0.005, 'la même cote était de 25,90', 0.55, "Avenue Ledru-Rollin : nappe à 25,90, ouvrage plongé de 3,39 m dans la nappe (fond de fouille vers 22,51, déduit). Lecture OCR seule (page non relevée, vers 322-324).", line='M1', de='gare_de_lyon', to='bastille', sigma=0.5)
fact(H03, L(124, 142, None), 'existing', 'floor_level', 'altitude_background_of_excavation', 20.89, 'm', 0.005, 'Le fond de la fouille descendait à la cote 20,89', 0.85, "Passage sous le collecteur de Sébastopol (square de la Tour Saint-Jacques) : fond de fouille à 5,36 m sous la nappe rencontrée à 26,25 (Hervieu p. 124-125 et Bienvenüe AFAS). Rail à 22,69 : 1,80 m entre rail et fond de fouille. " + ERA, line='M1', de='chatelet', to='hotel_de_ville', sigma=0.5)
fact(AFAS, OCR(None), 'existing', 'floor_level', 'altitude_background_of_excavation', 19.88, 'm', 0.005, 'est à la cote 19,88', 0.6, "Place de la Concorde, traversée de la rue Royale : fond de fouille à 19,88, à 5,82 m sous la nappe rencontrée à 25,70. Lecture OCR seule (page non relevée, vers 324-326), cohérente avec le rail à 21,73.", line='M1', de='concorde', to='champs_elysees_clemenceau', sigma=0.5)
# -- gabarits et valeurs types (Hervieu 1903, Biette 1906)
fact(H03, L(91, 109, None), 'existing', 'depth', 'depth_rail_type', 7, 'm', 0.5, '7 mètres environ entre le niveau des rails et le sol', 0.85, "Souterrain voûté courant : profondeur totale sous radier de 8 m ou un peu moins. Valeur type.", line='M1')
fact(H03, L(91, 109, None), 'existing', 'depth', 'depth_invert_type', 8, 'm', 0.5, 'une profondeur totale sous radier de 8 mètres ou un peu moins', 0.85, "Souterrain voûté courant. Valeur type.", line='M1')
fact(H03, L(36, 54, None, 'ocr_verified_non_on_image'), 'existing', 'dimension', 'height_platform_on_rail', 0.85, 'm', 0.005, 'leur hauteur au-dessus du niveau des rails est de 0,85 m.', 0.85, "Quais des stations (1900). La page 91 du même volume porte 1,05 imprimé, corrigé à la main en 0,85. Sert à passer d'une cote de rail à une cote de quai.")
fact(H03, L(166, 184, None), 'existing', 'depth', 'depth_rail_trench_covered', 4.80, 'm', 0.005, 'le premier correspond à 4,80 m.', 0.85, "Type à tablier métallique (tranchée couverte, stations « à fleur de sol ») : profondeur du rail à laquelle il correspond ; ailleurs dans le volume (OCR) : 3,533 m du rail au-dessous des poutres, « ce qui place le rail à 4,80 m. au-dessous de la surface du sol ».  Lu sur l'image (p. 166). Valeur type pour les stations à plafond métallique.", sigma=0.3)
fact(H03, L(166, 184, None), 'existing', 'depth', 'depth_rail_underground_min_vault', 6.15, 'm', 0.005, 'le second à 6,15 m.', 0.8, "Profondeur du rail à partir de laquelle le souterrain voûté est possible (le premier type, tranchée couverte, correspond à 4,80 m). L'OCR écrit « 6, 15 » ; lu sur l'image.", sigma=0.3)
fact(BIE, L(37, 46, None, 'ocr_verified_non_on_image'), 'existing', 'depth', 'depth_rail_type', 6, 'm', 0.5, 'le rail et la surface du sol descend à 6 mètres, environ', 0.7, "Limite d'emploi du type voûté selon Biette (en deçà : tablier métallique). Texte OCR.")
fact(H03, L(167, 185, None, 'ocr_verified_non_on_image'), 'existing', 'dimension', 'free_height_under_viaduct', 5.20, 'm', 0.005, 'soit 5,20 m. du dessous des poutres', 0.75, "Viaduc de la ligne 2 : hauteur minimale au-dessus des voies charretières, 6,36 m au-dessous du rail, 5,20 m au-dessous des poutres. Texte OCR, confirmé par Wikipédia FR (5,20 m).", line='M2', sigma=0.1)
fact('wikipedia_fr', 'Ligne 2 du métro de Paris', 'existing', 'dimension', 'free_height_under_viaduct', 5.20, 'm', 0.005, 'une hauteur libre de 5,20 mètres entre la voirie et les poutres', 0.7, "Viaduc de la ligne 2 (stations aériennes Barbès - Rochechouart, La Chapelle, Stalingrad, Jaurès) : le rail est à environ 6,4 m au-dessus de la chaussée (Hervieu).", line='M2', sigma=0.1)
fact(H03, L(167, 185, None, 'ocr_verified_non_on_image'), 'existing', 'dimension', 'height_rail_on_roadway_viaduct', 6.36, 'm', 0.005, 'a été fixée à 6,36 m. du dessous du rail', 0.7, "Viaduc de la ligne 2 : hauteur minimale du dessous du rail au-dessus des chaussées. Texte OCR.", line='M2', sigma=0.1)
fact(H03, L(166, 184, None, 'ocr_verified_non_on_image'), 'existing', 'dimension', 'length_rampe', 127.90, 'm', 0.005, 'à 127,90 m. et 186,47 m. la longueur des deux ouvrages', 0.7, "Ligne 2 : longueurs des deux ouvrages de passage souterrain/viaduc (boulevard Rochechouart : 127,90 m ; boulevard de la Villette : 186,47 m), à la déclivité maximale de 0,04. Texte OCR.", line='M2', value_2=186.47)
fact(H03, L(207, 225, None), 'existing', 'floor_level', 'altitude_invert_tunnel', 60.35, 'm', 0.005, 'radier du tunnel (60,35)', 0.5, "Ligne 2, tête de la tranchée couverte de la rampe (côté Anvers / Barbès) : radier du tunnel 60,35, radier de l'égout 52,01, « hauteur de 6,34 m » : l'arithmétique donne 8,34, l'un des trois nombres est faux dans l'original. sigma élargi à 2 m. " + ERA, line='M2', de='anvers', to='barbes_rochechouart', sigma=2.0)
# -- line 2 / 3: Villiers, Père Lachaise
fact('wikipedia_fr', 'Villiers (métro de Paris)', 'existing', 'floor_level', 'lowering_station', 1.6, 'm', 0.05, "abaisser le niveau de la future station d'1,6 m", 0.7, "Station de la ligne 3 à Villiers abaissée de 1,6 m par rapport à celle de la ligne 2 (pour passer ensuite sous la ligne 2). Hervieu 1908 p. 346 : escaliers de dix marches entre les deux stations accolées.", line='M3', station_id='villiers', de='villiers:M2', to='villiers:M3')
fact(H08, OCR(346), 'existing', 'floor_level', 'height_difference_between_stations', None, None, None, 'escaliers de dix marches', 0.7, "Villiers : communication entre les deux stations accolées (lignes 2 et 3) par des escaliers de dix marches dans le piédroit commun (environ 1,6 m ; déduit, non cité).", line='M3', station_id='villiers', means='stair', de='villiers:M2', to='villiers:M3')
# -- ligne 3 : Auber/Scribe, canal Saint-Martin
fact(H08, L(346, 398, None), 'existing', 'floor_level', 'altitude_ground', 35.54, 'm', 0.005, 'et le sol est à la cote 35,54 m.', 0.85, "Carrefour des rues Auber et Scribe (ligne 3 entre Opéra et Havre - Caumartin). " + ERA, line='M3', de='opera', to='havre_caumartin', sigma=0.3)
fact(H08, OCR(346), 'existing', 'floor_level', 'altitude_invert_collector', 25.58, 'm', 0.005, 'est de 25,58 m., celle de son extrados 31,05 m.', 0.8, "Collecteur de Clichy sous la ligne 3 au carrefour Auber/Scribe ; extrados à 31,05 (voûte remplacée par un tablier métallique au croisement). Phrase : « La cote d'altitude du radier du collecteur en ce point est de 25,58 m. » (texte OCR, non relu sur image).", line='M3', de='opera', to='havre_caumartin', sigma=0.3)
fact(H08, OCR(346), 'existing', 'floor_level', 'altitude_extrados_collector', 31.05, 'm', 0.005, 'celle de son extrados 31,05 m.', 0.8, "Collecteur de Clichy au carrefour Auber/Scribe.", line='M3', de='opera', to='havre_caumartin', sigma=0.3)
fact(H08, OCR(354), 'existing', 'floor_level', 'altitude_below_invert_canal', 26.74, 'm', 0.005, 'la cote 26,74 m.', 0.8, "Canal Saint-Martin au-dessus de la ligne 3 : « le dessous du radier du canal [à] la cote 26,74 m. » (l'OCR écrit « k la cote » ; chiffre non relu isolément sur image). " + ERA, line='M3', de='republique', to='parmentier', sigma=0.3)
fact(H08, OCR(354), 'existing', 'dimension', 'free_height_invert_canal_extrados', 3.70, 'm', 0.005, 'libre de 3,70 m.', 0.7, "Entre le dessous du radier du canal et l'extrados du souterrain de la ligne 3. Le même volume (p. 233) parle d'une « épaisseur de sol (2 mètres) » : désaccord interne, sigma élargi à l'écart. Texte OCR (« une [h]auteur libre de 3,70 m. »).", line='M3', de='republique', to='parmentier', sigma=1.7)
fact(H08, OCR(354), 'existing', 'floor_level', 'altitude_water_table', 23.83, 'm', 0.005, 'dont le niveau est à la cote 23,83 m.', 0.8, "Nappe aquifère traversée par la ligne 3 sous le canal Saint-Martin. " + ERA, line='M3', de='republique', to='parmentier', sigma=0.3)
fact(H08, OCR(233), 'existing', 'floor_level', 'lowering_profile', 4, 'm', 0.5, "s'abaisse d'abord de 4 mètres environ", 0.7, "Ligne 3 : de la station « Rue du Temple » à la place de la République (passage sous la ligne 5). « Environ ».", line='M3', de='temple', to='republique')
fact(H08, OCR(233), 'existing', 'floor_level', 'lowering_profile', 6, 'm', 0.5, 'de plus de 6 mètres encore', 0.7, "Ligne 3 : de la place de la République au passage sous le canal Saint-Martin. Borne inférieure.", line='M3', de='republique', to='parmentier', bound='min')
fact('wikipedia_fr', 'Ligne 3 du métro de Paris', 'existing', 'dimension', 'rampe', 40, '‰', 0.5, 'remonte alors en rampe de 40 ‰ sur 155 m', 0.7, "Après le canal Saint-Martin, vers la place de la République. Hervieu 1908 p. 354 (image) : pente de 0,04 sur 155 m commençant à 115 m de la station, puis rampe de 0,04 sur 239 m.", line='M3', de='parmentier', to='republique', length_m=155)
fact('wikipedia_fr', 'Ligne 3 du métro de Paris', 'existing', 'dimension', 'slope', 40, '‰', 0.5, 'longue de 831 mètres et en pente de 40 ‰', 0.7, "Interstation Gambetta - Père Lachaise.", line='M3', de='gambetta', to='pere_lachaise', length_m=831)
fact('wikipedia_fr', 'Ligne 3 du métro de Paris', 'existing', 'dimension', 'slope', 40, '‰', 0.5, 'le tunnel descend toujours en pente de 40 ‰', 0.7, "Sous l'avenue de la République, de Père Lachaise vers Rue Saint-Maur et Parmentier.", line='M3', de='pere_lachaise', to='parmentier')
fact('wikipedia_fr', 'Ligne 3 du métro de Paris', 'existing', 'dimension', 'slope', 40, '‰', 0.5, 'la ligne 3 est en pente de 40 ‰', 0.7, "Après Wagram et Pereire, pour passer sous la ligne d'Auteuil (RER C).", line='M3', de='pereire', to='porte_de_champerret')
fact('wikipedia_fr', 'Porte de Bagnolet (métro de Paris)', 'existing', 'depth', 'depth_anchor_piles', 27, 'm', 0.5, 'ancrés dans le calcaire à vingt-sept mètres de profondeur', 0.7, "Fondations de la station (quatre-vingts pieux d'un mètre de diamètre) : profondeur des pieux, pas celle des quais.", line='M3', station_id='porte_de_bagnolet')
# -- Opéra (shared structure)
P426 = L(426, 437, 'page_n437.jpg')
fact(ICF, P426, 'existing', 'depth', 'depth_rail', 16, 'm', 0.5, 'rails sont à 16 m au-dessous du sol, à la cote 20,13', 0.8, "Ouvrage de la place de l'Opéra : ligne n° 8 (Auteuil-Opéra, actuelle ligne 8) au niveau inférieur, rails à 16 m sous le sol, cote 20,13. Autre lot (M8) ; donne l'ordre vertical 3 > 7 > 8.", line='M8', ent_prop=['station:opera:M8'], altitude_ngf_m=20.13)
fact(ICF, P426, 'existing', 'floor_level', 'altitude_rail', 25.23, 'm', 0.005, 'Ceux de la ligne n° 7 sont à la cote 25,23', 0.8, "Ouvrage de la place de l'Opéra : rails de la ligne 7 (niveau intermédiaire). Autre lot (M7). " + ERA, line='M7', ent_prop=['station:opera:M7'], sigma=0.5)
fact(ICF, P426, 'existing', 'floor_level', 'altitude_water_table', 24.10, 'm', 0.005, "La nappe d'eau se trouve à la cote 24,10", 0.8, "Place de l'Opéra. " + ERA, line='M3', station_id='opera', sigma=0.3)
fact(ICF, P426, 'existing', 'floor_level', 'altitude_foundation', 11, 'm', 0.5, 'reposant sur le terrain solide à la cote 11', 0.6, "Massifs de l'ouvrage de l'Opéra fondés par caissons à air comprimé, arasés à la cote 24. Hervieu 1908 (p. 389, OCR) donne des arrêts de caissons à 13,61, 13,49 et 13,93 : désaccord, sigma élargi à l'écart.", line='M3', station_id='opera', sigma=2.9)
fact('wikipedia_de', 'Opéra (Métro Paris)', 'existing', 'depth', 'depth_structure', 21, 'm', 0.5, 'wurde ein 21 m tiefer Zylinder mit gemauerten Wänden geschaffen', 0.6, "Ouvrage commun de la place de l'Opéra (croisement des lignes 3, 7 et 8 sur trois niveaux) : profondeur du puits maçonné, pas celle d'un quai. Wikipédia FR/EN donnent 20 m.", line='M3', station_id='opera')
# -- line 4: crossing of the Seine
P912 = L(912, 927, 'page_n927.jpg')
P911 = L(911, 926, 'page_n926.jpg')
fact(BIE, L(53, 62, None), 'projected', 'depth', 'depth_extrados_under_seine', 5.62, 'm', 0.005, "l'extrados de la voûte à 5 m. 62", 0.85, "Ligne 4 sous le grand bras : extrados de la voûte à 5,62 m en contre-bas du plan d'eau normal de la Seine (27,20), soit extrados vers 21,58 (déduit).", line='M4', de='chatelet', to='cited')
fact(ICF, P912, 'projected', 'dimension', 'cover_of_earth_under_river', 1.5, 'm', 0.25, 'de 1,50 m à 2 m au-dessus de la voûte', 0.8, "Hauteur de terre minimale au-dessus de la voûte à la traversée sous le fleuve : 1,50 à 2 m.", line='M4', de='chatelet', to='saint_michel', value_min=1.5, value_max=2.0)
fact(ICF, P912, 'projected', 'dimension', 'rampe', 6, '‰', 0.5, 'rampe de 6 mm à la traversée sous le petit bras', 0.8, "Ligne 4 entre Cité et Saint-Michel : rampe de 6 mm par mètre, puis palier à la station Saint-Michel. Cohérent avec les cotes de rail 16,05 et 19,17.", line='M4', de='cited', to='saint_michel')
fact(ICF, P912, 'projected', 'floor_level', 'raising_rail', 3, 'm', 0.5, 'relever la cote du rail de 3 m environ', 0.8, "Le fonçage vertical par caissons a permis de relever le rail d'environ 3 m par rapport au projet au bouclier (Le Génie civil : avant-projet à 13,10, soit 2,95 m plus bas ; lecture OCR).", line='M4', de='chatelet', to='cited')
fact(ICF, P912, 'projected', 'dimension', 'length_platform', 75, 'm', 0.5, 'quais est de 75 m, et leur largeur 3,50 m', 0.8, "Stations Cité et Saint-Michel (projet 1905) : quais de 75 m × 3,50 m.", line='M4', station_id='cited', width_m=3.5)
fact(ICF, P911, 'existing', 'floor_level', 'altitude_water_table', 35.50, 'm', 0.005, 'à la cote (35,50) vers la gare du Nord', 0.75, "Niveau probable des eaux souterraines (nappe supérieure) vers la gare du Nord, ligne 4. " + ERA, line='M4', station_id='gare_du_nord', sigma=0.5)
fact(ICF, P911, 'existing', 'floor_level', 'altitude_water_table', 27.00, 'm', 0.005, 'cote (27,00) vers Saint-Germain-des-Prés', 0.75, "Niveau des eaux sur la rive gauche, ligne 4. " + ERA, line='M4', station_id='saint_germain_des_pres', sigma=0.5)
fact(GC, L(69, 90, 'page_n90.jpg'), 'projected', 'dimension', 'length_structure_station', 118, 'm', 0.5, 'ensemble de 118 mètres de longueur', 0.75, "Stations Cité et Saint-Michel : trois caissons formant un ensemble de 118 m (caisson central de la station et deux puits elliptiques d'accès de 18,50 m × 26 m). Wikipédia FR attribue 118 m aux quais : confusion probable (quais de 75 m selon les Mémoires ICF).", line='M4', station_id='cited')
fact('wikipedia_fr', 'Cité (métro de Paris)', 'existing', 'dimension', 'height_key_of_vault', 12.5, 'm', 0.05, 'sa clé culminant à 12,5 mètres', 0.5, "Hauteur de la clé de voûte de la station Cité ; niveau de référence non dit (hauteur intérieure du caisson ?) : objet inconnu, sigma élargi.", line='M4', station_id='cited', sigma=2.0)
fact('wikipedia_fr', 'Cité (métro de Paris)', 'existing', 'dimension', 'width_caisson', 16.5, 'm', 0.05, 'trois caissons en acier de 16,5 mètres de large', 0.7, "Station Cité (même disposition à Saint-Michel). Concorde avec les Mémoires ICF (16,50 m).", line='M4', station_id='cited')
fact('wikipedia_fr', 'Cité (métro de Paris)', 'existing', 'dimension', 'length_platform', 118, 'm', 0.5, 'Les quais font 118 mètres de long', 0.4, "Douteux : 118 m est la longueur de l'ensemble des trois caissons (Le Génie civil 1905) ; quais de 75 m au projet.", line='M4', station_id='cited', sigma=22)
fact('wikipedia_fr', 'Ligne 4 du métro de Paris', 'existing', 'dimension', 'slope', 40, '‰', 0.5, 'la ligne plonge par une rampe de 40 ‰', 0.7, "Après Châtelet, vers le sud, sous trois lignes de métro puis sous le grand bras de la Seine.", line='M4', de='chatelet', to='cited')
# -- ligne 4 : prolongement sud
fact(DP, (4, 4), 'existing', 'depth', 'depth_tunnel', 20, 'm', 0.5, 'entre 15 et 25 mètres de profondeur', 0.75, "Tunnel du prolongement Mairie de Montrouge - Bagneux, creusé en souterrain sous d'anciennes carrières : fourchette 15-25 m, valeur = milieu (objet : tunnel, niveau non précisé).", line='M4', de='mairie_de_montrouge', to='bagneux_lucie_aubrac', value_min=15, value_max=25, sigma=5.0)
fact(AFT, (12, 12), 'projected', 'floor_level', 'height_difference_connection', 30, 'm', 0.5, '30 m de dénivelé', 0.7, "Correspondance entre la station Bagneux de la ligne 4 et la gare de la ligne 15 (Grand Paris Express) : 30 m de dénivelé, 3 min.", line='M4', station_id='bagneux_lucie_aubrac', means='connection', de='bagneux_lucie_aubrac:M4', to='bagneux_lucie_aubrac:M15')
fact(AFT, (25, 25), 'existing', 'dimension', 'length_box_station', 140, 'm', 0.5, '140m de long 15m de large', 0.7, "Station « Verdun Sud » (Barbara) : boîte de 140 m × 15 m, réalisée à partir de 3 puits d'attaque.", line='M4', station_id='barbara', width_m=15)
fact('wikipedia_fr', 'Bagneux - Lucie Aubrac (métro de Paris)', 'projected', 'depth', 'depth_platform', 36, 'm', 0.5, 'Ses quais seront établis à une profondeur de 36 m.', 0.6, "Quais de la future station de la ligne 15 (autre lot) ; cohérent avec 8 m (ligne 4) + 30 m de dénivelé annoncé par l'AFTES, à 2 m près.", line='M15', ent_prop=['station:bagneux_lucie_aubrac:M15'])
# -- line 1: ends
fact('wikipedia_fr', 'Ligne 1 du métro de Paris', 'existing', 'dimension', 'rampe', 60, '‰', 0.5, 'une rampe de 60 ‰, la plus forte du réseau parisien', 0.7, "Du pont de Neuilly (passage aérien) vers le souterrain de l'avenue Charles-de-Gaulle.", line='M1', de='esplanade_de_la_defense', to='pont_de_neuilly')
fact('wikipedia_fr', 'Ligne 1 du métro de Paris', 'existing', 'dimension', 'rampe', 40, '‰', 0.5, 'de fortes rampes de 40 ‰ pour franchir divers collecteurs', 0.7, "Prolongement de Nation / Porte de Vincennes à Château de Vincennes : profil « en montagnes russes ».", line='M1', de='porte_de_vincennes', to='chateau_de_vincennes')
fact(SOY, (145, 6), 'existing', 'floor_level', 'altitude_water_table', 44.70, 'm', 0.05, 'La nappe fut trouvée à la cote 44,70 environ', 0.7, "Prolongement de la ligne 1 à Vincennes (3e lot, près du Fort) : nappe « vers la cote des naissances des voûtes des souterrains », ce qui situe les naissances vers 44,7 (indication indirecte du niveau du tunnel près de Château de Vincennes ; pas un ancrage). Soyer 1934. Système altimétrique de 1934 non précisé.", line='M1', station_id='chateau_de_vincennes', sigma=0.5)
fact(SOY, (140, 1), 'existing', 'floor_level', 'altitude_ground', 50.00, 'm', 0.005, 'le situe à cote 50,00', 0.7, "Sol au terminus de la ligne (Château de Vincennes) selon Soyer 1934 ; 51,20 à la porte de Vincennes, 53,70 à l'avenue du Château.", line='M1', station_id='chateau_de_vincennes', sigma=0.3)
# -- line 2: gradients (Wikipedia FR)
W2 = 'Ligne 2 du métro de Paris'
fact('wikipedia_fr', W2, 'existing', 'dimension', 'rampe', 34.5, '‰', 0.05, 'monte en rampe de 34,5 ‰ vers la station Victor Hugo', 0.7, "De Porte Dauphine vers Victor Hugo.", line='M2', de='porte_dauphine', to='victor_hugo')
fact('wikipedia_fr', W2, 'existing', 'dimension', 'rampe', 40, '‰', 0.5, "Après une pente d'ascension de 40 ‰ puis un court palier", 0.7, "Sortie du souterrain après Anvers, montée au viaduc avant Barbès - Rochechouart.", line='M2', de='anvers', to='barbes_rochechouart')
fact('wikipedia_fr', W2, 'existing', 'dimension', 'slope', 40, '‰', 0.5, 'grâce à une pente de 40 ‰', 0.7, "Retour en souterrain sous le boulevard de la Villette après Jaurès, vers Colonel Fabien.", line='M2', de='jaures', to='colonel_fabien')
fact('wikipedia_fr', W2, 'existing', 'depth', 'depth_intrados_tunnel_sncf', 7, 'm', 0.5, "dont l'intrados est situé à environ 7 m sous la chaussée", 0.65, "Tunnels des Batignolles (faisceau de Saint-Lazare) sous la ligne 2 à Rome : la ligne 2 est insérée entre ces tunnels et la chaussée, « à fleur de sol ». « Environ ».", line='M2', station_id='rome')
# -- RER A at Étoile (other batch)
fact('wikipedia_en', 'Charles de Gaulle–Étoile station', 'existing', 'floor_level', 'height_difference_rer_a_under_metro', 30, 'm', 0.5, 'The RER line A station, 30 m deeper', 0.5, "Gare du RER A à Étoile « 30 m plus bas » que le métro (référence floue). Autre lot (RER).", line='RER A', ent_prop=['station:charles_de_gaulle_etoile:RERA'], sigma=2.5)
fact('wikipedia_nl', 'Charles de Gaulle - Étoile (metrostation)', 'existing', 'depth', 'depth_station', 25, 'm', 0.5, 'op een diepte van 25 meter', 0.45, "Gare du RER A à Étoile « à 25 m de profondeur » (objet non dit). Diverge de l'article anglais (30 m plus bas que le métro). Autre lot (RER).", line='RER A', ent_prop=['station:charles_de_gaulle_etoile:RERA'], sigma=2.5)
fact('wikipedia_de', 'Raspail (Métro Paris)', 'existing', 'dimension', 'height_key_on_rail', 5, 'm', 0.5, 'beträgt 5 m über der Schienenoberkante', 0.6, "Station voûtée type (Raspail) : clé de voûte à 5 m au-dessus du rail, quais de 4 m de large.", line='M4', station_id='raspail')
# -- level observations without a value (Wikipedia FR)
def obs(name_page, sid, line, quote, what, note):
    fact('wikipedia_fr', name_page + ' (métro de Paris)', 'existing', 'floor_level', what, None, None, None, quote, 0.7, note, line=line, station_id=sid)
FL = "Station sous tablier métallique, directement sous la chaussée : rail à environ 4,8 m sous le sol selon le type de 1900 (Hervieu 1903, p. 166) ; valeur type, pas une mesure de la station."
obs('Bastille', 'bastille', 'M1', 'Le plafond de la partie souterraine, établie à fleur de sol', 'a_flush_of_ground', "Station en partie à ciel ouvert au-dessus du canal (bassin de l'Arsenal) ; partie couverte à fleur de sol.")
obs('Champs-Élysées - Clemenceau', 'champs_elysees_clemenceau', 'M1', "Le point d'arrêt de la ligne 1, à fleur de sol", 'a_flush_of_ground', FL)
obs('Hôtel de Ville', 'hotel_de_ville', 'M1', 'La station de la ligne 1 est établie à fleur de sol', 'a_flush_of_ground', FL)
obs('Louvre - Rivoli', 'louvre_rivoli', 'M1', 'Établie à fleur de sol, elle possède un plafond métallique', 'a_flush_of_ground', FL)
obs('Nation', 'nation', 'M1', 'Établie à fleur de sol, son plafond est constitué d\'un tablier métallique', 'a_flush_of_ground', FL)
obs('Palais-Royal - Musée du Louvre', 'palais_royal_musee_du_louvre', 'M1', 'La station de la ligne 1 est établie à fleur de sol', 'a_flush_of_ground', FL)
obs('Tuileries', 'tuileries', 'M1', 'Établie à fleur de sol, le plafond est constitué d\'un tablier métallique', 'a_flush_of_ground', FL)
obs('Concorde', 'concorde', 'M1', 'plafond de la station de la ligne 1 est un tablier métallique', 'ceiling_tablier_metal', FL)
fact('wikipedia_fr', 'Gare de Lyon (métro de Paris)', 'existing', 'dimension', 'width_tablier', 23.90, 'm', 0.005, "sont recouverts d'un tablier métallique de 23,90 mètres de largeur", 0.7, "Quais de la ligne 1 construits à ciel ouvert, sous tablier métallique portant la chaussée du boulevard Diderot. " + FL, line='M1', station_id='gare_de_lyon')
obs('Rome', 'rome', 'M2', 'Elle est établie à fleur de sol, directement sous la voirie', 'a_flush_of_ground', FL + " La ligne passe au-dessus de la tranchée ferroviaire de Saint-Lazare.")
obs('Barbès - Rochechouart', 'barbes_rochechouart', 'M2', 'sur la ligne 2, en viaduc au-dessus du terre-plein central', 'elevated_viaduct', "Station aérienne : rail au-dessus de la chaussée (au moins 6,36 m selon Hervieu 1903).")
obs('Stalingrad', 'stalingrad', 'M2', 'sur la ligne 2, en viaduc au-dessus du terre-plein central', 'elevated_viaduct', "Station aérienne : rail au-dessus de la chaussée (au moins 6,36 m selon Hervieu 1903).")
obs('Jaurès', 'jaures', 'M2', 'sur la ligne 2, en viaduc selon un axe nord-sud', 'elevated_viaduct', "Station aérienne : rail au-dessus de la chaussée (au moins 6,36 m selon Hervieu 1903).")
obs('La Chapelle', 'la_chapelle', 'M2', 'ici adapté aux stations aériennes de la ligne 2', 'elevated_viaduct', "Station aérienne (mention indirecte).")
obs('Opéra', 'opera', 'M3', 'La station de la ligne 3 est établie à fleur de sol', 'a_flush_of_ground', FL + " Cohérent avec le rail à 29,73 pour un sol vers 35,5.")
obs('Havre - Caumartin', 'havre_caumartin', 'M3', 'La station de la ligne 3, située à fleur de sol', 'a_flush_of_ground', FL + " À l'aplomb du tunnel du RER A.")
obs('Saint-Lazare', 'saint_lazare', 'M3', 'à fleur de sol au-dessus du tunnel de la ligne 13', 'a_flush_of_ground', FL + " Ordre vertical : ligne 3 au-dessus de la ligne 13.")
obs('Père Lachaise', 'pere_lachaise', 'M3', 'Les quais de la ligne 3 sont établis à fleur de sol', 'a_flush_of_ground', FL + " La ligne 2 passe dessous (quais à plus de 13 m).")
obs("Château d'Eau", 'chateau_d_eau', 'M4', 'Établie à fleur de sol, le plafond est constitué d\'un tablier métallique', 'a_flush_of_ground', FL)
obs('Réaumur - Sébastopol', 'reaumur_sebastopol', 'M4', 'Les quais de la ligne 4 sont établis à fleur de sol', 'a_flush_of_ground', FL)
obs('Réaumur - Sébastopol', 'reaumur_sebastopol', 'M3', 'la ligne 3 passant sous la ligne 4', 'order_vertical', "Ordre vertical à Réaumur - Sébastopol : ligne 4 au-dessus, ligne 3 dessous.")
obs('Strasbourg - Saint-Denis', 'strasbourg_saint_denis', 'M4', 'Le plafond est un tablier métallique', 'ceiling_tablier_metal', FL)
obs("Porte d'Orléans", 'porte_d_orleans', 'M4', 'Établie à fleur de sol, le plafond est constitué d\'un tablier métallique', 'a_flush_of_ground', FL)

# ---------------------------------------------------------------- checks
ids = [d['id'] for d in ANC + FACTS]
assert len(ids) == len(set(ids)), 'identifiants en double'
for d in ANC:
    assert ('depth_m' in d) != ('altitude_ngf_m' in d)
    assert d['sigma'] >= d['resolution']
    if d['measured_object'] == 'unknown':
        assert d['sigma'] >= d['resolution'] + 2 - 1e-9, d['id']
for d in ANC + FACTS:
    assert len(d['quote'].split()) <= 12, d['quote']
    if d['verification_quote'] == 'ECHEC':
        print('ECHEC', d['id'], d['quote'])
for f in set(d['file'] for d in ANC + FACTS):
    if not os.path.exists(RAC + f):
        ALERTS.append('fichier absent : ' + f)
if ALERTS:
    print('\n'.join('ALERTE ' + a for a in ALERTS))
    if '--force' not in sys.argv:
        sys.exit(1)

os.makedirs(RAC + 'data/interim/depth-hunter', exist_ok=True)
with open(RAC + f'data/interim/depth-hunter/{BATCH}.jsonl', 'w', encoding='utf-8') as f:
    for d in ANC:
        f.write(json.dumps(d, ensure_ascii=False) + '\n')
with open(RAC + f'data/interim/depth-hunter/{BATCH}_faits.jsonl', 'w', encoding='utf-8') as f:
    for d in FACTS:
        f.write(json.dumps(d, ensure_ascii=False) + '\n')

# ---------------------------------------------------------------- summary for the report
st = [d for d in ANC if d['carried'] == 'station']
tu = [d for d in ANC if d['carried'] == 'tunnel']
with_ = {(d['station_id'], d['line']) for d in st}
summary = {'anchors_total': len(ANC), 'anchors_station': len(st), 'anchors_tunnel': len(tu), 'facts': len(FACTS),
         'by_line': {l: {'station': sum(1 for d in st if d['line'] == l), 'tunnel': sum(1 for d in tu if d['line'] == l),
                           'stations_with_value': len({k for k in with_ if k[1] == l}), 'stations_of_batch': int((batch.line == l).sum())} for l in LINES},
         'no_value': {l: sorted(NAME[k] for k in GROUND if k[1] == l and k not in with_) for l in LINES},
         'proposed_entities': sorted({d['proposed_entity'] for d in ANC if d['proposed_entity']} | {e for d in FACTS for e in d['proposed_entities']}),
         'verif': {v: sum(1 for d in ANC + FACTS if d['verification_quote'] == v) for v in sorted({d['verification_quote'] for d in ANC + FACTS})}}
json.dump(summary, open(os.path.dirname(os.path.abspath(__file__)) + '/m01_m04_bilan.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: summary[k] for k in ('anchors_total', 'anchors_station', 'anchors_tunnel', 'facts', 'by_line', 'verif')}, ensure_ascii=False, indent=1))
