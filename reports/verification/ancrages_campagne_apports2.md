# Vérification à l'aveugle : candidats ap_008 à ap_012 (deuxième vague d'apports)

## Ce que j'ai fait, dans l'ordre

1. J'ai lu `data/interim/document_campaign/consigne_apports.md` et `reports/verification/apports2_questions.md`, et rien
   d'autre du projet.
2. J'ai lu les pages demandées dans `data/raw/apport_utilisateur/` (lecture seule, hors ligne, PyMuPDF de l'environnement du
   projet). J'ai lu la couche texte d'abord, puis les pages rendues à 200 dpi. Le Génie civil a été rendu à 300 dpi et les
   étiquettes de cotes des livrets SGP recadrées à 600-1200 dpi. Les images de travail sont restées dans le dossier temporaire de
   session, aucune n'est dans le dépôt. Mes lectures sont dans
   `reports/verification/ancrages_campagne_apports2_lectures.md`, écrit avant toute comparaison.
3. Ensuite seulement, j'ai ouvert `data/interim/depth-hunter/campagne_apports2.jsonl` et
   `reports/modeler/apports2_candidates.md`. Pour la comparaison, j'ai relu trois pages que le Modélisateur cite : p. 141
   (fig. 21, Sevran-Livry), p. 150 et p. 158 (Sevran-Beaudottes).
4. J'ai relancé `pytest` (sans cache) : `88 passed, 2 warnings in 3.52s`. `tests/acceptance` n'a qu'un commit (c9f18e5) et aucune
   modification en cours : aucun test d'acceptation n'a été modifié, sauté ou assoupli.

Verdicts : `reports/verification/ancrages_campagne_apports2.json`.

## Accords et désaccords

| Id | Verdict | Relu | Point clé |
|---|---|---|---|
| ap_008 Saint-Denis Pleyel M14 | accord | quai +9,50 NGF (p. 154) | La ligne 14 est bien au niveau N-4. La profondeur de 28 m = RDC 37,50 − 9,50 : ce n'est pas une source indépendante. La cote N-5 (+13,20) est une coquille. |
| ap_009 Sevran-Beaudottes RER B | accord, sigma au minimum | « Niveau S1 – 49,0 m NGF » (p. 152) | Voir plus bas. |
| ap_010 Sevran-Livry RER B | **désaccord** | 56,25 à 57,67 NGF, trois quais (p. 122) | Le milieu mêle le quai 1 (non RER, 55 cm). Correction : rail 56,3, sigma 1,0, ou pas d'appui. |
| ap_011 Saint-Maur – Créteil RER A | accord | quai 44.40 NGF (p. 62 et 64) | « Sur viaduc » ne figure pas dans les pages relues. |
| ap_012 Porte de Saint-Cloud M9 | accord, sigma au minimum | sol (36,200)/(36,100), rail R (27,48) : 8,72 m | La coupe est bien celle de la station. Projet de 1921 : le document ne prouve rien sur l'ouvrage construit. |

Taux de désaccord : 1 sur 5 (20 %).

### Sevran-Beaudottes : quai ou rail ?

- Le mot écrit est « quais ». Le mot seul ne permet pas de trancher.
- Les nombres de la p. 177 désignent le rail :
  - radier à 42.38, 7.72 sous les quais et 6,57 sous le rail ;
  - on en déduit quai 50,10 et rail 48,95, avec une différence de 1,15 égale à la hauteur de quai écrite p. 175.
- Le repère de la p. 177 n'est pas écrit. Mais la p. 158 donne le niveau fini du passage SNCF à 42,54 NGF, soit 0,16 m au-dessus de
  ce radier : la p. 177 est donc très probablement en NGF.
- Incertitude imposée : le rail est entre 47,85 et 49,0. Avec un sigma de 1,0 centré sur 49,0, la lecture « quai » reste à
  1,15 sigma. J'accepte, sans baisse du sigma possible.

### Porte de Saint-Cloud

- La légende nomme la station (« trois quais et cinq voies »). Le tiroir est un autre ouvrage, décrit à part.
- Le projet est publié au futur le 19 mars 1921.
- L'ouverture de 1923 et la conformité de l'ouvrage construit ne sont pas dans la source.
- Le sigma de 1,5 est le minimum. Avec l'écart de 4,1 m au modèle, il faut un recoupement sur l'ouvrage construit avant toute
  baisse.

### Sevran-Livry

- La fourchette écrite (1,42 m) porte sur trois quais de hauteurs différentes, sans dire quelle cote va à quel quai.
- Elle ne justifie un appui que s'il est faible, centré sur les quais RER (le haut de la fourchette, d'après la fig. 21 sans
  repère) et avec un sigma d'au moins 1,0.
- Le candidat tel qu'il est écrit met le rail vers 55,86, soit 0,3 à 0,6 m trop bas.

## Question 6 (tunnel, sans verdict)

Les cotes sont dans des images raster floues : le zoom n'ajoute pas de détail.

- **OA 631 (p. 90)** :
  - lisibles : « Z Rail_L14 » -1.690 NGF et sol N0 40.870 NGF ;
  - doute : le « 6 » pourrait être un « 8 » ;
  - la chaîne de cotes voisine est cohérente (S6 4.690, S7 -1.910, S8 -4.610) ;
  - différence sol − rail : 42,56 m, ou 42,76 si le chiffre est un 8 ;
  - utilisable avec une incertitude de lecture d'environ 0,2 m, pas au centimètre.
- **OA 332 (p. 75)** :
  - non sûr : « ZR » vers 5,68x et « QUAI » vers 6,78x NGF ;
  - N0 lu 38.730, déduit de S0 37.430 + 1,30, le premier chiffre est flou ;
  - l'étiquette du rail ne nomme pas de ligne, alors que le plan montre des sas L14 et L16/17 ;
  - je ne le recommande pas comme appui.

## Ce que je n'ai pas pu relire ou vérifier

- Les autres pages citées en recoupement par le Modélisateur : livret 3 p. 22 et p. 29, et la p. 56 et la p. 69 du livret L15 Sud.
- La date d'ouverture et le plan de l'ouvrage construit de Porte de Saint-Cloud : aucune source consultée, puisque toute requête
  réseau est interdite.
- Les lots de faits des Lecteurs : non ouverts.

## L'aveugle a-t-il été affaibli ?

Un peu, sans aucune valeur :

- la question Q2 posait déjà le doute quai ou rail ;
- la mission disait « gare de surface » pour Sevran-Livry et « projet de 1921 » pour Porte de Saint-Cloud.

Les deux derniers points se lisent de toute façon dans les documents. Aucun chiffre ne m'a été donné avant mes lectures.

Les documents relus ne contenaient aucun texte adressé aux agents.
