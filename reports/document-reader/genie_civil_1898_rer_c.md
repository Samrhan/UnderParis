# Lecteur de documents, lot genie_civil_1898_rer_c

Date : 2026-12-13. Documents : Le Génie civil t. XXXIII (`archiveorg_geniecivil3318unse`) et t. XXXIV
(`archiveorg_geniecivil3418unse`), repérés par le Documentaliste du RER C (ses faits : `data/interim/documentalist/campagne_rer_c_faits.jsonl`).

## Ce qui a été fait
- J'ai téléchargé 16 images de pages depuis archive.org, une requête à la fois avec un délai de 3 s, robots.txt respecté, par
  `pipeline.adapters.download`. Elles sont dans `data/raw/` avec leur SHA-256 et déclarées dans
  `data/interim/new_sources/genie_civil_1898_rer_c.yaml`. Les images font environ 300 dpi, au-dessus des 200 demandés.
  Aucune image n'est versionnée : les recadrages de lecture sont restés hors du dépôt.
- J'ai trouvé la **planche I** du t. XXXIII : feuillets 20 et 21 (vues 19 et 20), insérés entre les p. 10 et 11.
  Elle contient :
  - le profil en long coté de toute la ligne, fig. 1 ;
  - le plan, fig. 2 ;
  - les profils en travers, fig. 3 à 8, dont les stations de Courcelles-Levallois, de Neuilly-Porte-Maillot et de l'avenue du
    Bois-de-Boulogne ;
  - les coupes sous la place Pereire, l'avenue du Bois-de-Boulogne et l'avenue du Trocadéro, fig. 9 à 11.
- Pages lues sur l'image :
  - t. XXXIII : p. 1-6 et la planche I ;
  - t. XXXIV : p. 33-36, 145-147 et 162-164.
- Volume : **83 faits** dans `data/interim/document-reader/genie_civil_1898_rer_c.jsonl`.
  - Par type : 42 niveaux, 39 dimensions, 2 liaisons.
  - Par preuve : 78 cotes sur plan, 3 textes, 1 légende, 1 observation d'image.
  - Les 14 faits sans station sont des points entre deux gares : profils en travers entre Avenue Henri-Martin et Boulainvilliers,
    pont Sully, quai Saint-Bernard, repères d'eau.
- 15 entités proposées dans `genie_civil_1898_rer_c_entites.yaml`.
- Aucune mesure sur un dessin (D-015). Toutes les valeurs sont des cotes écrites. Les différences entre deux cotes d'une même
  figure sont signalées « différence calculée », dans la note seulement.

## Stations : cote de rail utilisable comme point d'appui ?
Aucun des deux volumes ne nomme son repère altimétrique : il y a deux compagnies, l'Ouest et l'Orléans. Je n'ai rien converti en
NGF. Deux usages restent possibles sans conversion :
- une **profondeur sous la chaussée**, quand le rail et la chaussée sont cotés dans la même figure ;
- un calage du repère par les plans d'eau cotés (indices ci-dessous), à faire par le Modélisateur avec une valeur moderne sûre
  de la retenue.

