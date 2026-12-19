# Builds data/interim/documentalist/nation_equipements_faits.jsonl and checks each quote against the document text.
# Run from the repository root with .venv/bin/python -I -W ignore <this script>
import json, re, glob, html, sys
import fitz

R = 'data/raw/'
HL = {}
for d in glob.glob(R + 'histolab_ratp_per001_*'):
    b = d.split('histolab_ratp_per001_')[1]
    pdf = glob.glob(d + '/*.pdf')
    meta = glob.glob(d + '/*.pdf.meta.json')
    if pdf and meta:
        HL[b] = (pdf[0], json.load(open(meta[0]))['url'])

SRC = {}
def hl(b):
    return ('histolab_ratp_per001_' + b, HL[b][1], HL[b][0])
SRC['hal'] = ('hal_craup_3334', 'https://halshs.archives-ouvertes.fr/halshs-02557524v1/file/craup-3334.pdf', R + 'docs/hal_craup_3334/craup-3334.pdf')
SRC['wpm'] = ('wikipedia_fr:Nation (métro de Paris)', 'https://fr.wikipedia.org/wiki/Nation_(métro_de_Paris)', R + 'wikipedia/fr/Nation (métro de Paris).html')
SRC['gc42'] = ('archiveorg_geniecivil4219unse', 'https://archive.org/details/geniecivil4219unse', R + 'archiveorg_geniecivil4219unse/geniecivil4219unse_djvu.txt')
SRC['gc48'] = ('archiveorg_geniecivil4819unse', 'https://archive.org/details/geniecivil4819unse', R + 'archiveorg_geniecivil4819unse/geniecivil4819unse_djvu.txt')
SRC['csic'] = ('informesdelaconstruccion_csic_3284', 'https://informesdelaconstruccion.revistas.csic.es/index.php/informesdelaconstruccion/article/download/3284/3698/4627', R + 'informesdelaconstruccion_csic_3284/vie_1972_informes_237.pdf')

_cache = {}
def norm(s):
    s = s.replace(' ', ' ').replace('’', "'")
    return re.sub(r'\s+', ' ', s).strip()

def text(file, page):
    key = (file, page)
    if key in _cache:
        return _cache[key]
    if file.endswith('.pdf'):
        doc = fitz.open(file)
        t = doc[page - 1].get_text()
    elif file.endswith('.html'):
        t = open(file).read()
        t = re.sub(r'<style.*?</style>|<script.*?</script>', '', t, flags=re.S)
        t = html.unescape(re.sub(r'<[^>]+>', ' ', t)) + ' ||| ' + html.unescape(re.sub(r'<[^>]+>', '', t))
    else:
        t = open(file, errors='ignore').read()
    _cache[key] = norm(t)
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
def fact(src, page, state, typ, prop, quantity, value, unit, res, evidence, quote, conf, note,
         means=None, de=None, to=None, object=None, date_object=None):
    sid, url, file = src
    F.append(dict(id=None, source_id=sid, source_url=url, file=file, page=page, state=state, type=typ,
                  entities=[], proposed_entities=prop, quantity=quantity, value=value, unit=unit,
                  resolution=res if value is not None else None,
                  sigma=sigma(value, res, state, evidence), evidence=evidence, quote=quote,
                  verified_quote=None, means=means, de=de, to=to, confidence=conf, note=note,
                  station_id='nation', measured_object=object, date_object=date_object))

# ---------------------------------------------------------------- RATP bulletin Jan.-Feb. 1970 (opening of the RER)
b70 = hl('197001')
fact(b70, 13, 'existing', 'space', ['nat_salle_entree_rer', 'nat_salle_sortie_rer'],
     "deux salles de contrôle superposées : entrée sur la ligne, sortie de la ligne (y compris correspondances)",
     None, None, None, 'text', "Deux salles de contrôle superposées : entrée sur la ligne et sortie",
     0.9, "Caractéristiques de la station terminale Nation à l'ouverture (déc. 1969). L'ordre (laquelle est au-dessus) n'est pas écrit ici ; voir nat_eq_008 et nat_eq_032.",
     object='salles de contrôle du RER A', date_object='1969')
