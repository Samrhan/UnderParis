"""Builds data/interim/documentalist/gare_de_lyon_equipements_faits.jsonl and checks each quote
against the document text (pymupdf for the PDFs, raw text of the cached HTML pages).
Run from the repository root: .venv/bin/python -I <this script>
"""
import json, re, html, sys
import pymupdf

SRC = {
 'histolab_ratp_per001_196901': ('https://ratp.histolab.fr/uploads/r/null/2/8/5/28552e1919306ccd85f7981a592d1511cd3b0dea6e375f3609b675e88299858f/FRAHRATP_PER001_196901.pdf', 'data/raw/histolab_ratp_per001_196901/FRAHRATP_PER001_196901.pdf'),
 'histolab_ratp_per001_197201': ('https://ratp.histolab.fr/uploads/r/null/b/8/a/b8a85c77621efaf1c812703b92bb629c1a2a847223c641199af076d28bcdaa46/FRAHRATP_PER001_197201.pdf', 'data/raw/histolab_ratp_per001_197201/FRAHRATP_PER001_197201.pdf'),
 'histolab_ratp_per001_197303': ('https://ratp.histolab.fr/uploads/r/null/6/6/9/669d3bfb521960197d79bac6a7c3a4b40aeefd574e4a98958c9153b974dc41a2/FRAHRATP_PER001_197303.pdf', 'data/raw/histolab_ratp_per001_197303/FRAHRATP_PER001_197303.pdf'),
 'histolab_ratp_per001_197406': ('https://ratp.histolab.fr/uploads/r/null/a/8/c/a8cde71c90aaafb28c2844b2885b68bd0a7203fb0771c01b6506b9a55ace43ec/FRAHRATP_PER001_197406.pdf', 'data/raw/histolab_ratp_per001_197406/FRAHRATP_PER001_197406.pdf'),
 'histolab_ratp_per001_197411': ('https://ratp.histolab.fr/uploads/r/null/1/f/f/1ffec63c8ba33f3b6c0bf9ddc3befda072a33fb9391b67b62c8148a1e1bd9730/FRAHRATP_PER001_197411.pdf', 'data/raw/histolab_ratp_per001_197411/FRAHRATP_PER001_197411.pdf'),
 'histolab_ratp_per001_197611': ('https://ratp.histolab.fr/uploads/r/null/5/9/3/59353b451d98686ff827f33a3cdc4268528db97af48893f1c741cf42e5e349f9/FRAHRATP_PER001_197611.pdf', 'data/raw/histolab_ratp_per001_197611/FRAHRATP_PER001_197611.pdf'),
 'histolab_ratp_per001_197709': ('https://ratp.histolab.fr/uploads/r/null/4/e/7/4e7f48db9d10b2a8fee0aec0c035c5ce81bb40c7a80425113781a9c7318f9b9c/FRAHRATP_PER001_197709.pdf', 'data/raw/histolab_ratp_per001_197709/FRAHRATP_PER001_197709.pdf'),
 'histolab_ratp_per001_197711': ('https://ratp.histolab.fr/uploads/r/null/4/3/4/434715e48a856a9bd164516e643503a8480809f5d63b8d9ee0831f746169b8ef/FRAHRATP_PER001_197711.pdf', 'data/raw/histolab_ratp_per001_197711/FRAHRATP_PER001_197711.pdf'),
 'igedd_rer_d_chatelet_gdl_2006': ('https://www.igedd.developpement-durable.gouv.fr/IMG/pdf/RER_D_ChateletGareLyon_cle776cb1-1.pdf', 'data/raw/docs/igedd_rer_d_chatelet_gdl_2006/rapport.pdf'),
 'prefidf_cp_sncfgc_gdl_cote_seine_2025': ('https://www.prefectures-regions.gouv.fr/ile-de-france/irecontenu/telechargement/133019/975830/file/Communiqu%C3%A9%20de%20presse%20SNCF%20Gares%20%26%20Connexions_Gare%20de%20Lyon%20se%20m%C3%A9tamorphose%20c%C3%B4t%C3%A9%20Seine_27.11.pdf', 'data/raw/prefidf_cp_sncfgc_gdl_cote_seine_2025/cp_gdl_cote_seine_27-11.pdf'),
 'paris_concertation_gdl_bercy_2019': ('https://cdn.paris.fr/paris/2020/09/16/07a9f780aecc576d8799f00154565219.pdf', 'data/raw/paris_concertation_gdl_bercy_2019/07a9f780aecc576d8799f00154565219.pdf'),
}
WIKI = {
 'Paris-Gare-de-Lyon': ('https://fr.wikipedia.org/wiki/Paris-Gare-de-Lyon', 'data/raw/wikipedia/fr/Paris-Gare-de-Lyon.html'),
 'Gare de Lyon (métro de Paris)': ('https://fr.wikipedia.org/wiki/Gare_de_Lyon_(m%C3%A9tro_de_Paris)', 'data/raw/wikipedia/fr/Gare de Lyon (métro de Paris).html'),
}


