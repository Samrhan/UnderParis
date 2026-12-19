# Builds data/interim/documentalist/gare_d_austerlitz_equipements_faits.jsonl and checks each quote against the
# document text (PDF text layer, archive.org OCR text, cached HTML pages and GeoJSON dataset).
# The figure elevations missing from the text layer and the passages with faulty OCR are checked on the image of the
# page (verification_citation: image_page): the IMAGE list below says which ones.
# Run from the repository root with .venv/bin/python -I -W ignore <this script>
import json, re, html
import fitz

R = 'data/raw/'
B6903 = R + 'histolab_ratp_per001_196903/FRAHRATP_PER001_196903.pdf'
B7701 = R + 'histolab_ratp_per001_197701/FRAHRATP_PER001_197701.pdf'
BIET = R + 'archiveorg_lechemindefermt00biengoog/lechemindefermt00biengoog_djvu.txt'
SNCF = R + 'apport_utilisateur/ressources.data.sncf.com__etat-fonctionnement-elevatique-gare.geojson'
ANNX = R + 'pref_ep_austerlitz_2020_annexes/Annexes.pdf'
ARRT = R + 'drieat_ap_2020_austerlitz_a7a8/arrete.pdf'
BATI = R + 'batiweb_austerlitz_etape_clef_2023/page.html'
WPEN = R + "wikipedia/en/Gare d'Austerlitz (Paris Metro).html"

SRC = {
    'b6903': ('histolab_ratp_per001_196903', json.load(open(B6903 + '.meta.json'))['url'], B6903, 'non'),
    'b7701': ('histolab_ratp_per001_197701', json.load(open(B7701 + '.meta.json'))['url'], B7701, 'non'),
    'biet': ('archiveorg_lechemindefermt00biengoog', 'https://archive.org/details/lechemindefermt00biengoog',
             R + 'archiveorg_lechemindefermt00biengoog/lechemindefermt00biengoog.pdf', 'oui (domaine public, 1906)'),
    'sncf': ('apport_sncf_etat-fonctionnement-elevatique-gare',
             'https://ressources.data.sncf.com/api/explore/v2.1/catalog/datasets/etat-fonctionnement-elevatique-gare/exports/geojson',
             SNCF, 'yes'),
    'annx': ('pref_ep_austerlitz_2020_annexes',
             'https://www.prefectures-regions.gouv.fr/ile-de-france/irecontenu/telechargement/77835/503231/file/Annexes.pdf',
             ANNX, 'non'),
    'arrt': ('drieat_ap_2020_austerlitz_a7a8',
             'https://www.drieat.ile-de-france.developpement-durable.gouv.fr/IMG/pdf/ap_2020_12_24_007_gare_austerlitz_ilot_a7a8_ocr.pdf',
             ARRT, 'non'),
    'bati': ('batiweb_austerlitz_etape_clef_2023',
             'https://www.batiweb.com/actualites/architecture/la-gare-d-austerlitz-franchit-une-etape-clef-dans-son-projet-de-renovation-42533',
             BATI, 'non'),
    'wpen': ("wikipedia_en:Gare d'Austerlitz (Paris Metro)", "https://en.wikipedia.org/wiki/Gare_d'Austerlitz_(Paris_Metro)",
             WPEN, 'oui (CC BY-SA)'),
}

ACC = {'e´': 'é', 'E´': 'É', 'a`': 'à', 'e`': 'è', 'a^': 'â', 'e^': 'ê', 'i^': 'î', 'o^': 'ô', 'u^': 'û', 'I^': 'Î'}


def norm(s):
    for k, v in ACC.items():
        s = s.replace(k, v)
    s = s.replace(' ', ' ').replace(' ', ' ').replace('’', "'").replace('ﬁ', 'fi')
    s = re.sub(r'-\s*\n\s*', '', s)          # coupures de mots en fin de ligne
    return re.sub(r'\s+', ' ', s).strip()


_cache = {}


def text(key, page):
    k = (key, page)
    if k in _cache:
        return _cache[k]
    f = SRC[key][2]
    if key in ('b6903', 'b7701', 'annx', 'arrt'):
        t = fitz.open(f)[page - 1].get_text()
    elif key == 'biet':
        t = open(BIET, encoding='utf-8').read()
    elif key == 'sncf':
        d = json.load(open(SNCF))
        t = '\n'.join(x['properties']['caption'] + ' | ' + x['properties']['localisationdescriptive']
                      for x in d['features'] if x['properties']['gareid'] == '002271ab-2ed4-4eaa-aed1-d1db7a81f230')
    else:
        t = open(f, encoding='utf-8').read()
        t = re.sub(r'(?s)<(script|style|noscript)[^>]*>.*?</\1>', ' ', t)
        t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    _cache[k] = norm(t)
    return _cache[k]


