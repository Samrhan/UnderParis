# Builds data/interim/documentalist/invalides_stalingrad_equipements_faits.jsonl and checks each quote against the
# document text. Run from the repository root with .venv/bin/python -I -W ignore <this script>
# Verification: text of the page (PDF) or of the file, normalized spaces; if the quote breaks a word at the line end
# (« abandon-/ner »), it is also searched for in the text where the « -<return> » breaks are joined. The
# citation_controle field says which of the two forms was found.
import json, re, glob, html
import fitz

R = 'data/raw/'
HL = {}
for d in glob.glob(R + 'histolab_ratp_per00*_*'):
    b = d.split('histolab_ratp_')[1]
    pdf = glob.glob(d + '/*.pdf')
    meta = glob.glob(d + '/*.pdf.meta.json')
    if pdf and meta:
        HL[b] = (pdf[0], json.load(open(meta[0]))['url'])

def hl(b):
    return ('histolab_ratp_' + b, HL[b][1], HL[b][0])

WP_STAL = ('wikipedia_fr:Stalingrad (métro de Paris)', 'https://fr.wikipedia.org/wiki/Stalingrad_(métro_de_Paris)',
           R + 'wikipedia/fr/Stalingrad (métro de Paris).html')
WP_INV = ('wikipedia_fr:Invalides (métro de Paris)', 'https://fr.wikipedia.org/wiki/Invalides_(métro_de_Paris)',
          R + 'wikipedia/fr/Invalides (métro de Paris).html')
WP_L2 = ('wikipedia_fr:Ligne 2 du métro de Paris', 'https://fr.wikipedia.org/wiki/Ligne_2_du_métro_de_Paris',
         R + 'wikipedia/fr/Ligne 2 du métro de Paris.html')
HERV = ('archiveorg_lechemindefermt01biengoog', 'https://archive.org/details/lechemindefermt01biengoog',
        R + 'archiveorg_lechemindefermt01biengoog/lechemindefermt01biengoog_djvu.txt')

_cache = {}
def norm(s):
    s = s.replace(' ', ' ').replace('’', "'").replace(' ', ' ')
    return re.sub(r'\s+', ' ', s).strip()

def texts(file, page):
    key = (file, page)
    if key in _cache:
        return _cache[key]
    if file.endswith('.pdf'):
        raw = fitz.open(file)[page - 1].get_text()
    elif file.endswith('.html'):
        t = open(file).read()
        t = re.sub(r'<style.*?</style>|<script.*?</script>', '', t, flags=re.S)
        raw = html.unescape(re.sub(r'<[^>]+>', ' ', t)) + ' ||| ' + html.unescape(re.sub(r'<[^>]+>', '', t))
    else:
        raw = open(file, errors='ignore').read()
    reglued = re.sub(r'-[ \t]*\n\s*', '', raw)
    _cache[key] = (norm(raw), norm(reglued))
    return _cache[key]

def sigma(val, res, state, evidence):
    if val is None:
        return None
    s = res
    if state in ('projected', 'unknown'):
        s += 0.10 * abs(val)
    if evidence == 'measured_image':
        s += 0.15 * abs(val)
    return round(s, 3)

F = []
def fact(src, page, station, state, typ, prop, quantity, value, unit, res, evidence, quote, conf, note,
         means=None, de=None, to=None, object=None, date_object=None, line=None, status_object=None):
    sid, url, file = src
    F.append(dict(id=None, source_id=sid, source_url=url, file=file, page=page, state=state, type=typ,
                  entities=[], proposed_entities=prop, quantity=quantity, value=value, unit=unit,
                  resolution=res if value is not None else None,
                  sigma=sigma(value, res, state, evidence), evidence=evidence, quote=quote,
                  verified_quote=None, quote_check=None, means=means, de=de, to=to, confidence=conf,
                  note=note, station_id=station, line=line, measured_object=object, date_object=date_object,
                  status_object=status_object, republishable='non' if sid.startswith('histolab') or sid.startswith('archiveorg') else 'oui (CC BY-SA)'))

INV, STA = 'invalides', 'stalingrad'

# =============================================================== INVALIDES
# ---- RATP bulletin Jan.-Feb. 1969: line 8 platforms
b = hl('per001_196901')
fact(b, 13, INV, 'existing', 'dimension', ['ist_inv_quai_m8'],
     "longueur du quai le plus long de la station M8 (avant allongement)", 105, 'm', 0.5, 'text',
     "a même un quai de 75 m et un quai de 105", 0.75,
     "Avant-projet d'allongement des quais courts de six stations de la ligne 8 (dont Invalides), approuvé le 10 janvier 1969. Le quai de 105 m n'est pas désigné (direction non écrite).",
     object='quai M8', date_object='1969', line='M8')
fact(b, 13, INV, 'existing', 'dimension', ['ist_inv_quai_m8'],
     "longueur du quai court de la station M8 (avant allongement)", 75, 'm', 0.5, 'text',
     "a même un quai de 75 m et un quai de 105", 0.75,
     "Même phrase. Allongement à 105 m prévu (avant-projet 1969) ; sa réalisation n'est pas écrite dans le lot.",
     object='quai M8', date_object='1969', line='M8')

# ---- RATP bulletin Jul.-Aug. 1975: transformation of the station
b = hl('per001_197507')
fact(b, 12, INV, 'existing', 'space', ['ist_inv_demi_stations_mortes'],
     "deux demi-stations « mortes » sur les anciens raccordements des lignes 14 et 8", None, None, None, 'text',
     "demi-stations «mortes», établies sur des voies qui devaient", 0.85,
     "Construites vers 1912-1922 pour la « ceinture intérieure » ; elles encadraient la station M8 (p. 12 : « deux demi-stations encadrant celle de la ligne n° 8 »).",
     object='demi-stations', date_object='1975', line='M8, M13')
