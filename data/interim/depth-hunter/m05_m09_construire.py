# Builds the outputs of batch m05_m09 (anchors, facts, sources, list of stations without a value).
import json, os, re, sys, hashlib, datetime
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R))
from pipeline.adapters.wikipedia import _text_html, _name
BATCH = 'm05_m09'
OUT = R / 'data/interim/depth-hunter'; OUT.mkdir(parents=True, exist_ok=True)

WP = {'fr': 'wikipedia_fr', 'en': 'wikipedia_en', 'from': 'wikipedia_de'}
def wp(lg, title):
    return dict(source_id=WP[lg], language=lg, title=title,
                source_url=f"https://{lg}.wikipedia.org/wiki/" + title.replace(' ', '_'),
                file=f"data/raw/wikipedia/{lg}/{_name(title)}.html")
BIETTE = dict(source_id='archiveorg_lemtropolitaind00bietgoog', language='fr',
              source_url='https://archive.org/details/lemtropolitaind00bietgoog',
              file='data/raw/archiveorg_lemtropolitaind00bietgoog/lemtropolitaind00bietgoog.pdf')
HERV2 = dict(source_id='archiveorg_lechemindefermt00biengoog', language='fr',
             source_url='https://archive.org/details/lechemindefermt00biengoog',
             file='data/raw/archiveorg_lechemindefermt00biengoog/lechemindefermt00biengoog.pdf')
SOYER5 = dict(source_id='archiveorg_biostor-270427', language='fr',
              source_url='https://archive.org/details/biostor-270427',
              file='data/raw/archiveorg_biostor-270427/biostor-270427.pdf')
DATUM = ("cote du nivellement en usage à Paris à la date du document (repère non précisé, "
         "Bourdalouë ou Lallemand probable) : écart possible de 0,3 à 0,6 m avec le NGF-IGN69")

def ent(station_id, line): return f"st_{station_id}_{line.lower()}"

A = []  # ancrages
def anc(station_id, line, object, *, depth=None, alt=None, datum=None, res, sigma, evidence='text',
        quote, src, page=None, note='', state='existing', bound=None, confidence=0.7, verif='text_page'):
    d = dict(id=f"{BATCH}_a{len(A)+1:03d}", station_id=station_id, station=None, line=line,
             entity=ent(station_id, line), measured_object=object)
    if depth is not None: d['depth_m'] = depth; d['datum_depth'] = datum or 'non précisé'
    if alt is not None: d['altitude_ngf_m'] = alt; d['datum_altitude'] = datum or 'non précisé'
    d.update(state=state, resolution=res, sigma=sigma, evidence=evidence, quote=quote,
             source_url=src['source_url'], source_id=src['source_id'], file=src['file'],
             page=page, language=src['language'], confidence=confidence, verification_quote=verif, note=note)
    if bound: d['bound'] = bound
    A.append(d)

# --- Ligne 7 bis
anc('buttes_chaumont', 'M7bis', 'platform', depth=31, datum='surface (« Oberfläche »)', res=0.5, sigma=1.0,
    quote="Ihre Bahnsteige befinden sich 31 m unter der Oberfläche",
    src=wp('de', 'Buttes Chaumont (Métro Paris)'), confidence=0.6,
    note="Valeur sans appel de note dans l'article allemand. Cohérente avec le dénivelé salle-quais de 24,58 m "
         "donné par l'article français (voir faits) si la salle est à environ 6 m sous la rue. "
         "Deux quais à des niveaux d'accès différents (-1 et -2) : la valeur ne dit pas lequel.")
anc('place_des_fetes', 'M7bis', 'unknown', depth=22.45, datum='« underground » (surface)', res=0.005, sigma=3.0,
    quote="one of the deepest stations in the metro, at 22.45 m underground",
    src=wp('en', 'Place des Fêtes station'), confidence=0.4,
    note="Station commune aux lignes 7 bis et 11 : le texte ne dit ni la ligne ni l'objet mesuré. "
         "Sigma = résolution + 2 m (objet inconnu) + 1 m (ligne non précisée). Trois valeurs divergentes "
         "pour cette station (22,45 ; 24 ; 27) : une ligne par valeur, pas de moyenne.")