fact(b70, 13, 'existing', 'dimension', ['nat_salle_entree_rer', 'nat_salle_sortie_rer'],
     "dimensions des deux salles de contrôle superposées : premier côté écrit", 36, 'm', 0.5, 'text',
     "Dimensions : 36 x 43 m.", 0.85,
     "Dimensions communes aux deux salles. L'orientation des côtés (lequel est parallèle aux voies) n'est pas écrite.",
     object='salles de contrôle du RER A', date_object='1969')
fact(b70, 13, 'existing', 'dimension', ['nat_salle_entree_rer', 'nat_salle_sortie_rer'],
     "dimensions des deux salles de contrôle superposées : second côté écrit", 43, 'm', 0.5, 'text',
     "Dimensions : 36 x 43 m.", 0.85, "Même citation que nat_eq_002. Forme carrée selon hal_craup_3334 p. 11 (nat_eq_030) : 36 x 43 n'est pas un carré exact.",
     object='salles de contrôle du RER A', date_object='1969')
fact(b70, 13, 'existing', 'space', ['nat_salle_entree_rer', 'nat_salle_sortie_rer'],
     "nombre de postes de contrôle automatiques (entrée 26, sortie 36)", 62, 'posts', 0.5, 'text',
     "postes de contrôle automatiques : 62 (entrée : 26, sortie : 36).", 0.85,
     "Désaccord avec la brochure de nov. 1971 (25 en entrée, 37 en sortie, nat_eq_012) ; même total 62.",
     object='lignes de contrôle', date_object='1969')
fact(b70, 13, 'existing', 'dimension', ['nat_couloirs_rer'],
     "longueur des couloirs d'accès et de correspondance de la station RER", 2900, 'm', 50, 'text',
     "Longueur des couloirs d'accès et de correspondance : 2 900 m.", 0.85,
     "Longueur cumulée de tous les couloirs (accès + correspondances vers M1, M2, M6, M9), pas celle d'un couloir. Valeur ronde : résolution 50 m.",
     object='couloirs (cumul)', date_object='1969')
fact(b70, 13, 'existing', 'link', ['nat_salle_entree_rer', 'nat_salle_sortie_rer'],
     "nombre d'escaliers mécaniques de la station RER (montants ou descendants)", 28, 'escaliers mécaniques', 0.5, 'text',
     "28 escaliers mécaniques montants ou descendants.", 0.9,
     "Dénivelées des appareils non écrites. Recoupé par la brochure de 1971 (nat_eq_013) et Labrunye-Lescure (nat_eq_034) ; le tableau de 1977 donne 27 + 1 (hlra_065).",
     means='escalator', object='escaliers mécaniques', date_object='1969')
fact(b70, 13, 'existing', 'dimension', ['nat_cul_de_sac_rer'],
     "longueur du cul-de-sac de manoeuvre du terminus provisoire", 281, 'm', 0.5, 'text',
     "avec cul-de-sac de manoeuvre de 281 m.", 0.7,
     "Désaccord : 286 m dans la brochure de nov. 1971 (nat_eq_015) et « sur 286m » dans le supplément de 1967 (méthodes d'exécution). Ouvrage de voies, pas d'espace voyageurs.",
     object='arrière-gare', date_object='1969')
fact(b70, 15, 'existing', 'space', ['nat_salle_entree_rer', 'nat_poste_surveillance'],
     "poste de surveillance technique visible depuis la salle de contrôle d'entrée", None, None, None, 'legend',
     "poste de surveillance tech- nique (visible de la salle de contrôle d'entrée)", 0.8,
     "Légende de photo, répétée deux fois. Avec hal_craup_3334 p. 12 (poste de contrôle « de la salle supérieure », nat_eq_032), place la salle d'ENTRÉE au-dessus : déduction, pas écrite telle quelle.",
     object='poste de surveillance', date_object='1969')