fact(b, 14, INV, 'existing', 'space', ['ist_inv_quai_m13_sud'],
     "demi-station direction sud de la ligne 13-14 : ancien quai terminal avec la voie située à l'est",
     None, None, None, 'text', "comprendra l'ancien quai terminal avec la voie située à l'est", 0.85,
     "La voie ouest est gardée comme voie d'évitement vers les garages de la boucle (même paragraphe). Écrit au futur en 1975 ; en service depuis le 9 nov. 1976 (Wikipédia, ist_eq_038).",
     object='demi-station M13 dir. sud', date_object='1975', line='M13')
fact(b, 14, INV, 'existing', 'space', ['ist_inv_quai_m13_nord'],
     "demi-station direction nord établie dans l'ancienne demi-station du raccordement M8 - M14",
     None, None, None, 'text', "en direction nord, la demi-station sera établie dans le gros oeuvre", 0.85,
     "Suite : « de l'ancienne demi-station inutilisée du raccordement de la ligne n° 8 vers la ligne n° 14, les positions respectives de la voie et du quai étant inversées ».",
     object='demi-station M13 dir. nord', date_object='1975', line='M13')
fact(b, 14, INV, 'existing', 'dimension', ['ist_inv_quai_m13_sud', 'ist_inv_quai_m13_nord'],
     "longueur des quais de la station M13 après allongement côté nord", 105, 'm', 0.5, 'text',
     "a été combiné avec un allongement des quais à 105 m.", 0.8,
     "Allongement fait avec le raccordement de la ligne 13 au nord de la station (travaux 1973-1976).",
     object='quais M13', date_object='1975', line='M13')
fact(b, 14, INV, 'existing', 'link', [],
     "ouvrage de raccordement vers la ligne 13, en construction sous l'aérogare des Invalides", None, None, None, 'text',
     "en cours de construction sous l'aérogare des Invalides", 0.75,
     "Ouvrage de voies au nord de la station (deux voies principales et une voie de manoeuvre vers les garages).",
     object='raccordement de voies', date_object='1975', line='M13')
fact(b, 15, INV, 'existing', 'space', ['ist_inv_salle_billets_origine'],
     "salle des billets d'origine, très exiguë, débouché en bordure de la rue de Constantine, reliée à l'extrémité nord des quais",
     None, None, None, 'text', "une salle des billets très exiguë avec un débouché en bordure", 0.85,
     "Suite : « de la rue de Constantine, communiquant par des couloirs et des escaliers avec l'extrémité nord des quais des stations ». Remplacée par la nouvelle salle (ouvrages construits à son emplacement).",
     object='salle des billets (1913-1974)', date_object='avant 1975', line='M8, M13', status_object='supprimé')
fact(b, 15, INV, 'existing', 'link', ['ist_inv_corresp_m8_m13'],
     "couloirs et escaliers de correspondance d'origine entre le milieu du quai unique M14 et les deux quais M8",
     None, None, None, 'text', "le milieu du quai unique de la ligne ry 14", 0.8,
     "« ry » = n° (OCR). Une partie de ces couloirs et escaliers a été conservée dans la transformation (même page).",
     means='couloirs et escaliers', de='milieu du quai unique M14 (auj. M13 dir. sud)', to='quais M8',
     object='correspondance M8 - M13', date_object='avant 1975', line='M8, M13')
fact(b, 15, INV, 'existing', 'space', ['ist_inv_salle_billets'],
     "vaste salle des billets à l'extrémité nord de la station M8 (1975)", None, None, None, 'text',
     "une vaste salle des billets à l'extrémité nord de la station", 0.85,
     "Débouché sur la rue de Constantine (même alinéa). Mise en service le 1er avril 1975 (ist_eq_013). Déjà résumée en note de hl_090.",
     object='salle des billets', date_object='1975', line='M8')
fact(b, 15, INV, 'existing', 'link', ['ist_inv_salle_billets', 'ist_inv_acces_constantine'],
     "escalier mécanique du débouché rue de Constantine (salle des billets vers la rue)", 5.37, 'm', 0.005, 'text',
     "équipé d'un escalier mécanique de 5,37 m d'élévation", 0.85,
     "Élévation = écart de hauteur entre la salle des billets et la rue (débouché). Sens non écrit. Déjà cité en note de hl_090 ; fait propre ici.",
     means='escalator', de='salle des billets (extrémité nord M8)', to='rue de Constantine (débouché)',
     object='escalier mécanique', date_object='1975', line='M8')
fact(b, 15, INV, 'existing', 'link', ['ist_inv_corresp_m8_m13'],
     "couloirs et escaliers à sens unique pour les flux les plus importants", None, None, None, 'text',
     "couloirs et escaliers à sens unique pour les flux", 0.7,
     "Tracés non écrits.", means='couloirs et escaliers', object='correspondance M8 - M13', date_object='1975', line='M8, M13')
fact(b, 15, INV, 'existing', 'access', ['ist_inv_salle_billets'],
     "mise en service de la nouvelle salle des billets", None, None, None, 'text',
     "salle des billets a été mise en service", 0.8, "Date écrite à la suite : « le 1- avril 1975 » (OCR de « 1er »).",
     object='salle des billets', date_object='1975-04-01', line='M8')
