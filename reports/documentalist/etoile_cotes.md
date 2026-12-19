# Documentaliste, lot « etoile_cotes » (2026-12-13)

Objet : cotes écrites du rail et des quais des lignes 1, 2, 6 et du RER A à Charles de Gaulle - Étoile, et
disposition des espaces voyageurs. Lots précédents relus et non refaits : `etoile_interieur`, `campagne_histolab`,
faits `histolab_rer_a_coupes`. Sujets des deux Lecteurs en cours (Mémoires 1905 fig. 39-46 ; bulletins 196712,
196803, 196811) non touchés.

## Livrables
- `data/interim/new_sources/etoile_cotes.yaml` : 6 sources (4 PDF téléchargés, 2 sans téléchargement).
- `data/interim/documentalist/etoile_cotes_faits.jsonl` : 32 faits (`etoile_cotes_f001` à `f032`), tous
  `republiable: non`, `entites: []` et `proposed_entities` (ENTITES.yaml ne couvre que Châtelet-Les Halles).
  Citations de 12 mots au plus. Les 18 citations de texte ont été retrouvées mot pour mot dans la couche texte des
  PDF ; les 14 cotes de figure ont été lues sur l'image des pages (rendus dans un dossier temporaire, non versionnés).
- `data/interim/document_campaign/a_telecharger_etoile.jsonl` : vide. Aucun nouveau document bloqué par robots.txt
  ou un 403 ; ceux qui le sont (page RATP sur la rénovation, Gallica, Bonjour RATP) figurent déjà dans
  `to_download.jsonl`.

## Accès et méthode
- ratp.histolab.fr : robots.txt entièrement commenté, aucune interdiction. Notices lues une à une (6 s de délai),
  PDF téléchargés dans `data/raw/<id>/` avec `.sha256` et `.meta.json`. Le SHA-256 calculé est égal à celui de
  l'adresse pour les 4 fichiers. Agent HTTP générique, sans nom de projet.
- archive.org : robots.txt n'interdit que `/control/` et `/report/` ; recherche avancée et métadonnées lues.
- defense-92.fr : robots.txt sans interdiction ; page lue en résumé.
- Une requête à l'API de recherche de Wikimedia Commons a été refusée par le contrôle des permissions de la session.
  Pas d'autre tentative. Le lot `etoile_interieur` avait déjà parcouru les catégories Commons de la station et noté
  deux plans de 1900-1903 dans le domaine public.
- Lecture des PDF par PyMuPDF lancé avec `python -I`. Les cotes anciennes ne sont pas converties : chaque fait donne
  la cote telle qu'écrite, `repere_altimetrique: non écrit`, et la cote du sol écrite sur la même figure.

## Requêtes
- Histolab : notices `janvier-1967-supplement-1` et `-2` ; notices des 22 suppléments et extraits de 1964 à 1967
  (description lue pour chacun) ; crible par mots-clés de 21 bulletins de 1967 à 1971 déjà en cache (196712, 196803
  et 196811 exclus).
- archive.org : `title:(metropolitain) AND (paris) AND date:[1895 TO 1925]`, `title:(chemin de fer metropolitain
  paris)`, `identifier:le-genie-civil*`, `identifier:geniecivil*`, Annales des ponts et chaussées 1898-1912,
  Nouvelles annales de la construction.
- Moteur de recherche : profils en long de la ligne 1 sur archive.org ; enquête publique, étude d'impact ou avis de
  l'Autorité environnementale pour la rénovation de la gare RER ; *Techniques et Architecture*, *Travaux*, RGCF 1970 ;
  plans et coupes de la station sur Commons.

## Documents téléchargés

### 1. `histolab_ratp_per001_196701_supplement2` : L. Lupiac, « Construction de la station Étoile » (ITBTP n° 226, oct. 1966)
Tiré à part de l'article, encarté dans le bulletin RATP de janvier 1967. C'est le document principal du lot. Il donne
des **cotes absolues** (repère non écrit) pour les quatre lignes, et des cotes du sol sur les mêmes figures.

