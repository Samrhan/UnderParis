# Builds data/interim/documentalist/concorde_madeleine_equipements_faits.jsonl (batch concorde_madeleine, prefix
# cma_eq) and checks each quote against the document text (PDF text layer, cached HTML pages, archive.org OCR
# text). The « observation_image » facts concern a figure label present in the text layer;
# the relative position (side) was seen on the page image, in words, without measurement (D-015).
# Run from the repository root with .venv/bin/python -I -W ignore <this script>
import json, re, html, glob
import pymupdf as fitz

R = 'data/raw/'


def histolab(elevation):
    pdf = glob.glob(R + 'histolab_ratp_' + elevation + '/*.pdf')[0]
    return ('histolab_ratp_' + elevation, json.load(open(pdf + '.meta.json'))['url'], pdf)


SRC = {
    'b6901': histolab('per001_196901'),
    'b6903': histolab('per001_196903'),
    'b7104': histolab('per001_197104'),
    'b7111': histolab('per001_197111'),
    'b7206': histolab('per001_197206'),
    'b7604': histolab('per001_197604'),
    'gc00': ('archiveorg_le-genie-civil-vol-37', 'https://archive.org/details/le-genie-civil-vol-37',
             R + 'archiveorg_le-genie-civil-vol-37/djvu.txt'),
    'gc05': ('archiveorg_geniecivil4819unse', 'https://archive.org/details/geniecivil4819unse',
             R + 'archiveorg_geniecivil4819unse/geniecivil4819unse_djvu.txt'),
    'wpc': ('wikipedia_fr:Concorde (métro de Paris)', 'https://fr.wikipedia.org/wiki/Concorde_(métro_de_Paris)',
            R + 'wikipedia/fr/Concorde (métro de Paris).html'),
    'wpm': ('wikipedia_fr:Madeleine (métro de Paris)', 'https://fr.wikipedia.org/wiki/Madeleine_(métro_de_Paris)',
            R + 'wikipedia/fr/Madeleine (métro de Paris).html'),
    'adlfi': ('adlfi_169535_madeleine', 'https://journals.openedition.org/adlfi/169535',
              R + 'adlfi_169535_madeleine/page.html'),
    'pma16': ('pma_l14_mso_mag_4_2016',
              'https://archive-clichy-batignolles.parisetmetropole-amenagement.fr/sites/default/files/l14_mso_mag_4_12-2016.pdf',
              R + 'pma_l14_mso_mag_4_2016/l14_mso_mag_4_12-2016.pdf'),
    'ae13': ('igedd_ae_l14_adaptation_stations_2013',
             'https://www.igedd.developpement-durable.gouv.fr/IMG/pdf/009056-01_avis-delibere_ae_cle1f5c16.pdf',
             R + 'igedd_ae_l14_adaptation_stations_2013/document.pdf'),
}

_cache = {}


def norm(s):
    s = s.replace(' ', ' ').replace(' ', ' ').replace('’', "'")
    return re.sub(r'\s+', ' ', s).strip()


def texts(file, page):
    key = (file, page)
    if key in _cache:
        return _cache[key]
    if file.endswith('.pdf'):
        t = fitz.open(file)[page - 1].get_text()
    elif file.endswith('.html'):
        t = open(file, errors='ignore').read()
        t = re.sub(r'<style.*?</style>|<script.*?</script>', '', t, flags=re.S)
        t = html.unescape(re.sub(r'<[^>]+>', '', t))
    else:
        t = open(file, errors='ignore').read()
    t1 = norm(re.sub(r'-\s*\n\s*', '', t))
    t2 = norm(re.sub(r'-\s*\n\s*', '-', t))
    _cache[key] = (t1, t2, norm(t))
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


