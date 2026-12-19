# Vérification à l'aveugle : ancrages Étoile 1965-1966 (et_001, et_002, et_003, et_004, et_010, et_011)

Vérificateur, contexte neuf. Méthode : lecture des sources d'abord, écrite ici, puis ouverture du lot.

## Étape 1 : lectures indépendantes (écrites le 2026-12-13 à 22:45, AVANT l'ouverture du lot)

À cette heure, ni `data/interim/depth-hunter/etoile_1965_1966.jsonl`, ni `reports/modeler/etoile_1965_1966.md`,
ni `pipeline/inference/etoile_anchors.py`, ni les lots `data/interim/document-reader/etoile_*.jsonl` et
`navigateur_pages.jsonl` n'ont été ouverts. Seuls ont été lus : CONSIGNE.md (sections 7, 11-13), DECISIONS.md
(D-015, D-020/D-021 « Cotes anciennes », D-022), les cinq sources ci-dessous, les lignes « Hôpital Bicêtre »,
« Étoile », « Fontenay » de `data/interim/anchors_detail.parquet` et l'article Wikipédia anglais de la station
Hôpital Bicêtre.

Empreintes recalculées : PDF 1965 `4553e455…a7ca`, PDF 1966 `ca2bbf8b…5141`, page Val de Fontenay `391b3a11…f19b`,
page world-architects `0a23e218…4fcfc` : identiques aux `.sha256` déposés. Les deux PDF sont des scans à 200 dpi
(images 1652 × 2124 px pour une page A4) : un rendu plus fin agrandit sans ajouter d'information ; les lectures
ci-dessous sont faites sur des agrandissements de ces 200 dpi.

### A. Notice RER 1965 (`histolab_ratp_per001_196505_supplement`), p. 13 du PDF, Doc. 133

Titre écrit : « Section "La Défense - Étoile" / STATION ÉTOILE / Coupe transversale / TERRASSEMENTS DE LA VOUTE A
PLEINE SECTION ». Texte de la page : « La réalisation de la station Étoile de la future transversale Est-Ouest est
actuellement bien avancée » ; « Cette station de 225 m de longueur sera… » ; « se trouve sous trois lignes de métro
en exploitation ».

Cotes de niveau écrites (entre crochets ou parenthèses) et objet écrit à côté :

| Cote lue | Objet écrit | Netteté, lectures possibles |
|---|---|---|
| `[57.42] env` | ligne du sol (rue), à gauche de l'arc, juste au-dessus de l'axe de la station RER | net ; « env » écrit. Lecture 57.42 (57.12 très peu probable). Confirmée par le profil en long de 1966 (Fig. 5) : « Sol (57,42) » au centre de la place. |
| `(58.62) env` | ligne du sol au pied de l'arc de triomphe (soubassement) | 2e chiffre barré par un trait vertical : 58.62 le plus probable, 59.62 non exclu. « env » écrit. |
| `Rail [48.29]` | sous « ligne n°1 / station "ETOILE" » | 1er chiffre en partie masqué par l'axe : 48.29 (48.28 possible). |
| `Rail [48.2?]` | sous « ligne n°6 / station "ETOILE" » | dernier chiffre noyé dans les hachures : 48.25, 48.28 ou 48.29. Le profil de 1966 écrit « (48,28) » pour la station de la ligne 6 : lecture retenue 48.28, plage 48.25-48.29. |
| `Rail [41.79]` | sous « ligne n°2 » (aucun mot « station ») | 41.79 ou 41.78 ; le texte OCR et l'article de 1966 (Fig. 5 et Fig. 38 « NIVEAU DU RAIL (41,78) ») donnent 41.78. |
| `Rail [32.08]` | sous « station "ETOILE" » du RER (voûte de 21 m, quais de 7,00) | net : 32.08. Confirmé par l'article de 1966 (texte et figures). |
| `[50.83]` | sans légende : boîte rectangulaire peu profonde entre la ligne 6 et l'arc | net ; objet non écrit (le dessin de 1966, Fig. 4, place au même endroit un « passage souterrain pour voitures (projeté) »). Pas un rail. |
| `5600` | sans crochets, au bout d'un trait sous les fondations de l'arc | écrit comme les cotes de longueur (700, 463, 2097, 3013, en cm) ; nature ambiguë ; inutilisable. |