fact(b, 15, INV, 'existing', 'floor_level', ['ist_inv_salle_billets'],
     "nouveaux ouvrages (tunnel et nouvelle salle) construits à l'air libre sous les terre-pleins de l'esplanade",
     None, None, None, 'text', "construit à l'air libre sous les terre-pleins de l'esplanade", 0.75,
     "Ouvrages en béton armé de section rectangulaire ; une petite partie en souterrain sous les accès au parking de l'esplanade. Indique des ouvrages peu profonds (tranchée ouverte), sans cote.",
     object='salle des billets et tunnel', date_object='1975', line='M8, M13')

# ---- RATP bulletin March-April 1976: interchange escalator
b = hl('per001_197604')
fact(b, 31, INV, 'existing', 'link', ['ist_inv_corresp_m8_m13'],
     "mise en service de l'escalier mécanique de correspondance partant du quai M8 dir. Balard (mars 1976)",
     None, None, None, 'text', "partant du quai direction Balard de la ligne 8", 0.85,
     "Même appareil que hl_090 (4,74 m d'élévation) : la date de mise en service est le fait nouveau.",
     means='escalator', de='quai M8 dir. Balard', to='quais M14 (auj. M13)',
     object='escalier mécanique', date_object='1976-03', line='M8, M13')

# ---- Bulletin RATP sept.-oct. 1976 : jonction 13-14
b = hl('per001_197609')
fact(b, 10, INV, 'existing', 'dimension', [],
     "longueur de la culotte de raccordement (passage de deux à trois voies à l'entrée nord de la station)", 129.22, 'm', 0.005, 'text',
     "la culotte de raccordement, longue de 129,22 m", 0.8,
     "Suite : « permettant de passer de deux à trois voies pour entrer dans la station «Invalides» ». Ouvrage de voies, pas d'espace voyageurs.",
     object='culotte de raccordement M13', date_object='1976', line='M13')
fact(b, 15, INV, 'existing', 'floor_level', ['ist_inv_gare_rer_c'],
     "écart entre la sous-face des radiers de la gare SNCF / aérogare et la clé de voûte du tunnel M13 (côté nord)", 4.60, 'm', 0.005, 'text',
     "distance évoluant du nord au sud de 4,60 à 1,20 m", 0.75,
     "Le tunnel M13 (rampe de 2,7 % du nord au sud) passe SOUS la gare SNCF des Invalides et l'aérogare. Les deux valeurs bornent l'écart du nord au sud ; la position exacte de chaque valeur le long de la gare n'est pas écrite.",
     object='radier gare RER C au-dessus du tunnel M13', date_object='1976', line='M13, RER C')
fact(b, 15, INV, 'existing', 'floor_level', ['ist_inv_gare_rer_c'],
     "écart entre la sous-face des radiers de la gare SNCF / aérogare et la clé de voûte du tunnel M13 (côté sud)", 1.20, 'm', 0.005, 'text',
     "distance évoluant du nord au sud de 4,60 à 1,20 m", 0.75,
     "Même phrase que ist_eq_017.", object='radier gare RER C au-dessus du tunnel M13', date_object='1976', line='M13, RER C')
fact(b, 16, INV, 'existing', 'depth', [],
     "profondeur du puits de chantier « Invalides » foncé pour la culotte de raccordement", 13.50, 'm', 0.005, 'text',
     "de 13,50 m de profondeur, dit puits", 0.5,
     "Puits de 2,50 x 7 m. Repère de la profondeur non écrit (surface de l'esplanade supposée) ; fond du puits = niveau du chantier de la galerie de tête, pas un quai. À ne pas prendre comme profondeur de station.",
     object='puits de chantier', date_object='1976', line='M13')

# ---- RATP bulletin Jan.-Feb. 1977: preliminary design of the interchange (board of 14 January 1977)
b = hl('per001_197701')
fact(b, 39, INV, 'projected', 'link', ['ist_inv_corresp_rer_c'],
     "avant-projet de la correspondance métro - gare SNCF, équipée de trottoirs roulants de grande longueur (et peut-être d'un TRAX)",
     None, None, None, 'text', "Cette correspondance sera équipée de trottoirs roulants de grande longueur", 0.75,
     "Avant-projet approuvé par le conseil de la RATP le 14 janvier 1977 (le STP l'approuve le 9 mars 1977, hl_091).",
     means='trottoirs roulants', de='gare SNCF des Invalides', to='station de métro Invalides',
     object='couloir de correspondance', date_object='1977-01-14', line='RER C, M8, M13')

# ---- RATP bulletin Jul.-Aug. 1977: description of the interchange (supplements to hl_091 to hl_093)
b = hl('per001_197707')
fact(b, 30, INV, 'existing', 'dimension', ['ist_inv_corresp_rer_c'],
     "distance entre la gare SNCF et la station de métro (avant le couloir)", 350, 'm', 50, 'text',
     "sont distantes d'environ 350 mètres", 0.7,
     "Valeur ronde (« environ ») : résolution 50 m. Distance entre stations, pas longueur du couloir. Déjà en note de hl_091.",
     object='distance gare SNCF - station métro', date_object='1977', line='RER C, M8, M13')
fact(b, 30, INV, 'projected', 'dimension', ['ist_inv_corresp_rer_c'],
     "longueur du couloir terminal de la correspondance (côté métro)", 15, 'm', 0.5, 'text',
     "un couloir long de 15 m et large de 4,50 m", 0.7,
     "Troisième élément après la galerie (hl_091) et la gaine inclinée (hl_092). Déjà en note de hl_091.",
     means='corridor', de='pied de la gaine inclinée', to='passerelle des quais M13 et M8',
     object='couloir terminal', date_object='1977', line='M8, M13')
