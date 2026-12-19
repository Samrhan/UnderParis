# Lot apport_avp_l14n_livret3 : AVP du maître d'ouvrage L14 Nord, 16, 17 Sud, livret 3 (2017)

- Source : `apport_170616_avp_du_maitre_d_ouvrage_lignes_14_16_17_sud_livret_3` (déposé par l'utilisateur, 132 pages,
  Société du Grand Paris, sous droits : faits cités seulement, `republiable: non`). Rien téléchargé, aucune requête réseau,
  dépôt d'apports non modifié. Aucun texte du document ne s'adresse à l'agent.
- Sorties : `data/interim/document-reader/apport_avp_l14n_livret3.jsonl` (61 faits, tous `projected`),
  `data/interim/document-reader/apport_avp_l14n_livret3_entites.yaml` (7 entités proposées ; ENTITES.yaml ne contient
  que Châtelet-Les Halles, donc `entites: []` partout et les entités proposées sont dans les notes).
  Fichiers de travail (hors Git) : `data/interim/document-reader/apport_avp_l14n_livret3/` (texte intégral, pages à 200 dpi,
  agrandissements, scripts `extraire_texte.py`, `render.py`, `zoom*.py`, `measured.py`, `facts.py`, `verify.py`).

## Ce que couvre le livret

La « ligne 14 Nord » de ce livret n'est **que le tronçon 5a** : puits Cachin (OA 632) – Saint-Denis Pleyel – OA 332,
soit 1 660 m (arrière-gare de 1 160 m comprise). Pont Cardinet, Porte de Clichy, Saint-Ouen et Mairie de Saint-Ouen
appartiennent au prolongement RATP Saint-Lazare – Mairie de Saint-Ouen, et le livret n'en dit rien (seulement que le
puits Cachin est réalisé par la RATP dans ce cadre). Aucune description des intérieurs de gare ni des correspondances :
ce sujet est au livret 2. Carrefour Pleyel (L13) : seul un contour « METRO 13 » est dessiné sur le profil (p29), et le
texte parle de l'atelier Pleyel et du tunnel L13 (p22-27), sans cote.

**Lignes 16 et 17 hors modèle** (La Courneuve Six-Routes, Le Bourget RER … Noisy-Champs, OA 330-343, puits 0101P-0704P, entonnements,
site de maintenance) : profondeurs de gares (p22) et de puits (p65-128) lues en texte, aucun fait extrait.

## Table des matières réelle

| Pages | Contenu |
|---|---|
| 1-3 | Couverture, sommaire général, sommaire du livret |
| 4-10 | 4.2.1 Référentiel de conception : programme L16 (4), tracé L14 (5-6), tracé L16/17 (7-8), étanchéité (8), coupes tunnel (9-10) |
| 11-18 | 4.2.2 Ouvrages souterrains : tronçon 5a, dont L14 (11-12), tronçon 1 (13-15), géologie et hydrogéologie (16-18) |
| 19-20 | 4.2.3 Anciennes carrières / dissolution du gypse |
| 21-61 | 4.2.4 Bâti et avoisinants : profondeurs des gares (22), points critiques (22-24), tunneliers (24-26), description détaillée L14 (27-29), L16/17 (30-46), méthodes, rameaux, gypse (47-55), entonnements et site de maintenance (56-61) |
| 62-128 | 4.2.5 Ouvrages annexes : généralités (62-64), synoptiques (65-67), OA 330-343 (68-88), OA 631 (89-90), OA 632 puits Cachin (91-94), puits du tronçon 1 (95-128) |
| 129-132 | Glossaire |

## Pages lues

- **En image (rendu 200 dpi, et agrandissements des images natives)** : 9, 11, 12, 27, 28, 29, 31, 32, 50, 65, 74, 75, 89, 90,
  92, 93, 94. Exploitées en détail : 9, 29, 65, 75, 90, 92 (illisible), 93.