F = []


def fact(key, page, state, typ, quantity, value, unit, res, evidence, quote, confidence, note, station,
         object, year, ent=(), de=None, to=None, means=None, sigma=None, image=False, page_txt=None):
    sid, url, file, rep = SRC[key]
    if sigma is None and value is not None:
        sigma = res
        if state in ('projected', 'unknown'):
            sigma = round(res + 0.10 * abs(value), 3)
    F.append(dict(id=None, source_id=sid, source_url=url, file=file, page=page_txt or page, state=state, type=typ,
                  entities=[], proposed_entities=list(ent), quantity=quantity, value=value, unit=unit,
                  resolution=res if value is not None else None, sigma=sigma if value is not None else None,
                  evidence=evidence, quote=quote, verified_quote=None,
                  verification_quote='image_page' if image else 'text',
                  means=means, de=de, to=to, confidence=confidence, note=note, station_id=station,
                  measured_object=object, year=year, republishable=rep, _key=key, _page=page))


G5, RC = 'gare_d_austerlitz', 'paris_austerlitz_rer'
P69 = 'PDF p. 13 (revue p. 11)'
P77 = 'PDF p. 44 (revue p. 42)'
P77F = 'PDF p. 44 (revue p. 42), croquis'
PB83 = 'PDF p. 106 (livre p. 83)'
PB141 = 'PDF p. 168 (livre p. 141)'

# ---------- RATP bulletin, March-April-May 1969: interchange underground SNCF station - metro ----------
fact('b6903', 13, 'existing', 'floor_level', 'niveau des quais de la ligne 5 par rapport aux quais SNCF de surface : niveau + 2',
     2, 'niveau relatif', 0.5, 'text', 'Les quais du métro sont au niveau + 2', 0.85,
     "Station de la ligne 5 « à l'intérieur d'un véritable pont qui domine les halls ». Niveaux nommés par le bulletin : "
     "référence 0 = quais SNCF de surface. Aucun mètre écrit.", G5, 'quais M5', 1969,
     ent=['aus_quais_m5'], page_txt=P69)
fact('b6903', 13, 'existing', 'space', 'salle des billets de la ligne 5 au niveau + 1, dans les bâtiments bordant la cour de départ',
     1, 'niveau relatif', 0.5, 'text', 'aménagée dans les bâtiments de la gare qui bordent la cour', 0.8,
     "La couche texte lit « au niveau -I- 1 » : « + 1 » sur l'image. Salle « agrandie et modernisée » en 1969. "
     "Cour de départ = actuelle cour Seine ? (côté quai d'Austerlitz) : à confirmer.", G5, 'salle des billets M5', 1969,
     ent=['aus_salle_billets_m5_depart'], page_txt=P69)
fact('b6903', 13, 'existing', 'floor_level', 'quatre voies de la gare souterraine de banlieue au niveau - 1, sous les voies des grandes lignes',
     -1, 'niveau relatif', 0.5, 'text', 'dont les quatre voies sont situées au niveau — 1', 0.85,
     "Gare souterraine mise en service le 3 mars 1969 (aujourd'hui RER C). Les voies se prolongent vers le tunnel d'Orsay.",
     RC, 'voies RER C', 1969, ent=['aus_gare_souterraine_rer_c'], page_txt=P69)
fact('b6903', 13, 'existing', 'space', 'deux quais desservis par de vastes couloirs longitudinaux et une salle des billets au niveau - 2',
     -2, 'niveau relatif', 0.5, 'text', 'par une salle des billets établie au niveau — 2', 0.85,
     "La salle des billets SNCF (salle d'échanges du RER C) est SOUS les voies (niveau - 2 sous niveau - 1). "
     "Corroboré par une observation du public citée par la commission d'enquête en 2020 (aus_eq_042).",
     RC, "salle des billets SNCF (salle d'échanges RER C)", 1969,
     ent=['aus_salle_echanges_rer_c', 'aus_quais_rer_c_a', 'aus_quais_rer_c_b'], page_txt=P69)
fact('b6903', 13, 'existing', 'link', 'longueur du passage entre la salle des billets SNCF (niveau - 2) et la salle des billets de la ligne 5 (niveau + 1)',
     120, 'm', 0.5, 'text', 'un grand passage de 120 m de long a été établi', 0.85,
     "Longueur totale du passage, escaliers mécaniques compris. Longueur 1969 ; le cheminement a pu changer depuis "
     "(travaux 2022-2027).", RC, 'passage SNCF - ligne 5', 1969,
     ent=['aus_passage_rer_c_m5'], de="salle des billets SNCF (niveau - 2)", to="salle des billets de la ligne 5 (niveau + 1)",
     means='couloir et escaliers mécaniques', page_txt=P69)
