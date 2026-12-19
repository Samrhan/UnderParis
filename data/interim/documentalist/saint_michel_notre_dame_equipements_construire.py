# Builds data/interim/documentalist/saint_michel_notre_dame_equipements_faits.jsonl and checks each quote
# against the document text (PDF text layer, cached HTML pages). The figure elevations missing from the text layer,
# and the illegible OCR text of the 1905 Génie civil, are checked on the page image (verification_citation:
# image_page): the IMAGE list below says which ones.
# Run from the repository root with .venv/bin/python -I -W ignore <this script>
import json, re, html
import fitz

R = 'data/raw/'
SRC = {
    'ep87': ('histolab_ratp_per003_198701',
             'https://ratp.histolab.fr/uploads/r/null/7/c/9/7c97f51f20e8f5ab9d3d995d998439338e2b5a138e2e0e15a3d0fcd0d130ee6c/FRAHRATP_PER003_198701.pdf',
             R + 'histolab_ratp_per003_198701/FRAHRATP_PER003_198701.pdf'),
    'ep88': ('histolab_ratp_per003_198801',
             'https://ratp.histolab.fr/uploads/r/null/5/4/2/5429b029878064f367a4d41227cc0b501106ef5ac25366fc75518b6b973e6cca/FRAHRATP_PER003_198801.pdf',
             R + 'histolab_ratp_per003_198801/FRAHRATP_PER003_198801.pdf'),
}
for b in ['198210', '197606', '197504', '197709', '197401']:
    import glob
    pdf = glob.glob(R + 'histolab_ratp_per001_' + b + '/*.pdf')[0]
    url = json.load(open(pdf + '.meta.json'))['url']
    SRC['b' + b] = ('histolab_ratp_per001_' + b, url, pdf)
SRC['gc05'] = ('archiveorg_geniecivil4819unse', 'https://archive.org/details/geniecivil4819unse/page/n90',
               R + 'archiveorg_geniecivil4819unse/page_n90.jpg')
SRC['gc05b'] = ('archiveorg_geniecivil4819unse', 'https://archive.org/details/geniecivil4819unse/page/n89',
                R + 'archiveorg_geniecivil4819unse/page_n89.jpg')
SRC['wpsm'] = ('wikipedia_fr:Saint-Michel (métro de Paris)', 'https://fr.wikipedia.org/wiki/Saint-Michel_(métro_de_Paris)',
               R + 'wikipedia/fr/Saint-Michel (métro de Paris).html')
SRC['wpg'] = ('wikipedia_fr:Gare de Saint-Michel - Notre-Dame', 'https://fr.wikipedia.org/wiki/Gare_de_Saint-Michel_-_Notre-Dame',
              R + 'wikipedia/fr/Gare de Saint-Michel - Notre-Dame.html')
SRC['wpo'] = ('wikipedia_fr:Odéon (métro de Paris)', 'https://fr.wikipedia.org/wiki/Odéon_(métro_de_Paris)',
              R + 'wikipedia/fr/Odéon (métro de Paris).html')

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
        t = open(file).read()
        t = re.sub(r'<style.*?</style>|<script.*?</script>', '', t, flags=re.S)
        t = html.unescape(re.sub(r'<[^>]+>', '', t))
    else:
        t = open(file, errors='ignore').read()
    # two readings of end-of-line hyphenations: « déni-\nvelée » -> « dénivelée »; « demi-\nquais » -> « demi-quais »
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
         means=None, de=None, to=None, object=None, date_object=None, image=False):
    sid, url, file = SRC[src]
    F.append(dict(id=None, source_id=sid, source_url=url, file=file, page=page_lib, page_pdf=page, state=state,
                  type=typ, entities=[], proposed_entities=prop, quantity=quantity, value=value, unit=unit,
                  resolution=res if value is not None else None, sigma=sigma(value, res, state, evidence),
                  evidence=evidence, quote=quote, verified_quote=None,
                  verification_quote='image_page' if image else 'text_document',
                  means=means, de=de, to=to, confidence=conf, note=note, station_id=station,
                  measured_object=object, date_object=date_object))

SMN, SM, CLU, ODE = 'saint_michel_notre_dame', 'saint_michel', 'cluny_la_sorbonne', 'odeon'
NGF_87 = ("Altitude NGF : l'article écrit NGF pour ses cotes de texte (étiage 26,50 NGF, crue 29,00 NGF) et la figure porte "
          "la même cote (26.50) pour la Seine ; la figure elle-même n'écrit pas « NGF ».")

# ======================================================================= Études-Projets, 1st quarter 1987 (C. Selosse)
e = 'ep87'
P = lambda p, r: 'PDF p. %d (revue p. %d)' % (p, r)
fact(e, 20, P(20, 18), 'existing', 'link', ['smn_passages_transversaux_rer_b'],
     "passages transversaux entre les deux demi-quais de la ligne B : ouvertures voûtées, largeur", 3.5, 'm', 0.005, 'text',
     "Il s'agit d'ouvertures voûtées de 3,50 m de largeur", 0.85,
     "Neuf passages (titre « Création de neuf passages transversaux »). Le projet de 1982 en prévoyait cinq (smn_eq désaccord, voir b198210 p. 24).",
     SMN, object='passages transversaux RER B', date_object='1987')
fact(e, 20, P(20, 18), 'existing', 'link', ['smn_passages_transversaux_rer_b'],
     "trois des neuf passages, au centre, ne servent qu'à passer d'un demi-quai à l'autre", 3, 'count', 0.5, 'text',
     "trois d'entre elles situées dans la zone centrale permettent seulement", 0.85,
     "Les six autres reçoivent les voyageurs venant des accès et des ouvrages de correspondance (même paragraphe ; dit aussi en 1988).",
     SMN, object='passages transversaux RER B', date_object='1987')
fact(e, 20, P(20, 18), 'existing', 'space', ['smn_salle_echanges_b_c'],
     "salle de correspondance B-C implantée sous la gare SNCF de la ligne C, reliée par escaliers aux quais B et C", None, None, None,
     'text', "salle de correspondance implantée sous la gare SNCF de la ligne C", 0.9, None, SMN,
     object='salle des échanges B-C', date_object='1987')
fact(e, 20, P(20, 18), 'existing', 'access', ['smn_acces_nord_parvis'],
     "ouvrages nord : simple issue de secours à l'angle de la rue de la Cité et du parvis Notre-Dame", None, None, None, 'text',
     "simple issue de secours à l'angle de la rue de la Cité", 0.85,
     "En 1987 l'accès nord n'est qu'une issue de secours, convertible plus tard en accès voyageurs (salle des billets, accès mécanisé rue de la Cité). En 1988 : ouverture prévue en septembre 1988 (voir ep88 p. 10).",
     SMN, object='accès nord (parvis Notre-Dame)', date_object='1987')
fact(e, 21, P(21, 19), 'existing', 'link', ['smn_acces_sud_harpe'],
     "accès sud : relie les quais B à la station Cluny par deux séries d'escaliers et un couloir sous la rue de la Harpe", None, None, None,
     'text', "les quais de la ligne B à la station « Cluny »", 0.9,
     "Suite : « séries d'escaliers et un couloir sous la rue de la Harpe, et comporte une salle des billets au-dessus des ouvrages de la ligne 10 ».",
     SMN, means='corridor', de='quais RER B (extrémité sud)', to='station Cluny (ligne 10)', object='accès sud', date_object='1987')