fact(b, 30, INV, 'projected', 'dimension', ['ist_inv_corresp_rer_c'],
     "largeur du couloir terminal de la correspondance (côté métro)", 4.50, 'm', 0.005, 'text',
     "un couloir long de 15 m et large de 4,50 m", 0.7, "Même phrase que ist_eq_022.",
     object='couloir terminal', date_object='1977', line='M8, M13')
fact(b, 30, INV, 'existing', 'space', ['ist_inv_passerelle_quais'],
     "passerelle donnant accès aux quais de la ligne 13 et à ceux de la ligne 8", None, None, None, 'text',
     "la passerelle donnant aux quais de la ligne n° 13", 0.75,
     "Suite : « et à ceux de la ligne n° 8 ». Le couloir terminal débouche « au droit » de cette passerelle. La passerelle existait en 1977 (présent de l'indicatif).",
     object='footbridge', date_object='1977', line='M8, M13')
fact(b, 30, INV, 'projected', 'floor_level', ['ist_inv_corresp_rer_c'],
     "la gaine inclinée relie le niveau imposé par le passage sous un collecteur et sous les tunnels de garage du métro à celui des accès aux lignes 8 et 13",
     None, None, None, 'text', "sous un collecteur d'égouts et sous les tunnels de garage du métro", 0.75,
     "Ordre vertical écrit : la galerie passe SOUS le collecteur de la rue de l'Université et SOUS les tunnels de garage de la boucle ; la gaine (7,75 m, hl_092) remonte de ce niveau à celui des accès M8/M13.",
     object='galerie de correspondance', date_object='1977', line='RER C, M8, M13')
fact(b, 30, INV, 'existing', 'floor_level', [],
     "niveau de la nappe phréatique en période d'étiage sous l'esplanade", 25.00, 'm NGF', 0.005, 'text',
     "phréatique à la cote 25,00 m NGF", 0.6,
     "Cote écrite NGF. Nappe dans les alluvions anciennes et modernes traversées par la galerie.",
     object='nappe phréatique', date_object='1977', line='RER C')
fact(b, 31, INV, 'projected', 'link', ['ist_inv_corresp_rer_c'],
     "nombre d'escaliers mécaniques de la gaine inclinée côté métro (type normal, inclinés à 30°)", 3, 'escaliers mécaniques', 0.5, 'text',
     "trois escaliers mécaniques de type normal inclinés à 30°", 0.75,
     "Plus un escalier fixe de 2 m de longueur (ist_eq_028). Doute : 7,75 m de dénivelée à 30° demandent environ 13,4 m en plan, plus que les 9 m de longueur écrits pour la gaine (hl_092).",
     means='escalator', de='galerie (niveau bas)', to='accès aux lignes 8 et 13',
     object='escaliers mécaniques', date_object='1977', line='M8, M13')
fact(b, 31, INV, 'projected', 'dimension', ['ist_inv_corresp_rer_c'],
     "longueur de l'escalier fixe de la gaine inclinée", 2, 'm', 0.5, 'text',
     "et d'un escalier fixe de 2 m", 0.6, "Grandeur (longueur en plan ou rampant) non précisée.",
     means='stair', object='escalier fixe', date_object='1977', line='M8, M13')
fact(b, 31, INV, 'projected', 'dimension', ['ist_inv_corresp_rer_c'],
     "longueur des trois trottoirs roulants prévus à l'origine dans la galerie", 174, 'm', 0.5, 'text',
     "trois trottoirs roulants de 174 m de longueur", 0.65,
     "Première version de l'avant-projet ; remplacée par un trottoir central de 168 m (hl_093) encadré par un TRAX de 175 m. Déjà en note de hl_093.",
     means='moving_walkway', object='trottoirs roulants', date_object='1977', line='RER C')
fact(b, 31, INV, 'projected', 'dimension', ['ist_inv_corresp_rer_c'],
     "longueur du TRAX (deux bandes) prévu de part et d'autre du trottoir roulant central", 175, 'm', 0.5, 'text',
     "des d'un TRAX de 175 ni de longueur", 0.6,
     "« ni » = m (OCR). Le TRAX n'a jamais été installé (abandon écrit en 1988, ist_eq_036).",
     means='moving_walkway_accelerated', object='TRAX', date_object='1977', line='RER C', status_object='abandonné')
fact(b, 31, INV, 'projected', 'space', ['ist_inv_salle_controle_commune'],
     "salle de contrôle commune aux deux réseaux, dans les emprises de la gare SNCF, organisée autour d'une zone hors contrôle au pied des escaliers du hall",
     None, None, None, 'text', "au pied de la batterie d'escaliers issue du grand hall de gare", 0.7,
     "Suite : « existant au niveau de la voirie ». La galerie est de plain-pied avec cette salle (hl_091).",
     object='salle de contrôle commune', date_object='1977', line='RER C, M8, M13')

# ---- Bulletin RATP avril 1979 et juin 1979 : TRAX
b = hl('per001_197904')
fact(b, 32, INV, 'projected', 'link', ['ist_inv_corresp_rer_c'],
     "additif : deux branches du TRAX de part et d'autre d'un trottoir roulant classique", None, None, None, 'text',
     "implantées de part et d'autre d'un trottoir roulant classique", 0.7,
     "Additif à l'avant-projet approuvé par le conseil (avril 1979).",
     means='moving_walkway_accelerated', object='TRAX', date_object='1979', line='RER C', status_object='abandonné')
