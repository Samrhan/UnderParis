"""French version of the texts that the map data carry in English (rules, documented texts, names).

    uv run python -m pipeline.export.french_texts          (after uv run python -m pipeline.export.tiles)

The pipeline writes its rules in English, with French words from the sources in the middle of them; the interface is
in French by default. This step translates, phrase by phrase (FRAGMENTS), every text that the object card or the
settings panel shows, and writes viewer/public/data/texts_fr.json with a `french_texts` entry in the manifest:

  {"rules": [...]        same indices as `rules` in the manifest
   "texts": {en: fr}}    documented texts, names, captions, sentences on the altitudes

Quotations (« … ») are never translated: they are what the document says, in its own language.
A text in which English remains (`english_left`) is an error: the step stops and lists it, so that a new wording in
the pipeline gets its French here rather than reaching the map half translated.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "viewer/public/data"
NAME_FILE = "texts_fr.json"

N = r"[+-]?\d+(?:[.,]\d+)?"

# (English pattern, French replacement), applied in order: a longer phrase comes before the words it contains.
FRAGMENTS: list[tuple[str, str]] = [
    # ---- anchors, rail
    (r"published depth anchor, referred to the rail", "ancrage de profondeur publié, rapporté au rail"),
    (r"altitude measured on a scaled long profile \(no written elevation\), referred to the rail",
     "altitude mesurée sur un profil en long à l'échelle (pas de cote écrite), rapportée au rail"),
    (rf"uncertainty raised to ({N}) m: the model is ({N}) m from the support", r"incertitude portée à \1 m : le modèle est à \2 m de l'appui"),
    (r"interpolated between anchors under constraints \(slopes, crossings, horizontal platforms\)",
     "interpolé entre ancrages sous contraintes (pentes, croisements, quais horizontaux)"),
    (r"track at ground level: IGN DEM altitude at the track", "voie au sol : altitude du MNT IGN au droit de la voie"),
    (rf"trench or covered track: DEM ground minus ({N}) m \(rule\)", r"tranchée ou voie couverte : sol du MNT moins \1 m (règle)"),
    (r"covered track at ground level \(rule\)", "voie couverte au niveau du sol (règle)"),
    (rf"carried track \(OSM layer ({N}) without bridge\): above ground, unknown height",
     r"voie portée (couche OSM \1 sans pont) : au-dessus du sol, hauteur inconnue"),
    (rf"DEM ground ± ({N}) m \(rule\)", r"sol du MNT ± \1 m (règle)"),
    (r"per OSM layer rank", "par rang de couche OSM"),
    (r"rail pris at the station node of the same line", "rail pris au nœud de station de la même ligne"),
    (r"rail pris at the nearest node of the same line, otherwise of any line", "rail pris au nœud le plus proche de la même ligne, sinon de toute ligne"),
    (r"rail pris at the nearest node carrying exactly the platform's lines \(service track excluded\)",
     "rail pris au nœud le plus proche portant exactement les lignes du quai (voie de service exclue)"),
    (rf"horizontal platform ({N}) m above the rail", r"quai horizontal à \1 m au-dessus du rail"),
    (r"\bfloor_level_converted, ", "niveau converti, "),
    (r"\belevation_document, ", "cote de document, "),
    (r"rail : cited, ", "rail : cité, "),
    (r"rail : interpolated, ", "rail : interpolé, "),
    (r"rail : heuristic, ", "rail : heuristique, "),
    # ---- typical platforms
    (r"typical platform, assumed position and layout", "quai type, position et disposition supposées"),
    (r"two side platforms, each on the outside of its track", "deux quais latéraux, chacun à l'extérieur de sa voie"),
    (r"two side platforms on either side of the axis \(a single OSM line for both tracks\)",
     "deux quais latéraux de part et d'autre de l'axe (une seule ligne OSM pour les deux voies)"),
    (r"two side platforms offset in plan", "deux quais latéraux décalés en plan"),
    (r"a single platform, on the side opposite the service track running alongside the track",
     "un seul quai, du côté opposé à la voie de service qui longe la voie"),
    (r"a single platform, the station having only one drawn one-way track", "un seul quai, la station n'ayant qu'une voie dessinée, à sens unique"),
    (r"assumed side \(to the right of the OSM track's direction of travel\)", "côté supposé (à droite du sens de circulation de la voie OSM)"),
    (r"platforms offset in plan according to the text", "quais décalés en plan d'après le texte"),
    (r"platforms of the two tracks offset from each other in plan \(narrow street\)",
     "quais des deux voies décalés l'un par rapport à l'autre, en plan (rue étroite)"),
    (r"offset of one assumed platform length", "décalage d'une longueur de quai supposé"),
    (r"car body clearance from metro_entraxe_voies", "jeu entre caisses de metro_entraxe_voies"),
    (r"position in plan\b", "position en plan"),
    (r"altitude: model rail \+", "altitude : rail du modèle +"),
    # ---- platforms and lines
    (rf"line (\S+) taken from proximity alone", r"ligne \1 tirée de la seule proximité"),
    (r"track outside any station", "voie hors de toute station"),
    (rf"station (\S+(?: [A-E])?) less than ({N}) m away: platform of that station", r"station \1 à moins de \2 m : quai de cette station"),
    (rf"platform tags \(layer ({N}) et level ({N})\) disagree with the nearest track \(([^)]*)\), agree with track",
     r"étiquettes du quai (couche \1 et niveau \2) discordantes avec la voie la plus proche (\3), concordantes avec la voie"),
    (rf"platform tags \((layer|level) ({N})\) disagree with the nearest track \(([^)]*)\), agree with track",
     r"étiquettes du quai (\1 \2) discordantes avec la voie la plus proche (\3), concordantes avec la voie"),
    (r"platform line \(([^)]*)\) instead of track", r"ligne du quai (\1) au lieu de la voie"),
    (rf"no track within ({N}) m of the platform point", r"aucune voie à \1 m du point du quai"),
    (rf"no track (.+?) within ({N}) m that agrees with its layer/level", r"aucune voie \1 à \2 m qui concorde avec sa couche et son niveau"),
    (rf"track (.+?) less than ({N}) m from its geometry", r"voie \1 à moins de \2 m de sa géométrie"),
    (r"\btag (?=(?:M\d|RER ))", "étiquette "),
    (rf"platform ref (\S+) at level ({N}), track (.+?) at level", r"quai ref \1 au niveau \2, voie \3 au niveau"),
    (r"platform ref (\S+) on track (.+?), tagged (.+?) by proximity", r"quai ref \1 sur la voie \2, étiqueté \3 par proximité"),
    (r"platform placed on track (.+?): line of its track", r"quai posé sur la voie \1 : ligne de sa voie"),
    (r"assumed crossover: OSM maps no link between the two directions", "communication supposée : OSM ne cartographie aucun raccord entre les deux sens"),
    # ---- floors and levels
    (r"OSM level \[?(\S+?)\]? with no supporting platform:", r"niveau OSM \1 sans quai d'appui :"),
    (r"(gabarit:\S+ \([^)]*\)) then (gabarit:\S+ \([^)]*\)) per level", r"\1 puis \2 par niveau"),
    (r"spread between level", "réparti entre le niveau"),
    (rf"\) and level ({N}) \(", r") et le niveau \1 ("),
    (r"written ground \(", "sol écrit ("),
    (rf"above sub-level ({N}) \(platforms (.+?), ({N}) m\) to which it is closest in plan \(({N}) m, against ({N}) m for the upper platforms\): platforms \+ height of one level \(({N}) m, typical value (\w+)\)",
     r"au-dessus du sous-niveau \1 (quais \2, \3 m) dont il est le plus proche en plan (\4 m, contre \5 m pour les quais du haut) : quais + hauteur d'un niveau (\6 m, valeur type \7)"),
    (r"the level table gave", "la table des niveaux donnait"),
    (r"the scale gave", "l'échelle donnait"),
    (r"written overhang:", "surplomb écrit :"),
    (r"RATP lift sheet", "fiche d'ascenseurs RATP"),
    (rf"below level ({N}) \((.+?), ({N}) m\): (gabarit:\S+ \([^)]*\)) per level", r"sous le niveau \1 (\2, \3 m) : \4 par niveau"),
    (rf"OSM level ({N}) converted by the level table \(section (\S+) p\. (\d+): ", r"niveau OSM \1 converti par la table des niveaux (coupe \2 p. \3 : "),
    (rf"OSM level ({N}) interpolated between levels ({N}) \((.+?)\) and ({N}) \((.+?)\) of the table",
     r"niveau OSM \1 interpolé entre les niveaux \2 (\3) et \4 (\5) de la table"),
    (rf"OSM level ({N}) split \((top|bottom|middle)\): platforms",
     lambda m: f"niveau OSM {m[1]} dédoublé ({ {'top': 'haut', 'bottom': 'bas', 'middle': 'milieu'}[m[2]] }) : quais"),
    (rf"level ({N}) split\b", r"niveau \1 dédoublé"),
    (rf"attached to sub-level ({N}) of the nearest platform in plan", r"rattaché au sous-niveau \1 du quai le plus proche en plan"),
    (rf"matched to OSM level ({N}): assumed", r"rapprochement du niveau OSM \1 : supposé"),
    (r"elevation of the platforms of this level re-read from the model", "altitude des quais de ce niveau relue du modèle"),
    (r"deviation between platforms", "écart entre quais"),
    (r"elevation of this level:", "altitude de ce niveau :"),
    (rf"written offset added to the model platform, inferred value, not an elevation", "écart écrit ajouté au quai du modèle, valeur déduite, pas une cote"),
    (rf"platform ((?:M\d+(?:bis)?|RER [A-E])(?:/(?:M\d+(?:bis)?|RER [A-E]))*(?: \S+)?) of the model \(", r"quai \1 du modèle ("),
    (rf"platform ((?:M\d+(?:bis)?|RER [A-E])) \+ ({N}) m written", r"quai \1 + \2 m écrits"),
    (rf"\) ([+-]) ({N}) m written\b", r") \1 \2 m écrits"),
    (r"supported by the OSM tracks of this level \(no platform with a level for the line\): model rail",
     "appui sur les voies OSM de ce niveau (aucun quai dont le niveau est donné pour la ligne) : rail du modèle"),
    (rf"lowered by ({N}) m to stay below the lowest terrain of the floor \(({N}) m, plus ({N}) m per half-level beyond ({N})\)",
     r"abaissé de \1 m pour rester sous le relief le plus bas du plancher (\2 m, plus \3 m par demi-niveau au-delà de \4)"),
    (rf"capped at ({N}) m below the reference ground \(minimum height and cover\)", r"plafonné à \1 m sous le sol de référence (hauteur minimale et couverture)"),
    (rf"capped at ({N}) m below the surface \(minimum height and cover\)", r"plafonné à \1 m sous la surface (hauteur minimale et couverture)"),
    (rf"capped at the local IGN ground \(({N}) m above\): the head emerges at the ground", r"plafonné au sol IGN local (\1 m au-dessus) : la tête débouche au sol"),
    (rf"the same-level platform (\S+) is at ({N}) m in the model, outside the neighbouring levels: deviation flagged, platform not moved",
     r"le quai de plain-pied \1 est à \2 m dans le modèle, hors des niveaux voisins : écart signalé, quai non déplacé"),
    (r"scale common to hub", "échelle commune au pôle"),
    (r"scale of station", "échelle de la station"),
    (r"floor on the same level \(level (\S+?)\) as platform (\S+): platform elevation re-read from the model",
     r"plancher de plain-pied (niveau \1) avec le quai \2 : altitude du quai relue du modèle"),
    (r"floor level with platform (\S+) \(OSM contiguity\): platform altitude re-read from the model",
     r"plancher de plain-pied avec le quai \1 (contiguïté OSM) : altitude du quai relue du modèle"),
    (r"floor of platform (\S+): altitude re-read from the model", r"plancher du quai \1 : altitude relue du modèle"),
    (r"way without level: OSM layer taken as a storey hint", "objet OSM sans niveau : couche OSM prise pour indice d'étage"),
    (r"staircase levels inferred from the stairwell or from the spaces at its ends \(way without level\)",
     "niveaux de l'escalier déduits de la trémie ou des espaces à ses bouts (objet OSM sans niveau)"),
    (r"link inferred from proximity", "lien déduit de la proximité"),
    # ---- flights and surface
    (rf"OSM route extended around its middle to stay within ({N}) degrees", r"tracé OSM allongé autour de son milieu pour tenir \1 degrés"),
    (rf"OSM path too short for the height difference \(({N}) degrees\): flight lengthened, assumed",
     r"tracé OSM trop court pour le dénivelé (\1 degrés) : volée allongée, supposée"),
    (rf"inclined part at ({N}) degrees centred on the OSM route, flat landings at the ends",
     r"partie inclinée à \1 degrés centrée sur le tracé OSM, paliers plats aux bouts"),
    (r"flight drawn along the major axis of the OSM staircase polygon", "volée tracée sur le grand axe du polygone d'escalier OSM"),
    (r"interpolated along the flight between its two landings", "interpolé le long de la volée entre ses deux paliers"),
    (r"surface entrance: elevation from the IGN DEM \(model point\)", "accès de surface : altitude du MNT IGN (point du modèle)"),
    (r"surface entrance: IGN DEM altitude", "accès de surface : altitude du MNT IGN"),
    (r"surface: elevation from the IGN DEM at the point", "surface : altitude du MNT IGN au point"),
    (r"surface: IGN DEM altitude", "surface : altitude du MNT IGN"),
    # ---- Châtelet pilot
    (r"elevation read on section (\S+) p\. (\d+) \((.+?) entrance\)", r"cote lue sur la coupe \1 p. \2 (accès \3)"),
    (r"elevation read on section (\S+) p\. (\d+) \(floor of the salle d’échanges\)", r"cote lue sur la coupe \1 p. \2 (plancher de la salle d’échanges)"),
    (r"assumed staircase \(link known from a text:", "escalier supposé (liaison connue par un texte :"),
    (r"between the assumed corridor and the model platform", "entre le couloir supposé et le quai du modèle"),
    (r"link known from a text", "liaison connue par un texte"),
    (rf"assumed route, straight under public space \(along street centrelines: ({N}) m for ({N}) m as the crow flies\)",
     r"tracé supposé, rectiligne sous l'espace public (par les axes de rues : \1 m pour \2 m en ligne droite)"),
    (r"altitude of the starting floor", "altitude du plancher de départ"),
    # ---- links
    (rf"assumed join \(< ({N}) m, not drawn in OSM\) between a link end and platform (\S+) on the same level",
     r"raccord supposé (< \1 m, non tracé dans OSM) entre un bout de liaison et le quai \2 de même niveau"),
    (r"elevation of the end \(", "altitude du bout ("),
    (rf"path missing from OSM, assumed along the shortest line between the closest nodes of the two components \(({N}) m in plan, ({N}) m height difference\)",
     r"tracé absent d'OSM, supposé au plus court entre les nœuds les plus proches des deux composantes (\1 m en plan, \2 m de dénivelée)"),
    (r"assumed path between (\S+) and (\S+)", r"tracé supposé entre \1 et \2"),
    (rf"crosses ({N}) track\(s\) in plan: passage over or under assumed", r"croise \1 voie(s) en plan : passage dessus ou dessous supposé"),
    (rf"closest pair \(({N}) m\) discarded because it would cut a track at the same level", r"paire la plus proche (\1 m) écartée car elle couperait une voie au même niveau"),
    (r"join of two free ends", "raccord de deux bouts libres"),
    (r"specific platform (\S+) \(written direction\)", r"quai précis \1 (direction écrite)"),
    (r"arrival at the edge closest to the hall", "arrivée au bord le plus proche de la salle"),
    (r"^interchange (.+?) - (.+?) attested:", r"correspondance \1 - \2 attestée :"),
    (r"two platforms of the (.+?) in the same station (\S+): passage between platforms assumed", r"deux quais du \1 dans la même station \2 : passage entre quais supposé"),
    (r"same station (\S+) served by (.+?) and (.+?) \(canonical model\)", r"même station \1 desservie par \2 et \3 (modèle canonique)"),
    (r"Apur reference: station", "référentiel Apur : station"),
    (r"announced as an interchange with", "annoncée en correspondance avec"),
    (r"article \x00(\d+)\x00: written interchange \(keyword \x00(\d+)\x00 re-read in the cache\)", "article \x00\\1\x00 : correspondance écrite (mot-clé \x00\\2\x00 relu dans le cache)"),
    (r"variant discarded: ", "variante écartée : "),
    (r"\bno side, (no|with) level, ends (platforms|component):", lambda m: _variant("no", m[1], m[2])),
    (r"\bwith side, (no|with) level, ends (platforms|component):", lambda m: _variant("with", m[1], m[2])),
    (r"would cut at the same level track (?=\S)", "couperait au même niveau la voie "),
    (rf"not enough room or more than ({N}) m", r"pas assez de place ou plus de \1 m"),
    (r"side (\x00\d+\x00) of (\S+) not applied: no model platform", r"côté \1 de \2 non appliqué : aucun quai du modèle"),
    (r"platform (\x00\d+\x00) not distinguished \(a single platform of the line in the graph\)", r"quai \1 non distingué (un seul quai de la ligne dans le graphe)"),
    (r"platform (\x00\d+\x00) of the hall:", r"quai \1 de la salle :"),
    (r"written vertical link", "liaison verticale écrite"),
    (rf"flight with written height difference ({N}) m", r"volée à dénivelée écrite de \1 m"),
    (rf"escalator with a written height difference of ({N}) m, position assumed at the end of the landing",
     r"escalier mécanique à dénivelée écrite de \1 m, position supposée au bout du palier"),
    (rf": ({N}) m on the path", r" : \1 m sur le tracé"),
    (rf"\(on the path ({N}) m: deviation reported\)", r"(sur le tracé \1 m : écart signalé)"),
    (rf"\(deviation ({N}) m: reported, not corrected", r"(écart de \1 m : signalé, non corrigé"),
    (r"\), design\)", "), projet)"),
    (r"location, direction and slope of the flight assumed", "emplacement, sens et pente de la volée supposés"),
    (r"descent first: flight within the hall footprint \(long axis, foot on the platform side\), then landing at platform level",
     "descente d'abord : volée dans l'emprise de la salle (grand axe, pied côté quai), puis palier au niveau du quai"),
    # ---- documented halls
    (r"floor written relative to the platform", "plancher écrit par rapport au quai"),
    (r"floor at assumed level (\S+)", r"plancher au niveau supposé \1"),
    (r"floor at the written NGF elevation", "plancher à la cote NGF écrite"),
    (r"floor inferred from a written depth", "plancher déduit d'une profondeur écrite"),
    (r"floor at this depth \(written\)", "plancher à cette profondeur (écrit)"),
    (rf"floor = voûte - ({N}) m of typical ceiling height \(assumed\)", r"plancher = voûte - \1 m de hauteur sous plafond type (supposée)"),
    (r"floor \(written voûte - typical ceiling height\)", "plancher (voûte écrite - hauteur sous plafond type)"),
    (rf"written at ({N}) m below the ground: IGN ground at the centre", r"écrit à \1 m sous le sol : sol IGN au centre"),
    (rf"written elevation \+", "cote écrite +"),
    (rf"check: written NGF elevation ({N}), deviation ({N}) m \(not corrected\)", r"contrôle : cote NGF écrite \1, écart \2 m (non corrigé)"),
    (r"written level: same level", "niveau écrit : même niveau"),
    (rf"written level: ({N}) m below the ground \(IGN ground at the middle\)", r"niveau écrit : \1 m sous le sol (sol IGN au milieu)"),
    (rf"written level: platform (.+?) of (\S+) ([+-]) ({N}) m", r"niveau écrit : quai \1 de \2 \3 \4 m"),
    (r"assumed level: level (\S+)", r"niveau supposé : niveau \1"),
    (r"documented interchange", "correspondance documentée"),
    (r"assumed interchange", "correspondance supposée"),
    (r"documented hall", "salle documentée"),
    (r"existence written", "existence écrite"),
    (r"inferred link \(not written\)", "liaison déduite (non écrite)"),
    (r"written height difference of the escalators:", "dénivelée écrite des escaliers mécaniques :"),
    (r"(length|width) written: (.+?) or (\S+) m depending on the source \(median used: (\S+) m\)",
     lambda m: f"{ {'length': 'longueur', 'width': 'largeur'}[m[1]] } écrite : {m[2]} ou {m[3]} m selon la source (médiane retenue : {m[4]} m)"),
    (r"length written:", "longueur écrite :"),
    (r"width written:", "largeur écrite :"),
    (rf"\(({N}) to ({N}) m depending on the source\)", r"(\1 à \2 m selon la source)"),
    (r"read by (Antigravity|Opus), verified", r"lu par \1, vérifié"),
    (r"read by (Antigravity|Opus), accepted by sample", r"lu par \1, accepté par échantillon"),
    (r"written level\b", "niveau écrit"),
    # ---- written / assumed (doc_part)
    (r"path in plan, joins to the platforms, location and slope of the flights(?: \(flight placed within the hall footprint, descent first\))?",
     lambda m: "tracé en plan, raccords aux quais, emplacement et pente des volées" + (" (volée placée dans l'emprise de la salle, descente d'abord)" if "flight placed" in m[0] else "")),
    (r"elevation of the landing \(assumed level (\S+?)\)", r"altitude du palier (niveau \1 supposé)"),
    (r"elevation of the landing", "altitude du palier"),
    (r"the link itself \(", "la liaison elle-même ("),
    (r"\bboth ends\b", "les deux bouts"),
    (r"end (north|south|east|west) \(", lambda m: f"bout {SIDES[m[1]]} ("),
    (r"length of the trottoirs roulants", "longueur des trottoirs roulants"),
    (rf"equipment height difference ({N}) m \(not imposed\)", r"dénivelée de l'équipement \1 m (non imposée)"),
    (rf"fixed flight, location, slope, height difference on the path ({N}) m", r"volée fixe, emplacement, pente, dénivelée sur le tracé \1 m"),
    (r"height difference taken from the model", "dénivelée prise dans le modèle"),
    (rf"height difference ({N}) m \(rising\), number of escalators \((\d+)\)", r"dénivelée \1 m (en montée), nombre d'escaliers mécaniques (\2)"),
    (rf"height difference ({N}) m \(written depth, round value, sigma ({N}) m\)", r"dénivelée \1 m (profondeur écrite, valeur ronde, sigma \2 m)"),
    (rf"height difference ({N}) m", r"dénivelée \1 m"),
    (r"position at the end of the gallery, side by side, direction of the extension, slope \(gauge\), start at gallery level",
     "position au bout de la galerie, côte à côte, sens du prolongement, pente (gabarit), départ au niveau de la galerie"),
    (r"(?<=: )start \(", "départ ("),
    (r"location, slope \(gauge\)", "emplacement, pente (gabarit)"),
    (r"existence, name, date\b", "existence, nom, date"),
    (r"(\d) m PROJECTED \(not drawn as existing\)", r"\1 m EN PROJET (non dessiné comme existant)"),
    (rf"\) of ({N}) m EN PROJET", r") de \1 m EN PROJET"),
    (r"footprint in plan: that of the platforms \(in the same vault\)", "emprise en plan : celle des quais (dans la même voûte)"),
    (rf"footprint ({N}) m x", r"emprise \1 m x"),
    (rf"level: ({N}) m above the platforms", r"niveau : \1 m au-dessus des quais"),
    (rf"level: ({N}) m below platform (\S+(?: [A-E](?= ))?) \(written height difference\)", r"niveau : \1 m sous le quai \2 (dénivelée écrite)"),
    (r"level: elevation \+", "niveau : cote +"),
    (rf"\bat ({N}) m below the ground", r"à \1 m sous le sol"),
    (r"exact shape \(rectangle of the model platforms\)", "forme exacte (rectangle des quais du modèle)"),
    (r"place along the hall", "place le long de la halle"),
    (r"orientation \(long side parallel to the platforms\)", "orientation (grand côté parallèle aux quais)"),
    (r"adjoining the strip of the (.+?) platforms on the (\S+) side", lambda m: f"accolée à la bande des quais {m[1]} du côté {SIDES[m[2]]}"),
    (r"beyond the (east|west|north|south) end of the (.+?) platforms, on their axis, on the side of the",
     lambda m: f"au-delà du bout {SIDES[m[1]]} des quais {m[2]}, dans leur axe, du côté de la"),
    (r"in line with the crossing of the (.+?) tracks \((\S+) side\)", lambda m: f"au droit du croisement des voies {m[1]} (côté {SIDES[m[2]]})"),
    (r"in line with the direction (east|west|north|south) \(assumed: no exit in the model\)",
     lambda m: f"au droit de la direction {SIDES[m[1]]} (supposé : aucune sortie dans le modèle)"),
    (r"lengthwise position \(centred in line with the sortie", "position en long (centrée au droit de la sortie"),
    (r"centred lengthwise in line with the sortie", "centrée en long au droit de la sortie"),
    (r"in line with the sortie", "au droit de la sortie"),
    (r"in line with OSM entrance (\S+) (\x00\d+\x00) \(the closest to the bottom among (\d+) entrances with this name\)",
     r"au droit de l'accès OSM \1 \2 (le plus proche du bas parmi \3 accès de ce nom)"),
    (r"in the middle of platform (\S+) \(written: (\x00\d+\x00); interior point of the OSM platform\)", r"au milieu du quai \1 (écrit : \2 ; point intérieur du quai OSM)"),
    (r"head at the stated point, descending towards the hub centre \((\S+)\), typical slope",
     lambda m: f"tête au point dit, descente vers le centre du pôle ({SIDES[m[1]]}), pente type"),
    (r"strip of the model (.+?) platforms", r"bande des quais \1 du modèle"),
    (r"\bpartie center\b", "partie centrale"),
    (r"width \(that of the model platform strip\)", "largeur (celle de la bande des quais du modèle)"),
    (r"reference ground: IGN terrain at the centre of the assumed hall \(the text writes the depth below the pavement\)",
     "sol de référence : relief IGN au centre de la salle supposée (le texte écrit la profondeur sous le trottoir)"),
    (r"platform (\S+(?: [A-E](?= ))?) of the model \((\d+) platform\(s\)\)", r"quai \1 du modèle (\2 quai(s))"),
    (r"platform (\S+(?: [A-E](?= ))?) of the model", r"quai \1 du modèle"),
    (r"\((\d+) platform\(s\)\)", r"(\1 quai(s))"),
    (r"level (\S+) of the scale of (\S+) \(model\)", r"niveau \1 de l'échelle de \2 (modèle)"),
    (r"not a written value", "pas une valeur écrite"),
    (r"\blink: written:", "liaison : écrit :"),
    (r"written: link\b", "écrit : liaison"),
    (r"written: depth", "écrit : profondeur"),
    (r"written: number of steps, depth", "écrit : nombre de marches, profondeur"),
    (r"inferred: step height", "déduit : hauteur de marche"),
    (r"assumed: shape of the shaft", "supposé : forme du puits"),
    (r"entrance and exit", "entrée et sortie"),
    (r"assumed: layout in plan", "supposé : tracé en plan"),
    (r"cross-section: quarry gallery gauge", "section : gabarit de galerie de carrière"),
    (r"\bwritten:", "écrit :"),
    (r"\bassumed:", "supposé :"),
    (r", ends(?=;| ;|$)", ", bouts"),
    (r", floor_level\b", ", niveau"),
    (r"(?<=[,:] )length (?=\d)", "longueur "),
    (r"(?<=[,:] )width (?=\d)", "largeur "),
    # ---- secondary layers
    (r"extruded regulatory sector: floor at the typical depth below ground", "secteur réglementaire extrudé : plancher à la profondeur type sous le sol"),
    (rf"\), height ({N}) m", r"), hauteur \1 m"),
    (r"the footprint is that of the risk, not of the voids", "l'emprise est celle du risque, pas celle des vides"),
    (r"sewer assumed under the street centreline, invert at the typical depth below ground", "égout supposé sous l'axe de la rue, radier à la profondeur type sous le sol"),
    # ---- catacombs (public route)
    (r"assumed layout in plan \(shortest path under the axis of public streets\), the ground is taken directly above the assumed layout",
     "tracé en plan supposé (plus court chemin sous l'axe des voies publiques), le sol est pris au droit du tracé supposé"),
    (rf"inferred step height ({N}) m \((.+?) / ({N}) steps\), not a measurement\. Shape and footprint of the shaft unknown: drawn as a vertical shaft directly below the porte",
     r"hauteur de marche déduite \1 m (\2 / \3 marches), pas une mesure. Forme et emprise du puits non connues : dessiné comme un puits vertical au droit de la porte"),
    (r"visitor entrance door", "porte d'entrée des visiteurs"),
    (r"visitor exit", "sortie des visiteurs"),
    (r"the exit has no longer been on (rue Rémy-Dumoncel) since", r"la sortie n'est plus \1 depuis"),
    (r"(\d+) steps going down", r"\1 marches à descendre"),
    (r"(\d+) steps going up", r"\1 marches à remonter"),
    (r"according to paris\.fr and Wikipedia", "selon paris.fr et Wikipédia"),
    (r"Assumed layout, not a survey: shortest path under the axis of public streets, from the entrance door to the exit door",
     "Tracé supposé, pas un relevé : plus court chemin sous l'axe des voies publiques, de la porte d'entrée à la porte de sortie"),
    (rf"m drawn\. The real route is about ({N}) km long \(official site, route reopened on (\d+) April (\d+)\)",
     r"m dessinés. Le parcours réel fait environ \1 km (site officiel, parcours rouvert le \2 avril \3)"),
    (r"official site", "site officiel"),
    (r"real layout not known \(no reusable public plan\)\. Hypothesis: the galleries follow the public streets \(no text says so in general; only the start, under avenue du Colonel-Rol-Tanguy, and a gallery under rue Rémy-Dumoncel are written\)\. Level: (\d+) m below the ground \(written, round value\)\. The ossuary \((.+?)\) has no written position: it is not drawn\.",
     r"tracé réel non connu (aucun plan public réutilisable). Hypothèse : les galeries suivent les voies publiques (aucun texte ne le dit en général ; seuls le début, sous l'avenue du Colonel-Rol-Tanguy, et une galerie sous la rue Rémy-Dumoncel sont écrits). Niveau : \1 m sous le sol (écrit, valeur ronde). L'ossuaire (\2) n'a pas de position écrite : il n'est pas dessiné."),
    (r"no public route", "aucun tracé public"),
    # ---- captions of the altitude method
    (r"written depth: (\d+) m below the surface \(round value, measured object not specified\); ground: IGN DEM at the point",
     r"profondeur écrite : \1 m sous la surface (valeur ronde, objet mesuré non précisé) ; sol : MNT IGN au point"),
    (r"written depth \((\d+) m\) below the IGN terrain", r"profondeur écrite (\1 m) sous le relief IGN"),
    (r"assumed layout\b", "tracé supposé"),
    (r"written offset \(difference of two elevations from the same section\) added to the elevation of the model platforms: inferred value, not an elevation",
     "écart écrit (différence de deux cotes d'une même coupe) ajouté à l'altitude des quais du modèle : valeur déduite, pas une cote"),
    (r"NGF elevation written in a document \(elevation read from a document\)", "cote NGF écrite dans un document (cote lue)"),
    (r"(position en plan) assumed", r"\1 supposée"),
    # ---- contributed entrances
    (r"declared by IDFM, not connected to the interior spaces", "déclaré par IDFM, non relié aux espaces intérieurs"),
    (r"only footprint within (\d+) m", r"seule emprise à moins de \1 m"),
    (r"entrance point inside the footprint", "point d'accès dans l'emprise"),
    # ---- object names
    (r"assumed platform \(quai type, position et disposition supposées\)", "quai supposé (quai type, position et tracé supposés)"),
    (r"surface tie of the lift", "raccord de l'ascenseur en surface"),
    (r"assumed join to the platform", "raccord supposé au quai"),
    (r"^assumed corridor towards the (\S+) platforms$", r"couloir supposé vers les quais \1"),
    (r"^assumed staircase towards the (\S+) platform$", r"escalier supposé vers le quai \1"),
    (r"^assumed crossover$", "communication supposée"),
    (r"join along the platform", "raccord le long du quai"),
    (rf"escalator of ({N}) m", r"escalier mécanique de \1 m"),
    (r"Former quarries zone \(PLU sector\)", "Zone d'anciennes carrières (secteur du PLU)"),
    (r"Antéludien gypsum zone \(PLU sector\)", "Zone de gypse antéludien (secteur du PLU)"),
    (r"Assumed basic sewer under the street centreline", "Égout élémentaire supposé, sous l'axe de la rue"),
    (r"Catacombs: sortie des visiteurs", "Catacombes : sortie des visiteurs"),
    (r"Catacombs: visitor entrance", "Catacombes : entrée des visiteurs"),
    (r"Catacombs: descent staircase \((\d+) steps\)", r"Catacombes : escalier de descente (\1 marches)"),
    (r"Catacombs: ascent staircase \((\d+) steps\)", r"Catacombes : escalier de remontée (\1 marches)"),
    (r"Catacombs: gallery of the visitor route", "Catacombes : galerie du parcours de visite"),
    # ---- sentence on the altitudes of a hub
    (r"Object elevations:", "Altitudes des objets :"),
    (r"(\d+) inferred from the OpenStreetMap storeys, fitted to the ground and the platforms", 
     lambda m: f"{m[1]} déduite{'s' if int(m[1]) > 1 else ''} des étages d'OpenStreetMap, calée{'s' if int(m[1]) > 1 else ''} sur le sol et les quais"),
    (r"(\d+) assumed paths? placed between the spaces (?:they connect|it connects)", 
     lambda m: f"{m[1]} tracé{'s' if int(m[1]) > 1 else ''} supposé{'s' if int(m[1]) > 1 else ''} placé{'s' if int(m[1]) > 1 else ''} entre les espaces reliés"),
    (r"(\d+) at an NGF elevation written in a document \(elevation read, position assumed\)", r"\1 à une altitude NGF écrite dans un document (cote lue, position supposée)"),
    (r"(\d+) at a height written relative to a model platform \(inferred value\)", r"\1 à une hauteur écrite par rapport à un quai du modèle (valeur déduite)"),
    (r"(\d+) at a height written relative to an assumed platform \(typical platform, position and elevation assumed\)",
     r"\1 à une hauteur écrite par rapport à un quai supposé (quai type, position et altitude supposées)"),
    (r"Elevations inferred from the OpenStreetMap storeys, fitted to the ground and the platforms: not measured elevations \(uncertainty from a few metres to more than (\d+) m, see the tooltip\)",
     r"Altitudes déduites des étages d'OpenStreetMap, calées sur le sol et les quais : pas des cotes mesurées (incertitude de quelques mètres à plus de \1 m, voir la fiche de l'objet)"),
    (r"(\d+) at a typical value \(typical storey or height\)", r"\1 à une valeur type (étage ou hauteur type)"),
    (r"These are written or inferred values, not measured elevations \(uncertainty from a few metres to more than (\d+) m, see the tooltip\)",
     r"Ce sont des valeurs écrites ou déduites, pas des cotes mesurées (incertitude de quelques mètres à plus de \1 m, voir la fiche de l'objet)"),
    # ---- anchors: quantity and measured object
    (r"^depth_rail\b|^depth\b", "profondeur"),
    (r"^platform$", "quai"),
    (r"^invert$", "radier"),
    (r"^route$", "parcours"),
    # ---- credits (settings panel, profile)
    (r"^Entrances \(names, direction of use, added entrances\): Île-de-France Mobilités, stop reference, datasets (\x00\d+\x00) and (\x00\d+\x00),",
     r"Accès (noms, sens d'usage, accès ajoutés) : Île-de-France Mobilités, référentiel des arrêts, jeux \1 et \2,"),
    (r"^Footprints of entrance stairs:", "Emprises des escaliers d'accès :"),
    (r"^Street names \(profile tooltip\): Ville de Paris, (\x00\d+\x00) \(street names\)", r"Noms des voies (infobulle du profil) : Ville de Paris, \1 (dénominations des voies)"),
    (r"^Carriageways \(same tooltip\):", "Chaussées (même infobulle) :"),
    (r"^geometric inference: plan route of the railway tracks from OpenStreetMap \(to within a few metres\), centrelines and carriageways from the Ville de Paris; neither measured nor documented$",
     "déduction géométrique : tracé en plan des voies ferrées d'OpenStreetMap (à quelques mètres près), axes et chaussées de la Ville de Paris ; ni mesuré, ni documenté"),
    # ---- what remains of the OSM vocabulary, also in the French parts
    (r"\bOSM level\b|\blevel OSM\b", "niveau OSM"),
    (r"\blayer/level\b", "couche et niveau"),
    (r"\bdemi-level\b", "demi-niveau"),
    (r"\blevels?\b", "niveau"),
    (r"\blayer\b", "couche"),
]
SIDES = {"north": "nord", "south": "sud", "east": "est", "west": "ouest", "north-east": "nord-est", "north-west": "nord-ouest",
         "south-east": "sud-est", "south-west": "sud-ouest"}


def _variant(side: str, level: str, ends: str) -> str:
    return (f"{'sans' if side == 'no' else 'avec'} côté, {'sans' if level == 'no' else 'avec'} niveau, "
            f"bouts {'aux quais' if ends == 'platforms' else 'à la composante'} :")


_COMPILED = [(re.compile(a), b) for a, b in FRAGMENTS]
_QUOTE = re.compile(r"« [^»]* »|« [^»]*$")

# Words that only exist in English among the texts of the project (« rail », « surface », « existence » exist in both).
_ENGLISH = re.compile(
    r"\b(?:the|and|of|to|with|without|from|by|at|on|in|is|are|not|no|its|this|that|than|then|or|as|for|per|below|above|under|within|"
    r"between|assumed|written|inferred|depth|height|width|length|level|floor|ground|platforms?|tracks?|stairs?|staircase|lift|"
    r"link|join|joins|path|flight|entrance|exit|line|storey|scale|elevation|slope|start|ends?|side|north|south|east|west|"
    r"center|centre of|footprint|shape|name|typical|uncertainty|published|interchange|documented|interpolated|heuristic|cited|"
    r"floor_level|floor_level_converted|elevation_document|unknown|street|steps?|read|verified)\b")
# French words that the list above would catch
_NOT_ENGLISH = re.compile(r"\bl'on\b|\bon (?:prend|y)\b", re.I)


def to_french(text: str) -> str:
    """French version of a text of the data; what is already French, quotations and identifiers are kept."""
    quotes: list[str] = []

    def keep(m: re.Match) -> str:
        quotes.append(m[0])
        return f"\x00{len(quotes) - 1}\x00"

    s = _QUOTE.sub(keep, text)
    for pattern, french in _COMPILED:
        s = pattern.sub(french, s)
    s = re.sub(r"(?<=[^\s;]); ", " ; ", s)                       # French punctuation
    s = re.sub(r"(?<=[^\s:]): ", " : ", s)
    s = re.sub(r"(?<![\w.,:/-])([+-]?\d+)\.(\d+)(?= (?:m|km|degrés)\b|\))", r"\1,\2", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: quotes[int(m[1])], s)


def english_left(french: str) -> list[str]:
    """English words left in a translated text, outside quotations and identifiers."""
    s = _QUOTE.sub(" ", french)
    s = _NOT_ENGLISH.sub(" ", s)
    s = re.sub(r"\S*[_:/=]\w\S*", " ", s)                         # identifiers: osm:way:12, gabarit:x_y, railway=platform
    return _ENGLISH.findall(s)


def shown_texts(output: Path) -> set[str]:
    """Texts of the data shown by the map, apart from the rules (which have their own index)."""
    manifest = json.loads((output / "manifest.json").read_text())
    out: set[str] = set()
    for layer in manifest["layers"].values():
        d = json.loads((output / layer["file"]).read_text())
        for o in [d.get("common") or {}, *d["objects"]]:
            out |= {o[k] for k in ("display_name", "doc", "dp", "ml", "na", "fr") if isinstance(o.get(k), str)}
    if (output / "hubs.json").exists():
        hubs = json.loads((output / "hubs.json").read_text())
        out |= {p["sentence_altitudes"] for p in (hubs if isinstance(hubs, list) else hubs["hubs"]) if p.get("sentence_altitudes")}
    out |= {f[k] for a in manifest.get("anchors", []) for f in a["facts"] for k in ("value", "object") if f.get(k)} - {"unknown"}
    for part in ("contributed_accesses", "street_profile"):
        info = manifest.get(part) or {}
        out |= {*info.get("attributions", []), *([info["method"]] if info.get("method") else [])}
    return out


def build(output: Path = OUTPUT) -> dict:
    manifest = json.loads((output / "manifest.json").read_text())
    rules = [to_french(r) for r in manifest["rules"]]
    texts = {t: f for t in sorted(shown_texts(output)) if (f := to_french(t)) != t}
    left = [(t, w) for t in [*rules, *(texts.get(t, t) for t in shown_texts(output))] if (w := english_left(t))]
    if left:
        raise SystemExit(f"{len(left)} text(s) still partly in English (add the wording to FRAGMENTS):\n"
                         + "\n".join(f"  {sorted(set(w))} {t[:300]}" for t, w in left[:40]))
    return {"rules": rules, "texts": texts}


def main() -> None:
    d = build()
    f = OUTPUT / NAME_FILE
    f.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
    mf = OUTPUT / "manifest.json"
    manifest = json.loads(mf.read_text())
    manifest["french_texts"] = NAME_FILE
    manifest.setdefault("files", {})[NAME_FILE] = f.stat().st_size
    mf.write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")))
    print(f"{NAME_FILE}: {len(d['rules'])} rules, {len(d['texts'])} texts, {f.stat().st_size / 1e3:.0f} kB")


if __name__ == "__main__":
    main()
