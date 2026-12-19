# Lecteur de documents : lot gpe_avp_l15sud_livret1

Document : `data/raw/apport_utilisateur/160412_AVP_MOA_L15S_CH_1_a_4_1_1_Livret_1.pdf` (source_id
`apport_sgp_avp_l15sud_livret1`, SHA-256 `11617c46…7c5d5`, vérifié). Société du Grand Paris, ligne 15 Sud,
avant-projet du maître d'ouvrage, livret 1 sur 5 (chapitres 1 à 4.1.1), version V2 du 7 mars 2016, 51 pages.
Fourni par l'utilisateur (D-020). « Propriété de la Société du Grand Paris » : lecture seule, citations courtes,
aucun plan recopié, rien publié. Source déjà déclarée par l'agent principal : aucune source nouvelle.

## Ce qui a été fait

- Couche texte extraite pour les 51 pages (PyMuPDF), toutes ont du texte. Rendu à 200 dpi des 51 pages, et à 400
  dpi du schéma linéaire de la p. 7, dans un dossier temporaire de session hors dépôt.
- Figures examinées sur l'image : 6 (p. 25, schéma de principe sans échelle), 11 (p. 38, bandes d'un quai), 14
  (p. 44, coupe de principe sans échelle), 15 (p. 45, tableau des ERP en image), schéma linéaire des gares (p. 7).
  Aucune figure à l'échelle, aucune cote : pas de preuve `elevation_on_plan` ni `measured_image`.
- Sorties : `data/interim/document-reader/gpe_avp_l15sud_livret1.jsonl` (64 faits) et
  `data/interim/document-reader/gpe_avp_l15sud_livret1_entites.yaml` (31 entités proposées). Ni `ENTITIES.yaml`,
  ni `SOURCES.yaml`, ni `data/canonical/`, ni `pipeline/`, ni `viewer/` n'ont été modifiés. Aucun commit.

## Résultat principal

**Le livret 1 est général.** Il couvre l'historique, le diagnostic des transports, la concertation et les réponses
à l'enquête publique, puis le référentiel commun des gares (programme, dimensionnement, mécanisation, sécurité
incendie, ERP). Il ne contient aucune altitude NGF, aucune cote de quai, de rail ou de radier, aucune dimension
de boîte, aucun nombre de niveaux par gare, aucune longueur de couloir de correspondance, aucun profil en long.
Il n'y a pas de tableau récapitulatif des gares avec des profondeurs. Les fiches par gare sont annoncées aux
chapitres 4.1.2 à 4.1.17, qui ne sont pas dans ce livret.

Le peu de chiffré sur les profondeurs (p. 40 et 43) :

