# Builds the outputs of batch v4_rer_bd_m7_m12 (Depth Hunter, wave 4).
# Anchors, facts, check of the quotes against the cached files. Downloads nothing.
import json, re, sys, html, unicodedata
from pathlib import Path
import pandas as pd

R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R))
from pipeline.adapters.wikipedia import _text_html, _name
import fitz

BATCH = 'v4_rer_bd_m7_m12'
OUT = R / 'data/interim/depth-hunter'
ST = pd.read_parquet(R / 'data/interim/model/rail_stations.parquet')
GROUND = {(r.station_id, r.line): r.ground for r in ST.itertuples()}
NAME = {r.station_id: r.display_name for r in ST.itertuples()}

def sha(p):
    f = R / (str(p) + '.sha256')
    return f.read_text().split()[0] if f.exists() else None

# ---------------------------------------------------------------- sources
VB = dict(source_id='archiveorg_travauxpublicsch00vanb', language='fr', republishable='non',
          source_url='https://archive.org/details/travauxpublicsch00vanb',
          file='data/raw/archiveorg_travauxpublicsch00vanb/travauxpublicsch00vanb.pdf')
RE16 = dict(source_id='archiveorg_la-revue-electrique-vol-16', language='fr', republishable='non',
            source_url='https://archive.org/details/la-revue-electrique-vol-16')
RE_TXT = 'data/raw/archiveorg_la-revue-electrique-vol-16/La Revue Électrique vol 16_djvu.txt'
ASI = dict(source_id='archiveorg_l-annee-scientifique-et-industrielle-vol-51', language='fr', republishable='non',
           source_url='https://archive.org/details/l-annee-scientifique-et-industrielle-vol-51',
           file="data/raw/archiveorg_l-annee-scientifique-et-industrielle-vol-51/L'Année Scientifique et Industrielle vol 51_djvu.txt")
IGEDD = dict(source_id='igedd_rer_d_chatelet_gdl_2006', language='fr', republishable='non',
             source_url='https://www.igedd.developpement-durable.gouv.fr/IMG/pdf/RER_D_ChateletGareLyon_cle776cb1-1.pdf',
             file='data/raw/docs/igedd_rer_d_chatelet_gdl_2006/rapport.pdf')

def wp(lg, title):
    return dict(source_id=f'wikipedia_{lg}:{title}', language=lg, republishable='yes',
                source_url=f'https://{lg}.wikipedia.org/wiki/' + title.replace(' ', '_'),
                file=f'data/raw/wikipedia/{lg}/{_name(title)}.html')

DATUM = ("cote du nivellement de la Ville de Paris en usage en 1906-1910 (repère non écrit) ; écart d'environ "
         "+0,4 m avec le sol IGN constaté à Assemblée nationale (chaussée 33,10 contre 32,7) : sigma 0,5 m")

# ---------------------------------------------------------------- texts for the check
_cache = {}
def norm(s):
    s = unicodedata.normalize('NFC', s).replace('’', "'").replace('’', "'").replace(' ', ' ').replace(' ', ' ')
    s = re.sub(r'¬\s*', '', s)            # archive.org OCR hyphenations
    s = re.sub(r'-\s*\n\s*', '-', s)
    return re.sub(r'\s+', ' ', s).lower()

def text(file, page=None):
    k = (file, page)
    if k in _cache: return _cache[k]
    p = R / file
    if file.endswith('.html'):
        t = _text_html(p.read_text(errors='replace'))
    elif file.endswith('.pdf'):
        d = fitz.open(p)
        t = d[page - 1].get_text() if page else ' '.join(x.get_text() for x in d)
    else:
        t = p.read_text(errors='replace')
    _cache[k] = norm(t)
    return _cache[k]

def check(o):
    if o.get('check_quote', '').startswith(('cote lue', 'lue sur')):
        return
    pg = o.get('page') if str(o.get('file', '')).endswith('.pdf') else None
    t = text(o['file'], pg)
    c = norm(o['quote'])
    if c not in t:
        raise SystemExit(f"citation introuvable {o['id']} : {o['quote']!r} dans {o['file']} p{pg}")
    o.setdefault('check_quote', 'text_page' if pg is None else 'text_page_pdf')