fact('b6903', 13, 'existing', 'link', 'escaliers mécaniques du niveau - 2 au niveau - 1 (début du passage vers la ligne 5)',
     None, None, None, 'text', "d'abord des escaliers mécaniques (du niveau — 2 au niveau — 1)", 0.85,
     "Nombre non écrit (pluriel). Dénivelée non écrite : un niveau.", RC, 'escaliers mécaniques', 1969,
     ent=['aus_passage_rer_c_m5'], de='niveau - 2 (salle des billets SNCF)', to='niveau - 1 (couloir)',
     means='escalier mécanique', page_txt=P69)
fact('b6903', 13, 'existing', 'dimension', 'largeur du couloir du passage au niveau - 1',
     5, 'm', 0.5, 'text', 'puis un couloir de 5 m de large (niveau — 1)', 0.85,
     "Le niveau - 1 est celui des voies souterraines : le couloir les longe ou passe à côté (« couloirs longitudinaux »).",
     RC, 'couloir niveau - 1', 1969, ent=['aus_passage_rer_c_m5'], page_txt=P69)
fact('b6903', 13, 'existing', 'link', 'escaliers mécaniques du couloir (niveau - 1) à la salle du métro (niveau + 1)',
     2, 'escaliers mécaniques', 0.5, 'text', 'enfin deux escaliers mécaniques aboutissant à la salle du métro', 0.85,
     "Deux niveaux franchis (de - 1 à + 1) : le niveau 0 des quais SNCF est traversé. Dénivelée non écrite.",
     G5, 'escaliers mécaniques', 1969, ent=['aus_passage_rer_c_m5', 'aus_salle_billets_m5_depart'],
     de='couloir niveau - 1', to='salle du métro ligne 5 (niveau + 1)', means='escalier mécanique', page_txt=P69)
fact('b6903', 13, 'existing', 'space', 'station de la ligne 10 souterraine et parallèle aux voies SNCF ; ligne 5 perpendiculaire',
     None, None, None, 'text', 'celle de la ligne n° 10, souterraine et parallèle aux voies', 0.85,
     "Orientation relative des deux stations de métro par rapport au faisceau de la gare.", G5, 'stations M5 et M10', 1969,
     ent=['aus_quais_m10'], page_txt=P69)

# ---------- RATP bulletin, January-February-March 1977: interchange M10 - underground station ----------
fact('b7701', 44, 'existing', 'space', 'salle des billets de la ligne 10 située sous la cour « Arrivée » de la gare',
     None, None, None, 'text', 'par la salle des billets située sous la cour « Arrivée »', 0.85,
     "Cour « Arrivée » = actuelle cour Muséum (côté boulevard de l'Hôpital). Le croquis nomme la salle « Salle de "
     "Distribution » (Billets) au niveau coté (28.55)/(28.57).", G5, 'salle de distribution M10', 1977,
     ent=['aus_salle_distribution_m10'], page_txt=P77)
fact('b7701', 44, 'existing', 'link', 'raccourci du cheminement métro (ligne 10) - SNCF par une communication directe entre deux couloirs parallèles',
     40, 'm', 0.5, 'text', 'Ils ont réduit de 40 mètres environ la longueur', 0.8,
     "Gain de longueur, pas une longueur de couloir. « Environ » : sigma porté à 5 m. Mise en service le 22 décembre 1976. "
     "Le croquis appelle l'ouvrage « NOUVEAU COULOIR », près de la tête ouest des quais de la ligne 10.",
     G5, 'nouveau couloir M10 - SNCF', 1976, ent=['aus_couloir_m10_rer_c'], sigma=5,
     de='couloir venant des quais de la ligne 10', to='couloir vers la gare souterraine SNCF',
     means='corridor', page_txt=P77)
fact('b7701', 44, 'existing', 'floor_level', 'cote du quai 1 « Arrivée » de la ligne 10 (croquis)',
     21.70, 'm (cote 1977, repère non dit)', 0.005, 'elevation_on_plan', 'Quai 1"ARRIVÉE" (21.70)', 0.7,
     "Cote écrite entre parenthèses sur le croquis, sans repère nommé. Les cotes du même croquis au boulevard de l'Hôpital "
     "(34.47, 34.27) sont du même ordre que le sol NGF d'aujourd'hui (34 m NGF aux piézomètres de 2020, aus_eq_044), "
     "mais le repère n'est pas écrit : aucune conversion. Objet supposé : sol du quai.",
     G5, 'quai M10', 1977, ent=['aus_quais_m10'], sigma=0.05, page_txt=P77F)