b = hl('per001_197906')
fact(b, 39, INV, 'projected', 'dimension', ['ist_inv_corresp_rer_c'],
     "longueur du TRAX dont le marché est passé (séance du 29 juin 1979)", 175, 'm', 0.5, 'text',
     "(TRAX) de 175 m de longueur", 0.7, "Concorde avec 1977 (ist_eq_030). Jamais installé (ist_eq_036).",
     means='moving_walkway_accelerated', object='TRAX', date_object='1979-06-29', line='RER C', status_object='abandonné')

# ---- RATP bulletin Jan.-Feb. 1980: opening of the corridor
b = hl('per001_198001')
fact(b, 30, INV, 'existing', 'dimension', ['ist_inv_corresp_rer_c'],
     "longueur du couloir de correspondance gare SNCF - lignes 8 et 13, mis en service en septembre 1979", 200, 'm', 10, 'text',
     "ouvrage d'une longueur voisine de 200 mètres", 0.75,
     "« voisine de » : résolution 10 m. Ouvrage entier (galerie + gaine + couloir terminal ?) ; à comparer à 185 + 9 + 15 = 209 m (hl_091, hl_092, ist_eq_022) : cohérent.",
     means='corridor', de='gare SNCF des Invalides', to='installations des lignes 8 et 13',
     object='couloir de correspondance', date_object='1979-09', line='RER C, M8, M13')
fact(b, 30, INV, 'existing', 'link', ['ist_inv_corresp_rer_c'],
     "le couloir est équipé d'un trottoir roulant (1979)", 1, 'trottoir roulant', 0.5, 'text',
     "est équipé d'un trottoir roulant qui", 0.7,
     "Un seul trottoir écrit en 1979 ; OSM décrit aujourd'hui deux trottoirs roulants d'environ 147 m chacun au level -2 (non écrit dans un texte).",
     means='moving_walkway', object='trottoir roulant', date_object='1979', line='RER C')

# ---- Études-Projets 1988: abandonment of the TRAX
b = hl('per003_198801')
fact(b, 24, INV, 'existing', 'link', ['ist_inv_corresp_rer_c'],
     "abandon du projet d'équipement du couloir métro - RER C par un TRAX", None, None, None, 'text',
     "il a été décidé d'abandonner le projet d'équipement du couloir de correspondance", 0.85,
     "Suite : « métro-RER ligne C à Invalides ». Le TRAX de 175 m (ist_eq_030, ist_eq_033) n'a donc jamais été installé.",
     means='moving_walkway_accelerated', object='TRAX', date_object='1988', line='RER C', status_object='abandonné')

# ---- Wikipedia FR, Invalides (métro de Paris)
fact(WP_INV, None, INV, 'existing', 'floor_level', ['ist_inv_quai_m8', 'ist_inv_quai_m13_sud'],
     "ligne 8 la plus à l'est, parallèle à la ligne 13 et légèrement plus bas", None, None, None, 'text',
     "se situe le plus à l'est, parallèlement et légèrement plus bas", 0.7,
     "Concorde avec hl_089 (M8 plus bas que M14). Écart de niveau non écrit.",
     object='quais M8 et M13', line='M8, M13')
fact(WP_INV, None, INV, 'existing', 'space', ['ist_inv_quai_m13_sud'],
     "M13 dir. Châtillon : quai central encadré par deux voies dont une de garage ; dir. nord : un quai, une voie",
     None, None, None, 'text', "un quai central est encadré par deux voies dont l'une", 0.7,
     "Concorde avec le bulletin de 1975 (ist_eq_004, ist_eq_005).", object='quais M13', line='M13')
fact(WP_INV, None, INV, 'existing', 'access', ['ist_inv_acces_constantine'],
     "accès unique de la station, partie est de l'esplanade, près des rues de Constantine et de l'Université",
     None, None, None, 'text', "d'un unique accès donnant sur la partie est de l'esplanade", 0.75,
     "Accès de la salle des billets de 1975 (débouché rue de Constantine, ist_eq_011) ; la correspondance RER C n'est pas comptée comme accès.",
     object='accès', line='M8, M13')
fact(WP_INV, None, INV, 'existing', 'space', ['ist_inv_demi_stations_mortes'],
     "partie du quai M8 dir. Balard fermée au public (« quai mort »)", None, None, None, 'text',
     "Une partie du quai en direction de Balard n'est pas accessible", 0.6,
     "Wikipédia rattache la demi-station fermée au quai M8 dir. Balard ; le bulletin de 1975 parle de demi-stations encadrant la station M8 (ist_eq_003). Côté et étendue non écrits.",
     object='quai mort M8', line='M8')
fact(WP_INV, None, INV, 'existing', 'space', ['ist_inv_demi_stations_mortes'],
     "la demi-station est (non transformée) reste fermée et devient un cul-de-sac", None, None, None, 'text',
     "elle devient une demi-station en cul-de-sac", 0.6,
     "Amputée de plus de la moitié de sa longueur par un mur (bureaux de sécurité), même article.",
     object='demi-station est', line='M8, M13')

# =============================================================== STALINGRAD
# ---- Hervieu 1903, Le chemin de fer métropolitain municipal de Paris, t. II (archive.org)
fact(HERV, 168, STA, 'existing', 'floor_level', ['ist_sta_quai_m2'],
     "hauteur minimale du dessous du rail du viaduc de la ligne 2 au-dessus des voies charretières", 6.36, 'm', 0.005, 'text',
     "a été fixée à 6,36 m. du dessous du rail", 0.6,
     "Règle de conception du viaduc de la circulaire Nord (soit 5,20 m sous les poutres). MINIMUM général, pas une hauteur relevée à Stalingrad ; la station est au-dessus du terre-plein central (m01_m04_f086), dont la hauteur sous rail n'est pas écrite.",
     object='rail M2 au-dessus de la chaussée', date_object='1903', line='M2')
