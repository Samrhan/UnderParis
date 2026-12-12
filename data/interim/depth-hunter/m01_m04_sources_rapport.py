# -*- coding: utf-8 -*-
"""Writes the source declaration and the report of the Depth Hunter, batch m01_m04."""
import json, os, glob, yaml
RAC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/'
RAW = RAC + 'data/raw/'
HERE = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(HERE + '/m01_m04_bilan.json'))
DATE = '2026-12-12'

def sha(rel):
    p = RAW + rel + '.sha256'
    return open(p).read().split()[0] if os.path.exists(p) else None

def files(rep, rationale='*'):
    out = []
    for f in sorted(glob.glob(RAW + rep + '/' + rationale)):
        if f.endswith(('.sha256', '.meta.json')):
            continue
        out.append({'display_name': os.path.basename(f), 'sha256': sha(rep + '/' + os.path.basename(f))})
    return out

PD = 'domaine public (statut archive.org : NOT_IN_COPYRIGHT)'
def ao(ident, title, main, note, license=PD, rep='oui (ouvrage du domaine public ; numérisation Google/archive.org)', usage=True):
    d = 'archiveorg_' + ident
    return {'id': d, 'title': title, 'url': 'https://archive.org/details/' + ident, 'format': 'texte OCR (djvu.txt), PDF image, images de pages (JPEG)',
            'license': license, 'republishable': rep, 'date': DATE, 'sha256': sha(d + '/' + main), 'access': 'ok', 'access_state': 'ok',
            'file': f'data/raw/{d}/{main}', 'files': files(d), 'usage': 'ancrages et faits' if usage else 'consultée, aucune valeur retenue', 'note': note}

def wiki(lg, note, n):
    return {'id': 'wikipedia_' + lg, 'title': f'Wikipédia ({lg}) : pages des stations et des lignes 1, 2, 3, 3 bis et 4 (pages /wiki/ seulement)',
            'url': f'https://{lg}.wikipedia.org/wiki/', 'format': 'HTML', 'license': 'CC BY-SA 4.0', 'republishable': "oui (attribution, partage à l'identique)",
            'date': DATE, 'sha256': None, 'access': 'ok', 'access_state': 'ok', 'file': f'data/raw/wikipedia/{lg}/',
            'note': f"{n} pages en cache ; une empreinte .sha256 par page à côté de chaque fichier. " + note}