fact('b7701', 44, 'existing', 'floor_level', 'cote au pied de l\'escalier sud-ouest descendant vers le quai 1 (croquis, local au sud de la salle de distribution)',
     21.75, 'm (cote 1977, repère non dit)', 0.005, 'elevation_on_plan', '(21.75)', 0.5,
     "Cote voisine de celle du quai 1 (21.70) : pied d'un escalier dont la tête porte (28.55). Objet lu sur le croquis "
     "(ordre des espaces), aucune mesure.", G5, 'escalier quai 1 - couloir', 1977, ent=['aus_quais_m10'], sigma=0.05,
     page_txt=P77F)
fact('b7701', 44, 'existing', 'floor_level', 'cote du niveau de la salle de distribution et des couloirs (têtes des escaliers des quais)',
     28.55, 'm (cote 1977, repère non dit)', 0.005, 'elevation_on_plan', '(28.55)', 0.65,
     "Écrite deux fois (couloir nord vers la gare SNCF, tête de l'escalier du local sud) ; (28.57) à la tête de l'escalier "
     "du quai 2 près de la salle (fait suivant). Niveau commun des couloirs et de la salle des billets de la ligne 10.",
     G5, 'salle de distribution et couloirs M10', 1977, ent=['aus_salle_distribution_m10'], sigma=0.05, page_txt=P77F)
fact('b7701', 44, 'existing', 'floor_level', 'cote en tête de l\'escalier du quai 2 « Porte d\'Auteuil », au bout ouest de la station (croquis)',
     28.57, 'm (cote 1977, repère non dit)', 0.005, 'elevation_on_plan', '(28.57)', 0.6,
     "Même niveau que (28.55) à 2 cm près.", G5, 'escalier quai 2 - couloir', 1977, ent=['aus_salle_distribution_m10'],
     sigma=0.05, page_txt=P77F)
fact('b7701', 44, 'existing', 'floor_level', 'cote du couloir qui monte vers la gare SNCF souterraine de banlieue (croquis, flèche « Vers la GARE SNCF »)',
     30.89, 'm (cote 1977, repère non dit)', 0.005, 'elevation_on_plan', '(30.89)', 0.55,
     "Point du couloir en rampe ou après un escalier, en direction de la gare souterraine. Ce n'est pas le niveau de la "
     "gare souterraine elle-même.", G5, 'couloir M10 - gare souterraine', 1977, ent=['aus_couloir_m10_rer_c'], sigma=0.1,
     page_txt=P77F)
fact('b7701', 44, 'existing', 'floor_level', 'cote en tête de l\'escalier vers la ligne 5 (croquis, « Vers LIGNE n° 5 »)',
     31.11, 'm (cote 1977, repère non dit)', 0.005, 'elevation_on_plan', '(31.11)', 0.55,
     "Absente de la couche texte : lue sur l'image de la page. Palier d'un escalier partant du couloir (28.55) vers la ligne 5.",
     G5, 'escalier vers ligne 5', 1977, ent=['aus_couloir_m10_m5'], sigma=0.1, image=True, page_txt=P77F)
fact('b7701', 44, 'existing', 'floor_level', 'cote en tête de l\'escalier d\'accès nord du boulevard de l\'Hôpital (côté Porte d\'Auteuil)',
     34.47, 'm (cote 1977, repère non dit)', 0.005, 'elevation_on_plan', '(34.47)', 0.65,
     "Absente de la couche texte : lue sur l'image. Débouché sur le trottoir du boulevard de l'Hôpital.",
     G5, 'accès boulevard de l\'Hôpital', 1977, ent=['aus_acces_bd_hopital'], sigma=0.05, image=True, page_txt=P77F)
fact('b7701', 44, 'existing', 'floor_level', 'cote en tête de l\'escalier d\'accès sud du boulevard de l\'Hôpital',
     34.27, 'm (cote 1977, repère non dit)', 0.005, 'elevation_on_plan', '(34.27)', 0.65,
     "Absente de la couche texte : lue sur l'image.", G5, 'accès boulevard de l\'Hôpital', 1977,
     ent=['aus_acces_bd_hopital'], sigma=0.05, image=True, page_txt=P77F)
# differences of two elevations written on the same figure (no datum conversion)
fact('b7701', 44, 'existing', 'link', 'écart de hauteur quai 1 de la ligne 10 (21.70) - salle de distribution et couloirs (28.55)',
     6.85, 'm', 0.01, 'elevation_on_plan', '(28.55)', 0.65,
     "Différence de deux cotes écrites sur le même croquis : 28.55 - 21.70. Valeur DÉDUITE, pas écrite. "
     "Escaliers fixes sur le croquis (aucun escalier mécanique dessiné en 1977).", G5, 'escaliers quais M10 - salle', 1977,
     ent=['aus_quais_m10', 'aus_salle_distribution_m10'], sigma=0.1, de='quai 1 ligne 10', to='salle de distribution',
     means='stair', page_txt=P77F)