# ---------------------------------------------------------------- ancrages
A = []
def anc(station_id, line, object, *, depth=None, alt=None, datum=None, res, sigma, evidence='text', state='existing',
        quote, src, page=None, file=None, confidence, note, station=None, entity=None, proposed_entity=None,
        method='reading', check_quote=None):
    o = dict(id=f'v4_x_{len(A)+1:03d}', station_id=station_id,
             station=station or NAME.get(station_id), line=line, entity=entity,
             proposed_entity=proposed_entity or (f'st_{station_id}_{line.lower().replace(" ", "_")}' if station_id else None),
             measured_object=object)
    if depth is not None: o['depth_m'] = depth
    if alt is not None: o['altitude_ngf_m'] = alt
    o.update(datum=datum, resolution=res, sigma=sigma, state=state, evidence=evidence, method=method, quote=quote,
             source_url=src['source_url'], source_id=src['source_id'], file=file or src.get('file'), page=page)
    o['sha256_file'] = sha(o['file'])
    o.update(language=src['language'], republishable=src['republishable'],
             ground_ngf_model_m=round(GROUND.get((station_id, line)), 1) if GROUND.get((station_id, line)) == GROUND.get((station_id, line)) and station_id else None,
             confidence=confidence)
    if check_quote: o['check_quote'] = check_quote
    o['note'] = note
    A.append(o)
    return o

ELEVATION_VB = ("cote lue sur le profil en long fig. 2 (vue 3 du PDF, image native 2 919 x 4 338 px rendue à 500 dpi) ; "
           "le texte de la même page dit que la ligne basse du profil est « le dessous du tube »")
# --- M12, crossing under the Seine (Van Bonn 1910): written elevations of the underside of the tube
anc('assemblee_nationale', 'M12', 'invert', alt=21.28, datum='nivellement de Paris, 1906-1910', res=0.005, sigma=0.5,
    evidence='elevation_on_plan', quote='(21.28)', src=VB, page=3, confidence=0.8, check_quote=ELEVATION_VB,
    proposed_entity='ouv_m12_traversee_seine_concorde',
    note=("Dessous (extrados bas) du tube, à l'origine des tunnels sous la Seine, au mur pignon de la chambre de "
          "raccordement de la station Université (Assemblée nationale), environ 25 m au-delà du pignon de la station "
          "(vue 20 : raccordements de 25 m). Même valeur en clair vue 37 : « au niveau de la cote de départ (21m28) ». "
          "Lien entre ligne basse et « dessous du tube » : vue 3, « le dessous du tube, au point bas, étant à 16 mètres "
          "environ en contrebas du niveau de l'étiage » et, sur la figure, flèche « 16,00 environ » de l'étiage (27,20) à "
          "(11,07). Objet « radier » faute de mieux : c'est la génératrice inférieure extérieure de l'anneau de fonte, "
          "pas un radier de station. " + DATUM + ". Recoupe le fait documentaliste v3_f009 (objet alors non tranché)."))
anc(None, 'M12', 'invert', alt=11.07, datum='nivellement de Paris, 1906-1910', res=0.005, sigma=0.5,
    evidence='elevation_on_plan', quote='(11.07)', src=VB, page=3, confidence=0.8, check_quote=ELEVATION_VB,
    station='traversée sous la Seine Assemblée nationale - Concorde (point bas)', proposed_entity='ouv_m12_traversee_seine_concorde',
    note=("Dessous du tube au point bas (puisard), sous le lit de la Seine, à environ 150 m de la rive gauche d'après "
          "la barre d'échelle. Contrôle par le texte de la page : étiage 27,20 moins « 16 mètres environ » = 11,20. " + DATUM))
anc('concorde', 'M12', 'invert', alt=19.32, datum='nivellement de Paris, 1906-1910', res=0.005, sigma=0.5,
    evidence='elevation_on_plan', quote='(19.32)', src=VB, page=3, confidence=0.75, check_quote=ELEVATION_VB,
    proposed_entity='ouv_m12_traversee_seine_concorde',
    note=("Dessous du tube à l'arrivée dans l'ouvrage de raccordement de la station Place de la Concorde (fin du lot, "
          "au droit de la porte du jardin des Tuileries d'après la vue 2). Sol de la place porté sur la même figure : "
          "(32 28). La station elle-même est au-delà du raccordement, en rampe de 0m033 par mètre (vue 3) : son rail est "
          "plus haut que ce point. " + DATUM))

# --- inferred rail (written rule: dimensioned section from the Revue électrique 1911, fig. 3)
RULE = ("Valeur DÉDUITE, pas lue. Rail = dessous du tube + rayon extérieur 2,62 (diamètre extérieur 5,240 coté sur la "
         "fig. 3 de La Revue électrique du 28 juillet 1911, p. 79, et déductible de Van Bonn vue 30 : bouclier de 5m34 "
         "intérieur, « 0m10 supérieur » au diamètre extérieur du tunnel) − 1,40 (distance de l'axe du tube au plan de "
         "roulement, cotée sur la même fig. 3 ; chiffre mal imprimé, lu « 1.400 », lecture « 1.600 » pas exclue ; une "
         "mesure sur l'image, 334 px pour 1,40 m à l'échelle du diamètre 5,24 = 1 257 px, donne 1,39 m). Donc rail = "
         "dessous + 1,22. Sigma 0,5 : repère altimétrique (0,4) et lecture de la cote 1.400 (0,2).")