def fact(src, page, page_lib, state, typ, prop, quantity, value, unit, res, evidence, quote, conf, note, station,
         means=None, de=None, to=None, object=None, date_object=None, verif='text_document'):
    sid, url, file = SRC[src]
    F.append(dict(id=None, source_id=sid, source_url=url, file=file, page=page_lib, page_pdf=page, state=state,
                  type=typ, entities=[], proposed_entities=prop, quantity=quantity, value=value, unit=unit,
                  resolution=res if value is not None else None, sigma=sigma(value, res, state, evidence),
                  evidence=evidence, quote=quote, verified_quote=None, verification_quote=verif,
                  means=means, de=de, to=to, confidence=conf, note=note, station_id=station,
                  measured_object=object, date_object=date_object))


MAD, CON = 'madeleine', 'concorde'
P = lambda p, r: 'PDF p. %d (revue p. %d)' % (p, r)

# ============================================== RATP bulletin, March-April 1971: rearrangement of the Madeleine entrances
e = 'b7104'
fact(e, 26, P(26, 24), 'existing', 'depth', ['mad_quais_m12'],
     "profondeur des quais de la ligne 12 sous le sol (avant le remaniement de 1969-1971)", 11, 'm', 0.5, 'text',
     "dont les quais sont à 11 m au-dessous du sol", 0.8,
     "Valeur ronde ; objet = quais M12, repère = sol (non précisé : chaussée de la place). Cohérent avec 3 m sous la chaussée "
     "+ 7,55 ou 7,95 m d'escalier mécanique (cma_eq_014, cma_eq_015, cma_eq_020), écart déduit, non écrit.",
     MAD, object='quais M12', date_object='1971')
fact(e, 26, P(26, 24), 'existing', 'space', ['mad_station_m8', 'mad_station_m12'],
     "implantation : station M8 sous le boulevard de la Madeleine, station M12 sous la chaussée est de la place", None, None,
     None, 'text', "l'une sous le boulevard de la Madeleine, l'autre sous la chaussée est", 0.9,
     "Concorde avec m8_068 (Wikipédia) pour la M8.", MAD, object='stations M8 et M12', date_object='1971')
fact(e, 26, P(26, 24), 'existing', 'space', ['mad_salle_billets_m8', 'mad_salle_billets_m12'],
     "chaque station (M8, M12) a sa propre salle des billets", 2, 'count', 0.5, 'text',
     "Chaque station comporte une salle des billets distincte", 0.9,
     "Deux salles des billets distinctes en 1971 ; état actuel non écrit.", MAD, object='salles des billets', date_object='1971')
fact(e, 26, P(26, 24), 'existing', 'link', [],
     "avant 1969 : couloirs d'entrée, de sortie et de correspondance groupés à une extrémité des quais (M8 et M12)", None, None,
     None, 'text', "les couloirs desservant les quais pour l'entrée, la sortie et la correspondance", 0.75,
     "Suite de la phrase : « étaient jusqu'à présent localisés à une des extrémités des quais ». Laquelle des extrémités : non écrit.",
     MAD, object='couloirs anciens', date_object='avant 1969')
fact(e, 26, P(26, 24), 'existing', 'link', ['mad_quais_m12'],
     "avant 1969 : aucun appareil élévateur à la station M12", None, None, None, 'text',
     "ne disposait pas d'appareils élévateurs", 0.85, None, MAD, object='station M12', date_object='avant 1969')
fact(e, 27, P(27, 25), 'existing', 'space', [],
     "date de mise en service des installations remaniées (travaux commencés en 1969)", 1971, 'année', 0.5, 'text',
     "au cours des mois de février et mars 1971", 0.9, None, MAD, object='remaniement des accès', date_object='1971')
fact(e, 27, P(27, 25), 'existing', 'space', ['mad_salle_billets_m8'],
     "salle des billets M8 agrandie dans les volumes libres du gros oeuvre (recette-contrôle, une boutique)", None, None, None,
     'text', "agrandie en profitant des volumes disponibles dans le gros oeuvre", 0.85, None, MAD,
     object='salle des billets M8', date_object='1971')
fact(e, 27, P(27, 25), 'existing', 'dimension', ['mad_couloirs_sortie_m8'],
     "largeur des deux couloirs réservés à la sortie des quais M8 (créés en 1969-1971)", 3, 'm', 0.5, 'text',
     "larges de 3 m, ils débouchent", 0.85,
     "Deux couloirs, un par quai (« Deux couloirs réservés pour la sortie des quais de la ligne n° 8 »).", MAD,
     means='corridor', de='quais M8', to='salle des billets M8', object='couloirs de sortie M8', date_object='1971')