| Objet | Cote écrite | Page | Preuve |
|---|---|---|---|
| Quai RER A | 33,14 (texte) ; (33,18) (fig. 5 et 39) | p. 10 ; p. 9, p. 30 | texte ; cote sur plan |
| Rail RER A | 32,08 | p. 10 (texte), fig. 5 et 8 | texte |
| Radier RER A | 31,39 | p. 10 | texte |
| Rail M2 au croisement de la gare RER | (41,78) | fig. 38 p. 30 (« NIVEAU DU RAIL ») ; fig. 5 | cote sur plan |
| Tunnel M1, partie ouest (sous la Grande-Armée) | (45,84) | fig. 5 p. 9 | cote sur plan, objet non écrit |
| Tunnel M1, partie est, accolé à la station M6 | (48,17) | fig. 5 p. 9 | cote sur plan, objet non écrit |
| Station M6, entre les quais | (48,28) | fig. 5 p. 9 | cote sur plan |
| Tunnel M6, partie ouest (près du puits secondaire) | (48,28) | fig. 5 p. 9 | cote sur plan, objet non écrit |
| Sommet de la voûte RER, sous M2 | (39,88) | fig. 5 p. 9 | objet non écrit |
| Sol : Grande-Armée / centre de la place / Friedland | (56,50) / (57,42) / (56,39) | fig. 5 p. 9 | cote sur plan |
| Sol : puits Friedland ; av. de la Grande-Armée | (56,66) ; (55,80) | fig. 22 p. 23 ; fig. 11 p. 14 | cote sur plan |

Écarts sol-rail sur la même figure : RER 24,3 à 25,3 m (la brochure de 1971 écrit 25 m) ; M2 au croisement 15,6 m
avec le sol du centre de la place (le Génie civil de 1900 écrit 16 m) ; station M6 9,1 m et M1 est 9,2 m.

Ce qui change pour le modèle : le rail M6 interpolé (48,3) est confirmé ; le rail M1 interpolé (46,6) est 1,6 m plus
bas que la cote écrite près de la station (48,17 en 1966, « Rail [48 29] » en 1965). La cote (45,84) est celle du
tunnel M1 à l'ouest, sous la Grande-Armée, en descente vers Argentine. Le repère n'est pas écrit : on ne peut dire
s'il s'agit de NGF orthométrique ou d'un autre système. Seules les différences avec le sol écrit sont sûres.

Texte : sous-sol occupé jusqu'à 17 m environ par M1, M6 et M2 ; radier de M2 « à quelques centimètres » au-dessus de
la voûte RER ; partie ouest sous M1 avec 4 m de terre entre les deux ; M6 à 6 m environ au-dessus de la voûte (anneau
198) ; pénétrations de 3,20 m dans les culées vers le « réseau de couloirs et d'intercommunications ».

**À faire lire par un Lecteur** : p. 7 (fig. 2, coupe pivotée : les cotes du rail de M1 et M6, de 2 mm de haut, sont
illisibles au dernier chiffre à 600 dpi ; passage pour voitures projeté (50,85 ?) ; nappe (22,20)) ; p. 9 (fig. 5,
position en long des sections M1, M6, M2 par rapport aux 225 m de la gare : à mesurer pour placer les cotes, sans
en faire des cotes) ; p. 12 (fig. 8) ; p. 16 (fig. 15) ; p. 28-31 (fig. 33, 34, 39, 40, 41 : croisement M2, gaine
d'escalier mécanique, couloir d'intercommunication). On en attend la confirmation des valeurs ci-dessus, l'objet
exact des cotes (45,84), (48,17) et (39,88), et la position des pénétrations de couloirs le long des quais.

### 2. `histolab_ratp_per001_196505_supplement` : « Les travaux du RER. Branche ouest » (mai-juin 1965)
p. 13, Doc. 133, coupe transversale de la station Étoile. C'est la seule figure où le mot « Rail » est écrit pour M1
et M6 : M1 « Rail [48 29] », M6 « Rail [48 29] » (le dernier chiffre est flou dans les deux cas), M2 « Rail
[41,78] », sol « [57,42] env. ». Un fait (M1). **Lecteur** : p. 13, pour lire le dernier chiffre sur l'image à pleine
résolution ; p. 10-16 pour le tunnel Seine-Étoile et la section Étoile-Auber.

### 3. `histolab_ratp_per001_196701_supplement1` : notice IT 112-66 « Les travaux du RER » (janvier 1967)
p. 18, Doc. 256, avenue de Neuilly : rail M1 (22,62), rail RER (12,08), sol de la contre-allée nord (34,23). Hors du
pôle. La position le long de l'avenue n'est pas écrite. Un fait. p. 19 : même coupe de l'Étoile que la fig. 4 de
Lupiac. p. 26 : place de la Nation, rails M2 (43,58), (43,05) et (42,89), hors lot, à signaler au lot Nation.
**Lecteur** : p. 18, 21-22, 26.