anc('assemblee_nationale', 'M12', 'rail', alt=22.50, datum='nivellement de Paris, 1906-1910', res=0.005, sigma=0.5,
    evidence='elevation_on_plan', method='deduction', quote='(21.28)', src=VB, page=3, confidence=0.55, check_quote=ELEVATION_VB,
    proposed_entity='ouv_m12_traversee_seine_concorde',
    note=("Rail à l'origine des tubes (pignon de la chambre de raccordement côté Seine), pas au droit des quais. " + RULE +
          " Cohérence : fond de fouille de la station 22,10 (vue 20) ; avec la pente de 0m04 sur les 25 m du raccordement, "
          "le rail des quais serait vers 23,5, soit environ 1,4 m au-dessus du fond de fouille (épaisseur radier + "
          "ballast plausible) : contrôle, pas une donnée."))
anc(None, 'M12', 'rail', alt=12.29, datum='nivellement de Paris, 1906-1910', res=0.005, sigma=0.5,
    evidence='elevation_on_plan', method='deduction', quote='(11.07)', src=VB, page=3, confidence=0.55, check_quote=ELEVATION_VB,
    station='traversée sous la Seine Assemblée nationale - Concorde (point bas)', proposed_entity='ouv_m12_traversee_seine_concorde',
    note='Rail au point bas sous la Seine. ' + RULE)
anc('concorde', 'M12', 'rail', alt=20.54, datum='nivellement de Paris, 1906-1910', res=0.005, sigma=0.5,
    evidence='elevation_on_plan', method='deduction', quote='(19.32)', src=VB, page=3, confidence=0.5, check_quote=ELEVATION_VB,
    proposed_entity='ouv_m12_traversee_seine_concorde',
    note=("Rail à la jonction tube / ouvrage de raccordement de la station Concorde, pas au droit des quais (plus hauts, "
          "rampe de 0m033 par mètre). " + RULE))

# --- M12, La Revue électrique 1911 (p. 82 = vue090.jpg)
RE82 = dict(file=RE_TXT, page=82)
anc('pigalle', 'M12', 'platform', depth=13, datum='ground', res=0.5, sigma=1.0, state='existing',
    quote='sont à 13 m au-dessous du sol', src=RE16, **RE82, confidence=0.7,
    note=("Phrase complète : « à la place Pigalle où les quais qui seront desservis par un escalier mécanique sont à "
          "13 m au-dessous du sol ». Station ouverte en avril 1911, article du 28 juillet 1911 (vue090.jpg, p. 82). "
          "Première valeur pour Pigalle (ligne 12)."))
anc('abbesses', 'M12', 'unknown', depth=25, datum='ground', res=0.5, sigma=5.0, state='projected',
    quote='elle sera située à 25 m au-dessous du sol', src=RE16, **RE82, confidence=0.4,
    note=("« la gare très profonde de la place des Abbesses (elle sera située à 25 m au-dessous du sol et sera desservie "
          "par un ascenseur) ». Projet de 1911, station ouverte en 1912. Diverge des 36 m (quais ou rail) de Wikipédia, "
          "Wikidata et du lot m10_m14 : gardée comme seconde valeur, à ne pas moyenner. Sigma : objet non dit (0,5 + 2) "
          "et état projeté (+2,5)."))
anc('lamarck_caulaincourt', 'M12', 'unknown', depth=12, datum='ground', res=0.5, sigma=3.7, state='projected',
    quote="située sur l'autre versant de la butte à 12 m", src=RE16, **RE82, confidence=0.4,
    note=("« la station de la rue Lamarck située sur l'autre versant de la butte à 12 m au-dessous du sol (il y aura un "
          "ascenseur à cette station) ». Projet de 1911. Diverge des 25 m (sous l'entrée rue Lamarck) du lot m10_m14 ; "
          "le repère n'est pas le même (sol à l'aplomb, non précisé) : deux lignes, pas de moyenne."))

# --- M12, Wikipedia DE (pages downloaded by this batch)
anc('abbesses', 'M12', 'unknown', depth=30, datum='ground', res=0.5, sigma=2.5, state='existing',
    quote='Die Station Abbesses liegt 30 Meter unter der Erde', src=wp('de', 'Métrolinie 12 (Paris)'),
    confidence=0.25,
    note=("Contredit la même page (« rund 36 Metern … Bahnsteighalle », section des stations) et toutes les autres "
          "sources (36 m). Sans référence. Gardée parce que c'est une valeur différente, avec une confiance faible."))