fact(e, 27, P(27, 25), 'existing', 'dimension', ['mad_couloirs_sortie_m8'],
     "débouché de chaque couloir de sortie M8 sur son quai : distance à l'extrémité du quai", 25, 'm', 0.5, 'text',
     "sur chacun des quais, à 25 m de son extrémité", 0.8,
     "Laquelle des deux extrémités : non écrit (probablement l'extrémité côté place, celle de la salle des billets).", MAD,
     object='couloirs de sortie M8', date_object='1971')
fact(e, 27, P(27, 25), 'existing', 'link', ['mad_salle_billets_m8'],
     "escaliers anciens salle des billets M8 - quais M8 affectés à l'entrée seule", None, None, None, 'text',
     "ont été affectés uniquement à l'entrée des voyageurs", 0.85, None, MAD, means='stair', de='salle des billets M8',
     to='quais M8', object='escaliers d\'entrée M8', date_object='1971')
fact(e, 27, P(27, 25), 'existing', 'floor_level', ['mad_station_m8', 'mad_station_m12'],
     "ordre vertical : la ligne 12 passe sous la ligne 8", None, None, None, 'text',
     "la ligne n° 12 qui passe sous la ligne n° 8", 0.9,
     "Concorde avec v4_f020 (Wikipédia, ligne 8 au-dessus de la ligne 12) et le projet de 1969 (cma_eq_018).", MAD,
     de='ligne 12', to='ligne 8', object='stations M8 et M12', date_object='1971')
fact(e, 27, P(27, 25), 'existing', 'dimension', ['mad_couloirs_sortie_m12'],
     "largeur des deux couloirs réservés à la sortie des quais M12", 2.5, 'm', 0.005, 'text',
     "ces couloirs, larges de 2,50 m, sont équipés", 0.85, None, MAD, means='corridor', de='quais M12',
     to='salle des billets M12', object='couloirs de sortie M12', date_object='1971')
fact(e, 27, P(27, 25), 'existing', 'link', ['mad_couloirs_sortie_m12', 'mad_salle_billets_m12'],
     "les couloirs de sortie M12 ont des escaliers mécaniques qui montent au niveau de la salle des billets M12", 2, 'count',
     0.5, 'text', "d'escaliers mécaniques aboutissant au niveau de la salle des billets", 0.85,
     "Deux couloirs, deux appareils (deux hauteurs d'élévation écrites).", MAD, means='escalator',
     de='quais M12', to='niveau de la salle des billets M12', object='escaliers mécaniques de sortie M12', date_object='1971')
fact(e, 27, P(27, 25), 'existing', 'dimension', ['mad_couloirs_sortie_m12'],
     "hauteur d'élévation du premier escalier mécanique de sortie M12", 7.55, 'm', 0.005, 'text',
     "hauteurs d'élévation de 7,55 m et 7,95 m", 0.85,
     "Sur le plan de la p. 24 de la revue, l'étiquette 7.55 est du côté ouest (église) de la station M12 (cma_eq_016).", MAD,
     means='escalator', de='quai M12 (côté ouest selon le plan)', to='niveau de la salle des billets M12',
     object='escalier mécanique de sortie M12', date_object='1971')
fact(e, 27, P(27, 25), 'existing', 'dimension', ['mad_couloirs_sortie_m12'],
     "hauteur d'élévation du second escalier mécanique de sortie M12", 7.95, 'm', 0.005, 'text',
     "hauteurs d'élévation de 7,55 m et 7,95 m", 0.85,
     "Sur le plan, l'étiquette 7.95 est du côté est de la station M12 (cma_eq_016). Écart de 0,40 m entre les deux : "
     "quais ou paliers d'arrivée à des niveaux différents, non expliqué.", MAD,
     means='escalator', de='quai M12 (côté est selon le plan)', to='niveau de la salle des billets M12',
     object='escalier mécanique de sortie M12', date_object='1971')