n = lambda lg: len(glob.glob(RAW + f'wikipedia/{lg}/*.html'))
sources = [
 wiki('fr', "Déjà en cache avant ce lot (aucun retéléchargement). Ancrages Cité, Barbara, Bagneux, ligne 3 bis ; pentes et mentions « à fleur de sol ».", n('fr')),
 wiki('en', "Déjà en cache. Aucune valeur propre au lot (fourchette 19-25 m de la ligne 3 bis traduite du français ; RER A à Étoile).", n('en')),
 wiki('de', "Pages des stations du lot et des lignes téléchargées par ce lot (une requête toutes les 2 s). Ancrages Cité (19,83 m), Saint-Michel (15,4 m), Porte des Lilas.", n('de')),
 wiki('it', "Pages des stations du lot téléchargées par ce lot. Un ancrage (Cité, 20 m).", n('it')),
 wiki('es', "Pages des stations du lot téléchargées par ce lot. Un ancrage (Cité, plus de 20 m).", n('es')),
 wiki('nl', "Pages des stations du lot téléchargées par ce lot. Un ancrage (Barbara, 25 m) ; RER A à Étoile.", n('nl')),
 wiki('ru', "Pages des stations du lot téléchargées par ce lot. Champs de profondeur des infoboîtes vides : aucune valeur.", n('ru')),
 ao('lechemindefermt01biengoog', "J. Hervieu (préface F. Bienvenüe), Le chemin de fer métropolitain municipal de Paris, t. I (ligne 1, circulaire Nord), Béranger, 1903", 'lechemindefermt01biengoog.pdf',
    "PDF sans couche texte : page PDF = page imprimée + 19. Valeurs relues sur les images de pages (p. 90, 91, 124, 134, 166, 183, 207). Planches de profils en long (pl. IV, XIV) non numérisées lisiblement."),
 ao('lechemindefermt00biengoog', "J. Hervieu, Le chemin de fer métropolitain municipal de Paris, t. II (circulaire Sud, ligne 3), Béranger, 1908", 'lechemindefermt00biengoog.pdf',
    "Pagination irrégulière (p. 346 = page 399 du PDF, p. 354 = page 409). Valeurs relues sur image : p. 346, 354 ; l'OCR lit mal certains chiffres (16,52 lu 46,32)."),
 ao('lemtropolitaind00bietgoog', "L. Biette, Le métropolitain de Paris, 1906", 'lemtropolitaind00bietgoog.pdf', "Page PDF = page imprimée + 10. Valeurs relues sur image : p. 42, 43, 53."),
 ao('mmoires92frangoog', "Mémoires et compte rendu des travaux de la Société des ingénieurs civils de France, 1905 (vol. 1) : travaux du Métropolitain, traversée sous la Seine", 'mmoires92frangoog_djvu.txt',
    "Texte OCR complet ; pages relues sur image : p. 408 (n419), 419 (n430), 420 (n431), 426 (n437), 911 (n926), 912 (n927). Le feuillet n436 est une planche."),
 ao('comptesrendusde22sessgoog', "F. Bienvenüe, « Le chemin de fer métropolitain municipal de Paris », Association française pour l'avancement des sciences, comptes rendus de la session de Paris, séance du 4 août 1900 (p. 309 et suivantes)", 'comptesrendusde22sessgoog_djvu.txt',
    "Texte OCR complet ; pages relues sur image : p. 314 (n328), 315 (n329), 318 (n332), 319 (n333). Les cotes de nappe et de fond de fouille des pages suivantes ne sont lues qu'en OCR."),
 ao('geniecivil4819unse', "Le Génie civil, t. XLVIII (novembre 1905 - avril 1906) : A. Dumas, « Traversée de la Seine par la ligne métropolitaine n° 4 » (p. 65-72)", 'geniecivil4819unse_djvu.txt',
    "Texte OCR médiocre ; pages relues sur image : p. 68 (n89), 69 (n90), 70 (n91), 71 (n92), 72 (n93). Aucun statut de droits dans les métadonnées : licence inconnue donc non republiable par règle (publication de 1905-1906, vraisemblablement dans le domaine public).",
    license='inconnue (aucun statut dans les métadonnées archive.org)', rep='non'),
 {'id': 'drieat_m4_dossier_presse', 'title': "RATP, dossier de presse « Prolongement de la ligne 4 à Bagneux », 13 janvier 2022 (12 p.)",
  'url': 'https://www.drieat.ile-de-france.developpement-durable.gouv.fr/IMG/pdf/dossier_presse.pdf', 'format': 'PDF (couche texte)', 'license': 'unknown', 'republishable': 'non',
  'date': DATE, 'sha256': sha('docs/drieat_m4_dossier_presse/dossier_presse.pdf'), 'access': 'ok', 'access_state': 'ok', 'file': 'data/raw/docs/drieat_m4_dossier_presse/dossier_presse.pdf',
  'usage': 'ancrages et faits', 'note': "Profondeur de quai de Barbara (20 m) et de Bagneux - Lucie Aubrac (8 m), p. 5 ; tunnel entre 15 et 25 m, p. 4."},
 {'id': 'aftes_pl4_2022', 'title': "AFTES, présentation du prolongement de la ligne 4 (2022, 41 diapositives)",
  'url': 'https://www.aftes.fr/wp-content/uploads/2022/10/presentation-pl4-aftes-2022.pdf', 'format': 'PDF (couche texte)', 'license': 'unknown', 'republishable': 'non',
  'date': DATE, 'sha256': sha('docs/aftes_pl4_2022/presentation-pl4-aftes-2022.pdf'), 'access': 'ok', 'access_state': 'ok', 'file': 'data/raw/docs/aftes_pl4_2022/presentation-pl4-aftes-2022.pdf',
  'usage': 'ancrages et faits', 'note': "Quais de la station « Verdun Sud » (Barbara) à 25 m, diapositive 25 ; 30 m de dénivelé M4/M15 à Bagneux, diapositive 12."},
 ao('mmoires69frangoog', "Mémoires de la Société des ingénieurs civils de France, 1899 (vol. 2)", 'mmoires69frangoog_djvu.txt', "Consulté (texte OCR) : aucune cote de station du lot.", usage=False),
 ao('le-chemin-de-fer-metropolitain-de-paris-1931', "Le chemin de fer métropolitain de Paris (brochure, 1931)", 'LeCheminDeFerMetropolitainDeParis-1931orig_djvu.txt', "Consulté : aucune profondeur.", license='unknown', rep='non', usage=False),
 ao('biostor-269569', "S. Meunier, « Intérêt géologique des travaux du métropolitain de Paris », 1906", 'biostor-269569_djvu.txt', "Consulté : aucune cote utile.", license='CC BY-NC 3.0', rep='oui (attribution, usage non commercial)', usage=False),
 ao('la-revue-electrique-vol-14', "La Revue électrique, vol. 14", 'La Revue Électrique vol 14_djvu.txt', "Consulté : rien d'utile.", license='unknown', rep='non', usage=False),
 ao('laroussemensueli02auguoft', "Larousse mensuel illustré, t. 2 (1907)", 'laroussemensueli02auguoft_djvu.txt', "Consulté : rien d'utile.", license='unknown', rep='non', usage=False),
 ao('encyclopedie-municipale-de-la-ville-de-paris', "Encyclopédie municipale de la Ville de Paris (1902)", "Encyclopédie_municipale_de_la_ville_[...]Aïtoff_David_bpt6k37013m_djvu.txt", "Consulté : rien d'utile.", license='unknown', rep='non', usage=False),
 {'id': 'archiveorg_recherche', 'title': "archive.org : résultats de recherche (catalogue et plein texte) ayant servi à trouver les ouvrages", 'url': 'https://archive.org/advancedsearch.php',
  'format': 'JSON', 'license': 'sans objet (résultats de recherche)', 'republishable': 'non', 'date': DATE, 'sha256': None, 'access': 'ok', 'access_state': 'ok', 'file': 'data/raw/archiveorg_recherche/',
  'files': files('archiveorg_recherche'), 'usage': 'repérage seulement', 'note': "Requêtes sans aucune donnée du projet ni de l'utilisateur ; robots.txt d'archive.org respecté (seuls /control/ et /report/ sont interdits)."},
 {'id': 'structurae', 'title': "Structurae : fiches « Cité Metro Station », « Traversée sous-fluviale de Météor », « Tunnel sous-fluvial des Invalides »", 'url': 'https://structurae.net/en/structures/cite-metro-station',
  'format': 'HTML', 'license': 'unknown', 'republishable': 'non', 'date': DATE, 'sha256': sha('structurae/cite-metro-station.html'), 'access': 'ok', 'access_state': 'ok', 'file': 'data/raw/structurae/',
  'files': files('structurae'), 'usage': 'consultée, aucune valeur retenue', 'note': "La fiche de la station Cité ne donne aucune profondeur."},
 # --- sources inaccessibles (aucun contournement)
 {'id': 'ratp_fr', 'title': 'Site ratp.fr (pages de stations, communiqués)', 'url': 'https://www.ratp.fr/', 'format': 'HTML', 'license': 'unknown', 'republishable': 'non', 'date': DATE, 'sha256': None,
  'access': 'inaccessible', 'access_state': 'inaccessible', 'file': None, 'note': "HTTP 403 pour le client du projet. Non contourné."},
 {'id': 'info_gouv_fr', 'title': 'info.gouv.fr (communiqués sur le prolongement de la ligne 4)', 'url': 'https://www.info.gouv.fr/', 'format': 'HTML', 'license': 'Licence Ouverte (probable)', 'republishable': 'non', 'date': DATE, 'sha256': None,
  'access': 'inaccessible', 'access_state': 'inaccessible', 'file': None, 'note': "HTTP 403. Non contourné."},
 {'id': 'iledefrance_mobilites_fr', 'title': 'Site iledefrance-mobilites.fr (pages projets)', 'url': 'https://www.iledefrance-mobilites.fr/', 'format': 'HTML', 'license': 'unknown', 'republishable': 'non', 'date': DATE, 'sha256': None,
  'access': 'inaccessible', 'access_state': 'inaccessible', 'file': None, 'note': "robots.txt renvoie 403 : hôte tenu pour fermé."},
 {'id': 'gallica_bnf', 'title': 'Gallica (BnF) : Le Génie civil, profils en long du Métropolitain, Hervieu', 'url': 'https://gallica.bnf.fr/', 'format': 'images, PDF', 'license': 'domaine public / conditions BnF', 'republishable': 'non', 'date': DATE, 'sha256': None,
  'access': 'inaccessible', 'access_state': 'inaccessible', 'file': None, 'note': "robots.txt renvoie 403 : hôte tenu pour fermé. Les planches de profils en long (Hervieu pl. IV, XIV, XXXVII ; Le Génie civil t. 48 pl. V) y seraient lisibles."},
 {'id': 'cnum_cnam', 'title': 'CNUM (Cnam) : Hervieu, Le chemin de fer métropolitain municipal de Paris (avec planches)', 'url': 'https://cnum.cnam.fr/', 'format': 'images, PDF', 'license': 'unknown', 'republishable': 'non', 'date': DATE, 'sha256': None,
  'access': 'inaccessible', 'access_state': 'inaccessible', 'file': None, 'note': "robots.txt : « Disallow: /PDF/ » et pages de visionneuse dans un fichier aux groupes mal formés ; lu de façon prudente comme une interdiction (choix consigné)."},
 {'id': 'madeleine_bastille_meteor', 'title': "J. Tricoire, Un siècle de métro en 14 lignes / « Du Madeleine-Bastille à Météor » (ouvrages imprimés)", 'url': 'https://archive.org/', 'format': 'livre (prêt numérique)', 'license': 'droits réservés', 'republishable': 'non', 'date': DATE, 'sha256': None,
  'access': 'inaccessible', 'access_state': 'inaccessible', 'file': None, 'note': "Prêt numérique soumis à un compte : non consulté."},
]
header = """# Sources declared by the Depth Hunter, batch m01_m04 (metro 1, 2, 3, 3 bis, 4). Consulted: 2026-12-12.
# Sources already declared elsewhere and reused without downloading again: archiveorg_soyer_profil_geol_m1 (Soyer 1934, facts on
# Château de Vincennes) and igedd_ae_m4_2011 (no depth), both in documentaliste_poles.yaml.
# wikipedia_fr, wikipedia_en, wikipedia_de are also declared by the m05_m09 and m10_m14 batches (same identifiers, same directory).
# acces: ok / inaccessible (robots.txt, server refusal or account required). No circumvention.
"""
os.makedirs(RAC + 'data/interim/new_sources', exist_ok=True)
with open(RAC + 'data/interim/new_sources/chasseur_m01_m04.yaml', 'w', encoding='utf-8') as f:
    f.write(header)
    yaml.safe_dump({'sources': sources}, f, allow_unicode=True, sort_keys=False, width=150)