anc('lamarck_caulaincourt', 'M12', 'unknown', depth=24, datum='street', res=0.5, sigma=2.5, state='existing',
    quote='mit 24 m unter dem Straßenniveau', src=wp('de', 'Lamarck – Caulaincourt (Métro Paris)'),
    confidence=0.35,
    note=("« gehört sie mit 24 m unter dem Straßenniveau gleichzeitig zu den tiefstgelegenen der Métro ». Sans "
          "référence. 24 contre 25 m (FR et EN, repère : l'entrée rue Lamarck) : probable variante de traduction, gardée "
          "comme valeur distincte."))

# ---------------------------------------------------------------- faits
F = []
def fact(type_, quantity, value, unit, *, src, quote, res=None, sigma=None, evidence='text', state='existing',
         page=None, file=None, confidence, note, station_id=None, line=None, entities=None, proposed_entities=None,
         de=None, to=None, means=None, check_quote=None):
    o = dict(id=f'v4_f_{len(F)+1:03d}', source_id=src['source_id'], page=page, state=state, type=type_,
             entities=entities or [], quantity=quantity, value=value, unit=unit, resolution=res, sigma=sigma,
             evidence=evidence, quote=quote, means=means, de=de, to=to, confidence=confidence,
             line=line, station_id=station_id, proposed_entities=proposed_entities or [],
             source_url=src['source_url'], file=file or src.get('file'), language=src['language'],
             republishable=src['republishable'])
    o['sha256_file'] = sha(o['file'])
    if check_quote: o['check_quote'] = check_quote
    o['note'] = note
    F.append(o)

ORD = 'ordre vertical'
# Van Bonn
fact('floor_level', ORD, None, None, src=VB, page=2, quote='de la ligne métropolitaine n° 1, située à une cote supérieure',
     confidence=0.9, station_id='concorde', line='M12', proposed_entities=['st_concorde_m1', 'st_concorde_m12'],
     de='st_concorde_m12', to='st_concorde_m1',
     note="Concorde : la gare du Nord-Sud (M12) est plus basse que celle de la ligne 1. Sans valeur.")
fact('depth', 'dessous du tube au point bas sous l\'étiage', 16, 'm', res=0.5, sigma=1.0, src=VB, page=3,
     quote='le dessous du tube, au point bas, étant à 16 mètres', confidence=0.8, line='M12',
     check_quote="lue sur l'image de la page 3 (phrase absente de la couche texte et de l'OCR djvu)",
     proposed_entities=['ouv_m12_traversee_seine_concorde'],
     note="« … environ en contrebas du niveau de l'étiage » (27,20 sur la fig. 2). Établit que la ligne basse du profil est le dessous du tube.")
fact('floor_level', "cote de l'étiage de la Seine", 27.2, 'm', res=0.005, sigma=0.5, src=VB, page=3, evidence='elevation_on_plan',
     quote='Etiage (27,20)', confidence=0.8, line='M12', check_quote=ELEVATION_VB,
     note="Le texte (vue 21) dit que l'étiage « varie entre (27 mètres) et (27m20) ». " + DATUM)
fact('floor_level', 'cote du sol, place de la Concorde', 32.28, 'm', res=0.005, sigma=0.5, src=VB, page=3, evidence='elevation_on_plan',
     quote='(32 28)', confidence=0.7, station_id='concorde', line='M12', check_quote=ELEVATION_VB,
     note="Cote de surface au-dessus de la station Concorde, à droite du profil. Sol IGN du modèle : 32,4.")
fact('dimension', 'diamètre intérieur libre des tubes', 5.0, 'm', res=0.5, sigma=0.5, src=VB, page=3,
     quote='le diamètre intérieur libre est de 5 mètres', confidence=0.9, line='M12',
     proposed_entities=['ouv_m12_traversee_seine_concorde'], note="Vue 41 : « Le tunnel a 5m19 de diamètre intérieur » (calcul du diaphragme) : écart non expliqué.")
fact('dimension', 'pente maximale des tubes', 40, 'mm/m', res=0.5, sigma=0.5, src=VB, page=3,
     quote='Les déclivités maxima sont de 0m04 par mètre.', confidence=0.9, line='M12',
     note='Descente depuis le boulevard Saint-Germain à 0m04, contre-pente de 0m0015 sur 75 m, remontée à 0m033 vers la Concorde (même page).')
fact('dimension', 'rampe de remontée vers la Concorde', 33, 'mm/m', res=0.5, sigma=0.5, src=VB, page=3,
     quote="il remonte à la rampe de 0m033 par mètre jusqu'à", confidence=0.85, line='M12', note='')
fact('dimension', 'longueur moyenne de la traversée (fig. 2)', 540, 'm', res=0.5, sigma=0.5, src=VB, page=3, evidence='elevation_on_plan',
     quote='Longueur moyenne 540 m', confidence=0.7, line='M12', check_quote=ELEVATION_VB,
     note="La Revue électrique (1911, p. 79) dit « 700 m de long environ » pour les tubes : désaccord gardé (fait suivant).")