fact(e, 26, P(26, 24), 'existing', 'link', ['mad_couloirs_sortie_m12'],
     "plan des ouvrages : les deux escaliers mécaniques de sortie M12 longent la station de part et d'autre des voies, "
     "7,55 m côté ouest (église), 7,95 m côté est ; la station M12 est au nord du boulevard, la M8 sous le boulevard",
     None, None, None, 'observation_image', "HAUTEUR D'ELEVATION 7.55", 0.6,
     "Lecture de l'image, en mots, sans mesure. La légende de la figure dit que les couloirs de correspondance ne sont pas "
     "représentés. Aucun tracé repris.", MAD, object='plan des accès 1971', date_object='1971', verif='text_document')
fact(e, 27, P(27, 25), 'existing', 'link', ['mad_salle_billets_m12'],
     "couloir d'accès à la salle des billets M12 élargi et approfondi ; escalier de l'angle place - boulevard déplacé", None,
     None, None, 'text', "a été élargi et approfondi; l'escalier débouchant sur le trottoir", 0.8, None, MAD,
     object='accès angle place - boulevard', date_object='1971')

# ============================================== Bulletin RATP, mars-avril 1969 : projet de transformation
e = 'b6903'
fact(e, 18, P(18, 16), 'projected', 'floor_level', ['mad_station_m8', 'mad_station_m12'],
     "ordre vertical (projet 1969) : la ligne 12 passe sous la ligne 8", None, None, None, 'text',
     "(la ligne n° 12 passe sous la ligne n° 8)", 0.85, None, MAD, de='ligne 12', to='ligne 8',
     object='stations M8 et M12', date_object='1969')
fact(e, 18, P(18, 16), 'projected', 'dimension', ['mad_couloirs_sortie_m12'],
     "projet 1969 : hauteur d'élévation prévue des escaliers mécaniques des deux sorties M12 (7 à 8 m ; milieu retenu)", 7.5,
     'm', 0.5, 'text', "un escalier mécanique de 7 à 8 m", 0.75,
     "Fourchette écrite 7 à 8 m ; réalisé : 7,55 et 7,95 m (cma_eq_014, cma_eq_015).", MAD, means='escalator',
     de='quais M12', to='niveau à 3 m sous la chaussée', object='escaliers mécaniques de sortie M12', date_object='1969')
fact(e, 18, P(18, 16), 'projected', 'depth', ['mad_salle_billets_m12'],
     "projet 1969 : niveau d'arrivée des escaliers mécaniques de sortie M12, sous la chaussée", 3, 'm', 0.5, 'text',
     "d'élévation aboutissant à 3 m sous la chaussée", 0.75,
     "En 1971 les appareils aboutissent « au niveau de la salle des billets » (cma_eq_013) : ce niveau serait donc à 3 m "
     "environ sous la chaussée (rapprochement, non écrit en 1971).", MAD, object='palier haut des escaliers M12',
     date_object='1969')
fact(e, 18, P(18, 16), 'existing', 'access', ['mad_acces_angle_place_boulevard'],
     "débouché extérieur commun aux stations M8 et M12, à l'angle de la place et du boulevard (élargi en 1969-1971)", None,
     None, None, 'text', "Le débouché à l'extérieur commun aux deux stations", 0.85,
     "Phrase complète : « ..., à l'angle de la place et du boulevard, sera élargi » (p. 17-18).", MAD,
     object='accès angle place - boulevard', date_object='1969')

# ============================================== RATP bulletin, November 1971: Tronchet entrance
e = 'b7111'
fact(e, 22, P(22, 20), 'existing', 'dimension', ['mad_salle_controle_tronchet'],
     "salle de contrôle « Tronchet » aménagée dans le volume du centre commercial (côté de la salle carrée)", 8, 'm', 0.5,
     'text', "une salle de contrôle de 8 m x 8m a pu être", 0.85,
     "8 m x 8 m. Ouverte le 22 octobre 1970 (cma_eq_026).", MAD, object='salle de contrôle Tronchet', date_object='1971')