def norm(t):
    t = t.replace('’', "'").replace(' ', ' ').replace(' ', ' ')
    t = re.sub(r'-\s*\n\s*', '', t)          # line break with hyphen
    t = re.sub(r'(\w)- (\w)', r'\1\2', t)      # « passe- relle » (break already flattened)
    t = re.sub(r'\s+', ' ', t)
    return t


_cache = {}
def text(source_id, page, wiki=None):
    if wiki:
        f = WIKI[wiki][1]
        if f not in _cache:
            h = open(f, encoding='utf-8').read()
            h = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)
            _cache[f] = norm(html.unescape(re.sub(r'<[^>]+>', ' ', h)))
        return _cache[f]
    f = SRC[source_id][1]
    d = pymupdf.open(f)
    return norm(d[page - 1].get_text())


def sig(val, res, state, evidence):
    if val is None:
        return None
    s = res
    if state in ('projected', 'unknown'):
        s += 0.10 * abs(val)
    if evidence == 'measured_image':
        s += 0.15 * abs(val)
    return round(s, 2)


F = []
def fact(sid, page, state, type_, quantity, value, unit, res, evidence, quote, conf, note,
         proposed_entities=(), object=None, means=None, de=None, to=None, wiki=None, year=None,
         page_label=None):
    F.append(dict(sid=sid, page=page, state=state, type=type_, quantity=quantity, value=value, unit=unit,
                  res=res, evidence=evidence, quote=quote, conf=conf, note=note,
                  proposed_entities=list(proposed_entities), object=object, means=means, de=de, to=to,
                  wiki=wiki, year=year, page_label=page_label))

H74 = 'histolab_ratp_per001_197406'
H77 = 'histolab_ratp_per001_197709'

# ---------------------------------------------------------------- 1969, ligne 1
fact('histolab_ratp_per001_196901', 13, 'existing', 'dimension',
     "largeur de l'escalier débouchant à l'extrémité aval du quai direction Neuilly (ligne 1)", 4.5, 'm', 0.05, 'text',
     "par un escalier de 4,5 m de large équipé de trois portillons", 0.8,
     "Bulletin RATP janv. 1969 (p. 11 du bulletin). Escalier d'accès principal du quai direction Neuilly, avant l'élargissement de décembre 1968. Trois portillons automatiques.",
     ['gdl_quais_m1'], object='stair', year=1969, means='stair', de='quai M1 direction Neuilly (extrémité aval)', to='accès principal')
fact('histolab_ratp_per001_196901', 13, 'existing', 'dimension',
     "largeur du quai direction Neuilly de la ligne 1 avant élargissement", 7, 'm', 0.5, 'text',
     "Les dispositions du quai, large de 7 m et", 0.75,
     "Largeur avant les travaux achevés le 19 décembre 1968. Désaccord avec la coupe de 1900 (quais de 6,00 m, hgc1900_m1_066, hgc1900_m1_067) : gardé, non tranché (aménagements possibles entre 1900 et 1968).",
     ['gdl_quais_m1'], object='platform', year=1969)
fact('histolab_ratp_per001_196901', 13, 'existing', 'dimension',
     "élargissement du quai direction Neuilly sur l'emplacement de l'ancienne voie extérieure", 3.5, 'm', 0.005, 'text',
     "pour élargir le quai de 3,50 m", 0.8,
     "Travaux terminés le 19 décembre 1968. La largeur obtenue (7 + 3,50 m) n'est pas écrite : non reprise comme valeur. La station comportait à l'origine quatre voies (deux voies de manœuvre extérieures).",
     ['gdl_quais_m1'], object='platform', year=1968)