fact('dimension', 'bouclier : diamètre intérieur, supérieur de 0,10 au diamètre extérieur du tunnel', 5.34, 'm', res=0.005, sigma=0.005,
     src=VB, page=30, quote='de 5m34 de diamètre intérieur, c’est-à-dire de 0m10 supérieur', confidence=0.85, line='M12',
     check_quote='texte_page_pdf (césure « inté¬ rieur » de la couche texte recollée)',
     note="Donne le diamètre extérieur du tube : 5,24 m (déduit), confirmé par la cote « 5.240 » de La Revue électrique 1911 fig. 3.")
fact('floor_level', 'cote du fond du puits de service de la station Université', 21.85, 'm', res=0.005, sigma=0.5, src=VB, page=23,
     quote='à fond, à la cote (21m85), soit à une profondeur de', confidence=0.8, station_id='assemblee_nationale', line='M12',
     note="« Ouvert le 6 avril 1906 à la cote (33m10) … » ; profondeur 11m25 (OCR « llm25 »). Fond de puits de chantier, pas un niveau de l'ouvrage fini. " + DATUM)
fact('floor_level', "cote du sol de la galerie supérieure d'avancement (station Université)", 27.19, 'm', res=0.005, sigma=0.5, src=VB, page=23,
     quote='ce puits fut descendu jusqu’à la cote (27m19), soit jusqu’au', confidence=0.7, station_id='assemblee_nationale', line='M12',
     note='Galerie de chantier dans l\'axe de la station (méthode belge). ' + DATUM)
fact('dimension', 'largeur entre piédroits de la station Université', 13.74, 'm', res=0.005, sigma=0.005, src=VB, page=20,
     quote='sa largeur entre piédroits est de 13m74', confidence=0.9, station_id='assemblee_nationale', line='M12',
     note='Longueur intérieure entre pignons : 75 m (même phrase).')

# La Revue électrique 1911
RE79 = dict(file=RE_TXT, page=79)
fact('depth', 'profondeur générale de la ligne sous le sol (Nord-Sud)', 4, 'm', res=0.5, sigma=2.0, src=RE16, **RE79,
     quote='suit de très près le niveau du sol, de 4 m', confidence=0.6, line='M12',
     note="« … de 4 m au-dessous de lui, sauf à la rencontre des lignes métropolitaines et de l'égout collecteur de Clichy ». Règle générale, sans objet (rail ou extrados) : sert de valeur type entre stations peu profondes.")
fact('depth', 'haut des tubes sous le quai (traversée de la Seine)', 16, 'm', res=0.5, sigma=1.0, src=RE16, **RE79,
     quote='le haut du tube est à 16 m au-dessous du quai', confidence=0.5, line='M12',
     proposed_entities=['ouv_m12_traversee_seine_concorde'],
     check_quote='texte OCR djvu, césure « au-/dessous » recollée',
     note="Quai = quai de la Seine (rive). Incohérent avec Van Bonn (haut du tube au point bas ≈ 16,3, soit environ 17 m sous un quai à 33,5) : ordre de grandeur seulement.")
fact('dimension', 'longueur des tubes', 700, 'm', res=50, sigma=50, src=RE16, **RE79,
     quote='Ces tubes à simple voie de 700 m de long environ', confidence=0.5, line='M12',
     note='Contre 540 m (« longueur moyenne », Van Bonn fig. 2). La Revue compte peut-être les raccordements.')
fact('dimension', 'hauteur du sommet de la voûte au-dessus du rail (tunnels Nord-Sud)', 4.52, 'm', res=0.005, sigma=0.005, src=RE16, **RE79,
     quote='hauteur de 4,52 m au-dessus du niveau du rail au sommet', confidence=0.85, line='M12',
     note="Section courante maçonnée, identique au Métropolitain (6,60 m de largeur au niveau des rails). Pas les stations.")
fact('depth', 'seuil de profondeur des quais imposant des ascenseurs', 12, 'm', res=0.5, sigma=0.5, src=RE16, **RE79,
     quote='lorsque la profondeur des quais dépasse 12 m', confidence=0.8,
     note="Règle de la Ville de Paris citée en 1911 : une station avec ascenseur a donc des quais à plus de 12 m sous le sol (indice pour Abbesses et Lamarck).")
