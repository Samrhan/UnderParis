# Ergonomie de la carte 3D : profondeur, navigation, couches

Demande : « c'est difficile de naviguer et de visualiser réellement la profondeur et les différentes couches ».
Priorités : (1) percevoir la profondeur, (2) naviguer, (3) distinguer les couches.

## Constats (carte utilisée dans Chrome piloté, trois modes, dessus, de côté, dessous)

- **Profondeur illisible dans la vue d'ensemble.** Les tracés ont la couleur de leur ligne : vu de dessus ou en
  oblique, rien ne distingue un tunnel à 5 m d'un tunnel à 35 m. De côté (inclinaison 82 à 85°), le relief
  semi-transparent masque le réseau, tassé sous l'horizon. La graduation NGF n'existe qu'en mode station. Le seul
  moyen de lire une profondeur était l'infobulle, où elle venait en 2e ligne d'un tableau de 10 rubriques.
- **Navigation.** Pas de retour à la vue de départ, pas de vue dessus, de côté ni oblique à un clic. On pivote
  autour du centre de l'écran, pas de l'objet qui intéresse. Pour trouver une station, il fallait la repérer à l'œil
  (ou passer par le sélecteur du panneau, en mode station seulement). Les gestes (clic droit pour pivoter) n'étaient
  dits nulle part hors des bulles des boutons.
- **Couches.** Dans la vue d'ensemble, 23 565 égouts (tous supposés sous l'axe des rues, valeur type) noient le
  métro ; les zones de carrières, grands polygones, captent le survol. On ne pouvait pas isoler une couche
  sans décocher les quatre autres.
- **Mesure en navigateur piloté** (rendu logiciel SwiftShader) : chaque transition par `jumpTo` image par image
  émettait un `moveend`, qui relançait le calcul des étiquettes et de toutes les couches à chaque image.

## Ce qui a été fait

**Profondeur**
- Mode de couleur **par profondeur** (carte de lecture en bas à gauche, touche `C`, `&couleur=depth`) : rampe
  séquentielle claire en surface et froide en profondeur, graduée de 0 à 45 m et plus, sommet par sommet ; gris
  clair au-dessus du sol, gris foncé si le sol est inconnu. Le style du trait (plein, tirets, pointillés) reste la
  fiabilité, et la légende le dit en toutes lettres : la couleur est la valeur centrale.
- **Profil en long** d'une ligne (bouton, touche `P`, `&profil=M14`) : sol MNT IGN (lu tous les 20 m) et terre
  dessous, rail sommet par sommet **sans lissage**, bande ± σ, trait selon la méthode (le segment prend le style le
  moins sûr de ses deux bouts), losanges sur les sommets appuyés sur un fait publié, stations nommées, exagération
  du profil écrite. Survol : profondeur en gros (« ≈ » si elle n'est pas publiée), rail ± σ, sol, méthode,
  station proche, et le même point repéré dans la 3D ; clic : la 3D s'y centre. Le parcours est le plus court
  chemin, dans le graphe ferroviaire de la ligne, entre ses deux points les plus éloignés à vol d'oiseau (une
  première version, « plus long des plus courts chemins », faisait l'aller par une voie et le retour par l'autre
  via la boucle du terminus : écartée).
- **Repères verticaux** : au survol, trait jaune du sommet visé jusqu'au sol, profondeur écrite à côté ; vue
  d'ensemble : un puits fin relie chaque station (au sol) à son quai le plus bas.
- **Exagération verticale** toujours à l'écran (carte de lecture, − / +, touches `[` `]`).
- **Infobulle hiérarchisée** : nom, puis profondeur en gros (± σ), puis la nature de la valeur avec son trait
  (publiée, convertie ou interpolée, « valeur type estimée, pas une mesure »), puis le détail inchangé.

**Navigation**
- Barre de **vues prédéfinies** : départ (`0`), dessus (`1`), oblique (`2`), de côté depuis N / E / S / O, dessous
  (`4`). Transition douce par `CheckOrientation.goA` (image par image avec `jumpTo`, cap par le plus court
  chemin) : essayée au-dessus et **sous l'horizon** (dessous → côté nord → dessous → départ → dessus, glisser et
  double-clic sous l'horizon) sans erreur.
- **Double-clic sur un objet** : la vue se centre dessus (l'axe de rotation passe alors par lui) ; ailleurs, zoom.
- **Recherche** de station ou de pôle (`/`), insensible aux accents, liste au clavier (flèches, Entrée, Échap) :
  vue d'ensemble → la carte s'y rend et l'entoure ; station ou voies → elle l'ouvre.
- **Aide** (`?`) des gestes et raccourcis ; **astuce** de première visite (trois gestes) qui s'efface au premier
  geste ou après 15 s (mémorisée ; masquée dans les captures).
- Le recalcul des étiquettes après un mouvement est différé de 120 ms (un seul recalcul par transition).

**Couches**
- Bouton **« isoler »** par couche (second clic : retour aux couches d'avant).
- **Égouts éteints** au départ de la vue d'ensemble (une note le dit dans le panneau ; ils restent allumés en
  station, et `viewer_check.json` les compte toujours).

Nouvelles captures : `depth_color.png`, `section_line.png` (M14, curseur posé), `station_below_depth.png`.

## Options écartées

- **Vue de côté « sous l'horizon »** (inclinaison 92 à 97°) pour une coupe en 3D : à l'échelle de Paris, les
  objets proches écrasent tout ; le profil en long dit la même chose bien plus lisiblement. Les vues de côté
  restent à 84°, utiles surtout en station.
- **Pivot autour du point sous le curseur** pendant le geste : compenser le centre à chaque image est fragile avec
  le centre surélevé sous l'horizon ; le double-clic pour recentrer couvre le besoin sans toucher aux gestes.
- **Plan de coupe horizontal** (« entre X et Y m sous le sol ») et **estompage avec la profondeur** : utiles, mais
  demandent un filtre par sommet dans le processeur graphique ; la couleur par profondeur répond d'abord au besoin.
- **Opacité par couche**, recoloration des carrières : non faits, faute de temps pour les finir proprement.
- Aucune dépendance ajoutée.

## Ce qui reste gênant

- Vue de côté dans la vue d'ensemble : le relief semi-transparent cache encore le réseau (baisser son opacité aide).
- Les zones de carrières captent toujours le survol dans la vue d'ensemble (« isoler » ou décocher les carrières).
- Profil : une seule voie, branches non suivies (RER, M7, M13) ; pas encore de choix de branche ; bande σ en dents
  de scie là où σ varie d'un sommet à l'autre (c'est la donnée).
- En rendu logiciel (captures), chaque image coûte plus d'une seconde : les transitions y paraissent saccadées.
- La carte de lecture occupe le coin bas gauche ; elle se réduit (« réduire », mémorisé).