fact(e, 21, P(21, 19), 'existing', 'access', ['smn_acces_est_petit_pont'],
     "accès est (angle du Petit Pont) : salle des billets intégrée à la gare SNCF, seul ouvrage construit par la SNCF", None, None, None,
     'text', "il comporte une salle des billets intégrée à la gare", 0.85,
     "L'accès est relie la salle des échanges en passant par les quais de la gare SNCF.", SMN,
     object='accès est « Petit Pont »', date_object='1987')
fact(e, 21, P(21, 19), 'projected', 'link', ['smn_ascenseur_quai_saint_michel'],
     "accès direct pour handicapés de la voirie aux quais de la ligne B, dans un immeuble à l'angle du quai Saint-Michel et de la rue Xavier-Privas",
     None, None, None, 'text', "un accès direct pour les handicapés depuis le niveau de la voirie", 0.85,
     "Accès au quai direction Orsay de la ligne C « ultérieurement » ; liaison salle des échanges - quai direction Austerlitz « par l'intermédiaire d'une nacelle ».",
     SMN, means='elevator', de='rue Xavier-Privas', to='quais RER B', object='accès handicapés', date_object='1987')
fact(e, 22, P(22, 20), 'existing', 'floor_level', [],
     "niveau d'étiage de la Seine (petit bras) au droit de la gare", 26.5, 'm NGF', 0.005, 'text',
     "(étiage 26,50 NGF)", 0.9,
     "Repère commun aux cotes des figures de l'article. Plus hautes eaux navigables : 29,00 NGF (même phrase).", SMN,
     object='Seine, petit bras', date_object='1987')
fact(e, 23, P(23, 21), 'existing', 'floor_level', [],
     "toit des marnes et caillasses sous les ouvrages (couche de 10 m environ sur le calcaire grossier)", 20.0, 'm NGF', 0.005, 'text',
     "à partir de la cote 20,00 NGF,", 0.7,
     "Schéma géologique global : remblais 7 m (11 m dans l'île de la Cité), alluvions modernes 2 à 4 m, alluvions anciennes 2 à 4 m.",
     SMN, object='géologie', date_object='1987')
fact(e, 24, P(24, 22), 'existing', 'dimension', ['smn_salle_echanges_b_c'],
     "salle des échanges B-C : premier côté écrit", 22, 'm', 0.5, 'text',
     "La salle des échanges de 22 m", 0.9,
     "Texte imprimé : « 22 m × 10 m » (le signe × manque dans la couche texte). Orientation des côtés non écrite. Surface « plus de 200 m2 » en 1988 (cohérent).",
     SMN, object='salle des échanges B-C', date_object='1987')
fact(e, 24, P(24, 22), 'existing', 'dimension', ['smn_salle_echanges_b_c'],
     "salle des échanges B-C : second côté écrit ; située directement sous les quais et les voies de la gare SNCF", 10, 'm', 0.5, 'text',
     "10 m, est située directement sous les quais et les voies", 0.9,
     "Même phrase que le fait précédent : la salle est SOUS la gare de la ligne C (ordre vertical écrit).", SMN,
     object='salle des échanges B-C', date_object='1987')
fact(e, 24, P(24, 22), 'existing', 'dimension', ['smn_gaines_b_echanges'],
     "deux gaines B - salle des échanges : ouverture", 6.7, 'm', 0.005, 'text',
     "par deux gaines de 6,70 m d'ouverture débouchant dans un couloir horizontal", 0.85,
     "Le couloir horizontal bas est relié au niveau des quais B par des pénétrations de 3,50 m (les passages transversaux).", SMN,
     object='gaines salle des échanges - quais B', date_object='1987')
fact(e, 24, P(24, 22), 'existing', 'dimension', ['smn_couloir_saint_severin'],
     "couloir horizontal prolongeant la première gaine (sous l'îlot Saint-Séverin) vers la salle des échanges : longueur", 23, 'm', 0.5, 'text',
     "horizontal de 23 m de longueur et de 6 m de largeur", 0.85,
     "Première gaine sous les immeubles du quartier Saint-Séverin ; la seconde gaine, sous le petit bras de la Seine, débouche directement dans la salle.",
     SMN, object='couloir haut côté Saint-Séverin', date_object='1987')
fact(e, 24, P(24, 22), 'existing', 'dimension', ['smn_couloir_saint_severin'],
     "même couloir horizontal : largeur", 6, 'm', 0.5, 'text',
     "horizontal de 23 m de longueur et de 6 m de largeur", 0.85, None, SMN,
     object='couloir haut côté Saint-Séverin', date_object='1987')
fact(e, 24, P(24, 22), 'existing', 'dimension', ['smn_gaines_b_echanges'],
     "dénivelée des deux gaines entre les quais B et la salle des échanges", 12.5, 'm', 0.5, 'text',
     "D'une dénivelée de 12,50 m environ, les deux gaines", 0.85,
     "« environ » : résolution portée à 0,5 m. 1988 : escaliers mécaniques de 12,50 m d'élévation (ep88). Différence des cotes de la figure 12 : (21.50) - (8.90) = 12,60 m.",
     SMN, de='quais RER B', to='salle des échanges', object='gaines salle des échanges - quais B', date_object='1987')
fact(e, 24, P(24, 22), 'projected', 'link', ['smn_gaines_b_echanges'],
     "chaque gaine B : un escalier mécanique à la montée et un escalier fixe de 4,40 m de large", 4.4, 'm', 0.005, 'text',
     "à la montée et un escalier fixe de 4,40 m", 0.85,
     "Valeur = largeur de l'escalier fixe. Réservation d'un second escalier mécanique (descente) qui réduirait l'escalier fixe central à 2,25 m (même paragraphe). Le projet de 1982 disait deux escaliers mécaniques par gaine.",
     SMN, means='escalator', de='quais RER B', to='salle des échanges', object='équipement des gaines B', date_object='1987')
fact(e, 24, P(24, 22), 'projected', 'dimension', ['smn_gaines_b_echanges'],
     "largeur de l'escalier fixe central si un second escalier mécanique est posé", 2.25, 'm', 0.005, 'text',
     "réduisant alors l'escalier fixe, central, à 2,25 m", 0.8, None, SMN,
     means='stair', object='équipement des gaines B', date_object='1987')
fact(e, 24, P(24, 22), 'existing', 'dimension', ['smn_gaines_c_orsay'],
     "dénivelée entre la salle des échanges et le quai C direction Orsay (deux gaines au sud de la salle)", 6.7, 'm', 0.005, 'text',
     "hauteur de la dénivelée 6,70 m", 0.85,
     "Différence des cotes de la figure 12 : (28.00) - (21.50) = 6,50 m (objet exact de (28.00) non légendé).", SMN,
     de='salle des échanges', to='quai RER C direction Orsay', object='gaines salle des échanges - quai C Orsay', date_object='1987')
fact(e, 24, P(24, 22), 'projected', 'link', ['smn_gaines_c_orsay'],
     "gaine parallèle au quai SNCF (sous les caves du quai Saint-Michel, 4 m de large) : escalier fixe de 2,10 m et escalier mécanique",
     2.1, 'm', 0.005, 'text', "un escalier fixe de 2,10 m de large et un escalier mécanique", 0.85,
     "Valeur = largeur de l'escalier fixe ; la gaine fait 4 m de large (même phrase).", SMN, means='escalator',
     de='salle des échanges', to='quai RER C direction Orsay', object='gaine parallèle au quai C', date_object='1987')
fact(e, 24, P(24, 22), 'projected', 'link', ['smn_gaines_c_orsay'],
     "gaine perpendiculaire au quai, sous la rue Xavier-Privas : 3,10 m de large, escalier fixe", 3.1, 'm', 0.005, 'text',
     "elle mesure 3,10 m de large et est équipée d'un escalier fixe", 0.85, None, SMN, means='stair',
     de='salle des échanges', to='quai RER C direction Orsay', object='gaine rue Xavier-Privas', date_object='1987')