fact('dimension', 'diamètre extérieur des tubes (fig. 3)', 5.24, 'm', res=0.0005, sigma=0.005, src=RE16, file='data/raw/archiveorg_la-revue-electrique-vol-16/vue087.jpg', page=79,
     evidence='elevation_on_plan', quote='Extérieur = 5.240', confidence=0.8, line='M12',
     check_quote='cote lue sur la figure 3 (vue087.jpg, 5 008 x 6 160 px)',
     proposed_entities=['ouv_m12_traversee_seine_concorde'], note='Coupe transversale cotée du tube ; diamètre intérieur coté « 5.000 » (lecture difficile).')
fact('dimension', "distance de l'axe du tube au plan de roulement (fig. 3)", 1.40, 'm', res=0.0005, sigma=0.2, src=RE16,
     file='data/raw/archiveorg_la-revue-electrique-vol-16/vue087.jpg', page=79, evidence='elevation_on_plan',
     quote='1.400', confidence=0.5, line='M12', check_quote='cote lue sur la figure 3 (vue087.jpg), impression empâtée',
     proposed_entities=['ouv_m12_traversee_seine_concorde'],
     note=("Cote verticale entre l'axe horizontal du tube et la ligne du rail. Lue « 1.400 » ; « 1.600 » pas exclu. "
           "Mesure de contrôle sur l'image (preuve mesure_image, non chiffrée ici) : 1,39 m à l'échelle du diamètre 5,24. "
           "Écartement 1.440 coté entre les rails. Sert à la déduction des ancrages v4_x_004 à 006 (rail = dessous + 1,22)."))
fact('floor_level', ORD, None, None, src=RE16, **RE79, quote='passe sous cette ligne, gagne',
     confidence=0.8, station_id='concorde', line='M12', de='st_concorde_m12', to='st_concorde_m1',
     note="Après la remontée de la Seine, à la place de la Concorde « où il y a correspondance avec la ligne 1 », le Nord-Sud passe sous la ligne 1. Concorde Van Bonn vue 2.")
fact('floor_level', ORD, None, None, src=RE16, **RE79, quote='reste de niveau en passant sous la ligne 5',
     confidence=0.7, station_id='pasteur', line='M12', de='st_pasteur_m12', to='st_pasteur_m6',
     note="Boulevard Pasteur : la ligne 5 de 1911 est l'actuelle ligne 6. Le Nord-Sud passe dessous.")
fact('floor_level', ORD, None, None, src=RE16, **RE79, quote='après avoir longé la ligne 4, elle passe au-dessous',
     confidence=0.7, station_id='montparnasse_bienvenue', line='M12', de='st_montparnasse_bienvenue_m12', to='st_montparnasse_bienvenue_m4',
     check_quote='texte OCR djvu, césure recollée',
     note="Boulevard du Montparnasse, entre Montparnasse et Notre-Dame-des-Champs. Concorde avec Wikipédia FR (fait v4_f suivant).")
fact('floor_level', ORD, None, None, src=RE16, **RE79, quote='passe au boulevard Haussmann sous la ligne 3 du Métropolitain',
     confidence=0.7, station_id='saint_lazare', line='M12', de='st_saint_lazare_m12', to='st_saint_lazare_m3',
     note="Entre Madeleine et Saint-Lazare (rue Tronchet / boulevard Haussmann).")
RE82f = dict(file=RE_TXT, page=82)
fact('depth', 'profondeur de la ligne sous la rue du Mont-Cenis (Lamarck - Jules Joffrin)', 5, 'm', res=0.5, sigma=2.5, state='projected',
     src=RE16, **RE82f, quote='du Mont-Cenis, à 5 m seulement au-dessous du sol', confidence=0.5, line='M12',
     note="Projet de 1911 (la section n'était pas ouverte). Objet non dit.")
fact('dimension', 'rampes de Notre-Dame-de-Lorette à la rue Lamarck', 40, 'mm/m', res=5, sigma=5, src=RE16, **RE82f,
     quote='des rampes de 3 à 4 pour 100', confidence=0.7, line='M12',
     check_quote="lue sur l'image vue090.jpg (OCR djvu fautive : « 3 á % pour 100 »)", note='Fourchette 30 à 40 ‰ ; valeur haute portée.')

# IGEDD 2006 (interconnexion RER D)
fact('floor_level', ORD, None, None, src=IGEDD, page=12, quote="la ligne Est-Ouest est située au niveau inférieur de l'ouvrage",
     confidence=0.9, station_id='gare_de_lyon', line='RER D', proposed_entities=['gdl_gare_rer_a', 'gdl_gare_rer_d'],
     de='gdl_gare_rer_a', to='gdl_gare_rer_d',
     note=("Gare de Lyon : RER A au niveau inférieur, voies SNCF (RER D) au niveau « directement supérieur » (fait suivant). "
           "Confirme par écrit l'ordre constaté par l'utilisateur. Aucune valeur de l'écart vertical (« environ 10 m ») n'a été trouvée."))