Coupe par la station ou par le tunnel (ce qui est écrit) : ligne 1 « station "ETOILE" », ligne 6 « station
"ETOILE" », RER « station "ETOILE" » ; ligne 2 : seulement « ligne n°2 », section étroite à une voûte, **pas de mot
« station »** (l'article de 1966 parle du « tunnel de la ligne no 2 » sous la place et dit la voûte RER « calée
directement sous le radier du souterrain de la ligne n° 2 »). Je lis donc : M1, M6 et RER par leurs stations, M2 par
son tunnel.

Repère altimétrique : aucun repère écrit sur la figure ni dans le texte du document (recherche NGF, nivellement,
repère, altitude dans le texte OCR des 20 pages : aucune occurrence pertinente ; les figures examinées n'en portent
pas). Règle D-021 « Cotes anciennes » : seule la différence sol − rail sur la même figure peut servir.

Différences sol − rail sur Doc. 133 (sans conversion) :
- RER : 57.42 − 32.08 = **25.34 m** (le sol 57.42 est écrit à l'aplomb de la station RER ; avec 58.62 : 26.54 m).
  Contrôle grossier à l'échelle (largeur 30,13 m = 443 px) : 25,3 m ≈ 370 px mesurés, cohérent.
- M1 station : 57.42 − 48.29 = 9.13 m (le sol au droit de la M1, plus à gauche, est un peu plus bas sur le dessin :
  la valeur est plutôt un majorant de ~0,3 m ; 58.62 donnerait 10.33 m, mais ce sol est loin, au pied de l'arc).
- M6 station : 57.42 − 48.28 = 9.14 m (9.13-9.17 selon la lecture du dernier chiffre).
- M2 tunnel : 57.42 − 41.78 = 15.64 m (point de tunnel, pas de station).
L'état : RER = ouvrage en construction en 1965 (« sera constituée ») ; M1, M6, M2 = existants en exploitation.

### B. Même PDF, p. 15, Doc. 137

Titre écrit : « Section "Étoile - Auber" / sous la station "Saint-Augustin" / Coupe transversale / PROCÉDÉ
TRADITIONNEL + POMPAGE ». La coupe montre en haut la voûte de la ligne 9 étiquetée « ligne n° 9 / station "S^T
AUGUSTIN" » (deux voies et quais), en bas le tunnel RER (largeur 8,70, hors tout 10,75), sous « boulevard haussman ».

| Cote lue | Objet écrit | Netteté |
|---|---|---|
| `(32.02)` | sol au pied de la façade gauche | net |
| `(31.78)` | sol, chaussée | net |
| `Ground(31.67)` | sol, sur l'axe | net (seule cote marquée « Sol ») |
| `(31.65)` | sol, chaussée | net |
| `(31.77)` | sol au pied de la façade droite | net |
| `(28.00)` | radier de l'égout gauche (pied de mur) | net ; pas un rail |
| `R(27.87)` | radier de l'égout droit | net ; pas un rail |
| `Rail (23.00)` deux fois | les deux voies de la ligne 9, station Saint-Augustin | net |
| `(26.20)`, `(20.50)`, `(8.20)` | traits de limites géologiques (alluvions modernes / anciennes / marnes et caillasses / calcaire) | nets ; pas des objets |
| `Rail (6.40)` | voie du RER, tunnel « sous la station » | net |

Coupe : par la **station** Saint-Augustin de la ligne 9 (mot « station » écrit) ; le RER est en **tunnel** (aucune
station RER à Saint-Augustin). Pas de repère écrit.

Différences sol − rail (sol d'axe 31.67 ; plage des sols écrits 31.65-32.02) :
- ligne 9, station Saint-Augustin : 31.67 − 23.00 = **8.67 m** (8.65 à 9.02 selon le sol pris) ;
- RER, tunnel sous Saint-Augustin : 31.67 − 6.40 = **25.27 m** (25.25 à 25.62). Point de tunnel, pas de station RER.
État : ligne 9 existante (en service) ; tunnel RER en projet en 1965 (le tronçon Étoile-Auber sous Saint-Augustin
n'était pas commencé ; la page dit des travaux voisins « vont commencer incessamment »).

### C. Article de 1966 (`histolab_ratp_per001_196701_supplement2`, Annales ITBTP n° 226, octobre 1966, séance du 22 février 1966)

- Cote du rail RER écrite **dans le texte**, p. 10 du PDF, § « b) Projet retenu : Une station unique » : « Il est
  situé à 1,75 m sous le niveau des quais à la cote 31,39, le niveau du rail étant à la cote 32,08 » (le même
  paragraphe : « quais établis à la cote 33,14 »).
- Sur les figures : p. 9, Fig. 5 « Profil en long » : « Niveau du rail (32,08) », « Quai (33,18) » (écart de 4 cm
  avec le 33,14 du texte), « Sol (56,50) » côté Grande Armée, « Sol (57,42) » au centre, « Sol (56,39) » côté
  Friedland ; L. n°1 « (45,84) » et « (48,17) » (tunnels, aux deux bouts), L. n°6 « (48,28) » (tunnel et station),
  L. n°2 « (41,78) », « (39,88) » (extrados de la voûte), Collecteur Marceau « (24,37) », Nappe « (22,00) env. ».
  P. 12 et 28 : « NIVEAU DU RAIL (32,08) » sur les coupes transversales ; p. 23, Fig. 22 : « SOL (56,66) » au puits
  d'accès Est. Aucun repère (NGF ou autre) écrit.
- Profondeur en mots, résumé p. 4 : « à une profondeur de 25 m environ ».
- Construit ou projet : l'ouvrage (gros œuvre) est **construit** : p. 32, « La jonction du dernier anneau de la
  station avec la partie Ouest de la voûte précédemment exécutée a été effectuée le 10 septembre 1965 » ; p. 33
  (discussion) « le gros œuvre de la station "Étoile" est complètement terminé » ; p. 5 (avant-propos) « la station
  "Étoile" et le souterrain "Étoile-Auber", sur 700 m… sont à peu près achevés ». Mais la cote du rail est une cote
  de conception (§ « Projet retenu ») : la voie n'est pas posée en 1966 (aménagements « avant de poursuivre plus
  avant les aménagements de la station », p. 32). Ma lecture : ouvrage existant, rail à sa cote de projet sur un
  radier construit à la cote 31,39 ; l'incertitude de pose est faible (centimétrique à décimétrique).
- Différences sol − rail possibles dans l'article : 57.42 − 32.08 = 25.34 (centre, Fig. 5) ; 56.50 − 32.08 = 24.42
  (puits Ouest) ; 56.39 − 32.08 = 24.31 (puits Est, Fig. 5) ; 56.66 − 32.08 = 24.58 (Fig. 22, figure différente).

### D. `navigateur_ratp_val_de_fontenay_modernisation/page.txt`

Oui. Phrase : « le nouvel accès/ sortie 6 "Place du Général-de-Gaulle" menant directement, et uniquement, au quai du
RER A en direction de Paris - St-Germain-en-Laye - Poissy - Cergy a été mis en service durant l'été 2026. En voirie,
il est situé avenue Val de Fontenay. Il est pourvu d'un large escalier fixe qui amène au quai 6,25 m plus bas. »
Dénivelée **6,25 m** entre l'accès 6 (son débouché « en voirie », avenue Val de Fontenay ; la page ne dit pas que ce
point est au niveau du relief naturel ni où commence l'escalier : un front de vente et une ligne de contrôle sont
mentionnés après) et le **quai direction Paris** (un seul quai, l'autre non dit). C'est une dénivelée quai, pas rail
(rail ≈ quai − ~1 m, valeur non écrite ici). Ouvrage existant (mis en service été 2026). Station : Val de Fontenay
(RER A), pas Fontenay-sous-Bois.

### E. `navigateur_world_architects_kremlin_bicetre/page.txt`

Oui : « La gare dont les quais se trouvent à 22 mètres en sous-sol » ; objet : les quais de la gare du
Kremlin-Bicêtre (Grand Paris Express, ligne 14, station appelée Hôpital Bicêtre / Kremlin-Bicêtre Hôpital) ; par
rapport au « sous-sol », sans autre précision (sol non défini). Le texte est rédigé au futur pour la gare (« la
présence demain de la nouvelle gare stimuleront ») : texte de projet ; « Année 2024 ». Architecte : « Jean-Paul
Viguier et Associés ».
Indépendance : dans `anchors_detail.parquet`, Hôpital Bicêtre a déjà deux appuis retenus : 26 m (`cp_m10m14_058`,
quais, sortiraparis) et 22 m (`cp_m10m14_059`, wikipedia_en, « Depth 22 m (72 ft) », objet « inconnu »). L'article
Wikipédia anglais attribue sa profondeur de 22 m à la référence 1, la page de projet du cabinet Viguier
(viguier.com, « gare-du-kremlin-bicetre »). La page world-architects est une fiche de projet du même cabinet
Viguier. **Source commune : la valeur de world-architects n'est pas indépendante du 22 m déjà retenu** ; elle en
précise seulement l'objet (quais). L'ajouter comme troisième appui serait un double compte.

---

## Étape 2 : verdicts (après ouverture du lot, 2026-12-13, ~23:00)

Lot ouvert ensuite : `data/interim/depth-hunter/etoile_1965_1966.jsonl` (6 candidats),
`reports/modeler/etoile_1965_1966.md`, `pipeline/inference/etoile_anchors.py` (parcouru),
`tests/test_etoile_anchors.py`. Verdicts lisibles par la machine : `ancrages_etoile_1965_1966.json`.

| Id | Station, ligne | Ma lecture (étape 1) | Lot | Verdict |
|---|---|---|---|---|
| et_001 | Charles de Gaulle-Étoile, M1 | 57.42 env − 48.29 (48.28) = 9.13 m, station, rail | 9.135 m, rail, sigma 1,0, existant | **accord** |
| et_002 | Charles de Gaulle-Étoile, M6 | 57.42 env − 48.28 (48.25-48.29) = 9.14 m, station, rail | 9.15 m (milieu 48.27), rail, sigma 1,0, existant | **accord** |
| et_003 | Charles de Gaulle-Étoile, RER A | 57.42 env − 32.08 = 25.34 m, station, rail ; ouvrage construit en 1966, rail à sa cote de projet | 25.34 m, rail, sigma 1,0, existant | **accord** (avec remarque de double compte sur cn_003) |
| et_004 | Saint-Augustin, M9 | 31.67 − 23.00 = 8.67 m (8.65-9.02), station M9, rail | 8.67 m, rail, sigma 0,5, existant | **accord** |
| et_010 | Val de Fontenay, RER A | quai direction Paris 6,25 m sous l'accès 6 en voirie, existant | 6.25 m, quai, sigma 0,5, texte, existant | **accord** |
| et_011 | Hôpital Bicêtre, M14 | quais 22 m « en sous-sol », projet, même source (Viguier) que le 22 m Wikipédia déjà retenu | 22 m, quai, sigma 2,7, projeté | **désaccord** (non indépendant) |

Taux de désaccord : 1 sur 6 (16,7 %). Erreurs de lecture : 0 sur 6 (toutes les valeurs du lot sont celles que j'ai
lues à l'aveugle, au centimètre près ; M6 : 48.27 au lieu de 48.28, sans effet). Le seul désaccord porte sur
l'indépendance d'une source, question que le Modélisateur m'avait renvoyée.

**Verdict du lot, au sens de la section 12 : au-dessus du seuil de 10 % (16,7 %), donc rejeté et à refaire une
fois.** Choix consigné : j'applique la règle à la lettre, en comptant tous les désaccords. La reprise se réduit à
retirer et_011 (ou à lui faire remplacer cp_m10m14_059, voir plus bas) ; les cinq autres candidats ne demandent aucune
correction. Note pour l'agent principal : `pipeline.inference.anchors` lit les verdicts candidat par candidat et
retiendrait les cinq « accord » même si le lot est déclaré rejeté ; c'est à lui de décider s'il attend la reprise.

**Fait à retirer :** et_011 (doublon de source avec cp_m10m14_059).

### Points contrôlés

- **Différence de deux cotes d'une même figure, sans conversion.** et_001 à et_004 : oui, sol et rail lus sur la
  même figure (Doc. 133 ou Doc. 137), aucun repère écrit, aucune cote convertie en altitude, conformément à D-021
  (« Cotes anciennes »). L'objet est écrit « Rail » dans les quatre cas. et_010 et et_011 sont des profondeurs
  publiées en texte, objet « quai » écrit dans les deux cas, ce que dit le lot.
- **Point d'application.** M1, M6, RER à l'Étoile : le mot « station » est écrit pour chacun sur la Doc. 133.
  M9 à Saint-Augustin : « station "S^T AUGUSTIN" » écrit. Aucun candidat de station n'est tiré d'une coupe de tunnel.
- **Sigma.** Couvre les lectures possibles (0,005 à 0,02 m), le « env » (plancher 1 m), la pente du sol de la place
  (≈ 0,3 m au droit de la ligne 1) et, pour Saint-Augustin, la plage des sols écrits (0,35 m au plus). Le pipeline
  ajoute en plus le sigma du sol de référence (≥ 1 m).
- **et_003 « existant ».** Fondé par l'article de 1966 : la cote 32,08 est écrite dans le texte et sur la coupe
  « de l'ouvrage terminé » ; le gros œuvre est achevé (jonction du dernier anneau le 10 septembre 1965, « gros œuvre
  complètement terminé »). Restriction : la cote du rail est celle du « Projet retenu », les voies ne sont pas posées
  en 1966. Mais le radier est construit à 31,39 et le rail en est à 0,69 m : l'erreur de pose possible est bien
  inférieure à 1 m. Ne pas majorer de 10 % me paraît justifié. Le lot dit « quai 33,18 et radier 31,39 existants » :
  le texte ne dit pas que les quais sont construits (formule un peu forte, sans effet). L'écart quai 33,14 (texte)
  / 33,18 (figure) est réel ; le lot le note.
- **Double compte.**
  - et_003 contre cn_003 (brochure 1971, « 25 m sous le sol », sigma 2) : les deux ne viennent pas du même
    document, mais le « 25 m » rond de 1971 est très probablement l'arrondi de la même cote de projet. Par le
    précédent de Porte Maillot (D-022, addendum « Cote écrite avant profondeur ronde »), et_003 devrait remplacer
    cn_003, qui passerait en `CONFIRMATIONS`. Si les deux restent, l'effet est faible (0,34 m d'écart). Le format
    `correction` du verdict ne permet pas de l'imposer : je le signale.
  - et_011 contre cp_m10m14_058 (26 m, sortiraparis) et cp_m10m14_059 (22 m, Wikipédia EN) : Wikipédia EN cite pour
    son 22 m la page de projet du cabinet Viguier ; world-architects publie la fiche de projet du même cabinet. Le
    second 22 m serait compté deux fois : **désaccord**. Suggestion : ne garder qu'un seul 22 m. et_011 est
    préférable à cp_m10m14_059 (objet écrit « quais », preuve texte, plus près de la source) et pourrait le
    remplacer, en état projeté.
  - et_004 : aucun appui existant de Saint-Augustin (M9) dans `anchors.parquet` ni dans `anchors_detail.parquet`.
  - et_001, et_002 : aucun appui existant pour M1 ni M6 à l'Étoile. et_010 : aucun appui à Val de Fontenay
    (`v4_ra_008` porte sur Fontenay-sous-Bois et n'est pas retenu).
- **Candidats écartés par le Modélisateur.** J'approuve les écarts que j'ai pu contrôler sur les sources :
  - **ligne 2 à l'Étoile** : sur la figure, « ligne n°2 » sans « station ». C'est un tunnel, et le rail 41,78 vaut déjà
    l'appui actuel de la station (41,79) : recoupement, pas un appui.
  - **ligne 1 en tunnel** (fig. 5 de 1966, 45,84 et 48,17) : nombres sans le mot « Rail », points de ligne, pas de sol
    au droit de 45,84.
  - **RER sous Saint-Augustin** (Doc. 137) : tunnel, pas de gare RER.
  - **avenue de Friedland** (Doc. 135) : tunnel. Je n'ai lu que le texte OCR de la p. 14.
  - **Auber** : sur la Doc. 138 de 1965 (p. 16), aucune cote de sol n'est écrite. Le rail RER est « Rail(1?0) », 1,20
    ou 1,70 (illisible à 200 dpi). La ligne 3 y est « ligne n° 3 », sans station, « Rail (22,18) ». L'écart tient pour
    ce seul motif.
  - Non contrôlés, sources non relues : avenue de Neuilly (Doc. 256), Nation (Doc. 266), Nanterre, station « M », La
    Défense, et les pages navp_049, navp_027, navp_012.
  - Aucun des six candidats ne me paraît à écarter pour un autre motif que celui d'et_011, et aucun écart contrôlé ne
    me paraît à reprendre.
- **Remarque d'information.** Sur la Doc. 137, il y a 16,60 m entre le rail M9 et le rail RER, contre 8,2 m dans le
  modèle. Le tunnel RER A du modèle sous Saint-Augustin est donc probablement trop haut, ou mal placé. Le Modélisateur
  le signale aussi. Rien n'entre.

### Tests

`uv run pytest tests/test_etoile_anchors.py -q`, sortie telle quelle :

```
...............                                                          [100%]
15 passed in 0.33s
```

- `tests/test_etoile_anchors.py` n'est pas suivi par Git (`??`) : il n'a pas d'historique, donc je ne peux pas
  vérifier s'il a été modifié depuis sa création.
- Lecture du fichier :
  - aucun `skip` ni `xfail` actif dans cette exécution. Deux `skip` conditionnels existent, « modèle absent » et
    « lot absent » ; ils ne se sont pas déclenchés ;
  - les seuils sont cohérents avec la consigne (sigma ≥ 0,5 ; ≥ 1 avec « env » ; ≥ 2 et objet « inconnu » sans le
    mot « rail »).
- Deux faiblesses, pas des assouplissements :
  1. `test_expected_candidates` exige la présence d'et_011 : le test fige un candidat que je juge non indépendant. Si
     et_011 est retiré, ce test devra changer : ce changement sera légitime, et il faudra le consigner.
  2. Aucun test ne contrôle la règle « station et non tunnel » autrement que par la liste des écarts (`DISCARDED`)
     codée à la main.
- Étiquettes de preuve : `elevation_on_plan` pour les différences, `text` pour les deux pages, étiquette « profondeur
  déduite… repère non écrit, aucune cote convertie en NGF ». Elles sont justes. Je n'ai trouvé aucune étiquette fausse.
- Tests d'acceptation (`tests/acceptance/`) : un seul commit (création, c9f18e5), aucune modification depuis, aucun
  `skip` ni `xfail`.

### Ce que je n'ai pas pu vérifier

- Le sol IGN aux points de station et à l'accès 6 de Val de Fontenay (valeurs du rapport du Modélisateur, non
  recalculées).
- La reprise de la Doc. 137 dans la notice de 1967 (PDF p. 21), non relue.
- Les figures 1967 (Neuilly, Nation, Nanterre, Auber 1967), non relues.
- Dans les deux PDF, le texte OCR ne contient aucun repère altimétrique, et je n'en ai vu aucun sur les figures
  examinées. Je n'ai pas examiné visuellement chaque figure des 56 pages.
- La page viguier.com elle-même : non consultée, pas d'autre accès réseau que Wikipédia autorisé. Le lien
  world-architects ↔ Viguier repose sur la mention « Architecte : Jean-Paul Viguier et Associés » de la page déposée.

## Second passage (lot refait une fois, contrôlé le 2026-12-13 vers 23:30)

Fichiers relus :
- `data/interim/depth-hunter/etoile_1965_1966.jsonl` : cinq candidats ;
- la partie « Reprise après verdict » de `reports/modeler/etoile_1965_1966.md` ;
- `pipeline/inference/etoile_anchors.py` : contrôle de `build_candidate` et `DISCARDED` ;
- `REPLACEMENTS` et `apply_replacements` dans `pipeline/inference/anchors.py` ;
- `tests/test_etoile_anchors.py` et `tests/test_anchors_replacements.py`.

### 1. Les cinq candidats en accord n'ont pas bougé

J'ai comparé chaque champ (hors note) à ma copie du premier passage. Pour et_001, et_002, et_003, et_004 et et_010,
tout est identique :
- profondeur, résolution, sigma, état, objet, preuve, étiquette ;
- citation, page, figure, calcul, motif du sigma ;
- faits d'origine, confirmations, recoupements, désaccords.

Seule la note d'et_003 change, comme annoncé. Elle ne dit plus les quais « existants ». Elle écrit désormais : radier
construit à 31,39, rail à 0,69 m au-dessus, cote du projet retenu, quais non dits construits (33,18 sur les figures,
33,14 dans le texte), remplacement de cn_003. C'est exactement ma remarque. **Accord maintenu pour les cinq.**

### 2. et_011 retiré ; Hôpital Bicêtre sans double compte

- Le lot ne contient plus aucun candidat d'Hôpital Bicêtre. `pipeline.inference.anchors._read` ne lit pour ce lot
  que et_001, et_002, et_003, et_004 et et_010.
- navp_054 n'apparaît que dans `DISCARDED`, catégorie « confirmation ». Ce classement est documentaire :
  `pipeline.inference.anchors` ne lit pas navp_054 du tout. Rien ne change pour cp_m10m14_059.
- `anchors_detail.parquet` garde pour cette station cp_m10m14_058 (26 m) et cp_m10m14_059 (22 m), les deux retenus.
  La médiane porte sur deux valeurs, comme avant le lot. Aucun chemin ne fait entrer un second 22 m.
- J'accepte le choix du retrait plutôt que de la substitution. Les raisons du Modélisateur sont justes :
  cp_m10m14_059 est déjà vérifié, l'altitude est la même, et son sigma est plus large, ce qui est prudent.

Notation dans le JSON : et_011 garde `"verdict": "desaccord"`, avec `"statut": "retire_du_lot"` et `"passage": 2`.
Je garde « desaccord » à dessein :
- `pipeline/inference/anchors.py` ne retient que « accord » ;
- `pipeline/export/canonical.py` écarte un fait « desaccord ». Un autre mot, par exemple « retire », lui ferait
  faire entrer le fait comme « non contrôlé » s'il réapparaissait dans un lot.

Comme l'identifiant n'est plus dans aucun lot, l'entrée ne sert plus qu'à garder la trace.

### 3. Remplacement de cn_003 par et_003

Le code fait ce qu'il dit :
- cn_003 ne passe en confirmation que si et_003 figure parmi les retenus (verdict « accord » et tous les filtres
  passés) **et** si cn_003 était lui-même retenu ;
- son motif devient « confirmation : … », ce qui trace l'écart dans `anchors_detail.parquet` et dans le décompte
  de `reports/anchors.md`.

Simulation sur le vrai `anchors_detail.parquet`, en mémoire, sans rien écrire : j'ai ajouté une ligne et_003
retenue et appliqué `apply_replacements`.
- Résultat : cn_003 passe à « non retenu, confirmation », et_003 reste retenu.
- Aucune autre ligne ne change ; « 1 changement », celui de cn_003.
- Les tests couvrent les deux branches : remplaçant retenu et remplaçant non retenu.

Conséquences :
- la station n'a jamais deux appuis de même origine : un seul des deux est retenu à la fois ;
- elle n'a jamais zéro appui : si et_003 n'est pas retenu, cn_003 reste.

Deux limites du mécanisme, sans effet aujourd'hui (remarques, pas des désaccords) :
- (a) `apply_replacements` ne vérifie pas que le remplaçant est à la même station et sur la même ligne que
  l'appui remplacé. Une entrée mal écrite dans `REPLACEMENTS`, ou une `correction` de station sur et_003, pourrait
  retirer un appui ailleurs et laisser une station sans appui. Le retrait resterait tracé (« confirmation : … »),
  mais rien ne le bloquerait. Je recommande d'ajouter ce contrôle et le test correspondant.
- (b) Le mécanisme ne peut pas écarter un appui « sans le dire » :
  - chaque entrée porte un motif écrit ;
  - il n'agit que sur les identifiants inscrits dans le dictionnaire ;
  - il n'existe aujourd'hui qu'une entrée, cn_003 → et_003.

  Il pourrait toutefois servir à écarter un appui gênant sous un motif de pure forme. C'est une question de revue des
  ajouts à `REPLACEMENTS`, comme pour `CONFIRMATIONS`.

### 4. Contrôle « station et non tunnel » et changement de `test_expected_candidates`

Le contrôle de `build_candidate` refuse une différence si la grandeur du fait du rail, écrite par le Lecteur, ne
contient pas « station » ou contient « tunnel ». Vérification sur les faits :

| Fait | Grandeur écrite par le Lecteur | Résultat du contrôle |
|---|---|---|
| etrer_003 | « cote du rail du tunnel de la ligne 2 au droit de la coupe » | refusé |
| etrer_033 | « cote du rail du tunnel RER sous la station Saint-Augustin » | refusé (contient les deux mots) |
| etrer_049 | « …de la ligne 1 sous l'avenue de Neuilly » | refusé |
| etrer_001, etrer_002, etrer_004, etrer_034 | « …de la station… » | acceptés |

C'est un vrai ajout. Il reste lexical : il dépend de la description du Lecteur, ce que le Modélisateur dit lui-même.
Ma lecture des figures concorde avec ces descriptions.

`test_expected_candidates` : seule a été retirée la ligne qui exigeait et_011 (22 m, projeté). Toutes les autres
assertions sont identiques. L'exigence est remplacée par `test_and_011_removed_after_verdict`, plus strict : aucun
candidat d'Hôpital Bicêtre, et navp_054 classé en confirmation. S'y ajoutent `test_station_and_non_tunnel` et
`test_no_platforms_said_existing`.

C'est un **changement légitime, pas un affaiblissement** :
- il découle du verdict ;
- il touche un test propre au lot, pas un test d'acceptation ;
- aucun seuil n'est relevé et aucun `skip` ni `xfail` n'est ajouté.

Les tests d'acceptation n'ont pas bougé.

### 5. Suite complète

`uv run pytest tests -q`, sortie exacte (dernière ligne et avertissements) :

```
........................................................................ [ 48%]
........................................................................ [ 96%]
.....                                                                    [100%]
2 warnings (osqp : DeprecationWarning « polish », PendingDeprecationWarning « raise_error »)
149 passed, 2 warnings in 3.88s
```

Aucun échec et aucun saut. Les échecs de `tests/test_documented_halls.py` signalés au premier passage ne se
reproduisent plus.

### Verdict du lot refait

- Cinq candidats, cinq accords. **Taux de désaccord : 0 sur 5 (0 %). Lot accepté.**
- Fait retiré : et_011 (déjà retiré par le Modélisateur).
- Remarque à suivre, hors verdict : contrôle « même station et même ligne » à ajouter dans `apply_replacements`.

### Ce que je n'ai pas pu vérifier au second passage

- `pipeline.inference.anchors` n'a pas été relancé : je ne l'ai pas lancé, faute d'écrire hors de `reports/`.
  L'effet réel sur `anchors.parquet` est donc seulement simulé en mémoire.
- Les points non vérifiés du premier passage restent valables : sols IGN, notice de 1967, page viguier.com.