fact('b7701', 44, 'existing', 'link', 'écart de hauteur salle de distribution (28.55) - têtes d\'escalier du boulevard de l\'Hôpital (34.47 et 34.27)',
     5.82, 'm', 0.01, 'elevation_on_plan', '(34.47)', 0.6,
     "Différences de cotes du même croquis : 34.47 - 28.55 = 5,92 m ; 34.27 - 28.55 = 5,72 m. Valeur médiane 5,82 m, "
     "sigma élargi à l'écart. DÉDUIT.", G5, 'escaliers d\'accès boulevard', 1977,
     ent=['aus_salle_distribution_m10', 'aus_acces_bd_hopital'], sigma=0.1, de='salle de distribution',
     to="boulevard de l'Hôpital", means='stair', image=True, page_txt=P77F)
fact('b7701', 44, 'existing', 'depth', 'profondeur du quai 1 de la ligne 10 sous les têtes des escaliers d\'accès du boulevard de l\'Hôpital',
     12.67, 'm', 0.01, 'elevation_on_plan', 'Quai 1"ARRIVÉE" (21.70)', 0.6,
     "34.47 - 21.70 = 12,77 m ; 34.27 - 21.70 = 12,57 m (cotes du même croquis). Médiane 12,67 m, sigma 0,1 m. "
     "DÉDUIT. Débouché des escaliers à une soixantaine de mètres à l'ouest de la station : la profondeur sous la rue "
     "au droit des quais peut différer.", G5, 'quai M10', 1977, ent=['aus_quais_m10', 'aus_acces_bd_hopital'],
     sigma=0.1, page_txt=P77F)
fact('b7701', 44, 'existing', 'link', 'montée du couloir (28.55) vers la gare SNCF (30.89) et vers la ligne 5 (31.11)',
     2.34, 'm', 0.01, 'elevation_on_plan', '(30.89)', 0.5,
     "30.89 - 28.55 = 2,34 m vers la gare souterraine ; 31.11 - 28.55 = 2,56 m vers la ligne 5. DÉDUIT. Le croquis ne "
     "donne pas la cote du terme de ces couloirs.", G5, 'couloirs M10 - SNCF et M10 - M5', 1977,
     ent=['aus_couloir_m10_rer_c', 'aus_couloir_m10_m5'], sigma=0.1, de='couloirs de la ligne 10',
     to='gare souterraine SNCF / ligne 5', page_txt=P77F)

# ---------- Biette, Le chemin de fer métropolitain municipal de Paris, 1906 (station « Gare d'Orléans ») ----------
fact('biet', 106, 'existing', 'access', 'accès de la station M5 à chaque extrémité, dans les bâtiments d\'arrivée (cour d\'arrivée) et de départ (cour du départ)',
     None, None, None, 'text', 'du côté Étoile, sur la cour d\'arrivée ; du côté Austerlitz', 0.85,
     "Deux accès de mêmes dispositions. Côté Étoile = vers Place d'Italie (cour d'arrivée, actuelle cour Muséum) ; "
     "côté Austerlitz = vers le quai et la Seine (cour du départ).", G5, 'accès M5', 1906,
     ent=['aus_salle_billets_m5_depart', 'aus_salle_billets_m5_arrivee'], page_txt=PB83, image=False)
fact('biet', 106, 'existing', 'dimension', 'largeur des deux escaliers du vestibule (de plain-pied avec le trottoir) à la salle des billets',
     2.75, 'm', 0.005, 'text', 'donne accès à deux escaliers de 2,75 m. de largeur', 0.85,
     "Deux volées à angle droit. Mêmes largeurs pour les escaliers de la salle aux quais.", G5, 'escaliers d\'accès M5', 1906,
     ent=['aus_salle_billets_m5_arrivee'], de='vestibule au niveau du trottoir', to='salle de distribution des billets',
     means='stair', page_txt=PB83, image=False)
fact('biet', 106, 'existing', 'dimension', 'longueur de la salle de distribution des billets (accès côté Étoile, décrit comme type des deux)',
     13.5, 'm', 0.005, 'text', 'qui mesure 13,50 m. de longueur sur 8,97 m. de largeur', 0.8,
     "L'OCR lit « 13,o0m. » : 13,50 sur l'image. Salle de 1906, agrandie et modernisée depuis (1969, 2024).",
     G5, 'salle des billets M5', 1906, ent=['aus_salle_billets_m5_arrivee'], page_txt=PB83, image=True)
fact('biet', 106, 'existing', 'dimension', 'largeur de la salle de distribution des billets',
     8.97, 'm', 0.005, 'text', 'qui mesure 13,50 m. de longueur sur 8,97 m. de largeur', 0.8,
     "Voir le fait précédent.", G5, 'salle des billets M5', 1906, ent=['aus_salle_billets_m5_arrivee'], page_txt=PB83, image=True)
