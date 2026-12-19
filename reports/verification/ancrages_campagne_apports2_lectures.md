# Relecture à l'aveugle : deuxième vague d'apports (lectures du Vérificateur)

Écrit avant d'ouvrir `data/interim/depth-hunter/campagne_apports2.jsonl` et
`reports/modeler/apports2_candidates.md`. Seuls fichiers du projet lus avant ce texte :
`data/interim/document_campaign/consigne_apports.md` et `reports/verification/apports2_questions.md`.

Méthode : couche texte par PyMuPDF (environnement du projet, hors ligne), puis rendu des pages à 200 dpi (Génie civil
à 300 dpi, recadrages de cotes à 600-1200 dpi). Images de travail dans le dossier temporaire de session, aucune dans
le dépôt. Page = page du fichier PDF. Fichiers dans `data/raw/apport_utilisateur/`, non modifiés.

## Q1. Saint-Denis Pleyel (`170616_AVP_..._Livret_2-195-388.pdf`, p. 153-155)

- p. 154, couche texte et image : « Niveau N-4 (+ 9,50 m NGF) - quais ». Repère écrit : NGF.
- p. 153 : « Rez-de-chaussée (+37,50 mètres NGF) – espace d'accueil/hall ». Repère : NGF.
  Autres niveaux écrits p. 153 : N-1 +29,50 m NGF, N-2 +22,50 m NGF, N-3 +15,50 m NGF.
- Ligne 14 : p. 154 énumère les quais du niveau N-4 : « Quai B : Ligne 15 [...] 14 en direction d'Orly et Paris »
  et « Quai 2 : Terminus de la ligne 14. » Les quais de la ligne 14 sont donc au niveau N-4 (un seul niveau de quais
  écrit pour les quatre lignes ; aucune cote propre à la ligne 14).
- p. 155 : « profondeur relative de la boite gare (quais à -28,00 m /TN) ». Comptée depuis le terrain naturel (TN).
  Cohérence : 37,50 − 9,50 = 28,00 m.
- Objet : niveau des quais (dalle de quai), pas le rail. Statut : projeté (AVP 2017).
- Anomalie écrite : p. 154 « Niveau N-5 (+13,20 m NGF) – sous-quais » alors que le même paragraphe dit
  « Situé 2,30 mètres sous les quais » : 9,50 − 2,30 = 7,20. La cote N-5 est fausse (coquille) ; elle ne touche pas
  la cote des quais, que confirment le RDC et les 28,00 m.
- Figure 14 (p. 154) : axonométrie sans cote. Confiance : haute. Rien d'illisible (couche texte).

## Q2. Sevran-Beaudottes, RER B (`170616_AVP_..._Livret_2-1-194.pdf`, p. 152, 175, 177)

- p. 152 : « les deux quais du RER B (Niveau S1 – 49,0 m NGF) ». Repère : NGF. Objet écrit : le niveau S1, désigné
  comme celui des quais. Statut : existant.
- p. 175 : « hauteur 115cm » pour chacun des deux quais latéraux. « La gare actuelle est souterraine ».
- p. 177 : « La cote en Z du radier du passage sous voies [...] à 42.38 » ; « soit 7.72 m. sous les quais, soit à
  6,57 m du Z rail. » Repère de 42.38 : **non écrit** (ni NGF ni autre). Objet : radier d'un passage souterrain
  projeté (« en première approche »).
- Calcul (déduit, pas écrit) : quai = 42,38 + 7,72 = 50,10 ; rail = 42,38 + 6,57 = 48,95 ; quai − rail = 1,15 m, égal
  à la hauteur de quai de la p. 175. La p. 177 est donc cohérente en elle-même.
- Quai ou rail pour la p. 152 ? Le texte dit « quais ». Mais 49,0 coïncide à 5 cm près avec le rail déduit de la
  p. 177 (48,95) et s'écarte de 1,10 m du quai déduit (50,10). Deux lectures possibles : (a) le « niveau S1 » arrondi
  désigne en fait le niveau des voies (rail) et le mot « quais » désigne l'accès ; (b) 49,0 est bien le quai et la
  cote 42,38 de la p. 177 n'est pas dans le même repère ou pas au même point. Le document ne permet pas de trancher
  formellement. Indice fort pour (a), mais 42,38 n'a pas de repère écrit, donc il ne peut pas, selon les règles,
  corriger une cote NGF.
- Conséquence : rail entre 47,85 (si 49,0 = quai, moins 1,15) et 49,0 (si 49,0 = rail) ; incertitude de l'ordre de
  ±0,6 m autour de 48,4, ou valeur 48,95 si l'on accepte (a).
- Image p. 177 (figure 26) : plan sans cote d'altitude lisible. Confiance : haute sur les valeurs, moyenne sur l'objet.

## Q3. Sevran-Livry, RER B (même fichier, p. 122, 140)