fact(e, 24, P(24, 22), 'projected', 'dimension', ['smn_gaines_c_austerlitz'],
     "gaine ouest sous la berge (3,20 m de large) vers le quai C direction Austerlitz : escalier fixe, dénivelée", 6.6, 'm', 0.005, 'text',
     "comporte un escalier fixe de 6,60 m de dénivelée", 0.85,
     "L'autre gaine, de même largeur et même dénivelée, a un escalier fixe de 1,30 m et un escalier mécanique.", SMN, means='stair',
     de='salle des échanges', to='quai RER C direction Austerlitz', object='gaines salle des échanges - quai C Austerlitz', date_object='1987')
fact(e, 24, P(24, 22), 'projected', 'dimension', ['smn_couloir_berge_petit_pont'],
     "couloir longeant le quai C vers l'accès « Petit Pont », prolongeant la gaine est équipée d'un escalier mécanique", 16, 'm', 0.5, 'text',
     "prolongée par un couloir longeant sur 16 mètres le quai", 0.8, None, SMN, means='corridor',
     de='gaine est (berge)', to='accès est « Petit Pont »', object='couloir sur berge', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_ouvrages_nord'],
     "ouvrages techniques nord : trémie vers la voirie, dénivelée (2 m de large, escalier fixe)", 4.8, 'm', 0.005, 'text',
     "trémie de 4,80 m de dénivelée et de 2 m de largeur", 0.8, "Trémie entre le centre de surveillance et la voirie.", SMN,
     means='stair', de='centre de surveillance', to='rue de la Cité', object='ouvrages techniques nord', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_ouvrages_nord'],
     "gaine haute des ouvrages nord (6,70 m de large, escalier fixe) : dénivelée", 11.4, 'm', 0.005, 'text',
     "de 11,40 m de dénivelée", 0.8, None, SMN, means='stair', object='ouvrages techniques nord', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_couloir_nord'],
     "couloir en palier des ouvrages nord (sous la Préfecture de police) : développement", 50, 'm', 0.5, 'text',
     "de 5 m de large et de 50 m de développement", 0.85,
     "Largeur 5 m (même citation). Volumes prévus pour devenir un accès voyageurs entièrement mécanisé.", SMN, means='corridor',
     object='couloir nord', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_ouvrages_nord'],
     "gaine basse des ouvrages nord vers l'extrémité nord du quai central B (6,70 m de large, escalier fixe) : dénivelée", 4.8, 'm', 0.005,
     'text', "de 4,80 m de dénivelée et de 6,70 m de large, descendant", 0.8, None, SMN, means='stair',
     de='couloir nord', to='quai RER B (extrémité nord)', object='ouvrages techniques nord', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_salle_billets_petit_pont'],
     "salle des billets de l'accès est « Petit Pont » (au-dessus des voies SNCF) : premier côté", 10.5, 'm', 0.005, 'text',
     "une salle des billets de 10,50 m sur 9,70 m", 0.85, "Second côté 9,70 m (même citation).", SMN,
     object='salle des billets Petit Pont', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_salle_billets_petit_pont'],
     "salle des billets de l'accès est « Petit Pont » : second côté", 9.7, 'm', 0.005, 'text',
     "une salle des billets de 10,50 m sur 9,70 m", 0.85, None, SMN, object='salle des billets Petit Pont', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_salle_billets_petit_pont'],
     "escalier fixe nord (2,30 m de large) de la salle Petit Pont au quai C : dénivelée", 4.6, 'm', 0.005, 'text',
     "au nord, de 2,30 m de largeur et de 4,60 m", 0.8,
     "L'escalier sud fait 1,50 m de large et 4,80 m de dénivelée (même phrase, suite en colonne suivante).", SMN, means='stair',
     de='salle des billets Petit Pont', to='quai RER C nord', object='escaliers Petit Pont', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_salle_billets_petit_pont'],
     "escalier fixe sud (1,50 m de large) de la salle Petit Pont au quai C : dénivelée", 4.8, 'm', 0.005, 'text',
     "1,50 m de largeur et de 4,80 m de dénivelée", 0.8, None, SMN, means='stair',
     de='salle des billets Petit Pont', to='quai RER C sud', object='escaliers Petit Pont', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_acces_sud_harpe'],
     "accès sud : première gaine d'escaliers (6,70 m de large), dénivelée", 9, 'm', 0.5, 'text',
     "dénivelée de 9 m et 11,30 m séparées", 0.85,
     "Deux gaines « équipées toutes deux comme les gaines d'intercommunications ». 1988 : 9,10 m et 11,40 m (désaccord léger).", SMN,
     means='escalator', object='gaines accès sud', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_acces_sud_harpe'],
     "accès sud : seconde gaine d'escaliers (6,70 m de large), dénivelée", 11.3, 'm', 0.005, 'text',
     "dénivelée de 9 m et 11,30 m séparées", 0.85, "L'ordre (laquelle est en haut) n'est pas écrit.", SMN,
     means='escalator', object='gaines accès sud', date_object='1987')
fact(e, 25, P(25, 23), 'existing', 'dimension', ['smn_acces_sud_harpe'],
     "accès sud : couloir en palier de 6,70 m de large entre les deux gaines, longueur", 22, 'm', 0.5, 'text',
     "couloir en palier de même largeur et de 22 m de longueur", 0.85, None, SMN, means='corridor',
     object='palier de l\'accès sud', date_object='1987')
fact(e, 26, P(26, 24), 'existing', 'dimension', ['smn_couloir_harpe'],
     "couloir rue de la Harpe : ouvrage cadre recevant les machineries et un trottoir roulant (sens du trafic de pointe), largeur",
     6.1, 'm', 0.005, 'text', "un ouvrage cadre de 6,10 m de largeur", 0.85,
     "Longueur du trottoir roulant non écrite. Passage piétonnier restant 4,30 m, pouvant recevoir un second trottoir roulant (partie centrale alors 2,50 m).",
     SMN, means='moving_walkway', object='couloir rue de la Harpe', date_object='1987')
fact(e, 26, P(26, 24), 'projected', 'dimension', ['smn_couloir_harpe'],
     "couloir rue de la Harpe : passage piétonnier restant à côté du trottoir roulant", 4.3, 'm', 0.005, 'text',
     "le passage piétonnier restant de 4,30 m pourra recevoir", 0.8, None, SMN, object='couloir rue de la Harpe', date_object='1987')
fact(e, 26, P(26, 24), 'existing', 'dimension', ['smn_couloir_harpe'],
     "ouvrage cadre au débouché de la rue de la Harpe (avant la salle des billets Cluny) : largeur", 5, 'm', 0.5, 'text',
     "de largeur au débouché de la rue", 0.7,
     "Phrase : « après un ouvrage cadre de 5 m de largeur au débouché de la rue de la Harpe » (la couche texte lit « duvrage »).",
     SMN, object='couloir rue de la Harpe', date_object='1987')
fact(e, 26, P(26, 24), 'existing', 'dimension', ['smn_salle_billets_cluny'],
     "salle des billets « Cluny » sous le boulevard Saint-Germain, au-dessus de l'avant-gare de la station : premier côté", 18.8, 'm',
     0.005, 'text', "une salle des billets de 18,80 m x 8,50 m, implantée", 0.85,
     "La figure 46 porte 21.00 et 17.00 sur le plan de la même salle (cotes d'emprise ?) : désaccord gardé.", CLU,
     object='salle des billets Cluny', date_object='1987')