# ---------------------------------------------------------------- 1972, ligne 1
fact('histolab_ratp_per001_197201', 14, 'existing', 'link',
     "passerelle et escalier desservant le quai direction Pont de Neuilly (ligne 1)", None, None, None, 'text',
     "à côté de la passerelle et de l'escalier qui desservent le quai", 0.7,
     "Bulletin RATP janv.-févr. 1972 : un emplacement libre de 4 m sur 12 m environ, voisin de la passerelle, devient un magasin sur deux niveaux donnant sur le quai et sur la passerelle. Atteste une passerelle au-dessus des voies de la ligne 1 côté quai direction Neuilly.",
     ['gdl_quais_m1', 'gdl_passerelle_m1'], object='footbridge', year=1972, means='passerelle et escalier', de='footbridge', to='quai M1 direction Pont de Neuilly')
# ---------------------------------------------------------------- 1973, programme
fact('histolab_ratp_per001_197303', 15, 'projected', 'link',
     "escaliers mécaniques entre les deux stations superposées (RER et SNCF banlieue)", None, None, None, 'text',
     "De nombreux escaliers mécaniques assureront les intercommunications entre les deux stations superposées", 0.75,
     "Bulletin RATP mars 1973, lot de génie civil de la gare de Lyon. Nombre non écrit (« de nombreux »).",
     ['gdl_quais_rer_a', 'gdl_quais_rer_d'], object='escalier mécanique', year=1973, means='escaliers mécaniques', de='station RER (quai RER A)', to='station SNCF banlieue (quais RER D)')
fact('histolab_ratp_per001_197303', 15, 'projected', 'link',
     "escaliers mécaniques et trottoirs roulants des liaisons salle des échanges - gare grandes lignes et salle des échanges - métro", None, None, None, 'text',
     "escaliers mécaniques et des trottoirs roulants équiperont les liaisons de la salle", 0.7,
     "Vers la gare SNCF (grandes lignes) et vers le métro urbain : ligne 1, ligne 5 alors prévue déviée par la gare de Lyon, future ligne 8 bis sous la rue de Bercy. Lignes 5 et 8 bis non réalisées à cet endroit.",
     ['gdl_salle_echanges_n26', 'gdl_mezzanine_m1'], object='escalier mécanique ; trottoir roulant', year=1973, means='escaliers mécaniques et trottoirs roulants', de='salle des échanges', to='gare grandes lignes ; métro urbain')
# ---------------------------------------------------------------- 1974, projet
fact(H74, 13, 'projected', 'space',
     "mezzanine d'accès au métro urbain (salle de recettes et contrôle) près de la station de la ligne 1, sous le terre-plein de la gare", None, None, None, 'text',
     "mezzanine d'accès au métro urbain formant salle de recettes et contrôle", 0.8,
     "Bulletin RATP juin-août 1974, ouvrage de correspondance a). Le bulletin de sept.-oct. 1974 parle de la « nouvelle salle des billets de la ligne n° 1 » (gdl_eq_015) : même objet probable.",
     ['gdl_mezzanine_m1'], object='mezzanine', year=1974)
fact(H74, 13, 'projected', 'floor_level',
     "position de la mezzanine de la ligne 1 : exactement au-dessus de la station prévue de la ligne 5", None, None, None, 'text',
     "disposée exactement au-dessus de la future station de la ligne n° 5", 0.7,
     "La station de la ligne 5 n'a pas été construite : la mezzanine reste, son niveau n'est pas écrit.",
     ['gdl_mezzanine_m1'], object='mezzanine', year=1974)
fact(H74, 13, 'projected', 'dimension',
     "largeur de la galerie supérieure perpendiculaire aux voies SNCF, en tête des quais", 20, 'm', 0.5, 'text',
     "La galerie supérieure, large de 20 m", 0.7,
     "Deux galeries superposées en tête des quais SNCF de surface : l'inférieure (trottoir roulant de 70 m, hl_079), la supérieure large de 20 m. Valeur jusqu'ici seulement dans la note de hl_079 et dans correspondances_documentees.yaml.",
     ['gdl_galerie_superieure'], object='gallery', year=1974)