fact(e, 22, P(22, 20), 'existing', 'floor_level', ['mad_salle_controle_tronchet'],
     "niveau : centre commercial (où est la salle de contrôle) au premier sous-sol du parc de stationnement, au nord et à l'est de la place",
     -1, 'sous-sol', 0.5, 'text', "complété par un centre commercial en premier sous-sol", 0.8,
     "« Premier sous-sol » du parc ; hauteur non écrite.", MAD, object='centre commercial / salle de contrôle',
     date_object='1971')
fact(e, 23, P(23, 21), 'existing', 'dimension', ['mad_galerie_tronchet'],
     "largeur de la galerie qui relie le dégagement du centre commercial aux deux trottoirs de la rue Tronchet, sous les chaussées",
     5.5, 'm', 0.05, 'text', "par une galerie de 5,5 m de large passant sous les chaussées", 0.85, None, MAD,
     means='corridor', de='dégagement du centre commercial (salle de contrôle)', to='trottoirs de la rue Tronchet',
     object='galerie Tronchet', date_object='1971')
fact(e, 23, P(23, 21), 'existing', 'dimension', ['mad_galerie_tronchet'],
     "hauteur d'élévation de l'escalier mécanique vers le trottoir côté pair de la rue Tronchet", 4.4, 'm', 0.005, 'text',
     "un escalier mécanique de 4,40 m d'élévation double l'escalier fixe", 0.85,
     "Donne l'écart entre la galerie Tronchet (niveau du centre commercial) et le trottoir : 4,40 m.", MAD,
     means='escalator', de='galerie Tronchet', to='trottoir côté pair de la rue Tronchet',
     object='escalier mécanique Tronchet', date_object='1971')
fact(e, 23, P(23, 21), 'existing', 'access', ['mad_salle_controle_tronchet'],
     "date d'ouverture des installations du métro côté Tronchet", 1970, 'année', 0.5, 'text',
     "les installations du métro ont été ouvertes le 22 octobre 1970", 0.9, None, MAD,
     object='salle de contrôle Tronchet', date_object='1970')
fact(e, 22, P(22, 20), 'existing', 'access', [],
     "ancien accès « supplémentaire » de la M12 côté rue Tronchet, derrière l'église, sans vente de billets, débouchant sur un terre-plein",
     None, None, None, 'text', "un accès « supplémentaire » sans poste de vente de billets", 0.8,
     "Remplacé par l'accès par la salle de contrôle du centre commercial (1970).", MAD, object='ancien accès Tronchet',
     date_object='avant 1970')

# ============================================== RATP bulletin, April 1976: rue Duphot escalators
e = 'b7604'
fact(e, 31, P(31, 29), 'existing', 'link', ['mad_acces_duphot'],
     "escalier mécanique compact salle des billets - extérieur, sortie côté rue Duphot, mis en service le 5 avril 1976",
     None, None, None, 'text', "Madeleine — lignes 8 et 13 — sortie côté rue Duphot", 0.7,
     "« Deux escaliers mécaniques compacts réunissant la salle des billets à l'extérieur » : la liste en compte deux au "
     "total, Madeleine et Vaugirard ; il y a donc probablement UN appareil à Madeleine. « lignes 8 et 13 » : sic (la ligne "
     "12 dessert Madeleine). Wikipédia : accès 3 « rue Duphot » avec un escalier mécanique montant (cma_eq_037).", MAD,
     means='escalator', de='salle des billets', to='rue Duphot', object='sortie rue Duphot', date_object='1976')

# ============================================== RATP bulletin, January-February 1969: lengthening of the line 8 platforms
e = 'b6901'
for st in (MAD, CON):
    fact(e, 13, P(13, 11), 'existing', 'dimension', ['%s_quais_m8' % st[:3]],
         "longueur des quais M8 en 1969 (une des six stations courtes de la ligne 8)", 75, 'm', 0.5, 'text',
         "ont des quais de 75 m", 0.7,
         "La liste des six stations nomme MADELEINE et CONCORDE. Wikipédia écrit encore 75 m pour la M8 à Concorde "
         "(cma_eq_051) : l'allongement projeté (cma_eq_031, cma_eq_032) n'est pas confirmé.", st, object='quais M8',
         date_object='1969')
