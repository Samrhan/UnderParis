# Documentaliste, lot `haussmann_auber_jonction` (2026-12-13)

Question : la liaison piétonne entre Haussmann-Saint-Lazare (RER E), Havre-Caumartin (M3, M9) et Auber (RER A), et
les salles de la gare Haussmann-Saint-Lazare. Ce lot complète `auber_couloirs` (auber_c_035 à auber_c_038) sans le refaire.

## Ce qui a été fait
- J'ai relu ce qui était déjà là : Wikipédia FR, EN et DE, la brochure de Pantin, l'étude d'impact Eole 2018 (chap. 2 et 3),
  le chapitre Zampieri-Bertrand, et les faits `auber_*`, `apport_gares_poles_hsl_*`, `apport_divers_*`.
- J'ai fait 11 recherches web et 15 essais de téléchargement par `download` (robots.txt respecté). 7 fichiers ont été
  obtenus dans `data/raw/<id>/` avec leur SHA-256.
- J'ai écrit 34 faits dans `data/interim/documentalist/haussmann_auber_jonction_faits.jsonl` (hsl_j_001 à 034). Les
  34 citations ont été vérifiées par un script sur le texte du document, sans tenir compte des espaces.
- J'ai déclaré 12 sources dans `data/interim/new_sources/haussmann_auber_jonction.yaml` : 7 obtenues, 4 inaccessibles,
  1 introuvable.
- J'ai porté 6 documents dans `data/interim/document_campaign/a_telecharger_jonction.jsonl`.

## Le cheminement, tel que les sources l'écrivent ou le dessinent
1. **Départ, côté RER E.** Wikipédia FR divise la gare en deux pôles, « Haussmann, à l'est, Saint-Lazare, à l'ouest ». Le
   couloir vers Havre-Caumartin et Auber part du pôle Haussmann (hsl_j_023 ; auber_c_036).
   - Le grand hall de ce pôle est le **hall Caumartin**, à l'axe de la rue de Caumartin : 2 400 m² creusés à ciel ouvert
     (hsl_j_009). Le bilan LOTI dit que deux halls prévus ont été remplacés par un seul (hsl_j_017). Il compte aussi un
     3e hall, Havre (hsl_j_018).
   - La coupe de Construction moderne place le pôle Haussmann sous la rue de Caumartin, donc vers le centre-est de la gare
     et non à l'extrémité est des quais (hsl_j_016).
   - Aucune source ne nomme de « pôle Caumartin » : c'est le hall Caumartin du pôle Haussmann.
2. **Couloir vers Havre-Caumartin.** Seul le plan schématique de Construction moderne (2000, p. 31) le dessine, et je l'ai
   lu sans rien mesurer (hsl_j_012, observation_image). Le couloir part du côté sud de la gare, au droit de la rue de
   Caumartin et près de l'accès place Georges-Berry. Il descend vers le sud sous la rue de Caumartin, croise la rue de
   Provence et s'arrête à Havre-Caumartin (pictogrammes M 9 et RER A, boulevard Haussmann).
3. **À Havre-Caumartin.** Le couloir aboutit au niveau de la ligne 9 (auber_c_035 : on passe par les quais de la ligne 9
   pour la ligne 3). Les deux gares RER communiquent par « un espace de la station Havre - Caumartin » (hsl_j_031). Le
   plan de 2000 ne montre aucun couloir propre vers Auber.
4. **Vers Auber.** Les documents de ce lot n'ajoutent rien. Ce qu'on sait vient du lot précédent : le couloir Auber -
   Havre-Caumartin, avec la galerie oblique Mathurins de 40 m et 14 m de dénivelée (bulletin RATP de 1971), et la salle de
   répartition Haussmann au-dessus de la ligne 9.

## Autres liaisons de la gare (mêmes documents)
- **Accès rue de Mogador.** Il est au bout d'une galerie sous la rue Joubert qui descend vers la rue de Provence
  (hsl_j_013). Il mène aux Galeries Lafayette par le sous-sol (hsl_j_024).
- **Second couloir du pôle Haussmann.** Il part vers le nord, en diagonale, jusqu'à Saint-Lazare M12 et l'accès de la rue
  Saint-Lazare (hsl_j_014, hsl_j_026).
- **Pôle Saint-Lazare.** C'est le hall Havre, à l'extrémité ouest. Il a un accès rue du Havre et des couloirs vers la M13
  et la gare Saint-Lazare (hsl_j_015, hsl_j_027).
- **Liaison entre les deux pôles.** Elle existe, mais aucune source ne dit à quel niveau (hsl_j_028).