fact('floor_level', ORD, None, None, src=IGEDD, page=12, quote='disposées autour de deux quais, au niveau directement supérieur',
     confidence=0.9, station_id='gare_de_lyon', line='RER D', proposed_entities=['gdl_gare_rer_d'],
     note="« Les quatre voies SNCF sont disposées autour de deux quais, au niveau directement supérieur. Cet aménagement permet la mise en place d'échanges « quai à quai » de type vertical ». Un seul étage d'écart.")
fact('floor_level', ORD, None, None, src=IGEDD, page=12, quote='Gare du Nord est conçu comme celui de Gare de Lyon',
     confidence=0.4, station_id='paris_gare_du_nord', line='RER B',
     note=("« L'ouvrage de Gare du Nord est conçu comme celui de Gare de Lyon » (schéma de 1976). À Gare du Nord, les "
           "quatre voies RER B et D sont aujourd'hui sur un même niveau (rapport du lot rer : niveau -3) ; la phrase "
           "vise sans doute deux niveaux (quais, mezzanine) : ambigu, confiance faible."))
fact('depth', 'profondeur du tunnel RER D Châtelet - Gare de Lyon', 20, 'm', res=5, sigma=7.0, src=IGEDD, page=18,
     quote='Profondeur du tunnel : 20 mètres', confidence=0.6, line='RER D', proposed_entities=['rer_d_tunnel_chatelet_gare_de_lyon'],
     note="Valeur ronde de fiche de synthèse (2,5 km, mis en service en 1995), objet et repère non dits : résolution 5 m, sigma 5 + 2.")
fact('floor_level', ORD, None, None, src=IGEDD, page=18, quote='situé dans sa majeure partie au même niveau que la ligne A',
     confidence=0.7, line='RER D', proposed_entities=['rer_d_tunnel_chatelet_gare_de_lyon'],
     note="Le tunnel du RER D « passe entre les tunnels existants pour les lignes A et B du RER ».")
fact('floor_level', ORD, None, None, src=IGEDD, page=40, quote='se trouvant au-dessus de la ligne A, remonte dans les alluvions',
     confidence=0.8, station_id='gare_de_lyon', line='RER D', proposed_entities=['rer_d_tunnel_chatelet_gare_de_lyon'],
     note="« seule la section boulevard de la Bastille – Gare de Lyon, se trouvant au-dessus de la ligne A, remonte dans les alluvions anciennes ». Cohérent avec l'étage supérieur de la gare.")

# Wikipedia FR / EN / DE: unquantified vertical orders (lines of the batch)
L12 = wp('fr', 'Ligne 12 du métro de Paris'); L7 = wp('fr', 'Ligne 7 du métro de Paris'); LD = wp('fr', "Ligne D du RER d'Île-de-France")
for cit, sid, ln, de, to, note, src in [
    ("a ses voies basées au niveau inférieur de l'ouvrage", 'gare_de_lyon', 'RER D', 'gdl_gare_rer_a', 'gdl_gare_rer_d',
     "Même information que l'IGEDD 2006 (probablement reprise) : pas un recoupement indépendant.", LD),
    ('cette dernière étant établie plus profondément', 'montparnasse_bienvenue', 'M12', 'st_montparnasse_bienvenue_m12', 'st_montparnasse_bienvenue_m4',
     "« Les points d'arrêt des lignes 4 et 12 sont quasi-alignés, cette dernière étant établie plus profondément. »",
     wp('fr', 'Montparnasse - Bienvenüe (métro de Paris)')),
    ('puis au-dessus de la ligne 10 à laquelle elle donne correspondance', 'sevres_babylone', 'M12', 'st_sevres_babylone_m10', 'st_sevres_babylone_m12',
     'Sèvres - Babylone : la ligne 12 passe au-dessus de la ligne 10, « après un profil en cuvette ».', L12),
    ('en passant au-dessus de la ligne 13', 'montparnasse_bienvenue', 'M12', 'st_montparnasse_bienvenue_m13', 'st_montparnasse_bienvenue_m12',
     'Entre Falguière et Montparnasse, sous le boulevard du Montparnasse.', L12),
    ('Le tracé passe au-dessus du tunnel de la ligne 14', 'madeleine', 'M12', 'st_madeleine_m14', 'st_madeleine_m12',
     'Vers Madeleine (rue Tronchet).', L12),
    ('au-dessus des lignes A et E du RER', 'saint_lazare', 'M12', None, 'st_saint_lazare_m12',
     '« puis passe sous les lignes 3 et 9 et au-dessus des lignes A et E du RER » (entre Madeleine et Saint-Lazare).', L12),
    ('à des niveaux différents à Louis Blanc', 'louis_blanc', 'M7', None, None,
     'Les deux voies de la ligne 7 desservent deux stations à des niveaux différents (station supérieure et inférieure, page de la station).', L7),
    ('le tracé passe au-dessus de la ligne 9 sous la rue Halévy', 'chaussee_d_antin_la_fayette', 'M7', 'st_chaussee_d_antin_la_fayette_m9', 'st_chaussee_d_antin_la_fayette_m7',
     'Entre Chaussée d\'Antin et Opéra.', L7),
    ('le tracé passe au-dessus du tunnel de la ligne 5', 'stalingrad', 'M7', 'st_stalingrad_m5', 'st_stalingrad_m7',
     'Entre Stalingrad et Château-Landon.', L7),
    ('situé au-dessus du tunnel de la ligne 14', 'chatelet', 'M7', 'st_chatelet_m14', 'st_chatelet_m7',
     'Châtelet, Pont Marie, Sully - Morland : la ligne 7 recoupe plusieurs fois la ligne 14 par-dessus.', L7),
    ('aménagé directement sous les quais et voies de la ligne 7', 'chaussee_d_antin_la_fayette', 'M7', None, 'st_chaussee_d_antin_la_fayette_m7',
     'Couloir de correspondance 7-9 sous la ligne 7.', wp('fr', "Chaussée d'Antin - La Fayette (métro de Paris)")),
    ('Unterhalb des Campus wird sie von der Linie 10 überquert', 'jussieu', 'M7', 'st_jussieu_m7', 'st_jussieu_m10',
     'Jussieu : la ligne 10 passe au-dessus de la ligne 7.', wp('de', 'Jussieu (Métro Paris)')),
    ('are at right-angles under the RER C platforms', 'saint_michel_notre_dame', 'RER B', 'smn_gare_rer_b', 'smn_gare_rer_c',
     'Saint-Michel Notre-Dame : quais du RER B sous ceux du RER C, à angle droit, sous la Seine. Sans valeur.',
     wp('en', 'Saint-Michel–Notre-Dame station')),
]:
    fact('floor_level', ORD, None, None, src=src, quote=cit, confidence=0.7, station_id=sid, line=ln, de=de, to=to,
         note=('de = ouvrage inférieur, vers = ouvrage supérieur. ' + note))