fact(b70, 12, 'existing', 'space', ['nat_salle_sortie_rer'],
     "la salle de sortie sert aussi aux correspondances", None, None, None, 'legend',
     "NATION : salle de contrôle de sortie et correspondance.", 0.75,
     "Légende de photo. Concorde avec « sortie de la ligne (y compris correspondances) » (p. 13).",
     object='salle de sortie', date_object='1969')

# ---------------------------------------------------------------- Brochure RATP nov. 1971 (RER)
b71 = hl('197111_brochure')
fact(b71, 14, 'existing', 'dimension', ['nat_salle_entree_rer', 'nat_salle_sortie_rer'],
     "deux salles de contrôle superposées de 36 x 43 m (entrée vers les quais, sortie)", 43, 'm', 0.5, 'text',
     "deux salles de contrôle superposées de 36 X 43 m", 0.85,
     "Recoupe nat_eq_002 / nat_eq_003 (même éditeur, deux ans plus tard). Valeur portée : le plus grand côté.",
     object='salles de contrôle du RER A', date_object='1971')
fact(b71, 14, 'existing', 'link', ['nat_salle_entree_rer', 'nat_salle_sortie_rer', 'nat_couloirs_rer'],
     "les deux salles sont réunies par des couloirs de correspondance aux stations M1, M2, M6, M9 ; longueur cumulée",
     2900, 'm', 50, 'text', "la longueur cumulée des couloirs de la station atteint 2 900 m", 0.85,
     "Les DEUX salles (entrée et sortie) sont reliées aux quatre stations de métro : deux circuits, voir nat_eq_033.",
     means='corridor', de='salles de contrôle RER', to='stations M1, M2, M6, M9', object='couloirs (cumul)', date_object='1971')
fact(b71, 14, 'existing', 'space', ['nat_salle_entree_rer', 'nat_salle_sortie_rer'],
     "postes de contrôle : 25 d'entrée dans une salle, 37 de sortie dans l'autre", 25, 'posts', 0.5, 'text',
     "l'autre, 37 postes de sortie", 0.8,
     "Le texte écrit « l'une 25 postes de contrôle d'entrée », « l'autre, 37 postes de sortie ». Désaccord avec 26 / 36 (nat_eq_004). Valeur portée : postes d'entrée.",
     object='lignes de contrôle', date_object='1971')
fact(b71, 14, 'existing', 'link', [],
     "nombre d'escaliers mécaniques de la station", 28, 'escaliers mécaniques', 0.5, 'text',
     "La station comporte 28 escaliers mécaniques montants et descendants", 0.9,
     "Recoupe nat_eq_006.", means='escalator', object='escaliers mécaniques', date_object='1971')
fact(b71, 14, 'existing', 'space', ['nat_salle_entree_rer'],
     "salle supérieure / salle d'entrée : la brochure illustre la « Salle d'entrée sur la ligne régionale »", None, None, None, 'legend',
     "Salle d'entrée sur la ligne régionale", 0.6,
     "Légende de photo seule ; n'écrit pas le niveau. Gardée pour le nom de la salle.", object='salle d\'entrée', date_object='1971')
fact(b71, 12, 'existing', 'dimension', ['nat_cul_de_sac_rer'],
     "longueur du cul-de-sac de manoeuvre en arrière-gare", 286, 'm', 0.5, 'text',
     "sac de manoeuvre de 286 m", 0.7,
     "Désaccord avec 281 m (nat_eq_007). Le mot est coupé en fin de ligne (« cul-de- / sac ») : la citation commence à « sac ».", object='arrière-gare', date_object='1971')
fact(b71, 13, 'existing', 'space', ['nat_salle_sortie_rer'],
     "salle de sortie et de correspondance de la ligne régionale vers le métro", None, None, None, 'legend',
     "Salle de sortie et de correspondance de la ligne régionale", 0.75,
     "Légende de photo. Sens écrit : du RER vers le métro.", object='salle de sortie', date_object='1971')