fact(HERV, 181, STA, 'existing', 'dimension', ['ist_sta_escaliers_m2'],
     "hauteur des marches des escaliers des stations en viaduc (1903)", 0.16, 'm', 0.005, 'text',
     "Les marches des escaliers ont 0,16 m. de hauteur", 0.55,
     "Paragraphe des stations en viaduc (Barbès, La Chapelle, rue d'Aubervilliers = Stalingrad, rue d'Allemagne = Jaurès). Escaliers d'origine ; rénovés en 2022 (m2_119), hauteur actuelle non écrite. Nombre de marches non écrit.",
     means='stair', object='tread', date_object='1903', line='M2')

# ---- RATP bulletin Nov.-Dec. 1968: interchange improvement project
b = hl('per001_196811')
fact(b, 23, STA, 'projected', 'link', ['ist_sta_couloir_sous_m7', 'ist_sta_quai_m7_ivry'],
     "escalier mécanique du couloir de correspondance sous la station M7 vers le quai dir. Mairie d'Ivry (projet 1968)", 5.30, 'm', 0.005, 'text',
     "par un escalier mécanique de 5,30 m de dénivelée", 0.75,
     "Projet approuvé le 22 novembre 1968 : couloir sous la station M7, depuis les lignes 2 et 5, avec accès à deux portillons. Réalisé en 1972 (ist_eq_052). Désaccord : 5,27 m en 1970 (ist_eq_050), 5,30 m en 1972.",
     means='escalator', de='couloir de correspondance sous la station M7', to="quai M7 dir. Mairie d'Ivry",
     object='escalier mécanique', date_object='1968', line='M7')
fact(b, 23, STA, 'projected', 'space', ['ist_sta_salle_nord_m7'],
     "salle supplémentaire de distribution et de contrôle à l'extrémité nord de la station M7 (projet antérieur à 1968)",
     None, None, None, 'text', "une salle supplémentaire de distribution et de contrôle à l'extrémité nord", 0.7,
     "Réalisée en 1970 (ist_eq_047).", object='salle des billets nord M7', date_object='1968', line='M7')

# ---- RATP bulletin Jan.-Feb. 1970: new entrances of the M7 station
b = hl('per001_197001')
fact(b, 23, STA, 'existing', 'space', ['ist_sta_salle_sud_m7'],
     "salle des billets d'origine de la station M7, à l'extrémité sud, de dimensions réduites, un seul débouché",
     None, None, None, 'text', "une salle des billets de dimensions réduites ne possédant qu'un seul débouché", 0.8,
     "Débouché « à l'angle de la rue de Flandre et du quai de la Seine » (même phrase). Dimensions non écrites. Station M7 sous la rue de Flandre (auj. avenue de Flandre).",
     object='salle des billets sud M7', date_object='avant 1970', line='M7')
fact(b, 23, STA, 'existing', 'space', ['ist_sta_salle_nord_m7'],
     "nouvelle salle des billets à l'extrémité nord de la station M7, sous la partie élargie de la chaussée",
     None, None, None, 'text', "une nouvelle salle des billets a été créée à l'extrémité nord", 0.85,
     "Mise en service le 19 janvier 1970 (même article). Correspond au « hall secondaire » de Wikipédia (ist_eq_060).",
     object='salle des billets nord M7', date_object='1970-01-19', line='M7')
fact(b, 23, STA, 'existing', 'access', ['ist_sta_salle_nord_m7'],
     "la salle nord est desservie par trois débouchés (un trottoir est, deux trottoir ouest de la rue de Flandre)", 3, 'débouchés', 0.5, 'text',
     "Cette salle est desservie par trois débouchés", 0.8,
     "Aujourd'hui : accès 4 (deux trémies dos à dos) et accès 5 (Wikipédia, m2_070) : 3 trémies, cohérent.",
     object='débouchés', date_object='1970', line='M7')
fact(b, 23, STA, 'projected', 'link', ['ist_sta_couloir_sous_m7', 'ist_sta_quai_m7_ivry'],
     "nouveau couloir sous les voies M7 aboutissant au milieu du quai dir. Mairie d'Ivry", None, None, None, 'text',
     "nouveau couloir construit sous les voies et aboutissant au milieu du quai", 0.8,
     "Travaux de la deuxième tranche (1970) ; l'ancien couloir sera réservé aux voyageurs quittant le quai.",
     means='corridor', de='lignes 2 et 5', to="quai M7 dir. Mairie d'Ivry (milieu)",
     object='couloir de correspondance', date_object='1970', line='M7')
fact(b, 23, STA, 'projected', 'link', ['ist_sta_couloir_sous_m7', 'ist_sta_quai_m7_ivry'],
     "escalier mécanique du nouveau couloir vers le quai M7 dir. Mairie d'Ivry (1970)", 5.27, 'm', 0.005, 'text',
     "escalier mécanique de 5,27 m d'élévation", 0.75,
     "Désaccord avec 5,30 m (1968, ist_eq_044 ; 1972, ist_eq_054). Médiane 5,30 m, écart 0,03 m.",
     means='escalator', de='couloir sous les voies M7', to="quai M7 dir. Mairie d'Ivry",
     object='escalier mécanique', date_object='1970', line='M7')

# ---- RATP bulletin Jan.-Feb. 1972: end of works (8 February 1972)
b = hl('per001_197201')
fact(b, 14, STA, 'existing', 'link', ['ist_sta_quai_m7_ivry'],
     "deux escaliers d'origine de 1,50 m de large, en trémie sur le quai M7 dir. Mairie d'Ivry, avec un couloir sous les voies",
     1.50, 'm', 0.005, 'text', "deux escaliers de 1,50 m de large seulement", 0.8,
     "Depuis 1972, réservés aux voyageurs quittant le quai vers les lignes 2 et 5. Largeur, pas hauteur.",
     means='stair', de="quai M7 dir. Mairie d'Ivry", to='couloir sous les voies vers lignes 2 et 5',
     object='stairs', date_object='1972', line='M7')