| Station | Cote de rail écrite | Référence dans le même dessin | Verdict |
|---|---|---|---|
| Musée d'Orsay | « Rail 28.20 » (plan fig. 2, coupes fig. 3 et 4) | quai d'Orsay (34.20), rue de Lille (32.00), rue de Bellechasse (32.50), trottoir (29.08) | **Oui.** Le rail est à 6,00 m sous la chaussée du quai et à 3,80 m sous la rue de Lille. C'est le meilleur point d'appui. |
| Saint-Michel - Notre-Dame | « Rails (28.17) » (fig. 7) ; « Rails (27.79) » sous la place Saint-Michel (fig. 8) | chaussée du quai (33.85), eau (27.00) | **Oui.** Le rail est à 5,68 m sous la chaussée du quai. Ce chiffre corrige l'estimation de 6,5 à 7 m de la note de `rer_c_c_019`. |
| Boulainvilliers | 41.32 et 40.79 aux deux bouts de la station (profil en long) ; 41.11 et 41.17 (profil P. 8 + 89 m) | terrain (49.72 ; mur à 51.30) sur P. 8 + 89 | **Oui, avec réserve.** Le rail est environ 8,6 m sous le terrain. La réserve porte sur la position du profil P. 8 + 89 dans la station, qui est déduite du chaînage. |
| Paris-Austerlitz RER | « Rail 32.02 » sous la place Walhubert ; « Rail 29.57 » à la sortie du tunnel | « SP 36 54 », sigle non expliqué (probablement le dessous du tablier) ; (35.71) en tête, objet non dit | **Partiel.** Le rail est clair, mais le point est à 70-120 m des voies de la gare et aucune chaussée n'est cotée. Le niveau des quais RER actuels par rapport à 1900 n'est pas établi. |
| Champ de Mars - Tour Eiffel | 30.56 en fin de projet (gare de 1900) | aucune | **Partiel.** C'est un point de ligne de la gare de 1900, pas de la gare actuelle. Il confirme la « cote 30 » du texte. |
| Avenue Henri-Martin | (47.02) à l'origine du projet ; P. 1 + 62 : rails à 48.58 (Auteuil), 47.06 et 44.44 | aucune cote de terrain à la station | **Non (pas encore).** L'objet de 47.02 est ambigu. Il contredit le texte (« cote 48,20 », vérifié sur l'image) de 1,18 m. Le point est à 200-300 m de la station. |
| Pereire - Levallois, Neuilly - Porte Maillot, Avenue Foch | aucune | — | **Non.** Les profils des stations (fig. 6 à 8) ne portent que des largeurs, sans aucune cote verticale. |
| Invalides, Pont de l'Alma, Javel, Avenue du Président Kennedy | — | — | Hors de ces pages. |

## Indices sur le repère altimétrique (aucune conversion faite)
- **Ouest, planche I** : « Retenue de Suresnes » à 27.70 et « P.H.E.N. (28.25) » sous le pont du Champ-de-Mars (pont Rouelle).
- **Orléans, p. 35** : chapes « jusqu'à la cote 29 », soit environ 2 m au-dessus de la retenue normale de Suresnes. La retenue
  serait donc vers 27 dans ce repère.
- **Orléans, fig. 3 (Orsay)** : « Hautes eaux (31.80) ».
- **Orléans, fig. 7 (Saint-Michel)** : plan d'eau (27.00). Mais ce petit bras était peut-être en amont de l'ancienne écluse de la
  Monnaie, donc dans un autre bief.
- **Écart** : entre 27.70 (Ouest) et « environ 27 » (Orléans), soit les deux compagnies n'ont pas le même repère, soit
  « environ » est large. Le calage doit se faire **compagnie par compagnie**.

## Corrections et confirmations des faits du Documentaliste
- `rer_c_c_007` et `rer_c_c_008` (profil « P. 8 + 89 m ») :
  - Le rattachement est corrigé : Boulainvilliers, et non Avenue Henri-Martin. Les profils P. 1 + 62 à P. 5 + 18 tombent
    exactement sur le chaînage du profil en long. Par exemple, à P. 5 + 18 les rails sont à 42.56 et 42.46, et le profil en long
    donne 42.46 à l'hectomètre 5,2. Donc 889 m tombe dans la station de Boulainvilliers. Faits `gc98_rerc_008` et `009`.
  - (38.00) est le plan de comparaison du dessin, pas un fond.
  - Doute : la légende commune des fig. 6 à 11 parle de la « séparation d'avec la ligne d'Auteuil ».
- `rer_c_c_006` : « 220 mètres » lu sur l'image, ce qui lève le doute. Le profil en long donne 230.66 pour l'autre souterrain à
  voie unique.
- `rer_c_c_001` (48,20) : confirmé sur l'image, mais en désaccord avec (47.02) sur la planche. J'ai gardé les deux.
- `rer_c_c_011` (voies à 5 m sous la chaussée) : c'est une valeur ronde. Les cotes de la planche donnent 6,00 m sous le quai
  d'Orsay et 3,80 m sous la rue de Lille.
- `rer_c_c_017` (5 m du rail à la clé, ouverture 9 m) : confirmé sur la fig. 4.
- `rer_c_c_019` (5,80 m sous les poutres) : texte confirmé. Mais la coupe fig. 7 donne le rail à 5,68 m sous la chaussée ; les
  « poutres » doivent désigner le dessus des poutres ou un autre point de la rampe.

## Dimensions intérieures relevées (état de 1900)
- **Orsay** : six quais. Longueurs : 210, 220, 240, 260 et 255 m. Largeurs : 6,00 m (×4) et 7,00 m. Deux quais de chariots de
  4,50 et 3,50 m. Hauteur de quai : 0,88 m au-dessus du rail.
- **Saint-Michel** : 12,60 m entre murs ; voûte de 12,90 m sous la place Saint-Michel. Sous les Grands-Augustins : 8,00 m.
- **Courcelles-Levallois** : 27,40 m entre murs ; quais centraux de 6,20 m ; entraxe des voies 3,60 m.
- **Neuilly-Porte-Maillot** : de 9,00 à 9,30 m entre les axes des voies extérieure et intérieure.
- **Avenue du Bois-de-Boulogne** : 28,80 m entre murs ; 9,40 m entre axes.
- **Boulainvilliers** : quai de 150 m ; 108,80 m à ciel ouvert entre des galeries couvertes de 24,20 et 17,00 m ; une passerelle.

## Doutes et choix
- **État et sigma.** Les dessins sont des projets ou des ouvrages en cours ; ils sont donc marqués « projeté ». Le sigma
  réglementaire (+10 % de la valeur) donne environ 3 à 5 m sur une altitude, ce qui n'a pas de sens physique. J'ai donc ajouté un
  champ `sigma_reading` (la résolution de la cote). C'est au Modélisateur de choisir l'incertitude réelle, écart entre construit et
  projet compris.
- **Fig. 7 (Neuilly)** : le milieu du profil est caché dans la pliure, ce qui rend illisibles la largeur totale « 26.. » et
  l'entraxe central.
- **Fig. 6 (Courcelles-Levallois)** : le quai sud se lit « 6.50 », mais la chaîne de cotes n'est juste qu'avec 6.20. J'ai retenu
  6.20.
- **K.0 de la planche** : lecture incertaine (46.06, 46.86 ou 48.06). J'ai retenu 46.06 par cohérence de pente, avec une
  confiance de 0,25.
- **Symboles « c » et « d »** en tête des quais d'Orsay : ils n'ont pas de légende. Une seule observation, sans valeur.
- **Fig. 10 et 11** : hauteurs des souterrains peu lisibles (5.20, 5.40). Elles sont citées en note seulement.
- **Sources** : aucune n'a été inaccessible. Les licences ne sont pas déclarées, donc les deux volumes sont `republiable: non` en
  tant que documents (D-016). Seules les valeurs sont reprises.