# ---------------------------------------------------------------- RATP bulletin March-April 1968: M2 terminus platform
b68 = hl('196803')
fact(b68, 10, 'existing', 'dimension', ['nat_quai_m2'],
     "largeur initiale du quai central du terminus M2", 6, 'm', 0.5, 'text',
     "La largeur initiale du quai (6 m)", 0.85, "Avant les travaux de 1967-1968.", object='quai central M2', date_object='1903-1967')
fact(b68, 10, 'existing', 'link', ['nat_quai_m2'],
     "trois trémies d'escaliers de correspondance M1, M6, M9 au milieu du quai M2 ; entrée et sortie par escaliers aux extrémités",
     3, 'trémies', 0.5, 'text', "débouchent actuellement trois trémies d'escaliers de correspondance avec les lignes", 0.85,
     "Texte complet : entrée et sortie « par des escaliers aux extrémités du quai, au milieu duquel débouchent actuellement trois trémies d'escaliers de correspondance avec les lignes 1, 6 et 9 ».",
     means='stair', de='quai central M2 (milieu)', to='M1, M6, M9', object='escaliers de correspondance', date_object='1968')
fact(b68, 10, 'existing', 'access', ['nat_quai_m2'],
     "entrée et sortie des voyageurs du quai M2 par des escaliers aux extrémités du quai", None, None, None, 'text',
     "s'effectuent par des escaliers aux extrémités du quai", 0.85, None,
     means='stair', de='quai central M2 (extrémités)', to='accès', object='escaliers d\'accès', date_object='1968')
fact(b68, 10, 'existing', 'dimension', ['nat_quai_m2'],
     "largeur des escaliers de correspondance du quai M2 avant élargissement", 1.5, 'm', 0.005, 'text',
     "escaliers de correspondance assez étroits de 1,50 m de large", 0.85, "Élargis de 1 m en 1968 (nat_eq_024).",
     means='stair', object='escaliers de correspondance', date_object='avant 1968')
fact(b68, 10, 'existing', 'dimension', ['nat_quai_m2'],
     "allongement du quai central M2", 28, 'm', 0.5, 'text', "de la ligne n° 2 et pour l'allonger de 28 m", 0.85,
     "Travaux de juillet 1967 à fin 1968. Longueur totale non écrite.", object='quai central M2', date_object='1968')
fact(b68, 11, 'existing', 'dimension', ['nat_quai_m2'],
     "élargissement du quai M2 sur les deux tiers de sa longueur", 3, 'm', 0.25, 'text',
     "d'élargir le quai de 2,50 à 3 m sur les deux tiers", 0.8,
     "Élargissement de 2,50 à 3 m (valeur portée : borne haute). Par déplacement de la voie extérieure de la boucle.", object='quai central M2', date_object='1968')
fact(b68, 11, 'existing', 'dimension', ['nat_quai_m2'],
     "largeur de la partie de quai M2 où stationnent les trains de 75 m après travaux", 9, 'm', 0.5, 'text',
     "stationner sur une partie de quai large de 9 m", 0.85, "6 m + 2,50 à 3 m ≈ 9 m : cohérent.", object='quai central M2', date_object='1968')
fact(b68, 11, 'existing', 'dimension', ['nat_quai_m2'],
     "trois escaliers existants élargis de 1 m", 1, 'm', 0.5, 'text', "Cette opération permet d'élargir de 1 m trois des escaliers actuels", 0.8,
     "Les trois escaliers de correspondance (1,50 m) passent à 2,50 m : déduction.", means='stair', object='escaliers de correspondance', date_object='1968')