## Niveaux et dimensions écrits
- **Voûtes des halls Nord et Sud.** Cote NGF 22, « soit 10 m sous le niveau du sol » (hsl_j_001 et 002). Le sol serait
  donc vers 32 NGF, ce qui concorde avec les ZTN 31,84 et 32,27 relevés plus à l'ouest.
- **Radiers.** -5 NGF (hsl_j_003). On peut aussi lire ce chiffre comme le niveau du rabattement : confiance 0,55.
- **Gare.** Longueur 225 m (hsl_j_004). Culées creuses de 6 m de large, avec des réservations d'accès aux quais tous les
  20 m (hsl_j_005 et 006). Piédroits de 1,20 m qui reçoivent les escaliers et les remontées mécaniques (hsl_j_007). Voûte
  centrale de 21 m de portée (hsl_j_008).
- **Rappel des lots précédents.** La brochure de Pantin place le niveau intermédiaire des halls entre 10 et 15 m de
  profondeur.

## Dates
- **Ouverture : 14 juillet 1999** (Construction moderne hsl_j_011, Wikipédia FR hsl_j_029). Wikipédia EN donne le
  12 juillet (hsl_j_030). On garde les deux ; le 14 est mieux sourcé.
- **Fermeture : de fin mars 2027 à 2029.** Les couloirs vers Auber et vers Haussmann-Saint-Lazare ferment avec la station
  (hsl_j_032, 033, 034 ; auber_c_038). Aucune date de réouverture n'est donnée et les trajets de remplacement ne sont pas
  publiés.

## Désaccords
- **Longueur de la gare.** 225 m (Construction moderne, Pantin) contre 255 m (Structurae). Les deux valeurs sont gardées.
- **Date d'ouverture.** 14 juillet contre 12 juillet 1999.
- **Rabattement de la nappe.** -5 NGF « sous les radiers » (2000, gare) contre -2 m NGF (2025, chambre ouest, autre
  ouvrage). Ce n'est pas forcément une contradiction.
- **Position du pôle Haussmann.** Wikipédia dit « à l'est ». Le plan et la coupe de 2000 le placent à la rue de Caumartin,
  vers le centre-est.
- **Destination des passages fermés.** ICI écrit « gare Saint-Lazare » là où les autres sources disent Haussmann-Saint-Lazare.
- **« Halls Nord et Sud » (2000) contre « hall Caumartin » et « hall Havre » (Pantin, LOTI).** Je n'ai pas tranché. Ce
  peuvent être les deux moitiés du hall Caumartin de part et d'autre des voûtes.

## Introuvable
- **Couloir Haussmann - Havre-Caumartin.** Aucune longueur, largeur ou dénivelée écrite, aucun nombre d'escaliers
  mécaniques ni de trottoirs roulants, aucune profondeur de son débouché à Havre-Caumartin.
- **Cheminement de Havre-Caumartin à Auber depuis le RER E.** Aucune description écrite.
- **Niveau des salles.** Aucun niveau écrit pour la salle du pôle Haussmann (seulement la cote des voûtes) ni pour le hall Havre.
- **Communication de la fib de 2002** (André, Fauvel, Poquet) : non trouvée en ligne. Articles AFTES et RGCF sur Eole :
  toujours introuvables.

## Inaccessible (adresse exacte dans `a_telecharger_jonction.jsonl`)
- Comité de ligne RER E du 24/06/2026 et DPI 2017 d'IDFM : robots.txt refusé (403).
- Affiche « gares voisines » et page de la gare de SNCF Gares & Connexions : robots.txt refusé (403).
- CPDP « Fonctionnalités des gares » et avis CGEDD 004956 : hôtes injoignables, déjà au registre.

## Choix
- **Plans.** Les plans et coupes de Construction moderne ont seulement été regardés, pour l'ordre des espaces et le sens
  des couloirs. J'ai rendu les images dans le dossier temporaire de la session : rien dans le dépôt, aucune mesure (D-015).
- **Entités.** `ENTITIES.yaml` ne contient aucune entité pour Haussmann-Saint-Lazare : `entities` est vide, et les noms sont
  proposés dans `proposed_entities`. Noms nouveaux proposés : `hsl_hall_caumartin`, `hsl_hall_havre`,
  `hsl_pole_saint_lazare`, `hsl_acces_mogador`, `hsl_acces_georges_berry`, `hsl_acces_rue_saint_lazare`,
  `saint_lazare_quais_m12`, `saint_lazare_quais_m13`. Je réutilise aussi `haussmann_pole_haussmann`, `hsl_gare_rer_e`,
  `auber_couloir_haussmann` et `havre_caumartin_quais_m9`. `hsl_hall_caumartin` désigne probablement la salle du pôle Haussmann.
- **Licence.** Toutes les sources ont une licence inconnue : republiable non.