for st in (MAD, CON):
    fact(e, 13, P(13, 11), 'projected', 'dimension', ['%s_quais_m8' % st[:3]],
         "avant-projet d'allongement des quais M8 à 105 m (longueur des stations courantes de la ligne)", 105, 'm', 0.5,
         'text', "l'avant-projet d'allongement des six stations intéressées", 0.4,
         "105 m : longueur des stations de la ligne 8 dite dans la même page (« stations longues de 105 m ») ; la longueur "
         "visée n'est pas écrite pour chaque station. Réalisation non attestée.", st, object='quais M8', date_object='1969')

# ============================================== Wikipedia: Madeleine
e = 'wpm'
fact(e, None, None, 'existing', 'space', ['mad_quais_m12'],
     "position des quais M12 : est de la place, en courbe le long de la chaussée latérale puis de la rue Tronchet", None, None,
     None, 'text', "en courbe selon l'axe de la chaussée latérale de ladite place", 0.7, None, MAD, object='quais M12',
     date_object='2025')
fact(e, None, None, 'existing', 'space', ['mad_quais_m14'],
     "position des quais M14 : nord-est de la place, sous l'axe de la rue de Sèze, orientés nord-ouest - sud-est", None, None,
     None, 'text', "au nord-est de la place et approximativement orientée nord-ouest/sud-est", 0.7,
     "Suite : « selon l'axe de la rue de Sèze ».", MAD, object='quais M14', date_object='2025')
fact(e, None, None, 'existing', 'space', ['mad_quais_m14'],
     "ouverture de la station M14 (premier tronçon de Météor)", 1998, 'année', 0.5, 'text',
     "Le 15 octobre 1998, la station de la ligne 14 est ouverte", 0.9,
     "Notice Mérimée : ligne inaugurée le 14 octobre 1998 (veille de l'ouverture au public).", MAD, object='station M14',
     date_object='1998')
fact(e, None, None, 'existing', 'link', ['mad_mezzanine_m14', 'mad_couloir_m12_m14'],
     "le couloir de correspondance avec la ligne 12 débouche sur la mezzanine d'accès aux quais M14", None, None, None, 'text',
     "sur la mezzanine d'accès aux quais, au débouché du couloir de correspondance", 0.7,
     "Phrase sur le vitrail Ryaba la Poule : « ... avec la ligne 12 ». Concorde avec m8_076 (mezzanine vitrée au bas des "
     "escaliers mécaniques) et m8_074.", MAD, means='corridor', de='couloir de correspondance M12', to='mezzanine M14',
     object='mezzanine M14', date_object='2025')
fact(e, None, None, 'existing', 'access', ['mad_acces_duphot'],
     "accès 3 « rue Duphot » : escalier fixe et escalier mécanique montant, dos à dos", 1, 'count', 0.5, 'text',
     "d'un escalier mécanique montant disposés dos-à-dos", 0.7, "Voir cma_eq_028 (1976).", MAD, means='escalator',
     to='boulevard de la Madeleine (no 23)', object='accès 3 rue Duphot', date_object='2025')

# ============================================== Génie civil, t. XLVIII (1905-1906), p. 446: Nord-Sud design
e = 'gc05'
fact(e, None, 't. XLVIII, p. 446 (texte OCR d\'archive.org)', 'projected', 'floor_level', ['mad_station_m8'],
     "projet 1905 : le Nord-Sud reste assez bas pour passer sous la ligne 8 au boulevard de la Madeleine", None, None, None,
     'text', "sous la ligne n° 8 boulevard de la Madeleine", 0.7,
     "OCR sans accents. Même ordre que les faits de 1969-1971 (cma_eq_011).", MAD, de='Nord-Sud (M12)', to='ligne 8',
     object='croisement M12 / M8', date_object='1905')