fact(b68, 11, 'existing', 'link', ['nat_quai_m2', 'nat_couloirs_rer'],
     "nouvel escalier de 3 m de large au milieu du quai M2, pour la correspondance avec le RER", 3, 'm', 0.5, 'text',
     "un nouvel escalier de 3 m de large, pour la correspondance", 0.85,
     "Texte : « ajouter, au milieu du quai, un nouvel escalier de 3 m de large, pour la correspondance avec la ligne régionale ».",
     means='stair', de='quai central M2 (milieu)', to='RER A', object='escalier de correspondance', date_object='1968')

# ---------------------------------------------------------------- RATP bulletin Nov.-Dec. 1969: second corridor M9 -> M2
b69 = hl('196911')
fact(b69, 11, 'existing', 'dimension', ['nat_couloir_m9_m2_bis'],
     "largeur du second couloir de correspondance M9 -> M2", 3, 'm', 0.5, 'text', "Cet ouvrage, large de trois mètres", 0.85,
     "Mis en service le 25 septembre 1969 ; parallèle au couloir primitif (hl_056, hl_057 : une centaine de mètres, 4 m).",
     means='corridor', de='M9', to='M2', object='couloir de correspondance', date_object='1969')
fact(b69, 11, 'existing', 'link', ['nat_couloir_m9_m2_bis', 'nat_quai_m2'],
     "le second couloir rejoint des escaliers existants du quai central M2 et du quai M9 direction Montreuil", None, None, None, 'text',
     "raccordé à des escaliers existants, desservant le quai central", 0.85, None,
     means='stair', de='second couloir M9-M2', to='quai central M2 ; quai M9 dir. Montreuil', object='stairs', date_object='1969')
fact(b69, 11, 'existing', 'link', ['nat_couloir_m9_m2_bis'],
     "nouvel escalier du second couloir vers le quai M9 direction Sèvres", None, None, None, 'text',
     "un nouvel escalier aboutissant au quai direction SÈVRES de cette ligne", 0.85, None,
     means='stair', de='second couloir M9-M2', to='quai M9 dir. Pont de Sèvres', object='stair', date_object='1969')
fact(b69, 11, 'existing', 'link', ['nat_couloir_m9_m2_bis'],
     "sens unique : le second couloir sert seulement de la ligne 9 vers la ligne 2", None, None, None, 'text',
     "utilisé uniquement par les voyageurs transitant de la ligne n° 9", 0.85,
     "Le couloir primitif assure les autres correspondances.", means='corridor', de='M9', to='M2', object='couloir de correspondance', date_object='1969')

# ---------------------------------------------------------------- Labrunye et Lescure 2020 (HAL)
hal = SRC['hal']
fact(hal, 11, 'existing', 'space', ['nat_salle_entree_rer', 'nat_salle_sortie_rer'],
     "deux salles d'échanges de forme carrée superposées", None, None, None, 'text',
     "Deux salles d'échange de forme carrée se superposent", 0.85, "Forme carrée : 36 x 43 m d'après les bulletins (nat_eq_002).",
     object='salles d\'échanges RER')
fact(hal, 11, 'existing', 'space', ['nat_salle_entree_rer', 'nat_salle_sortie_rer'],
     "une salle pour les entrées, l'autre pour les sorties, sans croisement de flux", None, None, None, 'text',
     "l'une accueillant les entrées, l'autre gérant les sorties", 0.85, None, object='salles d\'échanges RER')
fact(hal, 12, 'existing', 'space', ['nat_salle_entree_rer', 'nat_poste_surveillance'],
     "le poste de contrôle (« aquarium ») est dans la salle supérieure", None, None, None, 'legend',
     "poste de contrôle de la salle supérieure", 0.75,
     "Légende de la fig. 5 (photo de 1970). Avec nat_eq_008 (poste visible de la salle d'entrée), suggère salle d'entrée = salle supérieure, salle de sortie = salle inférieure ; Wikipédia FR dit aussi « salle d'échanges inférieure, servant à la sortie » (campagne_rer_a_035).",
     object='poste de contrôle')