fact(b, 14, STA, 'existing', 'dimension', ['ist_sta_couloir_sous_m7'],
     "longueur du nouveau couloir construit sous la ligne 7 (sens unique vers le quai dir. Mairie d'Ivry)", 60, 'm', 0.5, 'text',
     "nouveau couloir de 60 m de long et de 3 m", 0.8,
     "Désaccord avec Wikipédia : couloir à sens unique sous les voies, « D'une longueur de 50 mètres » (ist_eq_063). Garder les deux.",
     means='corridor', de='lignes 2 et 5', to="quai M7 dir. Mairie d'Ivry", object='corridor', date_object='1972-02-08', line='M7')
fact(b, 14, STA, 'existing', 'dimension', ['ist_sta_couloir_sous_m7'],
     "largeur du nouveau couloir sous la ligne 7", 3, 'm', 0.5, 'text',
     "nouveau couloir de 60 m de long et de 3 m", 0.8, "Même phrase que ist_eq_052.",
     object='corridor', date_object='1972', line='M7')
fact(b, 14, STA, 'existing', 'link', ['ist_sta_couloir_sous_m7', 'ist_sta_quai_m7_ivry'],
     "escalier mécanique perpendiculaire à l'axe de la station, du couloir sous la ligne 7 vers le quai dir. Mairie d'Ivry", 5.30, 'm', 0.005, 'text',
     "perpendiculaire à l'axe de la station — de 5,30 m d'élévation", 0.85,
     "État réalisé (8 février 1972). Désaccord 5,27 m (1970, ist_eq_050). Écart couloir - quai M7.",
     means='escalator', de='couloir sous la ligne 7', to="quai M7 dir. Mairie d'Ivry",
     object='escalier mécanique', date_object='1972', line='M7')
fact(b, 14, STA, 'existing', 'dimension', ['ist_sta_quai_m7_ivry'],
     "largeur du couloir terminal entre l'escalier mécanique et le quai (trois portillons automatiques)", 5.50, 'm', 0.005, 'text',
     "couloir terminal de 5,50 m de largeur aboutissant au quai", 0.8,
     "Gaine de l'escalier et couloir terminal sous une parcelle de 800 m² alors contiguë à la voie publique.",
     means='corridor', de='haut de l\'escalier mécanique', to="quai M7 dir. Mairie d'Ivry",
     object='couloir terminal', date_object='1972', line='M7')

# ---- Wikipedia FR, Stalingrad (métro de Paris)
fact(WP_STAL, None, STA, 'existing', 'space', ['ist_sta_salle_billets'],
     "salle de distribution souterraine près de l'accès 1 et de l'extrémité ouest des quais M5, créée en 1942",
     None, None, None, 'text', "se trouve à proximité de l'accès no 1 et de l'extrémité occidentale", 0.7,
     "Suite : « des quais de la ligne 5 ». « Ce hall d'accueil a été créé lors de l'arrivée de cette dernière ligne en 1942. » Dimensions et profondeur non écrites.",
     object='salle des billets principale', date_object='1942', line='M2, M5, M7')
fact(WP_STAL, None, STA, 'existing', 'link', ['ist_sta_salle_billets', 'ist_sta_quai_m2'],
     "la salle souterraine communique avec les quais aériens M2 par des escaliers fixes doublés d'un escalier mécanique montant",
     None, None, None, 'text', "par une série d'escaliers fixes doublée d'un escalier mécanique montant", 0.7,
     "Dénivelée non écrite : de la salle souterraine au quai sur viaduc (au moins 6,36 m de rail au-dessus de la chaussée selon la règle de 1903, ist_eq_042, plus la profondeur de la salle).",
     means='escaliers fixes et escalier mécanique', de='salle des billets souterraine', to='quais M2 (viaduc)',
     object='liaison salle - M2', line='M2')
fact(WP_STAL, None, STA, 'existing', 'link', ['ist_sta_salle_billets', 'ist_sta_galerie_sud_m5'],
     "galerie rectiligne d'environ 100 m contournant les quais M5 par le sud, vers la ligne 7", 100, 'm', 10, 'text',
     "une galerie rectiligne longue de près d'une centaine de mètres", 0.65,
     "« près d'une centaine » : valeur ronde, résolution 10 m. Fait partie de la « succession de couloirs » de la salle vers la ligne 7.",
     means='corridor', de='salle des billets (ouest M5)', to='ligne 7', object='gallery', line='M5, M7')
fact(WP_STAL, None, STA, 'existing', 'space', ['ist_sta_salle_m2_acces3'],
     "deuxième espace de vente sous le viaduc M2, dans l'entrée 3 (ancienne entrée de la station Rue d'Aubervilliers)",
     None, None, None, 'text', "un deuxième espace de vente et d'information est aménagé sous le viaduc", 0.7,
     "Correspond à la salle des billets de 1903 logée sous la travée précédant la station (m2_090 ; 6 x 9,50 m pour les stations en viaduc, m2_092, m2_093).",
     object='salle sous viaduc', line='M2')