anc('place_des_fetes', 'M7bis', 'unknown', depth=24, datum='non précisé (Wikidata P4511)', res=0.5, sigma=3.5,
    evidence='data_structured', quote='P4511 amount "+24" unit Q11573',
    src=dict(source_id='wikidata_entites', language='mul',
             source_url='https://www.wikidata.org/wiki/Special:EntityData/Q1789135.json',
             file='data/raw/wikidata_entites/Q1789135.json'),
    confidence=0.3, verif='json',
    note="Déclaration Wikidata sans qualificatif ni référence : pas de texte, la « citation » est la valeur "
         "brute de la déclaration. L'article allemand attribue 24 m à la station de la ligne 11 "
         "(« Die in 24 m Tiefe befindliche Station der Linie 11 », voir faits) : à ne pas appliquer à la "
         "7 bis sans arbitrage. ligne_incertaine.")
A[-1]['line_incertaine'] = True
anc('place_des_fetes', 'M7bis', 'unknown', depth=27, datum='non précisé (escaliers mécaniques depuis les édicules)',
    res=0.5, sigma=3.5, quote="256 marches pour 27 mètres de profondeur",
    src=wp('fr', 'Place des Fêtes (métro de Paris)'), confidence=0.3,
    note="La phrase décrit les escaliers mécaniques entre les édicules et la salle de distribution ; "
         "27 m paraît excessif pour une salle (256 marches de 16 cm feraient 41 m, de 10,5 cm 27 m). "
         "Objet et ligne non précisés. ligne_incertaine.")
A[-1]['line_incertaine'] = True
# --- Ligne 7
anc('maison_blanche', 'M7', 'unknown', depth=14, datum='non précisé', res=0.5, sigma=2.5,
    quote="à environ 14 mètres de profondeur", src=wp('fr', 'Maison Blanche (métro de Paris)'), confidence=0.6,
    note="« La station de la ligne 7 est établie sous l'avenue d'Italie […] à environ 14 mètres de profondeur » : "
         "objet non précisé (quai, rail ou radier), sigma = 0,5 + 2.")
anc('opera', 'M7', 'rail', depth=11, datum='ground', res=0.5, sigma=2.0, state='projected',
    quote="à 11 mètres environ au-dessous du sol", src=BIETTE, page='p. 57 (vue 67 du PDF)',
    confidence=0.6, verif='image_page',
    note="Biette 1906 : « Le rail de la ligne n° 7 devait se trouver, au point de croisement, à 11 mètres environ "
         "au-dessous du sol ». Valeur de projet (ligne ouverte en 1910), au point de croisement avec la ligne 3 "
         "sous la place de l'Opéra, pas au milieu des quais : sigma = 0,5 + 10 % + 0,4. Lu sur l'image de la page "
         "(l'OCR donne « II mètres »).")
# --- Ligne 8
anc('opera', 'M8', 'rail', depth=16, datum='ground', res=0.5, sigma=3.0, state='projected', bound='min',
    quote="celui de la ligne n° 8 à plus de 16 mètres", src=BIETTE, page='p. 57 (vue 67 du PDF)',
    confidence=0.5, verif='image_page',
    note="Borne inférieure (« à plus de 16 mètres » au-dessous du sol, au point de croisement). La même page dit "
         "les maçonneries communes descendues à 20 m : le rail de la ligne 8 est donc entre 16 et 20 m sous le sol. "
         "Valeur de projet de 1903-1906.")
# --- Ligne 5
anc('quai_de_la_rapee', 'M5', 'rail', alt=35.71, datum='« über dem Meeresspiegel » (système non précisé)',
    res=0.005, sigma=0.5, quote="Oberkante der Schienen liegt in einer Höhe von 35,71 m",
    src=wp('de', 'Quai de la Rapée (Métro Paris)'), confidence=0.6,
    note="Station à l'air libre sur remblai. Valeur sans appel de note ; système altimétrique non dit : sigma 0,5.")