fact(hal, 11, 'existing', 'link', ['nat_couloirs_rer'],
     "deux circuits séparés (entrée, sortie), chacun avec ses escaliers mécaniques et ses couloirs", None, None, None, 'text',
     "deux circuits disposant d'escaliers mécaniques et de couloirs distincts", 0.85, None,
     means='corridor', object='circuits entrée / sortie')
fact(hal, 6, 'existing', 'link', [],
     "nombre d'escaliers mécaniques à Nation", 28, 'escaliers mécaniques', 0.5, 'text',
     "28 escaliers mécaniques à Nation par exemple", 0.8, "Recoupe nat_eq_006 ; probablement repris des sources RATP.",
     means='escalator', object='escaliers mécaniques')
fact(hal, 11, 'existing', 'link', ['nat_couloirs_rer'],
     "distance parfois importante entre la gare RER et les stations de métro", None, None, None, 'text',
     "une distance parfois importante entre la gare de RER et les", 0.7,
     "Aucune longueur écrite. La fig. 4 (maquette du réseau de correspondance) n'est pas exploitée (D-015).", object='connections')

# ---------------------------------------------------------------- RATP bulletin Jan.-Feb. 1973: M9 exit
b73 = hl('197301')
fact(b73, 12, 'existing', 'access', ['nat_sortie_m9'],
     "deux escaliers mécaniques parallèles de sortie de la ligne 9 sur un terre-plein de la place, sous un édicule (remplacés en 1972)",
     2, 'escaliers mécaniques', 0.5, 'text', "La station NATION comportait deux escaliers mécaniques parallèles, pour la sortie", 0.85,
     "Édicule en béton supprimé et appareils anciens remplacés par des appareils modernes, en service le 15 décembre 1972. Nombre des nouveaux appareils non écrit. Photo « L'ancienne sortie en 1934 ».",
     means='escalator', de='M9', to='surface (terre-plein)', object='sortie M9', date_object='1934-1972')
fact(b73, 12, 'existing', 'access', ['nat_acces_rer'],
     "débouchés du RER sur la place : escaliers fixes et un escalier mécanique moderne, à l'air libre", None, None, None, 'text',
     "des escaliers fixes et un escalier mécanique moderne, sans protection", 0.8,
     "L'un des escaliers fixes du RER est « au voisinage immédiat de la sortie de la ligne n° 9 ». Nombre des débouchés non écrit.",
     means='escalator', de='RER A', to='surface', object='débouchés RER', date_object='1972')

# ---------------------------------------------------------------- Escaliers compacts M9 (1974-1975)
b75a = hl('197501')
fact(b75a, 47, 'existing', 'link', ['nat_quai_m9'],
     "escalier mécanique compact dans l'escalier de quai : quai M9 direction Montreuil vers les lignes 1 et 6 (24 décembre 1974)",
     1, 'escalier mécanique', 0.5, 'text', "Correspondance du quai direction « Montreuil » avec les lignes", 0.8,
     "Type compact, posé dans un escalier de quai existant. Dénivelée non écrite.", means='escalator',
     de='quai M9 dir. Mairie de Montreuil', to='M1, M6', object='escalier mécanique compact', date_object='1974')
b75b = hl('197507')
fact(b75b, 39, 'existing', 'link', ['nat_quai_m9'],
     "escalier mécanique compact : quai 1 de la M9 vers les lignes 1, 2 et 6 (25 avril 1975)",
     1, 'escalier mécanique', 0.5, 'text', "correspondance du quai 1 avec les lignes", 0.75,
     "« Quai 1 » non nommé ; le texte ajoute qu'un escalier analogue existait sur l'autre quai depuis décembre 1974 (nat_eq_038) : quai 1 = probablement direction Pont de Sèvres. Dénivelée non écrite.",
     means='escalator', de='quai M9 (quai 1)', to='M1, M2, M6', object='escalier mécanique compact', date_object='1975')