- p. 122 : « les altimétries des trois quais du RER B oscillent entre 56,25 mètres NGF et 57,67 mètres NGF ».
  Repère : NGF. Aussi : « Le bâtiment voyageurs existant s'implante ainsi à 56,30 mètres NGF » et « Le passage sous
  voies RER existant est à 52,92 mètres NGF ». Statut : existant.
- La phrase ne dit pas quel quai a quelle cote ; « trois quais » inclut le quai 1 de secours (non RER).
- p. 140, hauteurs de quai : quai 1 « hauteur 55cm » ; quai central 2 « hauteur 115cm côté voie 2 bis / 104cm côté
  voie 1 direction » ; quai 3 « hauteur de 115cm ». Gare de surface (voies au sol, souterrain d'accès).
- Objet : quais (pas le rail). Écart de la fourchette : 1,42 m. Confiance : haute sur les nombres ; l'attribution de
  chaque cote à chaque quai est impossible.

## Q4. Saint-Maur – Créteil, RER A (`160412_AVP_MOA_L15S_CH_4_1_2_a_4_1_9_Livret_2.pdf`, p. 62, 64)

- p. 62 : « Niveau quai RER A : +5.80m / 44.40 NGF » ; « Niveau Rdc, niveau de référence : 0.00 m / 38.60 NGF ».
  Repère : NGF. Objet : niveau de quai RER A (existant) ; RDC de la gare GPE projetée.
- p. 64 : « dont ses quais se situent à 44.40NGF, soit + 5m80 par rapport au niveau RDC ».
- Hauteur de quai : non écrite sur ces pages. Le quai RER A est au-dessus du RDC GPE (+5,80 m).
- Remarque : p. 62, la mezzanine est écrite deux fois avec des cotes différentes (-04.00 et -07.00 NGF pour
  -42.60 m) ; sans effet sur la cote du quai RER A, écrite deux fois à l'identique. Confiance : haute.

## Q5. Porte de Saint-Cloud (`Le_Génie_civil_..._bpt6k64900724.pdf`, p. 6 = p. 248 imprimée, fig. 5)

- Légende : « Coupe transversale de la station « Porte de Saint-Cloud », avec trois quais et cinq voies. »
  La coupe désigne la station des voyageurs, pas le tiroir ni un raccordement (le tiroir est décrit à part,
  « souterrain à trois voies de 160 mètres »).
- Cotes lues sur l'image (300 dpi, puis recadrage) : sol « (36,200) » à gauche et « (36,100) » à droite ; rail
  « R (27,48) » sous chacune des trois zones de voies. Toutes entre parenthèses. Lisibilité bonne.
- Repère : **non nommé** sur la figure ni sur la page ; ailleurs dans l'article (p. 3-4 du PDF) le rail est donné « à
  la cote (20,03) » sans nom de repère non plus. Ancien repère probable, non écrit : aucune conversion.
- Différence sol − rail (même figure) : 36,20 − 27,48 = 8,72 m ; 36,10 − 27,48 = 8,62 m.
- Statut : **projeté**. Article du 1921-03-19 (page 2 du PDF : « 1921-03-19 »), au futur : « la station « Porte de
  Saint-Cloud » [...] qui comportera cinq voies, sera établie sous le rond-point ». Rien dans le document ne dit que
  l'ouvrage a été construit tel quel.
- Autre cote de la figure : hauteur hors tout « 8,30 », hauteur libre « 4,30 », dalle « 1,80 » (lecture : 1,80 ou
  0,80, peu net). Confiance : haute sur 36,200 / 36,100 / 27,48.

## Q6. Ouvrages annexes OA 332 et OA 631 (`170616_AVP_..._Livret_3.pdf`, p. 75, 90)

- Couche texte : seulement les titres (« Figure 75 – Coupes du puits OA 332 », « Figure 93 – Coupe du puits OA 631 »).
  Les cotes sont dans des images raster de faible résolution ; le zoom (jusqu'à 1200 dpi) n'ajoute pas de détail.
- OA 631 (p. 90) : sol « 40.870 NGF » (étiquette N0), rail « -1.690 NGF » étiquette « Z Rail_L14 » (le 6 pourrait
  être un 8, flou), aussi « 12.242 NGF » « Z Rail_L15 ». Repère : NGF. Chaîne de cotes cohérente : S6 4.690,
  S7 -1.910, S8 -4.610. Différence sol − rail L14 ≈ 42,56 m (ou 42,76 si -1,890). Confiance : moyenne.
- OA 332 (p. 75) : étiquettes floues. Lecture probable : N0 « 38.730 NGF » (premier chiffre peu net, on lirait
  aussi 58 ; 38,73 est confirmé par S0 37.430 + 1,30), « QUAI » ≈ 6.78x NGF, « ZR » ≈ 5.68x NGF, S6 ≈ -0.315 NGF.
  L'étiquette rail est « ZR » sans nom de ligne ; le plan (fig. 76) montre « SAS L14 » et « SAS L16/17 », donc la
  ligne de la cote rail n'est pas écrite. Confiance : basse. Non sûre.