fact(e, 26, P(26, 24), 'existing', 'dimension', ['smn_salle_billets_cluny'],
     "salle des billets « Cluny » : second côté", 8.5, 'm', 0.005, 'text',
     "une salle des billets de 18,80 m x 8,50 m, implantée", 0.85, None, CLU, object='salle des billets Cluny', date_object='1987')
fact(e, 26, P(26, 24), 'existing', 'access', ['smn_salle_billets_cluny'],
     "deux trémies non mécanisées de part et d'autre du boulevard Saint-Germain", 2, 'count', 0.5, 'text',
     "Deux trémies non mécanisées assurent le débouché au sol", 0.85, None, CLU, means='stair',
     de='salle des billets Cluny', to='boulevard Saint-Germain', object='débouchés de l\'accès sud', date_object='1987')
fact(e, 40, P(40, 38), 'existing', 'dimension', ['smn_salle_billets_cluny'],
     "hauteur de la salle des billets Cluny, abaissée localement sous la multitubulaire PTT (lignes de contrôle)", 2.1, 'm', 0.005, 'text',
     "nécessitant l'abaissement de la salle de 2,70 m à 2,10 m", 0.8,
     "Lecture : hauteur sous plafond portée de 2,70 m à 2,10 m à l'emplacement des lignes de contrôle.", CLU,
     object='salle des billets Cluny', date_object='1987')
fact(e, 40, P(40, 38), 'existing', 'floor_level', ['smn_salle_billets_cluny'],
     "cote portée sur la salle des billets Cluny (figure 46, plan et coupe)", 31.7, 'm NGF', 0.005, 'elevation_on_plan',
     "(31.70)", 0.6, NGF_87 + " Objet exact (sol de la salle ?) non légendé.", CLU, object='salle des billets Cluny', date_object='1987')
fact(e, 40, P(40, 38), 'existing', 'floor_level', [],
     "cote du sol du boulevard Saint-Germain au droit de la salle Cluny (figure 46)", 35.75, 'm NGF', 0.005, 'elevation_on_plan',
     "(35.75", 0.6, NGF_87, CLU, object='ground', date_object='1987')
fact(e, 40, P(40, 38), 'existing', 'floor_level', [],
     "cote portée entre les voies de la ligne 10 sous la salle Cluny (figure 46, coupe)", 25.15, 'm NGF', 0.005, 'elevation_on_plan',
     "(25.15)", 0.55, NGF_87 + " Cote lue sur l'image (absente de la couche texte) ; objet non légendé (rail ou quai M10).", CLU,
     object='voies M10 (avant-gare Cluny)', date_object='1987', image=True)
fact(e, 24, P(24, 22), 'existing', 'floor_level', [],
     "cote du sol du quai Saint-Michel au-dessus des ouvrages d'intercommunication (figure 12, coupe)", 35.15, 'm NGF', 0.005,
     'elevation_on_plan', "(35.15)", 0.6, NGF_87 + " Lue sur l'image (la couche texte lit « (35.141 »).", SMN, object='ground',
     date_object='1987', image=True)
fact(e, 24, P(24, 22), 'existing', 'floor_level', ['smn_quais_rer_c'],
     "cote portée dans la gare de la ligne C (figure 12, coupe)", 28.0, 'm NGF', 0.005, 'elevation_on_plan',
     "(28.00)", 0.55, NGF_87 + " Non légendée : niveau des quais ou des voies C. La figure 42 donne quai C (28.25) et rail (27.85).",
     SMN, object='gare RER C', date_object='1987', image=True)
fact(e, 24, P(24, 22), 'existing', 'floor_level', ['smn_salle_echanges_b_c'],
     "cote portée sous la gare C, au niveau de la salle des échanges (figures 11 et 12)", 21.5, 'm NGF', 0.005, 'elevation_on_plan',
     "(21.50)", 0.6, NGF_87 + " Non légendée ; placée au niveau de la salle des échanges sur les deux figures.", SMN,
     object='salle des échanges B-C', date_object='1987', image=True)
fact(e, 24, P(24, 22), 'existing', 'floor_level', ['smn_quais_rer_b'],
     "cote portée au bas des gaines, au niveau de la gare B (figures 11 et 12)", 8.9, 'm NGF', 0.005, 'elevation_on_plan',
     "(8.90)", 0.6, NGF_87 + " Non légendée (couloir horizontal bas ou quais B). Cohérente avec la profondeur de 26 m écrite en 1988 : 35,15 - 8,90 = 26,25 m.",
     SMN, object='gare RER B', date_object='1987', image=True)
fact(e, 24, P(24, 22), 'existing', 'floor_level', ['smn_acces_sud_harpe'],
     "cote du palier entre les deux gaines de l'accès sud (figure 11, profil en long)", 20.5, 'm NGF', 0.005, 'elevation_on_plan',
     "(20.50)", 0.45, NGF_87 + " Cote lue sur l'image, de petite taille. Cohérente avec les dénivelées 9 et 11,30 m.", SMN,
     object='palier accès sud', date_object='1987', image=True)
fact(e, 25, P(25, 23), 'existing', 'floor_level', ['smn_ouvrages_nord'],
     "cote portée sur le couloir haut des ouvrages nord (figure 13, coupe)", 28.0, 'm NGF', 0.005, 'elevation_on_plan',
     "(28.00)", 0.5, NGF_87 + " Non légendée. Sol de la rue de la Cité : (35.20) sur la même figure.", SMN,
     object='ouvrages nord', date_object='1987', image=True)
fact(e, 25, P(25, 23), 'existing', 'floor_level', [],
     "cote du sol de la rue de la Cité au-dessus des ouvrages nord (figure 13)", 35.2, 'm NGF', 0.005, 'elevation_on_plan',
     "(35.20)", 0.6, NGF_87, SMN, object='ground', date_object='1987', image=True)
fact(e, 24, P(24, 22), 'existing', 'floor_level', ['smn_couloir_nord'],
     "cote portée sur le couloir en palier nord, au-dessus de la gare B (figure 11, profil en long)", 13.4, 'm NGF', 0.005, 'elevation_on_plan',
     "(13.40)", 0.35, NGF_87 + " Cote lue sur l'image, petite. Incohérence apparente : (28.00) - 11,40 = 16,60, pas 13,40 ; gardée, à confirmer.",
     SMN, object='couloir nord', date_object='1987', image=True)
fact(e, 38, P(38, 36), 'existing', 'floor_level', ['smn_quais_rer_c'],
     "cote du quai de la gare C à l'accès est (figure 42, coupe longitudinale)", 28.25, 'm NGF', 0.005, 'elevation_on_plan',
     "Quai (28.25)", 0.65, NGF_87, SMN, object='quai RER C', date_object='1987', image=True)
fact(e, 38, P(38, 36), 'existing', 'floor_level', ['smn_quais_rer_c'],
     "cote du rail de la gare C à l'accès est (figure 42)", 27.85, 'm NGF', 0.005, 'elevation_on_plan',
     "Rail (27.85)", 0.65, NGF_87 + " Lue sur l'image. Quai 0,40 m au-dessus du rail.", SMN, object='rail RER C', date_object='1987',
     image=True)
fact(e, 38, P(38, 36), 'existing', 'floor_level', ['smn_salle_billets_petit_pont'],
     "cote de la salle des billets « Petit Pont » (figure 42)", 32.7, 'm NGF', 0.005, 'elevation_on_plan',
     "(32.70)", 0.6, NGF_87 + " Placée sous le mot « Billets ». Quai C 4,45 m plus bas (cohérent avec 4,60 et 4,80 m écrits).",
     SMN, object='salle des billets Petit Pont', date_object='1987', image=True)