# ---------------------------------------------------------------- 1966: entrance building with escalator; 1967: planned length
b66 = hl('196601_supplement2')
fact(b66, 6, 'existing', 'access', ['nat_sortie_m9'],
     "débouché d'un escalier mécanique dans un édicule à Nation (1966)", None, None, None, 'legend',
     "Station « Nation » : débouché de l'escalier mécanique dans l'édicule.", 0.7,
     "Légende de photo. Sans doute l'édicule de la sortie M9 supprimé en 1972 (nat_eq_036) : rapprochement non écrit.",
     means='escalator', object='édicule', date_object='1966')
b67 = hl('196701_supplement1')
fact(b67, 25, 'projected', 'dimension', [],
     "longueur prévue de la station RER (projet 1967)", 225, 'm', 0.5, 'text', "Cette station, de 225 m de longueur", 0.6,
     "Désaccord avec 228 m (ouvrage ou quais : hl_016, campagne_rer_a_034) ; 225 m est aussi la norme de quai du RER (hal_craup_3334 p. 5).",
     object='station RER', date_object='1967')
fact(b67, 25, 'projected', 'space', [],
     "la station RER est sous deux lignes de métro en exploitation", None, None, None, 'text',
     "elle se trouve sous deux lignes de métro en exploitation", 0.8,
     "Les deux lignes ne sont pas nommées ici ; la coupe de 1971 (hlra_012) montre la ligne 2 et des raccordements de service au-dessus.",
     object='station RER', date_object='1967')

# ---------------------------------------------------------------- Informes de la Construcción 1972
csic = SRC['csic']
fact(csic, 1, 'existing', 'dimension', [],
     "longueur de la station RER Nation (légende)", 225, 'm', 0.5, 'legend', "Estación NATION: longitud 225 m.", 0.6,
     "Légende de photo, en espagnol. Désaccord avec 228 m (hl_016).", object='station RER', date_object='1972')

# ---------------------------------------------------------------- Génie civil (OCR)
gc42 = SRC['gc42']
fact(gc42, 345, 'existing', 'floor_level', ['nat_quai_m2'],
     "la station M2 (Circulaire Nord) est accolée, au même niveau, à celle de la ligne 1", None, None, None, 'text',
     "simplement accolee, au meme niveau, a eelle de la ligne", 0.75,
     "Texte OCR (accents perdus) ; page imprimée 345 lue dans l'en-tête OCR. Concorde avec campagne_m1_051 (échanges de quai à quai).",
     object='stations M1 et M2', date_object='1903')
gc48 = SRC['gc48']
fact(gc48, 128, 'existing', 'dimension', ['nat_quai_m6'],
     "largeur du quai central de la station terminus de la ligne 6 (alors ligne Place d'Italie - Nation)", 6, 'm', 0.5, 'text',
     "central large de 6 metres, place dans I'entrevoie", 0.6,
     "Texte OCR. Page : en-tête OCR « 128 », lecture incertaine. Projet ou ouvrage en cours en 1905-1906.",
     object='quai central M6', date_object='1906')

# ---------------------------------------------------------------- Wikipedia FR « Nation (métro de Paris) » (entrances, layout)
wp = SRC['wpm']
for cit, gr, conf, note, prop in [
    ("des escaliers mécaniques réservés à la sortie ainsi que deux escaliers fixes",
     "accès 4 « Boulevard Voltaire » : escaliers mécaniques de sortie et deux escaliers fixes, accès direct au RER", 0.7,
     "Même phrase suivie de « Il permet un accès direct au RER ».", ['nat_acces_4']),
    ("d'escaliers mécaniques et fixes et permet un accès direct au RER",
     "accès 5 « Avenue de Taillebourg » : escaliers mécaniques et fixes, accès direct au RER", 0.7, None, ['nat_acces_5']),
    ("Il est constitué d'un ascenseur qui permet uniquement d'accéder au RER",
     "accès 6 « Avenue du Bel-Air » : un ascenseur, vers le RER seulement", 0.7, None, ['nat_acces_6']),
    ("Constitué d'un escalier fixe, il est orné d'un édicule Guimard",
     "accès 2 « Avenue Dorian » : un escalier fixe, édicule Guimard", 0.7, None, ['nat_acces_2']),
    ("Disposant d'un escalier fixe, il est également orné d'un édicule",
     "accès 3 « Boulevard Diderot » : un escalier fixe, édicule Guimard", 0.7, None, ['nat_acces_3']),
    ("de l'avenue du Bel-Air. Il possède un escalier fixe. L'accès no 2",
     "accès 1 « Avenue du Trône » : un escalier fixe", 0.65, "La phrase précédente situe l'accès 1 à l'angle des avenues du Trône et du Bel-Air ; l'escalier fixe cité est celui de l'accès 1.", ['nat_acces_1']),
]:
    fact(wp, None, 'existing', 'access', prop, gr, None, None, None, 'text', cit, conf, note, means='stair', object='accès', date_object='2025')