fact(H74, 13, 'projected', 'link',
     "galerie supérieure : échanges entre quais SNCF de banlieue de surface (escaliers en tête des quais), métro urbain (par la mezzanine) et ligne régionale (par la salle des échanges)", None, None, None, 'text',
     "grâce à des escaliers à établir en tête des quais", 0.7,
     "La galerie supérieure porte une ligne de barrières délimitant la zone de contrôle SNCF.",
     ['gdl_galerie_superieure', 'gdl_mezzanine_m1', 'gdl_salle_echanges_n26'], object='gallery', year=1974,
     means='stairs', de='quais SNCF de surface (tête des quais)', to='galerie supérieure')
fact(H74, 14, 'projected', 'link',
     "galerie sous l'extrémité du bâtiment de la gare SNCF reliant salle des échanges, quais de banlieue SNCF et grandes lignes", None, None, None, 'text',
     "une galerie assurera la liaison entre la salle des échanges", 0.7,
     "Ouvrage de correspondance c) du projet de 1974. Peut-être l'actuel hall 3 (ancienne salle Méditerranée, gdl_eq_028) : rapprochement supposé, non écrit.",
     ['gdl_galerie_fond_de_gare', 'gdl_salle_echanges_n26'], object='gallery', year=1974,
     means='corridor', de='salle des échanges', to='quais banlieue et grandes lignes SNCF')
fact(H74, 14, 'projected', 'access',
     "accès traversant la rue de Bercy au milieu de la salle des échanges", None, None, None, 'text',
     "comportera en son milieu un accès traversant la rue de Bercy", 0.7,
     "Ouvrage d) du projet de 1974, vers les immeubles entre la rue de Bercy et la Seine. Recoupe hlra_060 (« Accès Bercy » sur la coupe de 1977) ; la position « en son milieu » n'est écrite qu'ici.",
     ['gdl_salle_echanges_n26', 'gdl_acces_bercy_salle'], object='accès', year=1974)
fact(H74, 13, 'projected', 'link',
     "escaliers mécaniques de la salle des échanges desservant les deux stations (RER et SNCF banlieue)", None, None, None, 'text',
     "avec des escaliers mécaniques desservant les deux stations", 0.75,
     "Troisième niveau de l'ouvrage commun dans l'énumération de 1974.",
     ['gdl_salle_echanges_n26', 'gdl_quais_rer_a', 'gdl_quais_rer_d'], object='escalier mécanique', year=1974,
     means='escaliers mécaniques', de='salle des échanges', to='quais RER A ; quais SNCF banlieue (RER D)')
fact(H74, 12, 'projected', 'dimension',
     "longueur inscrite sur le plan au droit de l'ouvrage commun", 225, 'm', 0.5, 'elevation_on_plan',
     "225m", 0.35,
     "Cote écrite sur le plan (page de droite) près du mot « OUVRAGE COMMUN » ; l'objet coté n'est pas lisible dans le texte extrait. Désaccord avec la longueur de 315 m écrite p. 13 (hl_078) : gardée comme mesure d'une partie (quais ou salle ?), objet inconnu. Aucune mesure prise sur le dessin.",
     ['gdl_ouvrage_aile_bercy'], object='ouvrage commun (partie non dite)', year=1974)
# ---------------------------------------------------------------- 1974, contract
fact('histolab_ratp_per001_197411', 33, 'projected', 'link',
     "couloirs et accès reliant la nouvelle salle des billets de la ligne 1 aux ouvrages du fond de gare SNCF, à la station de la ligne 1 et au parvis", None, None, None, 'text',
     "une série de couloirs et d'accès reliant la salle des billets", 0.75,
     "Marché de gros œuvre approuvé le 27 sept. 1974 (accès et intercommunications de la station RER, sous le parvis de la gare). Comprend aussi deux souterrains routiers.",
     ['gdl_mezzanine_m1', 'gdl_galerie_fond_de_gare'], object='corridor', year=1974,
     means='corridors', de='salle des billets de la ligne 1', to='fond de gare SNCF ; quais M1 ; parvis')
# ---------------------------------------------------------------- 1976-1977, chantier et mise en service
fact('histolab_ratp_per001_197611', 16, 'projected', 'link',
     "escaliers mécaniques entre le quai RER et la salle d'échanges (montage en cours, nov. 1976)", None, None, None, 'legend',
     "montages d'escaliers mécaniques entre le quai RER et la salle d'échanges", 0.8,
     "Légende de photo de chantier. Liaison directe quai RER A - salle d'échanges, à travers le niveau SNCF.",
     ['gdl_quais_rer_a', 'gdl_salle_echanges_n26'], object='escalier mécanique', year=1976,
     means='escaliers mécaniques', de='quai RER A', to="salle d'échanges")