anc('gare_d_austerlitz', 'M5', 'invert', alt=40.30, datum=DATUM, res=0.005, sigma=0.6,
    quote="Le dessous des poutres est arrêté à la cote 40,30 m.", src=HERV2,
    page='t. 2, p. 141 (vue 168 du PDF)', confidence=0.8, verif='image_page',
    note="Station aérienne dans la halle de la gare : la cote est celle de la sous-face des poutres des deux "
         "ponts-stations (classée « radier » faute de mieux : dessous de l'ouvrage, pas le rail). "
         "Hauteur libre minimale de 5,75 m au-dessus des voies de l'Orléans. Le rail est au-dessus de 40,30.")
anc('gare_du_nord', 'M5', 'rail', alt=38.25, datum=DATUM, res=0.005, sigma=1.5,
    quote="le rail est à + 38.25 à l'origine", src=SOYER5, page='p. 353 (vue 1 du PDF)',
    confidence=0.6, verif='image_page',
    note="Soyer 1941 (ligne « 5 bis », gare du Nord - Église de Pantin) : cote du rail à l'origine du prolongement, "
         "rue de Saint-Quentin, c'est-à-dire à l'entrée sud de la station Gare du Nord de la ligne 5 et non au "
         "milieu des quais ; pente générale donnée à 0,6 ‰. Sigma élargi pour la position et le repère.")
anc('eglise_de_pantin', 'M5', 'rail', alt=41.34, datum=DATUM, res=0.005, sigma=2.0,
    quote="à + 41.34 au terminus actuel dans Pantin", src=SOYER5, page='p. 353 (vue 1 du PDF)',
    confidence=0.5, verif='image_page',
    note="Cote du rail à l'extrémité de l'ouvrage de 1941 (« au delà de l'Église de Pantin, jusqu'à la rue du "
         "Petit-Pantin »), donc au fond de l'arrière-gare, quelques centaines de mètres après les quais d'Église "
         "de Pantin. Sigma élargi pour la position et le repère.")

F = []  # faits
def fact(type_, entities, quantity, value, unit, res, sigma, quote, src, *, page=None, state='existing',
         evidence='text', confidence=0.7, note='', verif='text_page', lines=None, **kw):
    d = dict(id=f"{BATCH}_f{len(F)+1:03d}", source_id=src['source_id'], source_url=src['source_url'],
             file=src['file'], page=page, language=src['language'], state=state, type=type_, entities=entities,
             lines=lines or [], quantity=quantity, value=value, unit=unit, resolution=res, sigma=sigma,
             evidence=evidence, quote=quote, confidence=confidence, verification_quote=verif, note=note)
    d.update(kw); F.append(d)

L7B = wp('fr', 'Ligne 7 bis du métro de Paris'); L7 = wp('fr', 'Ligne 7 du métro de Paris')
L8 = wp('fr', 'Ligne 8 du métro de Paris'); L5 = wp('fr', 'Ligne 5 du métro de Paris'); L6 = wp('fr', 'Ligne 6 du métro de Paris')
BC = wp('fr', 'Buttes Chaumont (métro de Paris)')
# 7 bis
fact('link', [ent('buttes_chaumont','M7bis')], 'nombre de marches de chaque escalier salle-quais', 149, 'treads', 0.5, 0.5,
     "deux escaliers symétriques comptant chacun 149 marches d'une hauteur de 165 mm", BC, lines=['M7bis'],
     means='stair', de='salle de distribution', to='platforms', confidence=0.5, note="Phrase marquée [réf. nécessaire] dans l'article.")
fact('floor_level', [ent('buttes_chaumont','M7bis')], 'dénivelé salle de distribution - quais (149 marches de 165 mm)', 24.58, 'm', 0.005, 1.0,
     "soit un dénivelé total de 24,58 m", BC, lines=['M7bis'], confidence=0.5,
     note="Valeur calculée par l'article (149 x 0,165), marquée [réf. nécessaire] ; dénivelé entre la salle et les quais, "
          "pas une profondeur sous la rue : borne inférieure de la profondeur des quais.")
fact('link', [ent('buttes_chaumont','M7bis')], 'dénivelé franchi par les ascenseurs', 29, 'm', 0.5, 1.0,
     "einen Höhenunterschied von knapp 29 m überwinden", wp('de','Buttes Chaumont (Métro Paris)'), lines=['M7bis'],
     means='elevator', de='surface ou salle (non précisé)', to='platforms', confidence=0.5, note="« knapp » : un peu moins de 29 m.")