# ------------------------------------------------------------------ rapport
pl = B['by_line']
L = []
L.append("# Chasseur de profondeurs — lot m01_m04 (métro 1, 2, 3, 3 bis, 4)\n")
L.append("Date : 2026-12-12. Sorties : `data/interim/chasseur-profondeurs/m01_m04.jsonl` (ancrages), `data/interim/chasseur-profondeurs/m01_m04_faits.jsonl` (faits), `data/interim/new_sources/chasseur_m01_m04.yaml` (sources). Scripts de construction : `data/interim/chasseur-profondeurs/m01_m04_construire.py` puis `m01_m04_sources_rapport.py` (les valeurs et citations y sont saisies à la main, le script contrôle et écrit).\n")
L.append("## Ce qui a été fait\n")
L.append("- Caches d'abord : Wikidata (P4511 et P2044 : **aucune valeur pour aucune des 100 stations du lot**, soit 108 couples station-ligne), pages Wikipédia FR et EN des stations et des cinq lignes (balayage par mots-clés puis lecture).")
L.append("- Pages Wikipédia DE, RU, IT, ES, NL des stations du lot téléchargées (pages `/wiki/` seulement, une requête toutes les 2 s, empreintes SHA-256).")
L.append("- Recherche de documents : archive.org (catalogue et plein texte) a livré les ouvrages techniques d'époque : Hervieu 1903 et 1908, Biette 1906, Mémoires de la Société des ingénieurs civils 1905, communication de Bienvenüe au congrès AFAS de 1900, Le Génie civil t. 48 (1905-1906). Pour le prolongement sud de la ligne 4 : dossier de presse RATP (2022) et présentation AFTES (2022).")
L.append("- Les PDF Google n'ont pas de couche texte et l'OCR est bruité : chaque valeur d'ancrage tirée de ces ouvrages a été relue sur l'image de la page (champ `verification_quote` = `image_page`). Les citations Wikipédia et PDF à couche texte sont contrôlées automatiquement contre le texte en cache.\n")
L.append("## Volumes\n")
L.append(f"- Ancrages : **{B['anchors_total']}** lignes, dont {B['anchors_station']} rattachées à une station (`carried` = `station`) et {B['anchors_tunnel']} points de tunnel entre deux stations (`carried` = `tunnel`, `station_id` nul, champs `between` et `place`).")
L.append(f"- Faits : **{B['facts']}** (pentes et rampes, cotes de nappe, de sol et de fond de fouille, gabarits types, dimensions, ordres verticaux, mentions « à fleur de sol » et « en viaduc » sans valeur).")
L.append(f"- Vérification des citations (ancrages + faits) : " + ", ".join(f"{k} : {v}" for k, v in B['verif'].items()) + ".\n")
L.append("| Ligne | Ancrages de station | Points de tunnel | Stations avec valeur / stations du lot |")
L.append("|---|---|---|---|")
for l, d in pl.items():
    L.append(f"| {l} | {d['station']} | {d['tunnel']} | {d['stations_with_value']} / {d['stations_of_batch']} |")