fact(WP_STAL, None, STA, 'existing', 'space', ['ist_sta_salle_nord_m7'],
     "hall secondaire reliant l'extrémité nord-est des quais M7 aux sorties 4 et 5 (ancienne salle des recettes de Boulevard de la Villette)",
     None, None, None, 'text', "un hall secondaire relie l'extrémité nord-est des quais de la ligne 7", 0.7,
     "Wikipédia y voit la salle de l'ex-station Boulevard de la Villette ; le bulletin de 1970 dit que la salle NORD est neuve (1970) et que la salle d'origine était au SUD (ist_eq_046, ist_eq_047). Désaccord sur l'origine de la salle, gardé.",
     object='hall secondaire M7', line='M7')
fact(WP_STAL, None, STA, 'existing', 'space', ['ist_sta_passerelles_m2'],
     "espaces d'échanges sous le viaduc M2 surtout en passerelles métalliques suspendues sous le tablier",
     None, None, None, 'text', "passerelles métalliques suspendues directement sous le tablier du métro", 0.7,
     "Niveau intermédiaire entre le sol du terre-plein et les quais M2 ; hauteur non écrite. La majeure partie du terre-plein est hors des espaces RATP.",
     object='passerelles sous viaduc', line='M2')
fact(WP_STAL, None, STA, 'existing', 'link', ['ist_sta_couloir_sous_m7', 'ist_sta_quai_m7_ivry'],
     "couloir à sens unique vers le quai M7 dir. Mairie d'Ivry, sous les voies M7 et parallèle à elles", None, None, None, 'text',
     "aménagé directement sous les voies de la ligne précitée", 0.7,
     "Même ouvrage que le couloir de 1972 (ist_eq_052) ; Wikipédia le dit PARALLÈLE aux voies, le bulletin de 1972 dit l'escalier mécanique perpendiculaire à l'axe.",
     means='corridor', to="quai M7 dir. Mairie d'Ivry", object='couloir sous M7', line='M7')
fact(WP_STAL, None, STA, 'existing', 'dimension', ['ist_sta_couloir_sous_m7'],
     "longueur du couloir à sens unique sous les voies M7", 50, 'm', 0.5, 'text',
     "D'une longueur de 50 mètres", 0.6,
     "Désaccord avec 60 m (bulletin 1972, ist_eq_052) : garder les deux, médiane 55 m, sigma élargi à l'écart (10 m).",
     object='couloir sous M7', line='M7')
fact(WP_STAL, None, STA, 'existing', 'dimension', ['ist_sta_quai_m2', 'ist_sta_quai_m5', 'ist_sta_quai_m7_ivry'],
     "longueur conventionnelle des quais des trois lignes", 75, 'm', 0.5, 'text',
     "d'une longueur conventionnelle de 75 mètres", 0.6,
     "« conventionnelle » : longueur type, pas relevée. Quais M2 sur viaduc, M5 et M7 sous voûte elliptique.",
     object='platforms', line='M2, M5, M7')
fact(WP_STAL, None, STA, 'existing', 'link', ['ist_sta_salle_billets'],
     "création en 1942 de couloirs de liaison réunissant les trois stations en un pôle", None, None, None, 'text',
     "fusionnent en un même pôle par la création de couloirs de liaison", 0.7,
     "Avant 1942, correspondance M2 - M7 par la voie publique.", means='corridors', object='connections', date_object='1942', line='M2, M5, M7')
fact(WP_STAL, None, STA, 'existing', 'link', ['ist_sta_salle_billets'],
     "accès 1 « Rue de l'Aqueduc » : une trémie d'escalier fixe et une trémie avec escalier mécanique montant",
     None, None, None, 'text', "l'autre disposant d'un escalier mécanique montant", 0.7,
     "Débouché sous le viaduc M2 sur le terre-plein du boulevard de la Villette ; l'accès 1 est voisin de la salle souterraine (ist_eq_056). Dénivelée non écrite.",
     means='escalator', de='salle des billets souterraine', to='terre-plein (rue)', object='accès 1', line='M2, M5, M7')

# ---- Wikipedia FR, Line 2: M5 deep under boulevard de la Chapelle
fact(WP_L2, None, STA, 'existing', 'floor_level', ['ist_sta_quai_m5'],
     "tunnel de la ligne 5 en profondeur sous le boulevard de la Chapelle, parallèle au viaduc M2 avant Stalingrad", None, None, None, 'text',
     "situé ici en profondeur sous le boulevard de la Chapelle", 0.6,
     "Profondeur non chiffrée. M7 passe au-dessus du tunnel M5 près de Stalingrad (v4_f_040, déjà au dépôt).",
     object='tunnel M5', line='M2, M5')

# ---------------------------------------------------------------- verification and writing
ok = True
for i, f in enumerate(F, 1):
    f['id'] = 'ist_eq_%03d' % i
    if len(f['quote'].split()) > 12:
        print('TROP LONG', f['id'], len(f['quote'].split()), f['quote']); ok = False
    page = f['page'] if f['file'].endswith('.pdf') else None
    raw, reglued = texts(f['file'], page)
    c = norm(f['quote'])
    if c in raw:
        f['verified_quote'], f['quote_check'] = True, 'text_page'
    elif c in reglued:
        f['verified_quote'], f['quote_check'] = True, 'text_page_breaks_reglued'
    else:
        f['verified_quote'] = False
        print('NON TROUVEE', f['id'], f['page'], c); ok = False
with open('data/interim/documentalist/invalides_stalingrad_equipements_faits.jsonl', 'w') as out:
    for f in F:
        out.write(json.dumps(f, ensure_ascii=False) + '\n')
print(len(F), 'faits ; toutes citations vérifiées' if ok else 'ERREURS')
for f in F:
    print(f['id'], f['station_id'], f['value'], f['unit'], '|', f['quantity'][:70])