fact(e, 38, P(38, 36), 'existing', 'floor_level', [],
     "cote du sol du quai Saint-Michel au Petit Pont (figure 42)", 35.73, 'm NGF', 0.005, 'elevation_on_plan',
     "(35.73)", 0.6, NGF_87, SMN, object='ground', date_object='1987')
fact(e, 39, P(39, 37), 'existing', 'floor_level', ['smn_couloir_harpe'],
     "cote portée au pied du cadre du couloir rue de la Harpe (figure 44, coupes)", 29.7, 'm NGF', 0.005, 'elevation_on_plan',
     "(29.70)", 0.5, NGF_87 + " Placée à l'angle bas du cadre (radier ou sol du couloir, non légendé). Sol de la rue : (34.20).",
     SMN, object='couloir rue de la Harpe', date_object='1987', image=True)
fact(e, 39, P(39, 37), 'existing', 'floor_level', [],
     "cote du sol de la rue de la Harpe (figure 44)", 34.2, 'm NGF', 0.005, 'elevation_on_plan',
     "Sol (34.20)", 0.6, NGF_87 + " Lue sur l'image.", SMN, object='ground', date_object='1987', image=True)
fact(e, 26, P(26, 24), 'existing', 'depth', [],
     "puits de reconnaissance « Petit Pont » (futur puits de décompression) : profondeur", 32, 'm', 0.5, 'text',
     "Un premier puits, de 32 mètres de profondeur", 0.7, None, SMN, object='puits Petit Pont', date_object='1983')
fact(e, 30, P(30, 28), 'existing', 'depth', ['smn_gaines_b_echanges'],
     "couverture de la gaine sous la Seine (sous le lit), en partie haute", 2.5, 'm', 0.005, 'text',
     "la couverture, de 2,50 m seulement en partie haute", 0.75, "Gaine creusée sous congélation à l'azote liquide.", SMN,
     object='gaine sous-fluviale', date_object='1985')
fact(e, 30, P(30, 28), 'existing', 'floor_level', ['smn_gaines_b_echanges'],
     "fond du puits en Seine creusé pour la gaine sous-fluviale", 9.0, 'm NGF', 0.5, 'text',
     "creusement du puits jusqu'à la cote 9,00 environ", 0.55,
     "La phrase précédente écrit « 18,50 NGF » (base du batardeau) ; « environ ». Proche de (8.90) de la figure 12.", SMN,
     object='puits en Seine', date_object='1985')
fact(e, 43, P(43, 41), 'existing', 'link', ['smn_couloir_harpe'],
     "trottoir roulant du couloir rue de la Harpe en cours d'installation à partir de mars 1987", None, None, None, 'text',
     "le trottoir roulant en cours d'installation à partir de mars 1987", 0.8, None, SMN, means='moving_walkway',
     object='couloir rue de la Harpe', date_object='1987')

# ======================================================================= Études-Projets, 1st quarter 1988 (inauguration)
e = 'ep88'
P = lambda p, r: 'PDF p. %d (revue p. %d)' % (p, r)
fact(e, 8, P(8, 6), 'existing', 'dimension', ['smn_quais_rer_b'],
     "gare B : deux demi-quais centraux, largeur", 3.2, 'm', 0.005, 'text', "deux demi-quais centraux de 3,20 m", 0.9,
     "Suite : « de large et 225 m de long reliés entre eux par neuf passages voûtés transversaux de 3,50 m de large ».", SMN,
     object='quais RER B', date_object='1988')
fact(e, 8, P(8, 6), 'existing', 'dimension', ['smn_quais_rer_b'],
     "gare B : longueur des demi-quais", 225, 'm', 0.5, 'text', "et 225 m de long reliés entre eux", 0.9,
     "Même longueur que la zone de tunnels élargis à 8 m (1977, b197709 p. 24 ; 1987 p. 19).", SMN, object='quais RER B', date_object='1988')
fact(e, 8, P(8, 6), 'existing', 'link', ['smn_passages_transversaux_rer_b'],
     "gare B : neuf passages voûtés transversaux de 3,50 m", 9, 'count', 0.5, 'text',
     "par neuf passages voûtés transversaux de 3,50 m de large", 0.9, "Le projet de 1982 en prévoyait cinq.", SMN,
     object='passages transversaux RER B', date_object='1988')
fact(e, 8, P(8, 6), 'existing', 'depth', ['smn_quais_rer_b'],
     "profondeur de la gare B", 26, 'm', 0.5, 'text', "Sa profondeur est de 26 m.", 0.85,
     "Référence (sol ? quai ? rail ?) non écrite. Cotes de la figure 12 de 1987 : sol 35,15, bas des gaines 8,90 (écart 26,25 m).", SMN,
     object='gare RER B', date_object='1988')
fact(e, 9, P(9, 7), 'existing', 'depth', ['smn_salle_echanges_b_c'],
     "profondeur de la salle d'échanges RATP-SNCF", 13, 'm', 0.5, 'text', "située à 13 m de profondeur environ", 0.85,
     "« environ ». Cotes de 1987 : sol 35,15 et (21.50), écart 13,65 m.", SMN, object='salle des échanges B-C', date_object='1988')
fact(e, 9, P(9, 7), 'existing', 'dimension', ['smn_salle_echanges_b_c'],
     "surface de la salle d'échanges", 200, 'm2', 0.5, 'text', "Elle occupe une surface de plus de 200 m2.", 0.8,
     "Borne basse (« plus de »). 22 × 10 m en 1987 = 220 m².", SMN, object='salle des échanges B-C', date_object='1988')
fact(e, 9, P(9, 7), 'existing', 'link', ['smn_gaines_b_echanges'],
     "deux gaines à escaliers mécaniques entre les quais B et la salle d'échanges : élévation", 12.5, 'm', 0.005, 'text',
     "Deux gaines équipées d'escaliers mécaniques de 12,50 m d'élévation", 0.9, "Nombre d'escaliers mécaniques par gaine non écrit ici.", SMN,
     means='escalator', de='quais RER B', to='salle des échanges', object='gaines salle des échanges - quais B', date_object='1988')
fact(e, 9, P(9, 7), 'existing', 'link', ['smn_gaines_c_orsay', 'smn_gaines_c_austerlitz'],
     "pour chaque quai C, deux gaines dont une mécanisée, dénivelée", 6.7, 'm', 0.005, 'text',
     "une mécanisée de 6,70 m de dénivelée", 0.85,
     "Phrase : « pour chaque quai par deux gaines, dont une mécanisée de 6,70 m de dénivelée ». En 1987 la gaine ouest côté Austerlitz est donnée à 6,60 m.",
     SMN, means='escalator', de='salle des échanges', to='quais RER C', object='gaines salle des échanges - quais C', date_object='1988')
fact(e, 9, P(9, 7), 'existing', 'dimension', ['smn_couloir_harpe'],
     "couloir sous la rue de la Harpe (accès sud, commun aux lignes B et 10) : longueur", 100, 'm', 5, 'text',
     "rue de la Harpe d'une longueur de 100 m environ", 0.85,
     "« environ » : résolution 5 m. Longueur du trottoir roulant non écrite.", SMN, means='corridor',
     de='gaines de l\'accès sud', to='salle des billets Cluny', object='couloir rue de la Harpe', date_object='1988')