fact('floor_level', [ent('danube','M7bis')], 'hauteur du rail au-dessus du sol ferme de fondation', 33.49, 'm', 0.005, 0.5,
     "rail se situe ainsi à 33,49 mètres au-dessus de ce sol ferme", wp('fr','Danube (métro de Paris)'), lines=['M7bis'],
     note="Hauteur au-dessus du sol stable sous les carrières remblayées (fondations sur puits), pas une profondeur sous la rue.")
fact('floor_level', [ent('buttes_chaumont','M7bis')], 'sol de carrière sous le radier du tunnel, à l\'est de Buttes Chaumont', 2.50, 'm', 0.005, 0.3,
     "les puits atteignent le sol de carrière, 2,50 mètres sous le radier", L7B, lines=['M7bis'])
fact('dimension', [ent('botzaris','M7bis')], 'profondeur des maçonneries de fondation sous la station', 20, 'm', 0.5, 2.0,
     "auf Mauerwerk, das bis zu 20 m in die Tiefe reicht", wp('de','Botzaris (Métro Paris)'), lines=['M7bis'], confidence=0.5,
     note="« bis zu » : maximum ; profondeur des fondations, pas des quais.")
fact('dimension', [ent('bolivar','M7bis')], 'rampe entre Jaurès et Bolivar', 40, '‰', 0.5, 0.5,
     "une rampe de 40 ‰ qui lui permet d'atteindre la station Bolivar", L7B, lines=['M7bis'])
fact('dimension', [ent('buttes_chaumont','M7bis')], 'rampe entre Bolivar et Buttes Chaumont (sous le parc)', 40, '‰', 0.5, 0.5,
     "toujours en rampe de 40 ‰ sous le parc des Buttes-Chaumont", L7B, lines=['M7bis'])
fact('depth', ['st_place_des_fetes_m11'], 'profondeur de la station de la ligne 11 à Place des Fêtes', 24, 'm', 0.5, 2.5,
     "Die in 24 m Tiefe befindliche Station der Linie 11", wp('de','Place des Fêtes (Métro Paris)'), lines=['M11'], confidence=0.5,
     note="Hors lot (ligne 11), gardé parce qu'il lève l'ambiguïté de la valeur Wikidata de 24 m.")
# 7
fact('dimension', [ent('sully_morland','M7'), ent('jussieu','M7')], 'pente de la plongée sous la Seine (côté Sully - Morland)', 40, '‰', 0.5, 0.5,
     "plonge alors sous la Seine en pente de 40 ‰", L7, lines=['M7'])
fact('dimension', [ent('jussieu','M7')], 'rampe de remontée vers Jussieu', 40, '‰', 0.5, 0.5,
     "remonte en rampe de 40 ‰ sous les facultés", L7, lines=['M7'])
fact('dimension', [ent('sully_morland','M7'), ent('jussieu','M7')], 'longueur de la traversée sous-fluviale', 678, 'm', 0.5, 1.0,
     "par une traversée d'une longueur de 678 mètres", wp('fr','Sully - Morland (métro de Paris)'), lines=['M7'])
fact('dimension', [ent('corentin_cariou','M7'), ent('porte_de_la_villette','M7')], 'pente et rampe du passage sous le canal Saint-Denis', 40, '‰', 0.5, 0.5,
     "redescend en pente de 40 ‰ pour passer sous le canal Saint-Denis", L7, lines=['M7'])
fact('dimension', [ent('pierre_et_marie_curie','M7'), ent('mairie_d_ivry','M7')], 'pente entre Pierre et Marie Curie et Mairie d\'Ivry', 36.75, '‰', 0.005, 0.1,
     "après une pente de 36,75 ‰, la station terminale Mairie d'Ivry", L7, lines=['M7'])
fact('dimension', [ent('le_kremlin_bicetre','M7')], 'rampe entre la porte d\'Italie et Le Kremlin-Bicêtre', 40, '‰', 0.5, 0.5,
     "forte rampe à 40 pour mille jusqu'à la station Kremlin-Bicêtre", L7, lines=['M7'])