| Gare L15 Sud | Valeur | Objet mesuré, référence | Page |
|---|---|---|---|
| toutes (moyenne) | 25 à 30 m « en général » | « profondeur moyenne des gares », objet et référence non dits | 40 |
| Le Vert de Maisons | plus de 30 m | « à plus de 30 m de profondeur » ; contexte GA 15 = quais ; référence non dite | 43 |
| Bagneux | plus de 30 m | idem | 43 |
| Châtillon-Montrouge | plus de 30 m | idem | 43 |
| Saint-Maur Créteil | « cinquantaine de mètres » | profondeur de la gare, objet non dit ; seule gare « complexe » | 43 |
| Villejuif IGR | « cinquantaine de m » | idem ; 4 escaliers mécaniques de « plus d'environ 19 m » (p. 41) | 41, 43 |
| Saint-Maur Créteil, Le Vert de Maisons, Villejuif IGR, Châtillon-Montrouge | mécanisation mixte (EM + batterie d'ascenseurs) | recommandée pour les séquences « à partir d'une vingtaine de mètres » : déduction seulement | 40 |
| autres gares | rien | | |

Autres faits utiles : 16 gares, 33 km souterrains gares comprises (p. 7) ; 15 distances entre gares lues sur le
schéma linéaire (p. 7, preuve `legend`, somme 32,3 km) ; quais tous latéraux, largeur minimale 3,90 m (p. 38) ;
dénivelé quai – mezzanine ≤ 7 m « dans la plupart des cas » (p. 41) ; le profil du tunnel remonte aux gares (p. 18) ;
Champigny Centre en 4 voies / 4 quais, ouvrage d'entonnement en tranchée à environ 800 m à l'ouest (p. 22-23) ;
tracé décalé de quelques mètres vers le nord à la sortie de Fort d'Issy-Vanves-Clamart (p. 20).

## Stations existantes du modèle

- Correspondance avec un mode lourd RATP ou SNCF, gare par gare (figure 15, p. 45) : 13 faits `link` sans valeur.
- Correspondances avec le métro existant sans ascenseur systématique, avec escaliers mécaniques : Créteil
  L'Échat (M8), Villejuif Louis Aragon (M7), Châtillon-Montrouge (M13), Pont de Sèvres (M9) (p. 35).
- Les gares SNCF d'interconnexion sont « aujourd'hui aériennes » (p. 45 ; Issy, Les Ardoines, Le Vert de Maisons,
  Clamart, Bry) ; quai aérien Transilien à Fort d'Issy-Vanves-Clamart.
- Aucune profondeur des lignes existantes, aucune position relative (dessus, dessous), aucune longueur de couloir.
- Villejuif IGR : un seul ERP pour les lignes 14 et 15 (p. 45), projet en 2016.

## Volumes

| | Nombre |
|---|---|
| Faits | 64 |
| État | 61 projetés, 3 existants |
| Type | 22 dimensions, 22 liaisons, 8 espaces, 8 profondeurs, 3 niveaux, 1 accès |
| Preuve | 34 texte, 30 légende (schéma linéaire p. 7, figure 11 p. 38, tableau figure 15 p. 45) |
| Faits chiffrés | 34 |
| Entités proposées | 31 (17 pour la ligne 15 Sud, 14 stations existantes) |

Contrôle automatique : citation de 12 mots au plus et de moins de 90 caractères ; toute citation `text` retrouvée
mot pour mot dans la couche texte de sa page ; sigma conforme à la règle. Les citations `legend` (étiquettes en
image) ont été relues sur l'image.

## Contenu des autres livrets (d'après les renvois du livret 1)

Le sommaire du livret 1 ne couvre que les chapitres 1 à 4.1.1. Les renvois du texte annoncent :
- 4.1.2 à 4.1.17 : une fiche par gare (« le projet complet d'interconnexion en gare ») : **le plus utile**
  (profondeurs, niveaux, coupes probables). Vraisemblablement le livret 2, peut-être aussi le livret 3.
- 4.5 (4.5.1, 4.5.2) : avant-projets des correspondances par la RATP et la SNCF (ouvrages de raccordement aux
  stations existantes) : **très utile** pour la position relative des lignes et les couloirs.
- 6.2.3 « Anciennes carrières », 6.2.4 « Bâti – Avoisinants » : contraintes du tracé, utile pour le tunnel.
- 9.2 : financement, inutile ici. Le livret « Annexes Pièces écrites » contient la délibération du STIF.
- La répartition exacte de ces chapitres entre les livrets 2 à 5 n'est pas donnée ; le tracé et le profil en long
  (chapitre 4.2 présumé) ne sont pas cités nommément.

Remarque : le fichier `data/raw/apport_utilisateur/Livret 2_AVPm 1.2.pdf` est le livret 2 de la **ligne 18**
(avant-projet modificatif, mars 2022), pas celui de la ligne 15 Sud (première page lue seulement).

## Doutes et choix

- Entités : `ENTITIES.yaml` ne contient que Châtelet-Les Halles. `entities`, `from` et `to` sont vides ; les
  identifiants proposés sont dans la note de chaque fait, comme pour le lot clh_b00e.
- « à plus de 30 m » : codé comme valeur 30 avec la mention « borne inférieure » dans `quantity` et dans la note.
  « cinquantaine » : codé 50 m avec une résolution prise à 5 m. La fourchette « 25 à 30 m » est codée 27,5 ± 2,5
  (calcul déclaré).
- Les « 19 m » de Villejuif IGR : dénivelé franchi présumé (les seuils d'escaliers mécaniques du document sont des
  dénivelés), non explicite.
- Écart entre « Onze » gares en correspondance avec le réseau actuel (p. 7) et « 14 gares sur 16 » (p. 26) : les
  deux valeurs sont gardées.
- Bry-Villiers-Champigny : la figure 15 dit seulement « SNCF » ; la gare existante liée reste un identifiant
  provisoire à revoir.
- Le texte de la p. 7 annonce les gares « d'est en ouest », mais le schéma les range d'ouest en est ; les
  distances sont attribuées selon l'ordre du schéma.