fact(e, 9, P(9, 7), 'existing', 'dimension', ['smn_couloir_harpe'],
     "couloir sous la rue de la Harpe : largeur, équipé d'un trottoir roulant", 6.1, 'm', 0.005, 'text',
     "et de 6,10 m de largeur, équipé d'un trottoir roulant", 0.9, None, SMN, means='moving_walkway',
     object='couloir rue de la Harpe', date_object='1988')
fact(e, 9, P(9, 7), 'existing', 'dimension', ['smn_acces_sud_harpe'],
     "accès sud : escaliers fixes et mécaniques, première dénivelée", 9.1, 'm', 0.005, 'text',
     "respectivement 9,10 m et 11,40 m de dénivelées", 0.85, "1987 : 9 m et 11,30 m.", SMN, means='escalator',
     object='gaines accès sud', date_object='1988')
fact(e, 9, P(9, 7), 'existing', 'dimension', ['smn_acces_sud_harpe'],
     "accès sud : escaliers fixes et mécaniques, seconde dénivelée", 11.4, 'm', 0.005, 'text',
     "respectivement 9,10 m et 11,40 m de dénivelées", 0.85, "1987 : 11,30 m.", SMN, means='escalator',
     object='gaines accès sud', date_object='1988')
fact(e, 9, P(9, 7), 'projected', 'access', ['smn_acces_nord_parvis'],
     "accès nord : débouché place du parvis Notre-Dame par un escalier fixe et un escalier mécanique", None, None, None, 'text',
     "par un escalier fixe et un escalier mécanique", 0.8,
     "Aménagé en issue de secours en février 1988 ; « son ouverture définitive est prévue pour septembre 1988 » (p. 10).", SMN,
     means='escalator', de='accès nord', to='parvis Notre-Dame', object='accès nord', date_object='1988')
fact(e, 10, P(10, 8), 'existing', 'link', ['smn_ascenseur_quai_saint_michel'],
     "ascenseur réservé aux handicapés : voie publique (quai Saint-Michel) - quai central de la gare B, réservation d'un arrêt au quai C Orsay",
     None, None, None, 'text', "Un ascenseur réservé aux handicapés relie la voie publique", 0.9, None, SMN, means='elevator',
     de='quai Saint-Michel (voirie)', to='quai central RER B', object='elevator', date_object='1988')
fact(e, 8, P(8, 6), 'existing', 'space', ['smn_quais_rer_b'],
     "ouverture au public de la gare B et réouverture de la station Cluny", None, None, None, 'text',
     "ont eu lieu le 17 février 1988", 0.9, "Inauguration le 15 février 1988 (p. 7).", SMN, object='mise en service', date_object='1988')
fact(e, 11, P(11, 9), 'existing', 'dimension', [],
     "station Cluny - La Sorbonne : longueur de la voûte revêtue de la mosaïque", 75, 'm', 0.5, 'text',
     "(75 m de long, 18 m de large)", 0.75, "Dimensions de la mosaïque de la voûte ; 18 m = développé de la voûte, pas une largeur en plan.",
     CLU, object='voûte de la station Cluny', date_object='1988')

# ======================================================================= Bulletin RATP oct. 1982 (projet)
e = 'b198210'
fact(e, 24, 'PDF p. 24 (revue p. 22)', 'projected', 'link', ['smn_passages_transversaux_rer_b'],
     "achèvement de la gare à quai central par cinq passages transversaux (projet 1982)", 5, 'count', 0.5, 'text',
     "en créant cinq passages transversaux", 0.8, "Désaccord avec les neuf passages réalisés (1987, 1988).", SMN,
     object='passages transversaux RER B', date_object='1982')
fact(e, 24, 'PDF p. 24 (revue p. 22)', 'projected', 'link', ['smn_acces_nord_parvis'],
     "accès nord projeté : salle des billets reliée aux quais par escaliers fixes et quatre escaliers mécaniques deux à deux en série",
     4, 'count', 0.5, 'text', "quatre escaliers mécaniques disposés deux à deux en série", 0.75,
     "Projet de 1982, non réalisé tel quel : en 1987-1988 l'accès nord est une issue de secours à escaliers fixes.", SMN,
     means='escalator', de='quais RER B', to='salle des billets nord', object='accès nord (projet)', date_object='1982')
fact(e, 24, 'PDF p. 24 (revue p. 22)', 'projected', 'access', ['smn_acces_nord_parvis'],
     "accès nord projeté : deux débouchés sur la place du parvis Notre-Dame, dont un mécanisé", 2, 'count', 0.5, 'text',
     "deux débouchés dont un mécanisé", 0.75, None, SMN, object='accès nord (projet)', date_object='1982')
fact(e, 26, 'PDF p. 26 (revue p. 24)', 'projected', 'link', ['smn_gaines_b_echanges'],
     "salle des échanges reliée aux quais B par deux gaines équipées chacune de deux escaliers mécaniques et d'un escalier fixe",
     2, 'count', 0.5, 'text', "deux gaines équipées chacune de deux escaliers mécaniques", 0.75,
     "Valeur = escaliers mécaniques par gaine (projet). 1987 : un escalier mécanique montant par gaine, le second réservé.", SMN,
     means='escalator', de='quais RER B', to='salle des échanges', object='gaines B (projet)', date_object='1982')
fact(e, 26, 'PDF p. 26 (revue p. 24)', 'projected', 'link', ['smn_gaines_c_orsay', 'smn_gaines_c_austerlitz'],
     "salle des échanges reliée à chacun des quais C par un escalier fixe et un escalier mécanisé", None, None, None, 'text',
     "par un escalier fixe et un escalier mécanisé", 0.75, None, SMN, means='escalator',
     de='salle des échanges', to='quais RER C', object='liaisons C (projet)', date_object='1982')
fact(e, 26, 'PDF p. 26 (revue p. 24)', 'projected', 'access', ['smn_acces_sud_harpe'],
     "accès sud retenu (additif du 20 janvier 1981) : sous la rue de la Harpe, débouché à l'angle des boulevards Saint-Germain et Saint-Michel",
     None, None, None, 'text', "établir l'accès Sud sous la rue de la Harpe", 0.8,
     "Dix variantes comparées ; le premier tracé en « L » aboutissait à l'angle du boulevard Saint-Michel et de la rue Saint-Séverin (p. 24).",
     SMN, object='accès sud (projet)', date_object='1981')

# ======================================================================= RATP bulletin June-August 1976 (M4 Saint-Michel)
e = 'b197606'
fact(e, 36, 'PDF p. 36 (revue p. 32)', 'existing', 'depth', ['smn_quais_m4'],
     "quais de la station Saint-Michel (M4) sous le niveau du sol", 15, 'm', 0.5, 'text',
     "quais situés à près de 15 m sous le niveau du sol", 0.8, "« près de ». Projet 1905 : 15,50 m sous la chaussée (gc05).",
     SM, object='quais M4', date_object='1976')
fact(e, 36, 'PDF p. 36 (revue p. 32)', 'existing', 'link', ['smn_caisson_sud_m4'],
     "ascenseurs installés dès 1910 dans les accès côté place Saint-André-des-Arts", None, None, None, 'text',
     "des ascenseurs ont été installés dès l'origine, en 1910,", 0.8,
     "Désaccord de date : 1911 selon b197504 p. 35 et b197709 p. 47.", SM, means='elevator', object='caisson sud M4', date_object='1910')
fact(e, 36, 'PDF p. 36 (revue p. 32)', 'existing', 'dimension', ['smn_caisson_nord_m4'],
     "côté place Saint-Michel : escaliers fixes dans le caisson, dénivellation entre quais et salle des billets", 12, 'm', 0.5, 'text',
     "avec une dénivellation de 12 m entre quais et salle des billets", 0.85, "État avant les travaux de 1976-1979.", SM,
     means='stair', de='quais M4', to='salle des billets', object='caisson nord M4', date_object='1976')