fact('biet', 106, 'existing', 'dimension', 'hauteur de la salle de distribution des billets',
     2.5, 'm', 0.005, 'text', 'et 2,50 m. de hauteur', 0.8,
     "Hauteur sous plafond 1906.", G5, 'salle des billets M5', 1906, ent=['aus_salle_billets_m5_arrivee'], page_txt=PB83)
fact('biet', 106, 'existing', 'floor_level', 'salle des billets sur un plancher métallique à mi-hauteur entre le sol du vestibule et les quais',
     None, None, None, 'text', 'à peu près à mi-hauteur entre le sol du vestibule', 0.8,
     "Mezzanine : niveau intermédiaire entre la rue (trottoir) et les quais du viaduc. Cohérent avec le niveau + 1 du bulletin "
     "de 1969 (quais au niveau + 2).", G5, 'salle des billets M5', 1906,
     ent=['aus_salle_billets_m5_arrivee'], page_txt=PB83, image=False)
fact('biet', 106, 'existing', 'link', 'escaliers de la salle des billets à chacun des quais, deux volées chacun, superposés aux précédents',
     2, 'stairs', 0.5, 'text', 'composés chacun de deux volées, conduisent à chacun des quais', 0.8,
     "Un escalier par quai et par accès. Largeur 2,75 m.", G5, 'escaliers salle - quais M5', 1906,
     ent=['aus_salle_billets_m5_arrivee', 'aus_quais_m5'], de='salle de distribution', to='quais de la ligne 5',
     means='stair', page_txt=PB83, image=False)
fact('biet', 168, 'existing', 'floor_level', 'cote du dessous des poutres de la station M5 au-dessus des voies de l\'Orléans',
     40.30, 'm (cote 1906, repère non dit)', 0.005, 'elevation_on_plan', 'Le dessous des poutres est arrêté à la cote 40,30 m.', 0.7,
     "Cote écrite dans le texte (preuve « cote » faute de mieux). DÉSACCORD avec le Génie civil (campagne_m5_003 : 39,52). "
     "Les deux sont gardés ; repères non dits, aucune conversion.", G5, 'viaduc M5', 1906, ent=['aus_viaduc_m5'],
     sigma=0.78, page_txt=PB141, image=False)
fact('biet', 168, 'existing', 'dimension', 'hauteur libre minimale sous les poutres de la station au-dessus des voies de l\'Orléans',
     5.75, 'm', 0.005, 'text', 'laissant une hauteur libre minimum de 5,75 m.', 0.75,
     "DÉSACCORD avec le Génie civil (campagne_m5_004 : 5,45 m « au-dessus du rail le plus élevé »). Médiane 5,60 m, "
     "écart 0,30 m. Voies « dans des plans de niveau variable ».", G5, 'viaduc M5', 1906, ent=['aus_viaduc_m5'],
     sigma=0.3, page_txt=PB141, image=False)
fact('biet', 168, 'existing', 'dimension', 'portée entre axes des appuis 18-19 (traversée du hall central, travées droites de la station)',
     52.55, 'm', 0.0005, 'text', 'Traversée du hall central', 0.75,
     "Tableau : « 18-19 travées droites. 52,550 Traversée du hall central. » Le Génie civil écrit 50 m (campagne_m5_005, "
     "chiffre rond) : gardés tous les deux.", G5, 'viaduc M5', 1906, ent=['aus_viaduc_m5'], sigma=2.55,
     page_txt=PB141, image=False)

# ---------- SNCF, status of lifting equipment (open dataset, supplied by the user) ----------
SP = 'enregistrements de la gare Paris Austerlitz (gareid 002271ab-…)'
fact('sncf', None, 'existing', 'link', 'escalier mécanique entre l\'accès aux quais de la gare souterraine et le quai A (voies 2 et 4 du RER C)',
     1, 'escalier mécanique', 0.5, 'text', 'Esc mec - Accès quai A / Gare souterraine / EM n°1', 0.75,
     "Localisation : « Voies 2 et 4 RER C / Accès Quais Gare souterraine ». Niveaux non chiffrés. Relevé de 2026.",
     RC, 'escalier mécanique EM n°1', 2026, ent=['aus_quais_rer_c_a', 'aus_salle_echanges_rer_c'],
     de='accès aux quais (gare souterraine)', to='quai A, voies 2 et 4', means='escalier mécanique', page_txt=SP)
fact('sncf', None, 'existing', 'link', 'escaliers mécaniques entre l\'accès aux quais de la gare souterraine et le quai B (voies 1 et 3 du RER C)',
     2, 'escaliers mécaniques', 0.5, 'text', 'Esc mec - Accès quai B / Gare souterraine / EM n°7', 0.75,
     "EM n°7 et EM n°8, même localisation « Voies 1 et 3 RER C / Accès Quais Gare souterraine ».",
     RC, 'escaliers mécaniques EM n°7 et 8', 2026, ent=['aus_quais_rer_c_b', 'aus_salle_echanges_rer_c'],
     de='accès aux quais (gare souterraine)', to='quai B, voies 1 et 3', means='escalier mécanique', page_txt=SP)