L.append("")
L.append("Détail des ancrages de station : Cité (7 lignes : 25 m, 25 m, 19,83 m, 20 m, plus de 20 m, environ 19 m, rail à la cote 16,05), Saint-Michel (3 : 15,4 m, 15,50 m, rail à la cote 19,17), Barbara (4 : 20 m et 25 m), Bagneux - Lucie Aubrac (2 : 8 m), Pelleport, Saint-Fargeau et Porte des Lilas (fourchette commune 19-25 m), Père Lachaise ligne 2 (2 : 13 m et plus), Charles de Gaulle - Étoile ligne 2 (2 : quais à 13 m), Opéra ligne 3 (rail à la cote 29,73), cinq stations de la ligne 1 sous la rue de Rivoli (fourchette de rail 27-29).\n")
L.append("Points de tunnel : ligne 1, rail à 25,40 (rue Crozatier), 23,96 (avenue Ledru-Rollin), 22,69 et 13,70 m sous chaussée (collecteur de Sébastopol, square de la Tour Saint-Jacques), 21,73 et 11,43 m sous chaussée (rue Royale, Concorde) ; ligne 3, rail à 29,73 (carrefour Auber/Scribe), radier à 16,52 et rail à 19 m sous chaussée (canal Saint-Martin) ; ligne 4, rail à 11,15 m sous le plan d'eau de la Seine (grand bras).\n")
L.append("## Stations sans valeur trouvée\n")
L.append("Aucune profondeur ni altitude publiée propre à la station (les mentions qualitatives et valeurs types sont dans les faits).\n")
for l, v in B['no_value'].items():
    L.append(f"- **{l}** ({len(v)}) : " + ", ".join(v) + ".")