fact(e, 36, 'PDF p. 36 (revue p. 32)', 'existing', 'space', ['smn_caisson_nord_m4', 'smn_caisson_sud_m4'],
     "caisson horizontal des quais complété à ses deux extrémités par deux caissons verticaux de section ovoïde montant aux chaussées",
     None, None, None, 'text', "deux caissons cylindriques verticaux, de section ovoïde", 0.85,
     "Accès « les uns débouchant place Saint-André-des-Arts, les autres place Saint-Michel ».", SM, object='caissons M4', date_object='1976')
fact(e, 37, 'PDF p. 37 (revue p. 33)', 'existing', 'dimension', ['smn_couloir_m4_rer_c'],
     "couloir salle des billets M4 - installations SNCF (gare du quai Saint-Michel) : largeur avant travaux", 2, 'm', 0.5, 'text',
     "par un couloir large seulement de 2 m aux installations", 0.8, None, SM, means='corridor',
     de='salle des billets M4', to='gare SNCF Pont-Saint-Michel', object='couloir M4 - RER C', date_object='1976')
fact(e, 37, 'PDF p. 37 (revue p. 33)', 'existing', 'dimension', ['smn_passerelle_rer_c'],
     "gare SNCF : unique passerelle au-dessus des voies, largeur avant travaux", 2, 'm', 0.5, 'text',
     "qu'une unique passerelle de 2 m de large", 0.8, "Projet SNCF : doublement de la passerelle (même page).", SMN,
     object='passerelle RER C', date_object='1976')
fact(e, 37, 'PDF p. 37 (revue p. 33)', 'projected', 'dimension', ['smn_couloir_m4_rer_c'],
     "élargissement projeté du couloir de correspondance SNCF-RATP", 4, 'm', 0.5, 'text',
     "l'élargissement à 4 m du couloir actuel de correspondance", 0.75, None, SM, means='corridor', object='couloir M4 - RER C',
     date_object='1976')
fact(e, 37, 'PDF p. 37 (revue p. 33)', 'projected', 'link', ['smn_escalier_orsay_m4'],
     "nouvel escalier direct du quai C direction Orsay à la salle des billets M4, qui devient salle d'échanges ; quai élargi", 28, 'm', 0.5,
     'text', "ce quai sera élargi sur une longueur de 28 m", 0.75,
     "Valeur = longueur d'élargissement du quai Orsay (tréfonds des immeubles à l'angle du quai et de la place Saint-Michel).", SM,
     means='stair', de='quai RER C direction Orsay', to='salle d\'échanges M4', object='liaison M4 - RER C', date_object='1976')
fact(e, 37, 'PDF p. 37 (revue p. 33)', 'projected', 'floor_level', ['smn_palier_m4'],
     "palier général (salle de vente et de contrôle) constitué dans le caisson nord, au-dessus des voies M4", 5.4, 'm', 0.005, 'text',
     "à 5,40 m au-dessus des voies", 0.8, "Écart au-dessus des voies (rail), écrit.", SM, object='palier de contrôle M4', date_object='1976')
fact(e, 37, 'PDF p. 37 (revue p. 33)', 'projected', 'dimension', ['smn_palier_m4'],
     "escaliers mécaniques montants palier - salle des échanges : premier élément, élévation", 4.33, 'm', 0.005, 'text',
     "2 escaliers successifs de 4,33 et 3,35 m d'élévation", 0.8,
     "Quais -> palier (5,40 m) puis palier -> salle des échanges en deux escaliers successifs. 5,40 + 4,33 + 3,35 = 13,08 m au-dessus des voies, pour « 12 m entre quais et salle d'échanges » (quai plus haut que le rail).",
     SM, means='escalator', de='palier de contrôle', to='salle d\'échanges M4', object='escaliers mécaniques M4', date_object='1976')
fact(e, 37, 'PDF p. 37 (revue p. 33)', 'projected', 'dimension', ['smn_palier_m4'],
     "escaliers mécaniques montants palier - salle des échanges : second élément, élévation", 3.35, 'm', 0.005, 'text',
     "2 escaliers successifs de 4,33 et 3,35 m d'élévation", 0.8, None, SM, means='escalator',
     de='palier de contrôle', to='salle d\'échanges M4', object='escaliers mécaniques M4', date_object='1976')

# ======================================================================= Bulletin RATP 1975 et 1977, 1974
e = 'b197504'
fact(e, 25, 'PDF p. 25 (revue p. 23)', 'existing', 'dimension', ['smn_caisson_central_m4'],
     "caisson central de la station (Cité comme Saint-Michel) : longueur", 66, 'm', 0.5, 'text',
     "un caisson central de 66 m de long, large de 16,50 m", 0.8,
     "Désaccord : 68 m dans le Génie civil de 1905 (projet). Caisson « correspondant au volume entourant la presque totalité des deux quais ».",
     SM, object='caisson central M4', date_object='1909')
fact(e, 25, 'PDF p. 25 (revue p. 23)', 'existing', 'dimension', ['smn_caisson_central_m4'],
     "caisson central de la station : largeur", 16.5, 'm', 0.005, 'text',
     "un caisson central de 66 m de long, large de 16,50 m", 0.85, "Même largeur hors tout sur la figure 7 du Génie civil 1905 (16.500).",
     SM, object='caisson central M4', date_object='1909')
fact(e, 25, 'PDF p. 25 (revue p. 23)', 'existing', 'dimension', [],
     "souterrain M4 entre le petit bras et la station Saint-Michel creusé après congélation du sol", 64, 'm', 0.5, 'text',
     "sur une largeur de 64 m dans un terrain aquifère", 0.7, "Désaccord : 62,27 m prévus en 1905 (gc05).", SM,
     object='souterrain congelé M4', date_object='1909')
fact(e, 35, 'PDF p. 35 (revue p. 38)', 'existing', 'link', ['smn_caisson_sud_m4'],
     "premiers ascenseurs du métro établis en 1911, dont Saint-Michel", None, None, None, 'text',
     "en 1911, dans les stations Saint-Michel, Cité", 0.75, "Désaccord de date avec b197606 (1910).", SM, means='elevator',
     object='ascenseurs M4', date_object='1911')
e = 'b197709'
fact(e, 24, 'PDF p. 24 (revue p. 22)', 'existing', 'dimension', ['smn_quais_rer_b'],
     "tunnels à voie unique de la ligne B élargis à 8 m sur 225 m entre la rue Saint-Séverin et la Préfecture de police, en palier",
     225, 'm', 0.5, 'text', "sur une longueur de 225 m, la largeur passe à 8 m", 0.85,
     "Réservation de la future gare ; « le profil en long devient horizontal » (même phrase). hl_043 donne déjà la largeur de 8 m (légende p. 22).",
     SMN, object='tunnels de réservation RER B', date_object='1977')
e = 'b197401'
fact(e, 24, 'PDF p. 24 (revue p. 22)', 'projected', 'depth', ['smn_quais_rer_b'],
     "extrados des tunnels de la ligne B sous le lit du petit bras de la Seine", 10, 'm', 0.5, 'text',
     "l'extrados du tunnel étant à 10 m sous le lit du fleuve", 0.7, "Projet 1973-1974.", SMN, object='tunnels RER B sous le petit bras',
     date_object='1974')