fact('histolab_ratp_per001_197711', 13, 'existing', 'link',
     "escalier mécanique reliant la salle d'échanges au niveau des quais RER", None, None, None, 'legend',
     "Escalier mécanique reliant la salle d'échanges au niveau des quais RER", 0.8,
     "Légende de photo (bulletin nov.-déc. 1977, inauguration). Ni nombre ni hauteur.",
     ['gdl_quais_rer_a', 'gdl_salle_echanges_n26'], object='escalier mécanique', year=1977,
     means='escalier mécanique', de="salle d'échanges", to='quais RER A')
fact(H77, 38, 'existing', 'link',
     "liaisons entre les niveaux de la gare RER : escaliers mécaniques et ascenseurs", None, None, None, 'text',
     "assurée essentiellement par des escaliers mécaniques et des ascenseurs", 0.75,
     "Entre les cinq niveaux (hl_038) : quais RER, quais SNCF, salle d'échanges, étage technique, hall d'entrée rue de Bercy.",
     ['gdl_salle_echanges_n26', 'gdl_quais_rer_a', 'gdl_quais_rer_d', 'gdl_aile_bercy_n33'], object='escalier mécanique ; ascenseur', year=1977)
fact(H77, 49, 'projected', 'link',
     "appareils élévateurs de Gare de Lyon dont l'installation est reportée à 1981 (arrivée des lignes SNCF de banlieue en souterrain)", 11, 'devices', 0.5, 'text',
     "et onze à Gare de Lyon", 0.75,
     "Sur les appareils du tableau p. 47 du bulletin (hlra_064 : 38 escaliers mécaniques type intérieur, 6, 3). Le type des onze appareils n'est pas dit.",
     ['gdl_quais_rer_d'], object='escalier mécanique ou ascenseur', year=1977)
fact(H77, 50, 'projected', 'link',
     "nombre de trottoirs roulants prévus dans un couloir d'intercommunication de Gare de Lyon", 3, 'sidewalks', 0.5, 'text',
     "Trois trottoirs roulants sont prévus à Gare de Lyon dans un couloir", 0.8,
     "Longueur « 80 m environ » : hl_049 (même phrase suivante). Le bulletin de 1974 ne parlait que d'un trottoir de 70 m (hl_079). Installation liée à l'arrivée des lignes SNCF de banlieue en souterrain. Le tableau p. 47 donne 3 en dernière colonne pour Gare de Lyon (hlra_064).",
     ['gdl_galerie_inferieure'], object='trottoir roulant', year=1977, means='trottoirs roulants')
fact(H77, 53, 'projected', 'link',
     "essai envisagé d'un trottoir accéléré TRAX dans un couloir de la station Gare de Lyon", None, None, None, 'text',
     "un tel appareil de type TRAX, dans l'un des couloirs", 0.6,
     "Intention de 1977. Les bulletins de 1982 placent ensuite le prototype TRAX dans le couloir RATP-SNCF d'Invalides : rien n'indique qu'il ait été posé à Gare de Lyon.",
     [], object='trottoir accéléré', year=1977)
fact(H77, 85, 'existing', 'floor_level',
     "niveau du parvis où sont placés les aérocondenseurs de la centrale de froid", 38.65, 'm (NGF probable)', 0.005, 'text',
     "Les aérocondenseurs sont placés sur le parvis au niveau 38,65", 0.6,
     "Repère non écrit sur cette page ; les autres cotes du même bulletin sont dites NGF (hl_040 à hl_042). Le chiffre est proche du nom « N38 / allée de Bercy » des documents SNCF de 2023 (rer_a_gdl_vdf_003) : rapprochement non écrit.",
     ['gdl_allee_bercy_n38'], object='parvis (dalle)', year=1977)
fact(H77, 93, 'existing', 'floor_level',
     "nombre de niveaux souterrains superposés de l'ouvrage Gare de Lyon", 4, 'floor_levels', 0.5, 'text',
     "constituée de quatre niveaux souterrains superposés", 0.7,
     "De bas en haut : quais RER, quais SNCF, salle des échanges, niveau technique. Désaccord de décompte : 5 niveaux p. 36 du même bulletin (hl_038, hall compris), 6 niveaux en 1974 (hl_078, bâtiments éventuels compris), six niveaux de sous-sol en 2023 (campagne_rer_a_028). Gardés tous.",
     ['gdl_ouvrage_aile_bercy'], object='ouvrage commun', year=1977)