fact(e, None, 't. XLVIII, p. 446 (texte OCR d\'archive.org)', 'projected', 'floor_level', ['con_station_m12', 'con_station_m1'],
     "projet 1905 : la station du Nord-Sud à la Concorde passe sous la ligne 1 et sera tout près de sa station", None, None,
     None, 'text', "qui passe sous la ligne metropolitaine n° 1", 0.7,
     "OCR sans accents. Suite : « se trouvera tout pres de la station correspond ante de celte ligne ». Concorde avec "
     "v4_f_001, v4_f_020.", CON, de='station Nord-Sud (M12)', to='station M1', object='stations M12 et M1',
     date_object='1905')
fact(e, None, 't. XLVIII, p. 446 (texte OCR d\'archive.org)', 'projected', 'space', ['mad_quais_m12'],
     "projet 1905 : le Nord-Sud arrive par la rue Duphot, prend le côté droit (est) de la place puis l'axe de la rue Tronchet",
     None, None, None, 'text', "dont elle emprunle le cote droit pour aboutir a la rue Tronchet", 0.6,
     "OCR fautive (« emprunle », « cote »). Concorde avec cma_eq_033.", MAD, object='tracé M12', date_object='1905')

# ============================================== ADLFI: Météor archaeological monitoring, place de la Madeleine
e = 'adlfi'
fact(e, None, 'notice, § 2', 'existing', 'space', [],
     "deux puits de travail du chantier Météor : à l'est de la place (face au no 22) et au nord-est (face au no 30)", None,
     None, None, 'text', "se trouvait en face du no 22 tandis que le second", 0.6,
     "Puits de chantier, pas un ouvrage voyageurs. L'accès 1 actuel, avec l'ascenseur vers la M14, débouche aussi au droit "
     "du no 22 (m8_070) : rapprochement non écrit.", MAD, object='puits de travail Météor', date_object='1993')
fact(e, None, 'notice, § 2', 'existing', 'depth', [],
     "profondeur du local souterrain « ville de Paris » construit dans l'opération Météor", 4.5, 'm', 0.05, 'text',
     "construction du local « ville de Paris » (4,5 m de profondeur)", 0.5,
     "Local technique, pas un espace voyageurs. Terrain naturel « à environ 32 m » (même notice, repère non écrit).", MAD,
     object='local ville de Paris', date_object='1993')

# ============================================== Line 14: emergency exit and safe zone (designs 2013-2017)
fact('ae13', 3, 'PDF p. 3', 'projected', 'access', [],
     "projet 2013 : création d'une issue de secours à la station Madeleine (M14)", None, None, None, 'text',
     "d'une issue de secours à la station Madeleine", 0.8, None, MAD, object='issue de secours M14', date_object='2013')
fact('pma16', 5, 'PDF p. 5', 'projected', 'space', [],
     "zone hors sinistre de la station M14, avec deux issues vers l'extérieur ; travaux des issues dès janvier 2017", 2,
     'count', 0.5, 'text', "À Madeleine et Pyramides, la création des issues de secours commencera", 0.6,
     "« pourvues de deux issues menant à l'extérieur » (même paragraphe). Position non écrite.", MAD,
     object='zone hors sinistre M14', date_object='2016')

# ============================================== Génie civil, t. XXXVII (1900), p. 212: line 1 place de la Concorde
fact('gc00', None, 't. XXXVII, p. 212 (texte OCR d\'archive.org)', 'existing', 'depth', [],
     "ligne 1 : fond de fouille sous la chaussée au passage sous le collecteur d'Asnières, place de la Concorde (pleine voie)",
     11.5, 'm', 0.005, 'text', "et 11\" 50 au-dessous de la chaussée", 0.6,
     "OCR « 11\" 50 » = 11 m 50. Même phrase : « fond de la fouille à la cote 20, soit à 6 mètres sous la nappe » (cote "
     "ancienne, non convertie). Pleine voie à l'ouest de la station, pas la station. Rail à 11,43 m sous la chaussée au même "
     "point selon Bienvenüe (m01_m04_a036).", CON, object='fouille du tunnel M1 sous le collecteur d\'Asnières',
     date_object='1900')