fact('floor_level', [ent('opera','M7'), ent('opera','M8')], 'profondeur des maçonneries communes de l\'ouvrage de croisement de l\'Opéra', 20, 'm', 0.5, 2.5,
     "descendues à 20 mètres de profondeur et plonger de 9 mètres", BIETTE, page='p. 57 (vue 67 du PDF)', state='projected',
     lines=['M7','M8'], verif='image_page', note="Fondations communes aux lignes 3, 7 et 8 ; 9 m dans la nappe.")
# 8
fact('dimension', [ent('invalides','M8')], 'descente pour passer sous la ligne 13 aux Invalides', 40, '‰', 0.5, 0.5,
     "amorce une descente de 40 ‰ pour passer sous les voies", L8, lines=['M8'])
fact('dimension', [ent('invalides','M8'), ent('concorde','M8')], 'descente vers la traversée sous la Seine (rive gauche)', 40, '‰', 0.5, 0.5,
     "entame sa deuxième descente de 40 ‰", L8, lines=['M8'])
fact('dimension', [ent('concorde','M8')], 'rampe de remontée vers Concorde (rive droite)', 35, '‰', 0.5, 0.5,
     "par une rampe en courbe de 35 ‰", L8, lines=['M8'])
fact('dimension', [ent('bastille','M8')], 'pente du passage sous la ligne 5 et le canal Saint-Martin', 40, '‰', 0.5, 0.5,
     "sous le canal Saint-Martin par une rampe de 40 ‰", L8, lines=['M8'])
fact('dimension', [ent('reuilly_diderot','M8'), ent('montgallet','M8')], 'rampe entre Reuilly - Diderot et Montgallet', 40, '‰', 0.5, 0.5,
     "par une rampe de 40 ‰ que la ligne rejoint Montgallet", L8, lines=['M8'])
fact('dimension', [ent('charenton_ecoles','M8'), ent('ecole_veterinaire_de_maisons_alfort','M8')], 'rampe du viaduc sur la Marne', 40, 'mm/m', 0.5, 0.5,
     "Le viaduc est en rampe continue de 40 mm/m", L8, lines=['M8'])
fact('dimension', [ent('charenton_ecoles','M8'), ent('ecole_veterinaire_de_maisons_alfort','M8')], 'pente des deux ouvrages métalliques sur la Marne (longs de 199 m)', 40.14, '‰', 0.005, 0.1,
     "longs de 199 m et de pente 40,14 ‰", L8, lines=['M8'])
fact('dimension', ['st_pointe_du_lac_m8'], 'hauteur de l\'ouvrage routier au-dessus de la ligne près de Pointe du Lac', 4.10, 'm', 0.005, 0.1,
     "surplombe la ligne de 4,10 m", L8, lines=['M8'], note="Ligne au niveau du sol à cet endroit.")
# 5
fact('dimension', ['st_saint_marcel_m5', ent('gare_d_austerlitz','M5')], 'rampe d\'accès au viaduc, boulevard de l\'Hôpital', 40, '‰', 0.5, 0.5,
     "atteint par une rampe de 40 ‰ sur le côté est", L5, lines=['M5'])
fact('dimension', [ent('quai_de_la_rapee','M5')], 'pente du viaduc du quai de la Rapée', 40, '‰', 0.5, 0.5,
     "rentre sous terre par une pente de 40 ‰", L5, lines=['M5'])
fact('dimension', ['ouv_m5_canal_ourcq'], 'longueur de l\'ouvrage souterrain sous le canal de l\'Ourcq', 78, 'm', 0.5, 1.0,
     "franchi grâce à un ouvrage souterrain de 78 m de long", L5, lines=['M5'])
fact('dimension', ['ouv_m5_prolongement_pantin_1941'], 'pente générale du tronçon Gare du Nord - Église de Pantin', 0.6, '‰', 0.05, 0.1,
     "La pente générale de la ligne, qui est construite sans rampe importante", SOYER5, page='p. 353 (vue 1 du PDF)', lines=['M5'], verif='image_page',
     note="La suite de la phrase donne « est de 0,6 ‰ » ; (41,34 - 38,25) / 5 345 m = 0,58 ‰, cohérent.")