L.append("")
L.append("Parmi les priorités fixées (profondes, sous la Seine, pôles, aériennes) restent sans valeur chiffrée propre : Châtelet et Les Halles ligne 4, Gare du Nord, Gare de l'Est, Montparnasse - Bienvenüe, Saint-Lazare, République, Nation, Bastille, La Défense, Gambetta, et les quatre stations aériennes de la ligne 2 (seule la hauteur type du viaduc est publiée : rail à au moins 6,36 m au-dessus des chaussées, 5,20 m sous poutres).\n")
L.append("## Sources inaccessibles (aucun contournement)\n")
L.append("- ratp.fr et info.gouv.fr : HTTP 403 pour le client du projet.")
L.append("- iledefrance-mobilites.fr et gallica.bnf.fr : robots.txt en 403, hôtes tenus pour fermés. Gallica porte les planches de profils en long (Hervieu pl. IV, XIV, XXXVII ; Le Génie civil t. 48 pl. V) qui donneraient les cotes de rail de toutes les stations des lignes 1 à 4.")
L.append("- cnum.cnam.fr : robots.txt aux groupes mal formés interdisant `/PDF/` et la visionneuse ; lu prudemment comme une interdiction.")
L.append("- Planches des exemplaires archive.org (Google) : non dépliées à la numérisation ou illisibles (figure 160 de Hervieu 1908, profil à Villiers : abandonnée).")
L.append("- Ouvrages modernes en prêt numérique (compte exigé) : non consultés.\n")
L.append("## Doutes\n")
L.append("1. **Système altimétrique** : les cotes de 1900-1908 sont dans le nivellement de l'époque (« nivellement général de la France » d'alors), non converties en NGF-IGN69 ; l'écart peut atteindre quelques décimètres. Les altitudes portent `datum_type` = `nivellement_era` et un sigma d'au moins 0,5 m. Aucune conversion n'a été faite.")
L.append("2. **Cité** : Wikipédia FR donne les quais à 25 m ; les sources techniques (rail à la cote 16,05, quais à environ 19 m sous chaussée) et Wikipédia DE (19,83 m) s'accordent sur 19-20 m. Avec un sol vers 35,5-35,9, 19,83 m correspond exactement au rail à 16,05 (déduction signalée en note, non inscrite comme mesure). La valeur de 25 m est probablement celle d'un autre objet (fond de caisson ou de puits) ; les lignes sont gardées séparées.")
L.append("3. **Barbara** : 20 m de profondeur de quai (dossier de presse RATP) contre 25 m (AFTES, Wikipédia FR et NL). Deux lignes par valeur, pas de moyenne.")
L.append("4. **Saint-Michel** : lecture « 15 m 50 » sur l'image du Génie civil, alors que l'OCR lisait « 30 » ; sigma élargi de 0,2 m. Wikipédia DE donne 15,4 m.")
L.append("5. **Cité et Saint-Michel, état projeté** : les cotes de rail viennent de textes de 1905-1906 décrivant un projet en cours d'exécution (état `projected`, sigma augmenté de 10 %). L'ouvrage construit n'a pas été vérifié par une source postérieure, hormis la concordance avec Wikipédia DE.")
L.append("6. **Points bas de la ligne 1** : le rattachement à une interstation (Reuilly-Diderot/Gare de Lyon, Gare de Lyon/Bastille, Châtelet/Hôtel de Ville, Concorde/Champs-Élysées - Clemenceau) est fait d'après le plan des rues ; pour la rue Royale, le côté (est ou ouest de la station Concorde) reste à confirmer sur le tracé.")
L.append("7. **Fourchette 27-29 de la rue de Rivoli** : appliquée à Hôtel de Ville, Châtelet, Louvre - Rivoli, Palais Royal et Tuileries comme valeur de tronçon (milieu 28, sigma 1,5) ; ce n'est pas une mesure de station. Concorde est écartée (trop proche du point bas).")
L.append("8. **Ligne 3 bis** : une seule fourchette (19 à 25 m) pour trois stations ; le milieu (22 m) n'est qu'une valeur de commodité.")
L.append("9. **Ligne 2, rampe d'Anvers** : radier du tunnel 60,35, radier de l'égout 52,01, « hauteur de 6,34 m » : l'un des trois nombres est faux dans l'original (fait à sigma 2 m, pas d'ancrage).")
L.append("10. **Opéra** : fond des massifs à la cote 11 (Mémoires ICF) contre arrêts de caissons vers 13,5-13,9 (Hervieu 1908, OCR) ; hauteur libre sous le canal Saint-Martin 3,70 m contre « 2 mètres » ailleurs dans Hervieu 1908. Désaccords gardés dans les faits avec sigma élargi.")
L.append(f"11. **Lectures OCR non relues sur image** : {B['verif'].get('ocr_verified_non_on_image', 0)} faits (aucun ancrage), confiance abaissée. L'abaissement de 4,50 m de la ligne 3 à Villiers (Hervieu 1903, p. 200) n'a pas été repris faute de citation exacte retrouvée.\n")
L.append("## Choix d'ambiguïté\n")
L.append("- Les **points de tunnel** sont dans le fichier d'ancrages avec `carried` = `tunnel` et `station_id` nul, pour qu'un filtre sur `station_id` ne les prenne pas pour des stations ; leur entité proposée est `tunnel:<ligne>:<a>--<b>`.")
L.append("- Objet non dit : `unknown` et sigma élargi de 2 m. « Environ » : résolution d'une demi-unité. « Plus de » : champ `bound` = `min`.")
L.append("- État projeté : +10 % de la valeur pour une profondeur ; pour une altitude, +10 % de la profondeur correspondante sous le repère cité (plan d'eau de la Seine), et non 10 % de l'altitude, qui n'aurait pas de sens.")
L.append("- Fourchettes publiées : valeur = milieu, bornes dans des champs `*_min_m` / `*_max_m`, `method` = `middle_of_published_range`, sigma = demi-étendue (plus 0,5 m pour une altitude d'époque).")
L.append("- Les Wikipédia IT, ES, NL et la phrase anglaise sur la ligne 3 bis sont tenues pour dérivées (confiance basse) ; l'article anglais n'est pas compté comme ancrage.")
L.append("- Licence : ouvrages archive.org marqués NOT_IN_COPYRIGHT tenus pour republiables ; Le Génie civil t. 48 (aucun statut), dossier de presse RATP et AFTES : licence inconnue, non republiables.")
L.append("- `ground_ngf_model_m` reprend la colonne `ground` de `rail_stations.parquet` à titre de repère ; aucune altitude n'a été déduite d'une profondeur.\n")
L.append("## entites_proposees\n")
L.append("`ENTITIES.yaml` ne contient que les entités `clh_*` ; seules `clh_metro_m1` (Châtelet ligne 1) et `clh_metro_m4` existent pour ce lot. Identifiants proposés (forme `station:<station_id>:<ligne>` et `tunnel:<ligne>:<a>--<b>`), portés par les champs `proposed_entity` / `proposed_entities` :\n")
L.append("```")
L.extend(B['proposed_entities'])
L.append("```")
os.makedirs(RAC + 'reports/depth-hunter', exist_ok=True)
open(RAC + 'reports/depth-hunter/m01_m04.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('ok', len(sources), 'sources')