### 4. `histolab_ratp_per001_196601_supplement2` : « L'aménagement des stations du réseau métropolitain » (1966)
Aucune occurrence d'« Étoile ». Aucun apport pour ce lot.

## Faits tirés de bulletins déjà en cache (non relevés par les lots précédents)
- **197101 (janv.-mars 1971), p. 13** : salle de contrôle ouest **sous l'avenue Carnot** (en service depuis février
  1970) ; salle est **sous l'avenue de Friedland** (ouverte le 4 mars 1971, 11 barrières). Côté Friedland, 9
  escaliers mécaniques : **4 des quais à un palier intermédiaire, 3 du palier à la salle, 2 de la salle au
  trottoir**. Deux débouchés à 2 escaliers mécaniques chacun (Friedland, Champs-Élysées). Un **couloir « hors
  contrôle »** relie la salle aux salles d'accès du métro qui encadrent les avenues de Wagram et Hoche (sa longueur
  n'est pas écrite). 6 faits.
- **197003 (mars-mai 1970), p. 15** : la salle Carnot sert à l'entrée, à la sortie et à la correspondance avec les
  lignes 1 et 6 ; liaison prévue avec le parking de l'avenue Foch. 2 faits. Les autres chiffres de cette page sont
  ceux de la brochure de 1971, déjà relevés (`hl_018` à `hl_023`).

## Ce qui n'existe pas ou n'a pas été trouvé
- Aucune enquête publique, étude d'impact ni avis de l'Autorité environnementale sur la rénovation de la gare RER
  2019-2030 : rien n'est remonté (opération sans dossier réglementaire publié, semble-t-il).
- *Techniques et Architecture* n° 2 (1970), *Travaux* et RGCF 1970 sur Étoile : pas en ligne librement.
- archive.org : pas de nouvel ouvrage du domaine public avec un profil en long de M1 ou de la circulaire sud autour
  de l'Étoile. Les volumes du *Génie civil* présents sur archive.org (33, 34, 37, 41-43, 45, 47, 48, 53...) sont déjà
  au registre. La série « Ligne du boulevard de Courcelles à Ménilmontant 1902-1904 » (8 notices, domaine public)
  est faite de photographies isolées de chantier : déclarée, rien n'est attendu en cotes.
- Histolab 1964-1966 : les numéros ordinaires ont des sommaires génériques, ils n'ont pas été téléchargés. Seuls les
  suppléments thématiques ont été triés sur leur description : deux retenus, aucun autre sur Étoile.

## Doutes et choix
- **Quai RER : 33,14 (texte) ou 33,18 (deux figures).** Les deux sont gardés (section 5) : médiane 33,16, sigma
  0,04 m.
- **Objet des cotes des tunnels M1 et M6 sur la fig. 5.** L'objet n'est pas écrit. « Rail probable » d'après la
  convention de la figure : la cote M2 (41,78) y est celle que la fig. 38 nomme « niveau du rail ». Sigma porté à
  0,3-0,5 m. M1 près de la station : 48,17 (1966, fig. 5) et 48,29 (1965, dernier chiffre flou) ; à confirmer par un
  Lecteur.
- **Repère altimétrique non écrit** : les cotes du sol (55,8 à 57,4) sont proches du sol actuel (vers 57 m), sans
  que le système soit établi. Rien n'est converti (D-021).
- Le couloir « hors contrôle » de 1971 est peut-être le « couloir urbain » des pages RATP récentes : non vérifié,
  noté seulement.

## Entités proposées
Nouvelles par rapport au lot `etoile_interieur` : `etoile_tunnel_m1_ouest`, `etoile_palier_friedland`,
`etoile_salles_acces_metro_wagram_hoche`, `etoile_liaison_parking_foch`, `m1_tunnel_avenue_de_neuilly`.
Les autres sont reprises de `etoile_interieur` (`etoile_gare_rer_a`, `etoile_quais_m1`, `etoile_quais_m6`,
`etoile_boucle_m6`, `etoile_tunnel_m2_traversee`, `etoile_salle_carnot`, `etoile_salle_friedland`,
`etoile_couloir_urbain`, `etoile_couloirs_correspondance`, `etoile_acces_friedland`, `etoile_pole`,
`etoile_quai_rer_a_est`, `etoile_quai_rer_a_ouest`).