fact('floor_level', [ent('gare_du_nord','M5')], 'altitude du contact sables de Beauchamp / calcaire de Saint-Ouen sous la rue de Saint-Quentin (radier à moins de 3 m au-dessus)', 34.60, 'm (cote)', 0.005, 0.6,
     "le radier n'est pas à plus de 3 m. au-dessus d'eux", SOYER5, page='p. 357 (vue 5 du PDF)', lines=['M5'], verif='text_ocr', confidence=0.5,
     note="Lu dans le texte OCR (non relu sur l'image) : contact à + 34.60 sous la rue de Saint-Quentin ; borne : radier <= 37,6 environ à l'origine, cohérent avec le rail à + 38.25.")
fact('floor_level', [ent('gare_d_austerlitz','M5')], 'hauteur libre minimale sous les poutres de la station, au-dessus des voies de l\'Orléans', 5.75, 'm', 0.005, 0.1,
     "laissant une hauteur libre minimum de 5,75 m.", HERV2, page='t. 2, p. 141 (vue 168 du PDF)', lines=['M5'], verif='image_page')
fact('floor_level', [ent('gare_d_austerlitz','M5')], 'distance verticale de rail à rail entre le métro et les voies de l\'Orléans (minimum)', 6.11, 'm', 0.005, 0.2,
     "entre les deux voies ferrées reste supérieure à 6 m. 11", BIETTE, page='p. 56 (vue 66 du PDF)', lines=['M5'], verif='image_page', bound='min')
fact('floor_level', ['ouv_m5_viaduc_austerlitz'], 'altitude du rail sur le viaduc d\'Austerlitz', 39.56, 'm (cote)', 0.005, 0.6,
     "Niveau du rail 39,56", HERV2, page='t. 2, p. 147 (vue 176 du PDF)', lines=['M5'], verif='image_page', confidence=0.8,
     note="Tableau des caractéristiques du projet de base de l'Administration ; le tableau du projet adopté (p. 148, lu dans l'OCR seulement) répète 39,56. "
          "Ligne de tableau : les points de conduite entre le libellé et la valeur sont omis dans la citation. " + DATUM + ". C'est un ancrage d'altitude du rail entre Gare d'Austerlitz et Quai de la Rapée.")
fact('floor_level', ['ouv_m5_viaduc_austerlitz'], 'altitude du dessous du tablier du viaduc d\'Austerlitz', 38.53, 'm (cote)', 0.005, 0.6,
     "Niveau du dessous du tablier 38,53", HERV2, page='t. 2, p. 147 (vue 176 du PDF)', lines=['M5'], verif='image_page', note="Ligne de tableau : points de conduite omis dans la citation. " + DATUM)
fact('floor_level', ['ouv_m5_viaduc_austerlitz'], 'passage libre du viaduc d\'Austerlitz au-dessus de l\'eau', 11.33, 'm', 0.005, 0.1,
     "Passage libre au-dessus de l'eau 11,33", HERV2, page='t. 2, p. 147 (vue 176 du PDF)', lines=['M5'], verif='image_page',
     note="38,53 - 11,33 = 27,20 : niveau de l'eau retenu par Hervieu (« niveau de l'eau (cote 27,20) », p. 143, OCR).")
fact('floor_level', ['ouv_m5_viaduc_austerlitz'], 'hauteur du tablier du viaduc d\'Austerlitz au-dessus du niveau de navigation', 12, 'm', 0.5, 1.0,
     "situé à 12 mètres environ du niveau de navigation", BIETTE, page='p. 48 (vue 58 du PDF)', lines=['M5'], verif='image_page')
# 6
fact('dimension', ['st_nationale_m6', 'st_chevaleret_m6'], 'rampe entre Nationale et Chevaleret', 33.2, '‰', 0.05, 0.2,
     "descend en rampe de 33,2 ‰ jusqu'à la station Chevaleret", L6, lines=['M6'])