fact(H77, 94, 'existing', 'link',
     "couloirs de liaison sous le fond de gare et salle des billets de la ligne 1 (maquette de 1977)", None, None, None, 'legend',
     "les couloirs de liaison sous le fond de gare", 0.65,
     "Légende de la maquette au 1/150 : à côté de l'ouvrage commun RATP-SNCF, la salle des billets de la ligne 1 et les couloirs de liaison sous le fond de gare.",
     ['gdl_mezzanine_m1', 'gdl_galerie_fond_de_gare'], object='corridor', year=1977)
# ---------------------------------------------------------------- 2006, IGEDD
fact('igedd_rer_d_chatelet_gdl_2006', 12, 'existing', 'link',
     "échanges verticaux quai à quai entre RER A (niveau inférieur) et quais SNCF (niveau directement supérieur)", None, None, None, 'text',
     "mise en place d'échanges « quai à quai » de type vertical", 0.7,
     "Ordre des niveaux déjà v4_f_026, v4_f_027. Ici : le principe de correspondance quai à quai par liaisons verticales.",
     ['gdl_quais_rer_a', 'gdl_quais_rer_d'], object='liaison verticale', year=2006, means='liaisons verticales', de='quai RER A', to='quais RER D')
# ---------------------------------------------------------------- Wikipedia FR (cached pages)
fact('wikipedia_fr', None, 'existing', 'link',
     "accès en milieu de quai de la ligne 14 rejoignant la passerelle au-dessus des voies, qui débouche dans la salle d'échanges du RER", None, None, None, 'text',
     "Ce nouvel accès rejoint la passerelle existante au-dessus des voies", 0.65,
     "Page « Gare de Lyon (métro de Paris) ». Accès financé par le STIF en 2009, mis en service le 16 décembre 2011 selon la page. La passerelle est aussi appelée accès « Maison de la RATP » / « rue de Bercy ».",
     ['gdl_quais_m14', 'gdl_passerelle_m14', 'gdl_salle_echanges_n26'], object='footbridge', year=2011,
     means='escalier (non dit) et passerelle', de='quai M14 (milieu)', to="salle d'échanges du RER", wiki='Gare de Lyon (métro de Paris)')
fact('wikipedia_fr', None, 'existing', 'access',
     "accès n° 13 « Rue Van Gogh » : un escalier mécanique montant et un descendant", 2, 'escaliers mécaniques', 0.5, 'text',
     "1 escalator montant débouchant au 203, rue de Bercy", 0.6,
     "Page « Gare de Lyon (métro de Paris) » : 1 montant (203, rue de Bercy), 1 descendant (face au 205). Hauteur non écrite.",
     ['gdl_acces_van_gogh'], object='escalier mécanique', year=None, means='escaliers mécaniques', de='rue de Bercy', to='souterrain (niveau non dit)',
     wiki='Gare de Lyon (métro de Paris)')
fact('wikipedia_fr', None, 'existing', 'space',
     "hall 3, ancienne salle Méditerranée, reliant la gare grandes lignes à la gare souterraine", None, None, None, 'text',
     "salle Méditerranée, qui relie la gare grandes lignes à la gare souterraine", 0.7,
     "Page « Paris-Gare-de-Lyon ».",
     ['gdl_hall3'], object='hall', wiki='Paris-Gare-de-Lyon')
fact('wikipedia_fr', None, 'existing', 'floor_level',
     "hall 3 situé en dessous des voies du hall 1, perpendiculairement, donnant accès au début des voies du hall 2", None, None, None, 'text',
     "situé en dessous de façon perpendiculaire aux voies du « hall 1", 0.65,
     "Page « Paris-Gare-de-Lyon ». « En dessous » du niveau des voies de surface (N38) ; le niveau exact n'est pas écrit (niveau rue de Bercy N33 probable, non écrit).",
     ['gdl_hall3', 'gdl_allee_bercy_n38'], object='hall', wiki='Paris-Gare-de-Lyon')