fact('sncf', None, 'existing', 'link', 'escaliers mécaniques entre l\'accès RER et l\'accès grandes lignes',
     3, 'escaliers mécaniques', 0.5, 'text', 'Accès RER / Accès grandes lignes', 0.75,
     "EM n°2, n°3 et n°4. Relient le niveau de la gare souterraine (salle d'échanges ou couloirs) au niveau des grandes "
     "lignes (surface) : lecture supposée, les niveaux ne sont pas chiffrés. Pourrait être la trémie RER C - Grande Halle "
     "du schéma de principe (aus_eq_039) : non établi.", RC, 'escaliers mécaniques EM n°2, 3, 4', 2026,
     ent=['aus_salle_echanges_rer_c', 'aus_grande_halle'], de='accès RER', to='accès grandes lignes',
     means='escalier mécanique', page_txt=SP)
fact('sncf', None, 'existing', 'link', 'ascenseurs des quais A et B de la gare souterraine (IDF quai A 4522, IDF quai B 4523)',
     2, 'elevators', 0.5, 'text', 'Ascenseur - IDF QUAI B (4523)', 0.75,
     "Localisations « Voies 2 et 4 RER C / Acces Quais Gare souterraine » et « Voies 1 et 3 RER C / Acces Quais Gare "
     "souterraine ». Un ascenseur par quai.", RC, 'ascenseurs 4522 et 4523', 2026,
     ent=['aus_quais_rer_c_a', 'aus_quais_rer_c_b', 'aus_salle_echanges_rer_c'], de='accès aux quais (gare souterraine)',
     to='quais A et B', means='elevator', page_txt=SP)
fact('sncf', None, 'existing', 'link', 'ascenseur « Prince » entre les grandes lignes et la gare souterraine',
     1, 'elevator', 0.5, 'text', 'Grandes lignes / Gare souterraine', 0.75,
     "Libellé « Ascenseur - Ascenseur Prince ». Probablement l'ascenseur unique d'accès aux voies cité par le public en 2020 "
     "et que la Région propose de prolonger (rer_c_c_031) : non établi.", RC, 'ascenseur Prince', 2026,
     ent=['aus_grande_halle', 'aus_salle_echanges_rer_c'], de='grandes lignes (surface)', to='gare souterraine',
     means='elevator', page_txt=SP)

# ---------- Annexes to the report of the inquiry commission (2020) ----------
fact('annx', 86, 'projected', 'link', 'trémie de la salle d\'échanges souterraine du RER C vers la Grande Halle Voyageurs, par ascenseur ou escalier mécanique',
     None, None, None, 'text', 'souterraine du RER C, par ascenseur ou escalier mécanique, directement', 0.75,
     "Contribution d'Île-de-France Mobilités : principes du schéma de principe du pôle approuvé le 8 juillet 2020. "
     "Vérification après normalisation des accents détachés de la couche texte (« me´canique »).",
     RC, 'trémie RER C - Grande Halle', 2020, ent=['aus_tremie_rer_c_ghv', 'aus_salle_echanges_rer_c', 'aus_grande_halle'],
     de="salle d'échanges souterraine du RER C", to='Grande Halle Voyageurs', means='ascenseur ou escalier mécanique')
fact('annx', 86, 'projected', 'link', 'mécanisation des accès au viaduc de la ligne 5 (correspondances M5 - M10 et métro - RER C)',
     None, None, None, 'text', 'grâce à la mécanisation des accès au viaduc du métro', 0.75,
     "Même contribution. Réalisation annoncée par la RATP : quatre escaliers mécaniques de la Grande Halle au viaduc, "
     "fin 2027 (navp_014).", G5, 'accès au viaduc M5', 2020, ent=['aus_viaduc_m5', 'aus_grande_halle'],
     de='Grande Halle', to='quais de la ligne 5', means='escalier mécanique')
fact('annx', 86, 'projected', 'access', 'deux traversées piétonnes nord-sud perpendiculaires à la Grande Halle Voyageurs',
     2, 'traversées', 0.5, 'text', 'nord/sud perpendiculaires à la Grande Halle Voyageurs existante', 0.7,
     "Même contribution d'IDFM : « deux traversées » (la couche texte lit « pieétonnes »). Niveau non écrit.", RC, 'traversées de la Grande Halle', 2020,
     ent=['aus_grande_halle'], sigma=0.5)