fact('dimension', ['st_bercy_m14'], 'pente de la ligne 14 au sud de la station Bercy', 41.66, '‰', 0.005, 0.5,
     "Mit einem Gefälle von 41,66 ‰ führt die Strecke südlich der Station", wp('de','Bercy (Métro Paris)'), lines=['M14'], confidence=0.5,
     note="Hors lot : la phrase est dans le paragraphe de la ligne 14 (la voie passe ensuite sous les voies de la gare de Bercy) ; ne concerne pas la ligne 6.")
fact('floor_level', ['ouv_m6_viaduc_passy'], 'hauteur du rail du viaduc de Passy au-dessus du niveau normal de la Seine', 16, 'm', 0.5, 1.0,
     "le rail se trouve placé à 16 mètres environ", BIETTE, page='p. 45 (vue 55 du PDF)', lines=['M6'], verif='image_page',
     note="Tablier horizontal. Niveau normal de la Seine : cote 27,20 à 27,30 chez Hervieu (t. 2), soit un rail vers la cote 43 (déduction, non publiée telle quelle).")
fact('floor_level', ['ouv_m6_viaduc_passy'], 'hauteur moyenne des chaussées du pont de Passy (Bir-Hakeim) au-dessus du niveau normal de la Seine', 8.50, 'm', 0.005, 0.3,
     "au-dessus du niveau normal de la Seine est de 8 m. 50", BIETTE, page='p. 45 (vue 55 du PDF)', lines=['M6'], verif='image_page')
fact('floor_level', ['ouv_m6_viaduc_bercy'], 'hauteur du rail du viaduc de Bercy au-dessus du niveau moyen de la Seine', 14.95, 'm', 0.005, 0.5,
     "placé à 14 m. 95 au-dessus du niveau moyen de la Seine", BIETTE, page='p. 50 (vue 60 du PDF)', lines=['M6'], verif='image_page',
     note="Lu sur l'image agrandie (l'OCR est illisible à cet endroit). Entre Quai de la Gare et Bercy.")
fact('floor_level', ['ouv_m6_viaduc_bercy'], 'hauteur du rail du viaduc de Bercy au-dessus du pavé de la chaussée du pont', 5.22, 'm', 0.005, 0.1,
     "n'est distant du pavé de la chaussée que de 5 m. 22", BIETTE, page='p. 50 (vue 60 du PDF)', lines=['M6'], verif='image_page')
fact('floor_level', [], 'hauteur minimale du rail des parties aériennes au-dessus des chaussées (lignes 2, 5 et 6)', 6.36, 'm', 0.005, 0.1,
     "le rail a été placé à 6 m. 36, au moins", BIETTE, page='p. 23 (vue 33 du PDF)', lines=['M5','M6'], verif='image_page', bound='min',
     note="Règle générale des viaducs du réseau en 1906 : correspond à 5,20 m de hauteur libre sous les poutres.")
fact('floor_level', [], 'hauteur libre minimale sous les viaducs au-dessus des voies franchies', 5.20, 'm', 0.005, 0.1,
     "Deren Unterkante liegt meist in einer Höhe von 5,20 m", wp('de','Métrolinie 6 (Paris)'), lines=['M6'], bound='min',
     note="Même valeur chez Biette p. 23 (« hauteur libre de 5 m. 20 sous les poutres ») et Hervieu t. 2 p. 139-140 (OCR).")
fact('floor_level', [], 'distance rail - surface du sol nécessaire au souterrain voûté type', 6, 'm', 0.5, 0.6,
     "le rail et la surface du sol descend à 6 mètres, environ", BIETTE, page='p. 21 (vue 31 du PDF)', lines=[], verif='image_page', bound='min',
     note="Gabarit général (utile à l'Estimateur) : en deçà, tablier métallique.")
fact('floor_level', [], 'distance rail - surface du sol à partir de laquelle une station est voûtée', 7, 'm', 0.5, 0.5,
     "au moins 7 mètres entre le rail et la surface du sol", BIETTE, page='p. 21 (vue 31 du PDF)', lines=[], verif='image_page', bound='min',
     note="Gabarit général (utile à l'Estimateur) : en deçà, station à plancher métallique.")
# line 15 interchange (out of scope, planned)
def l15(ident, val, cit, src, res=0.5, object='platforms'):
    fact('depth', [ident], f'profondeur de la station de la ligne 15 ({object})', val, 'm', res, round(res + 0.1*val, 2), cit, src,
         state='projected', lines=['M15'], confidence=0.5, note="Ligne 15 hors périmètre (D-008) ; ne concerne pas les quais existants de la ligne du lot.")