- **En texte seulement** : 1-8, 10, 13-26, 30, 33-49, 51-64, 66-73, 76-88, 91, 95-132 (tout le texte des 132 pages a été extrait
  et parcouru ; les figures des pages L16/17 et du tronçon 1 n'ont pas été vues en image).
- **Non lues en image** : 12, 15, 25-26, 28, 31-32 (rendues mais non analysées), 35-46, 56-61, 69-73, 77-88, 94, 96-128.

## Faits principaux (L14)

- Tunnel L14 : diamètre fonctionnel 7,55 m ; entraxe des voies 2,90 m ; Zrail à 2,46 m sous le centre ; voussoirs 0,40 m,
  vide annulaire 0,15 m, tolérance 0,10 m (p9, p24). Diamètre d'excavation non arrêté en AVP ; la coupe type (p9) est
  dessinée sur 9,80 m (2,44 sous le rail, 7,36 au-dessus). Un seul rameau L14 (p50).
- Profil en long (p27, fig. 26 p29) : la gare est le point haut ; montée en faible pente depuis Cachin ; descente à
  20 ‰ sous le faisceau du Landy pour passer sous la L15 ; point bas au droit de l'OA 631 (Z = -1,685, étiquette floue) ;
  remontée à 5 ‰ vers l'OA 332. Garde de 4,138 m entre la L15 et la L14 (5,203 m si le diamètre est de 7,80 m).
- **Cotes NGF écrites** : OA 332 (p75) ZR 5,680 NGF, QUAI 6,780, surface H0 38,750, niveaux S0-S6 ; OA 631 (p90)
  Z Rail_L14 -1,690 NGF, Z Rail_L15 12,242 NGF, H0 40,870, niveaux S0-S8. Puits Cachin (p93) : Z rail = 6,40,
  TN = 35,72, **sans repère écrit**, donc seule la différence de 29,3 m sert de profondeur.
- Saint-Denis Pleyel : « profondeur de gare » de 28,0 m, du quai le plus profond au parvis (p22, ligne du quai non
  précisée) ; L16/17 « à 30 mètres de profondeur » (p32). Rail L14 en gare **mesuré** sur le profil : 8,3 m, sol 36,6 m
  (`measured_image`, sigma ≥ 1 m).
- Synoptique (p65) : en gare, un puits de décompression et un puits de ventilation-décompression ; l'OA 631 ne sert qu'à
  l'accès des secours ; l'OA 332 assure ventilation, décompression et secours.

## Recoupement avec reports/anchors.md

- `saint_denis_pleyel` M14, retenu : rail **9,2 m NGF** (sigma 1,4), profondeur 27,9 m (Wikipédia, sortiraparis).
  Document : rail **8,3 m** mesuré sur l'échelle du profil (p29), profondeur rail-sol mesurée 28,3 m ; 28,0 m écrits
  pour quai le plus profond – parvis (p22). C'est **cohérent** pour la profondeur, et environ 0,9 m plus bas pour
  l'altitude, dans les deux sigma. L'échelle du profil n'écrit pas NGF, mais elle se comporte en NGF : trois cotes écrites
  y tombent à moins de 0,1 m (Cachin 6,48 mesuré contre 6,40, OA 332 5,68 contre 5,680 NGF, point bas -1,62 contre -1,685).
  Ce n'est pas une cote écrite : elle n'a pas à remplacer l'appui, seulement à le recouper.
- Rien sur `mairie_de_saint_ouen`, `saint_ouen`, `porte_de_clichy`, `pont_cardinet`, `saint_lazare` (L14).
- Valeurs nouvelles qui peuvent servir d'appui au tunnel L14 entre Saint-Denis Pleyel et l'arrière-gare (aucun appui
  aujourd'hui) : rail -1,690 NGF à l'OA 631 et 5,680 NGF à l'OA 332 (cotes écrites) ; rail 29,3 m sous le sol au puits Cachin.

## Doutes et choix

- **OA 631, contradiction texte-dessin** : le texte (p89) écrit 29,5 m pour la L14 et 43,4 m pour la L15. La coupe (p90) et
  le profil (p29) mettent la L14 en dessous (rail à -1,69 NGF, environ 42,6 m sous H0) et la L15 au-dessus (12,24 NGF,
  environ 28,6 m sous H0). Les étiquettes du texte semblent interverties. Les deux valeurs sont gardées (section 5) ;
  confiance du fait de texte à 0,4.
- Les cotes des coupes p75 et p90 sont lues sur des images rastérisées floues. Elles ont été contrôlées par les écarts
  cotés sur la même coupe (concordance au centimètre près). Le dernier chiffre de ZR 5,680 (0 ou 9) et de -1,690
  (6 ou 8) reste incertain : `sigma_reading` vaut 0,02 pour ces cotes.
- « QUAI » 6,780 NGF à l'OA 332 désigne un niveau du puits (1,10 m au-dessus du rail), pas un quai voyageurs.
- `sigma` suit la règle du rôle (résolution + 10 % de la valeur, + 15 % et au moins 1 m pour une mesure). Pour des
  altitudes NGF, ces 10 % n'ont pas de sens physique : `sigma_reading` porte la vraie incertitude de lecture.
- Les faits de cote tirés d'une image citent la légende de la figure, puisque la cote n'existe pas dans la couche texte ;
  la note recopie la cote telle qu'elle est lue. La coupe p92 du puits Cachin est illisible : aucun fait n'en est tiré.
- Le fait p93 « profondeur 29,32 m » est une différence entre deux cotes de la même figure : c'est une valeur déduite,
  et la note le dit.

## Contrôles faits

- Les 61 lignes sont du JSON valide. Chaque citation fait 12 mots au plus et se retrouve mot pour mot (aux espaces près)
  dans la couche texte de la page indiquée (`verify.py` : 61 sur 61). Aucun chemin absolu dans les fichiers écrits.
- Non vérifié : position en plan des ouvrages (pas d'échelle relevée sur les cartes p12, p27-28), cotes des coupes du
  puits Cachin p92 et p94, vues en plan des niveaux p75 et p90, profils L16/17 p31-32.