# ============================================== RATP bulletin, June 1972: Concorde entrances and car park
e = 'b7206'
fact(e, 16, P(16, 14), 'existing', 'access', ['con_acces_rue_royale_ouest'],
     "débouché d'accès des stations M8 et M1 sur le trottoir de la place, à l'ouest de la rue Royale (entourage en pierre)",
     None, None, None, 'text', "sur le trottoir de la place, à l'ouest de la rue Royale", 0.85,
     "Probablement l'accès 7 « Avenue Gabriel » de Wikipédia (rapprochement non écrit).", CON, object='accès ouest rue Royale',
     date_object='1972')
fact(e, 16, P(16, 14), 'existing', 'link', ['con_acces_rue_royale_ouest'],
     "les couloirs piétons du parc de stationnement souterrain de la place aboutissent dans cet accès du métro", None, None,
     None, 'text', "faire aboutir dans les accès au métropolitain les couloirs", 0.8,
     "Grille de clôture nocturne déplacée pour laisser l'accès au parc en permanence.", CON, means='corridor',
     de='parc de stationnement sous la place', to='accès ouest rue Royale', object='liaison parc - métro',
     date_object='1972')

# ============================================== Wikipedia: Concorde
e = 'wpc'
fact(e, None, None, 'existing', 'space', ['con_quais_m1'],
     "position des quais M1 : nord-est de la place, en légère courbe sous le débouché de la rue de Rivoli", None, None, None,
     'text', "en légère courbe sous le débouché de la rue de Rivoli", 0.75, None, CON, object='quais M1', date_object='2025')
fact(e, None, None, 'existing', 'space', ['con_quais_m8'],
     "position des quais M8 : nord de la place, dans l'axe de la rue Royale", None, None, None, 'text',
     "au nord de la place selon l'axe de la rue Royale", 0.75, None, CON, object='quais M8', date_object='2025')
fact(e, None, None, 'existing', 'space', ['con_quais_m12'],
     "position des quais M12 : le long du jardin des Tuileries, presque parallèle à la M8, axe de la rue Saint-Florentin",
     None, None, None, 'text', "dans l'axe de la rue Saint-Florentin", 0.75,
     "Même phrase : « le long du jardin des Tuileries, quasi parallèlement à celle de la ligne 8 ».", CON, object='quais M12', date_object='2025')
for lg in ('m8', 'm12'):
    fact(e, None, None, 'existing', 'dimension', ['con_quais_%s' % lg],
         "longueur des quais %s" % lg.upper(), 75, 'm', 0.5, 'text',
         "d'une longueur plus conventionnelle de 75 mètres", 0.6,
         "Phrase : « ceux des lignes 8 et 12 sont d'une longueur plus conventionnelle de 75 mètres ». M1 : 90 m (campagne_m1_069)."
         + (" Projet d'allongement de 1969 (cma_eq_032)." if lg == 'm8' else ''), CON, object='quais %s' % lg.upper(),
         date_object='2025')

# ======================================================================= verification and writing
ok = True
for i, f in enumerate(F, 1):
    f['id'] = 'cma_eq_%03d' % i
    if len(f['quote'].split()) > 12:
        print('TROP LONG', f['id'], len(f['quote'].split()), f['quote']); ok = False
    page = f['page_pdf'] if f['file'].endswith('.pdf') else None
    c = norm(f['quote'])
    f['verified_quote'] = any(c in t for t in texts(f['file'], page))
    if not f['verified_quote']:
        print('NON TROUVEE', f['id'], f['page'], c); ok = False
with open('data/interim/documentalist/concorde_madeleine_equipements_faits.jsonl', 'w') as out:
    for f in F:
        out.write(json.dumps(f, ensure_ascii=False) + '\n')
print(len(F), 'faits ; toutes citations vérifiées' if ok else 'ERREURS')
for f in F:
    print(f['id'], f['station_id'], f['value'], f['unit'], '|', f['quantity'][:70])