fact('wikipedia_fr', None, 'existing', 'floor_level',
     "position de la station de la ligne 1 : sous le boulevard Diderot au nord-est, à l'opposé de la ligne 14 et de la gare souterraine", None, None, None, 'text',
     "sous le boulevard Diderot au nord-est, à l'opposé de la ligne 14", 0.75,
     "Page « Paris-Gare-de-Lyon » : la gare souterraine (RATP et SNCF) est sous la rue de Bercy au sud-ouest. Donne le sens de la traversée M1 - RER/M14 sous la gare.",
     ['gdl_quais_m1', 'gdl_quais_m14'], object='station', wiki='Paris-Gare-de-Lyon')
# ---------------------------------------------------------------- 2025, press release (prefecture copy)
fact('prefidf_cp_sncfgc_gdl_cote_seine_2025', 1, 'projected', 'link',
     "nouvelles liaisons verticales gare de surface - salle d'échange RER/Métro : un escalier fixe et un double escalier mécanique", 2, 'links', 0.5, 'text',
     "un escalier fixe et un double escalier mécanique", 0.85,
     "Communiqué SNCF Gares & Connexions (daté du 21 janvier 2025 en tête, mis en ligne le 27 novembre 2025). Précise le « deux nouvelles circulations verticales » de 2023 (apport_gares_poles_gdl_010) : l'une est un escalier fixe, l'autre un double escalier mécanique. Travaux 2025-2029.",
     ['gdl_escaliers_salle_rue', 'gdl_salle_echanges_n26', 'gdl_aile_bercy_n33'], object='escalier fixe ; escalier mécanique double', year=2025,
     means='escalier fixe ; double escalier mécanique', de='gare de surface (niveau rue de Bercy)', to="salle d'échange RER/Métro")
fact('prefidf_cp_sncfgc_gdl_cote_seine_2025', 4, 'projected', 'space',
     "espaces souterrains RATP réaménagés pour 2032, connectés à la rue de Bercy dès 2029", None, None, None, 'text',
     "les espaces souterrains qui seront réaménagés pour 2032 (MOA RATP)", 0.8,
     "Suite de la phrase : « et connectés à la rue de Bercy dès 2029 ». Recoupe apport_gares_poles_gdl_014 (réaménagement d'ensemble de la zone RATP).",
     ['gdl_salle_echanges_n26'], object="salle d'échanges", year=2025)
fact('prefidf_cp_sncfgc_gdl_cote_seine_2025', 4, 'projected', 'dimension',
     "surface de nouveaux espaces entièrement dédiés à la circulation des voyageurs", 2000, 'm2', 0.5, 'text',
     "2 000 m² de nouveaux espaces entièrement dédiés à la circulation", 0.7,
     "Désaccord de périmètre, gardé : 8 200 m² « sous la dalle » (2023, apport_gares_poles_gdl_008) et 3 000 m² de circulation voyageurs (2019, gdl_eq_038). Les trois chiffres ne mesurent pas la même chose.",
     ['gdl_aile_bercy_n33'], object='espaces de circulation (niveau rue de Bercy)', year=2025)
fact('prefidf_cp_sncfgc_gdl_cote_seine_2025', 2, 'projected', 'link',
     "nouvel escalier entre le niveau rue de Bercy et l'allée de Bercy sur la dalle", None, None, None, 'text',
     "renforcée par la construction d'un escalier", 0.7,
     "« La liaison avec l'allée de Bercy, située sur la dalle, sera également renforcée par la construction d'un escalier ».",
     ['gdl_allee_bercy_n38', 'gdl_aile_bercy_n33'], object='stair', year=2025, means='stair', de='niveau rue de Bercy', to='allée de Bercy (dalle)')
# ---------------------------------------------------------------- 2019, concertation
fact('paris_concertation_gdl_bercy_2019', 4, 'projected', 'link',
     "deux nouveaux accès pour les circulations verticales entre modes de transport", 2, 'accès', 0.5, 'text',
     "Deux nouveaux accès pour améliorer les circulations verticales", 0.65,
     "Dépliant de concertation (27 mai - 8 juillet 2019 ; SNCF G&C, RATP, Ville de Paris). Projet antérieur à celui de 2023-2025 (deux liaisons verticales).",
     ['gdl_escaliers_salle_rue'], object='circulations verticales', year=2019)