# ======================================================================= Génie civil, 2 Dec. 1905, A. Dumas, p. 68-69 (design)
e = 'gc05'
G = 't. XLVIII, n° 5 (2 déc. 1905), p. 69 (feuillet n90)'
fact(e, None, G, 'projected', 'dimension', ['smn_caisson_central_m4'],
     "station Saint-Michel (comme Cité) : trois caissons formant un ensemble, longueur", 118, 'm', 0.5, 'text',
     "trois caissons formant un ensemble de 118 mètres de longueur", 0.85,
     "Ensemble = caisson central + deux puits d'accès + intervalles de 1,50 m. Wikipédia FR donne « quais de 118 mètres » (désaccord d'objet).",
     SM, object='caissons M4', date_object='1905', image=True)
fact(e, None, G, 'projected', 'dimension', ['smn_caisson_central_m4'],
     "caisson central contenant la station proprement dite : longueur", 68, 'm', 0.5, 'text',
     "un caisson de 68 mètres de longueur contenant la station proprement dite", 0.8,
     "Lu sur l'image (la couche OCR lit « 08 »). Désaccord : 66 m (b197504).", SM, object='caisson central M4', date_object='1905', image=True)
fact(e, None, G, 'projected', 'dimension', ['smn_caisson_nord_m4', 'smn_caisson_sud_m4'],
     "puits elliptiques d'accès (escaliers et ascenseurs) aux deux extrémités : petit axe, dans le sens du tracé", 18.5, 'm', 0.005, 'text',
     "Le petit axe de ces puits aura 18 m 50", 0.8, "Imprimé « 18m50 » (m en exposant). Grand axe 26 m, perpendiculaire au tracé (même phrase).",
     SM, object='puits d\'accès M4', date_object='1905', image=True)
fact(e, None, G, 'projected', 'dimension', ['smn_caisson_nord_m4', 'smn_caisson_sud_m4'],
     "puits elliptiques d'accès : grand axe, perpendiculaire au tracé", 26, 'm', 0.5, 'text',
     "tandis que le grand axe aura 26 mètres", 0.8, None, SM, object='puits d\'accès M4', date_object='1905', image=True)
fact(e, None, G, 'projected', 'depth', ['smn_quais_m4'],
     "quais de la station Saint-Michel sous la chaussée (projet)", 15.5, 'm', 0.005, 'text',
     "ceux de la station Saint-Michel à 15 m 50", 0.8, "Imprimé « 15m50 ». Quais de la Cité à « environ 19 mètres » (même phrase).",
     SM, object='quais M4', date_object='1905', image=True)
fact(e, None, G, 'projected', 'dimension', [],
     "souterrain M4 sous le chemin de fer d'Orléans, creusé après congélation : longueur prévue", 62.27, 'm', 0.005, 'text',
     "il doit être appliqué est de 62 m 27", 0.7, "Imprimé « 62m27 ». Désaccord : 64 m (b197504).", SM,
     object='souterrain congelé M4', date_object='1905', image=True)
e = 'gc05b'
G8 = 't. XLVIII, n° 5 (2 déc. 1905), p. 68 (feuillet n89)'
fact(e, None, G8, 'projected', 'dimension', ['smn_caisson_central_m4'],
     "voûte des stations en caisson : plein cintre, rayon", 6.25, 'm', 0.005, 'text',
     "un arc en plein cintre de 6 m 25 de rayon", 0.8,
     "Imprimé « 6m25 ». Naissances à 0,40 m au-dessus des quais (même phrase). Wikipédia FR : voûte haute de 12,5 m.", SM,
     object='voûte de la station M4', date_object='1905', image=True)
fact(e, None, G8, 'projected', 'dimension', ['smn_quais_m4'],
     "quais des stations en caisson (Cité, Saint-Michel) : largeur, au lieu de 4,10 m", 3.5, 'm', 0.005, 'text',
     "que 3 m 50 de longueur au lieu de 4 m 10", 0.7,
     "Le texte écrit « longueur » ; il s'agit manifestement de la largeur des quais (comparée aux 4,10 m des autres stations).", SM,
     object='quais M4', date_object='1905', image=True)
fact(e, None, G8, 'projected', 'dimension', ['smn_caisson_central_m4'],
     "coupe du tunnel dans une station fondée sur caisson (figure 7) : ouverture intérieure", 12.5, 'm', 0.005, 'elevation_on_plan',
     "Ouverture 12,500", 0.75, "Cote inscrite ; largeur hors tout 16,500 sur la même figure.", SM, object='voûte de la station M4',
     date_object='1905', image=True)

# ======================================================================= Wikipedia FR
e = 'wpsm'
fact(e, None, None, 'existing', 'dimension', ['smn_caisson_central_m4'],
     "station Saint-Michel (M4) : hauteur de la voûte elliptique", 12.5, 'm', 0.05, 'text',
     "voûte elliptique particulièrement haute : 12,5 mètres", 0.6, "Source citée par l'article non identifiée (réf. 4).", SM,
     object='voûte de la station M4', date_object='2025')
fact(e, None, None, 'existing', 'dimension', ['smn_quais_m4'],
     "station Saint-Michel (M4) : longueur des quais selon Wikipédia", 118, 'm', 0.5, 'text',
     "Les quais font 118 mètres de long", 0.4,
     "Désaccord d'objet : 118 m est la longueur de l'ensemble des trois caissons en 1905 (gc05), le caisson des quais faisant 66 ou 68 m.",
     SM, object='quais M4', date_object='2025')
e = 'wpg'
fact(e, None, None, 'existing', 'space', ['smn_quais_rer_c'],
     "gare C : rénovation 2022-2023, réouverture de 28 ouvertures dans le mur de quai", 28, 'count', 0.5, 'text',
     "rouvrir 28 des ouvertures comblées après 1910", 0.6,
     "Désaccord : 27 baies (communiqué 2022, apport_gares_poles_smn_004) ; 26 baies en 1900 (rer_c_c_024).", SMN,
     object='baies du mur de quai RER C', date_object='2023')
e = 'wpo'
fact(e, None, None, 'existing', 'dimension', [],
     "station Odéon : quais de la ligne 4 rallongés", 90, 'm', 0.5, 'text',
     "Ceux de la ligne 4 ont été rallongés à 90 mètres", 0.6, None, ODE, object='quais M4 Odéon', date_object='2025')
fact(e, None, None, 'existing', 'dimension', [],
     "station Odéon : quais de la ligne 10", 75, 'm', 0.5, 'text',
     "d'une longueur plus conventionnelle de 75 mètres", 0.6, None, ODE, object='quais M10 Odéon', date_object='2025')

# ======================================================================= verification and writing
# Quotes verified by eye on the page image (figure elevations missing or misread from the text layer, 1905 OCR):
IMAGE_VIEWS = {f['quote'] for f in F if f['verification_quote'] == 'image_page'}
ok = True
for i, f in enumerate(F, 1):
    f['id'] = 'smn_eq_%03d' % i
    if len(f['quote'].split()) > 12:
        print('TROP LONG', f['id'], len(f['quote'].split()), f['quote']); ok = False
    if f['verification_quote'] == 'image_page':
        f['verified_quote'] = True   # checked on the page image (see report)
        continue
    page = f['page_pdf'] if f['file'].endswith('.pdf') else None
    c = norm(f['quote'])
    f['verified_quote'] = any(c in t for t in texts(f['file'], page))
    if not f['verified_quote']:
        print('NON TROUVEE', f['id'], f['page'], c); ok = False
with open('data/interim/documentalist/saint_michel_notre_dame_equipements_faits.jsonl', 'w') as out:
    for f in F:
        out.write(json.dumps(f, ensure_ascii=False) + '\n')
print(len(F), 'faits ; toutes citations vérifiées' if ok else 'ERREURS')