fact(wp, None, 'existing', 'space', ['nat_quai_m1'],
     "station M1 en courbe sous la partie sud de la place, entre les boucles des lignes 2 et 6", None, None, None, 'text',
     "est en courbe, sous la partie sud de la place, enserrée entre", 0.7, "Suite : « les stations en boucle des lignes 2 et 6 ».", object='station M1')
fact(wp, None, 'existing', 'space', ['nat_quai_m2'],
     "station M2 au sud-ouest de sa boucle, large quai central", None, None, None, 'text',
     "La station est établie au sud-ouest de la boucle", 0.7,
     "Arrivée de la boucle sous l'avenue de Taillebourg, départ sous l'avenue du Trône (même paragraphe).", object='station M2')
fact(wp, None, 'existing', 'floor_level', ['nat_quai_m2'],
     "station M2 à fleur de sol, sous tablier métallique", None, None, None, 'text',
     "Établie à fleur de sol, son plafond est constitué d'un tablier métallique", 0.7, None, object='station M2')
fact(wp, None, 'existing', 'space', ['nat_quai_m6'],
     "station M6 : deux voies encadrant un quai en îlot, seule station du pôle non en courbe", None, None, None, 'text',
     "Elle est toutefois la seule à ne pas être établie en courbe", 0.7,
     "Boucle M6 : arrivée sous l'avenue du Bel-Air, départ sous l'avenue Dorian (même article).", object='station M6')
fact(wp, None, 'existing', 'space', [],
     "une salle d'échanges près des quais de la ligne 9 (légende de photo)", None, None, None, 'legend',
     "Salle d'échanges près des quais de la ligne 9.", 0.4,
     "Légende de galerie seulement : position, niveau et dimensions non écrits.", object='salle d\'échanges M9')
fact(wp, None, 'existing', 'space', ['nat_acces_1'],
     "une salle d'échanges au niveau de l'accès 1 (légende de photo)", None, None, None, 'legend',
     "Salle d'échanges au niveau de l'accès no 1.", 0.4, "Légende de galerie seulement.", object='salle d\'échanges accès 1')

# ---------------------------------------------------------------- verification and writing
ok = True
for i, f in enumerate(F, 1):
    f['id'] = 'nat_eq_%03d' % i
    if len(f['quote'].split()) > 12:
        print('TROP LONG', f['id'], len(f['quote'].split()), f['quote']); ok = False
    t = text(f['file'], f['page'] if f['file'].endswith('.pdf') else None)
    c = norm(f['quote'])
    f['verified_quote'] = c in t
    if not f['verified_quote']:
        print('NON TROUVEE', f['id'], f['page'], c); ok = False
for f in F:
    f['file'] = f['file']  # path relative to the repository
with open('data/interim/documentalist/nation_equipements_faits.jsonl', 'w') as out:
    for f in F:
        out.write(json.dumps(f, ensure_ascii=False) + '\n')
print(len(F), 'faits ; toutes citations vérifiées' if ok else 'ERREURS')