fact('floor_level', 'approfondissement de la gare reconstruite', 0.5, 'm', res=0.05, sigma=0.5, src=wp('en', 'Luxembourg station (Paris)'),
     quote='is now situated half a meter deeper than the previous station', confidence=0.4, station_id='luxembourg', line='RER B',
     note='Valeur relative (reconstruction de 1977), sans repère absolu.')
fact('floor_level', ORD, None, None, src=ASI, page=554, quote='se superposent sous le carrefour de ces deux rues', confidence=0.7,
     station_id='louis_blanc', line='M7', check_quote='texte OCR (djvu) de la p. 554',
     note="1907 : au-delà de la station dédoublée Louis Blanc, les quatre voies des lignes 7 et 7 bis « se superposent sous le carrefour » Faubourg-Saint-Martin / La Fayette. Coupe à la bifurcation p. 552-553 (image non téléchargée).")
# DE: same values as existing anchors (not counted again as anchors to avoid duplicates)
fact('depth', 'profondeur des quais', 36, 'm', res=0.5, sigma=1.0, src=wp('de', 'Abbesses (Métro Paris)'),
     quote='zu den rund 36 Meter unter der Oberfläche liegenden Bahnsteigen', confidence=0.5, station_id='abbesses', line='M12',
     note='Même valeur que les ancrages FR/EN du lot m10_m14 : traduction probable, pas un recoupement. Versé en fait, pas en ancrage (doublon).')
fact('depth', "profondeur atteinte par l'ouvrage de la station", 20, 'm', res=0.5, sigma=2.5, src=wp('de', 'Front Populaire (Métro Paris)'),
     quote='Das Gebäude, welches bis in 20 m Tiefe reicht', confidence=0.4, station_id='front_populaire', line='M12',
     note="Même valeur que la page FR (« à 20 m de profondeur ») déjà en ancrage dans m10_m14 ; ici l'objet est le fond de l'ouvrage (radier probable). Versé en fait (doublon).")

# ---------------------------------------------------------------- check and writing
for o in A + F:
    if len(o['quote'].split()) > 12:
        raise SystemExit(f"citation trop longue {o['id']}")
    check(o)
ids = [o['id'] for o in A + F]; assert len(ids) == len(set(ids))
with open(OUT / f'{BATCH}.jsonl', 'w') as f:
    for o in A: f.write(json.dumps(o, ensure_ascii=False) + '\n')
with open(OUT / f'{BATCH}_faits.jsonl', 'w') as f:
    for o in F: f.write(json.dumps(o, ensure_ascii=False) + '\n')
print(len(A), 'anchors', len(F), 'facts')