fact('paris_concertation_gdl_bercy_2019', 4, 'projected', 'link',
     "ouverture de deux trémies existantes", 2, 'trémies', 0.5, 'text',
     "Ouverture de deux trémies existantes pour plus de confort et de lumière", 0.65,
     "Recoupe paris_requalification_gdl_2022 (deux trémies nouvelles et deux revues, rer_de_041) ; ici seulement l'ouverture de deux trémies existantes. Ce qu'elles relient n'est pas dit (salle d'échanges - niveau rue probable).",
     ['gdl_salle_echanges_n26', 'gdl_aile_bercy_n33'], object='trémie', year=2019)
fact('paris_concertation_gdl_bercy_2019', 4, 'projected', 'floor_level',
     "lumière naturelle depuis la façade rue de Bercy jusqu'à la salle d'échanges", None, None, None, 'text',
     "se diffusera au sein de la gare jusqu'à la salle d'échanges", 0.5,
     "Suppose des trémies ouvertes entre le niveau rue et la salle d'échanges ; le texte ne dit pas lesquelles.",
     ['gdl_salle_echanges_n26', 'gdl_aile_bercy_n33'], object='trémie', year=2019)
fact('paris_concertation_gdl_bercy_2019', 4, 'projected', 'dimension',
     "surface de circulation voyageurs du projet de 2019", 3000, 'm2', 0.5, 'text',
     "3 000 M² DE CIRCULATION VOYAGEURS", 0.55,
     "Chiffre clé du projet 2019. Désaccord de périmètre avec 2 000 m² (2025, gdl_eq_033) et 8 200 m² (2023).",
     ['gdl_aile_bercy_n33'], object='espaces de circulation', year=2019)
fact('paris_concertation_gdl_bercy_2019', 4, 'existing', 'space',
     "passerelle située face au hall 3 (suppression envisagée en 2019)", None, None, None, 'text',
     "La suppression de la passerelle, située face au Hall 3", 0.6,
     "Existence de la passerelle en 2019 ; sa suppression « pourrait être envisagée ». Niveau non dit.",
     ['gdl_passerelle_hall3', 'gdl_hall3'], object='footbridge', year=2019)
fact('paris_concertation_gdl_bercy_2019', 4, 'projected', 'space',
     "nouvelle galerie commerciale et de services entre la galerie Diderot et le hall 3", None, None, None, 'text',
     "services entre la galerie Diderot et le Hall 3", 0.6,
     "Donne l'ordre en plan galerie Diderot - hall 3 le long de la rue de Bercy (niveau rue de Bercy probable, non écrit).",
     ['gdl_galerie_diderot', 'gdl_hall3', 'gdl_aile_bercy_n33'], object='gallery', year=2019)


def main():
    out, ok_all = [], True
    for i, f in enumerate(F, 1):
        fid = f'gdl_eq_{i:03d}'
        sid = f['sid']
        if f['wiki']:
            url, file = WIKI[f['wiki']]
            t = text(sid, None, f['wiki'])
        else:
            url, file = SRC[sid]
            t = text(sid, f['page'])
        cit = norm(f['quote'])
        ok = cit in t
        nmots = len(f['quote'].split())
        if not ok or nmots > 12:
            ok_all = False
            print('ECHEC', fid, ok, nmots, f['quote'], file=sys.stderr)
        val = f['value']
        res = f['res']
        out.append({
            'id': fid, 'source_id': sid, 'source_url': url, 'file': file,
            'page': f['page'] if not f['wiki'] else 'page HTML « ' + f['wiki'] + ' »',
            'state': f['state'], 'type': f['type'], 'entities': [], 'proposed_entities': f['proposed_entities'],
            'quantity': f['quantity'], 'value': val, 'unit': f['unit'],
            'resolution': res, 'sigma': sig(val, res, f['state'], f['evidence']) if val is not None else None,
            'evidence': f['evidence'], 'type_evidence': f['evidence'], 'quote': f['quote'], 'verified_quote': ok,
            'means': f['means'], 'from': f['from'], 'to': f['to'], 'confidence': f['conf'], 'note': f['note'],
            'station_id': 'gare_de_lyon', 'hub': 'gare_de_lyon', 'measured_object': f['object'], 'year': f['year'],
        })
    with open('data/interim/documentalist/gare_de_lyon_equipements_faits.jsonl', 'w', encoding='utf-8') as fh:
        for o in out:
            fh.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(len(out), 'faits ; citations toutes vérifiées :', ok_all)


main()