l15('st_creteil_l_echat_m15', 16, "ses quais seront à une profondeur de 16 mètres", wp('fr',"Créteil - L'Échat (métro de Paris)"))
l15('st_creteil_l_echat_m15', 21, "Line 15: 21 m (69 ft)", wp('en',"Créteil–L'Échat station"), object='non précisé')
l15('st_villejuif_louis_aragon_m15', 30, "ses quais seront à une profondeur de 30 mètres", wp('fr','Villejuif - Louis Aragon (métro de Paris)'))
l15('st_villejuif_louis_aragon_m15', 42, "Line 15: 42 m (138 ft)", wp('en','Villejuif–Louis Aragon station'), object='non précisé')
l15('st_pont_de_sevres_m15', 28, "Ses quais seront à une profondeur de −28 mètres", wp('fr','Pont de Sèvres (métro de Paris)'))
l15('st_pont_de_sevres_m15', 29, "Line 15: 29 m (95 ft)", wp('en','Pont de Sèvres station'), object='non précisé')
l15('st_fort_d_aubervilliers_m15', 26, "Depth26 m", wp('en',"Fort d'Aubervilliers station"), object='non précisé')

# --- checks
s = pd.read_parquet(R / 'data/interim/model/rail_stations.parquet')
batch = s[s.line.isin(['M5','M6','M7','M7bis','M8','M9'])]
names = {(r.station_id, r.line): r.display_name for r in batch.itertuples()}
grounds = {(r.station_id, r.line): float(r.ground) for r in batch.itertuples()}
def norm(t): return re.sub(r'\s+', ' ', t.replace(' ', ' ').replace(' ', ' ').replace(' ',' ')).strip()
cache = {}
def text(file):
    if file not in cache: cache[file] = norm(_text_html((R / file).read_text(errors='replace')))
    return cache[file]
err = []
for d in A + F:
    n = len(d['quote'].split())
    if n > 12: err.append((d['id'], 'citation trop longue', n))
    if not (R / d['file']).exists(): err.append((d['id'], 'fichier absent', d['file']))
    if d['verification_quote'] == 'text_page':
        if norm(d['quote']) not in text(d['file']): err.append((d['id'], 'citation introuvable', d['quote']))
    if d['sigma'] < d['resolution']: err.append((d['id'], 'sigma < resolution'))
for d in A:
    k = (d['station_id'], d['line'])
    if k not in names: err.append((d['id'], 'station inconnue', k)); continue
    d['station'] = names[k]; d['ground_ngf_m_model'] = round(grounds[k], 2)
ids = [d['id'] for d in A + F]; assert len(ids) == len(set(ids))
print('errors', err)
if err: sys.exit(1)
(OUT / f'{BATCH}.jsonl').write_text(''.join(json.dumps(d, ensure_ascii=False) + '\n' for d in A))
(OUT / f'{BATCH}_faits.jsonl').write_text(''.join(json.dumps(d, ensure_ascii=False) + '\n' for d in F))
with_ = {(d['station_id'], d['line']) for d in A}
no = sorted(k for k in names if k not in with_)
D = Path(os.environ.get('SOUS_PARIS_TRAVAIL', 'travail')) / 'm05_m09'      # working folder outside the repository
json.dump(dict(no=[[a, b, names[(a, b)]] for a, b in no], n_batch=len(names),
               by_line={l: sum(1 for d in A if d['line'] == l) for l in ['M5','M6','M7','M7bis','M8','M9']},
               facts_by_line={l: sum(1 for d in F if l in d['lines']) for l in ['M5','M6','M7','M7bis','M8','M9','M11','M14','M15']},
               n_a=len(A), n_f=len(F), entities=sorted({e for d in F for e in d['entities']} | {d['entity'] for d in A})),
          open(D / 'summary.json', 'w'), ensure_ascii=False, indent=1)
print(len(A), 'anchors', len(F), 'facts', len(no), 'couples station-ligne sans valeur sur', len(names))