fact('annx', 141, 'existing', 'space', 'salle d\'échanges de la gare souterraine située sous les voies et les quais du RER C (observation du public)',
     None, None, None, 'text', "la salle d'échanges de cette station soit située sous les voies", 0.45,
     "Observation d'un particulier citée par la commission (procès-verbal du 19 août 2020) : non experte, mais concorde "
     "avec le bulletin de 1969 (aus_eq_004). La commission demande ensuite pourquoi aucun escalier mécanique ni ascenseur "
     "n'est prévu à la ligne 5 (question 53) : le dossier de 2020 ne les montrait pas.", RC, "salle d'échanges RER C", 2020,
     ent=['aus_salle_echanges_rer_c'])

# ---------- Environmental authorisation order of 24 December 2020 ----------
fact('arrt', 27, 'projected', 'floor_level', 'tranche altimétrique inondable du rez-de-chaussée de la Grande Halle Voyageurs (crue de référence 34,70 m NGF)',
     34.15, 'm NGF', 0.005, 'text', 'GHV niveau rdc|34,15 -— 34,70', 0.4,
     "Tableau des volumes d'expansion de crue : la tranche commence à 34,15 m NGF pour le rez-de-chaussée de la GHV, le "
     "sous-sol GHV, la cour Muséum et l'îlot A7A8. Lecture : le sol du rez-de-chaussée de la halle (niveau des quais grandes "
     "lignes) est vers 34,15 m NGF ou un peu au-dessous. Supposé, pas écrit comme cote de sol.",
     RC, 'Grande Halle Voyageurs, rez-de-chaussée', 2020, ent=['aus_grande_halle'], sigma=0.5)
fact('arrt', 16, 'existing', 'floor_level', 'cote du sol aux piézomètres du projet, à l\'ouest de la halle (PP1, PP2)',
     34, 'm NGF', 0.5, 'text', 'Z sol (m NGF)', 0.5,
     "Tableau des piézomètres : Z sol 34 m NGF (valeur ronde) pour PP1 et PP2, près du boulevard de l'Hôpital "
     "(Lambert 93 653321 / 6860435 environ). Repère pour le sol, pas pour une salle.", G5, 'ground', 2020, ent=[], sigma=0.5)

# ---------- Batiweb, 27 juin 2023 ----------
fact('bati', None, 'existing', 'dimension', 'longueur de la Grande Halle Voyageurs',
     280, 'm', 0.5, 'text', '280 mètres de long et ses 15 000 m² de verrière', 0.7,
     "Chiffre de presse (AFP), arrondi : sigma 5 m.", RC, 'Grande Halle Voyageurs', 2023, ent=['aus_grande_halle'], sigma=5)
fact('bati', None, 'projected', 'link', 'première étape avant 2024 : meilleure liaison entre la gare souterraine du RER et la gare de surface',
     None, None, None, 'text', 'une meilleure liaison entre la gare souterraine du RER et la gare', 0.6,
     "Article de juin 2023. Modernisation globale annoncée pour le printemps 2027.", RC, 'liaison RER C - surface', 2023,
     ent=['aus_salle_echanges_rer_c', 'aus_grande_halle'], de='gare souterraine du RER', to='gare de surface')

# ---------- Wikipedia EN ----------
fact('wpen', None, 'existing', 'floor_level', 'ordre des niveaux : quais M5, mezzanine M5, rue, mezzanine M10, quais M10',
     None, None, None, 'text', 'B1 Mezzanine for line 10 platform connection', 0.35,
     "Tableau « Station layout » (révision 1378281729) : la mezzanine de la ligne 5 est entre la rue et les quais du viaduc "
     "(étiquetée B1 par erreur), celle de la ligne 10 entre la rue et les quais souterrains. Ordre seulement.",
     G5, 'niveaux du pôle', 2026, ent=['aus_salle_billets_m5_depart', 'aus_salle_distribution_m10'])

IMAGE_ONLY = set()   # quotes to look for on the image only (text missing from the text layer)
ok = 0
for i, f in enumerate(F, 1):
    f['id'] = 'aus_eq_%03d' % i
    t = text(f.pop('_key'), f.pop('_page'))
    found = norm(f['quote']) in t
    if f['verification_quote'] == 'image_page':
        f['verified_quote'] = True        # verified on the page image (Documentalist's reading)
        f['note'] += ' Citation vérifiée sur l\'image de la page' + (' (aussi présente dans le texte).' if found else '.')
    else:
        f['verified_quote'] = found
    if len(f['quote'].split()) > 12:
        raise SystemExit('citation trop longue : ' + f['id'])
    ok += f['verified_quote']
    if not f['verified_quote']:
        print('NON VÉRIFIÉE', f['id'], f['quote'])
with open('data/interim/documentalist/gare_d_austerlitz_equipements_faits.jsonl', 'w') as out:
    for f in F:
        out.write(json.dumps(f, ensure_ascii=False) + '\n')
print(len(F), 'faits ;', ok, 'citations vérifiées')
