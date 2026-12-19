# Lecteur de documents : lot gpe_avpm_l18_livret2

Document : `data/raw/apport_utilisateur/Livret 2_AVPm 1.2.pdf` (220 p., texte extractible), Société du Grand Paris,
ligne 18 Versailles-Chantiers - Aéroport d'Orly, avant-projet modificatif du maître d'ouvrage, livret 2
« Description du projet : gares », mars 2022. `source_id` : `apport_sgp_avpm_l18_livret2`. SHA-256 vérifié
(`4a9af61e...6b55b3d`). Fourni par l'utilisateur (D-020) : sous droits, lecture seule, faits cités seulement, aucune
image ni plan repris. Lecture partielle volontaire : seul le chapitre « Gare d'Orly » (p. 26-30) et le sommaire.

## Ce qui a été fait

- Couche texte de tout le livret extraite (recherche par mots-clés seulement), sommaire (p. 3-4) lu.
- Pages 26 à 30 rendues à 200 dpi dans un dossier temporaire hors dépôt ; recadrages plus fins des figures 20 (coupe)
  et 21 (synthèse des flux). La coupe est une image raster basse définition (1588 x 696 px) : les petites cotes sont à
  peine lisibles.
- Sorties : `data/interim/document-reader/gpe_avpm_l18_livret2.jsonl` (62 faits) et
  `data/interim/document-reader/gpe_avpm_l18_livret2_entites.yaml` (22 entités proposées).
- Toutes les citations de type `text` ont été vérifiées automatiquement contre la couche texte de la page.

## Aéroport d'Orly : ce qui est établi (état « projete », p. 29 sauf mention)

| Objet | Valeur | Référence | Preuve | Citation |
|---|---|---|---|---|
| Niveau accueil (niveau -1) | -8 m | « sous la surface » | texte | « Le niveau accueil, situé à -8m sous la surface » |
| Niveau de correspondance (-2) | -14 m | idem | texte | « Le niveau de correspondance, situé à -14m sous la surface » |
| Niveau des quais (-3), L14 et L18 | -21 m | idem | texte | « Le niveau des quais, situé à -21m sous la surface » |
| Niveau de service (non voyageurs) | -25 m | idem | texte | « A -25m sous la surface, un quatrième niveau de service » |
| Accès routier de livraison | au niveau -8 m | idem | texte | « un accès routier au niveau -8m depuis une route de service » |
| Dénivelés surface/accueil/correspondance/quais | 8,00 / 6,00 / 7,00 m | relatifs | légende (fig. 21) | « Grand dénivelé (8,00m) » |
| Cote près de la route de service | 78.84 | non écrite (NGF ?) | cote sur plan (fig. 20) | « 78.84 » |

- Objet mesuré : « le niveau », sans dire s'il s'agit du sol fini ou de la dalle ; ce n'est ni le rail ni le radier.
  Référence : « la surface », non définie (sans doute le niveau 0 des émergences, sous le parvis du bâtiment de
  Jonction). Aucune altitude NGF dans le chapitre, aucune profondeur de rail, de radier ni de fond de fouille.
  Valeurs arrondies au mètre dans le texte ; la figure 21 (8 + 6 + 7 = 21,00 m) les confirme.
- Ligne 14 et ligne 18 : quais au même niveau (-21 m), côte à côte et parallèles, pas superposés (« lignes 14 et 18
  sont parallèles et situées au même niveau »). Les axonométries (fig. 22-23) montrent deux tubes parallèles dans une
  même boîte. Écart entre axes non donné et non mesurable (pas d'échelle).
- Quatre quais (fig. 21) : Quai 14 dir. Pleyel, Quai 14 dir. Orly_*, Quai 18 dir. Versailles, Quai 18 dir. Orly_*.
  Largeurs de quai non données pour Orly.

## Intérieur de la gare d'après le document

- Trois niveaux voyageurs plus un niveau de service. Accueil : vente, contrôle, commerces, locaux techniques
  électriques et informatiques. Correspondance : locaux de désenfumage des tunnels et de ventilation ; sur la figure 21
  il se compose de deux « Mezzanine » séparées par une ligne de contrôle (LC3), l'une côté L14, l'autre côté L18.
- Correspondance : de L14 vers L18 quai à quai au niveau -3, par la ligne de contrôle LC4 ; de L18 vers L14 par le
  niveau -2. Les correspondances font 75 % des flux de la gare.
- Trois émergences (Sud-Ouest vers le bâtiment de Jonction/Orly 3 ; Sud-Est vers Orly 4, T7, T9 ; Nord au
  rez-de-chaussée du parking silo, vers la gare routière), toutes reliées au niveau accueil. Liaison par ascenseurs et
  couloir entre l'accueil et le niveau départ du bâtiment de Jonction et d'Orly 1. Galerie parking silo - bâtiment de
  Jonction. Accès technique à l'Est. Le parking silo P0 est reconstruit au-dessus de la partie nord de la gare. Le
  tunnel L14 Sud traverse la boîte.
- Équipements par liaison (fig. 21, schéma non à l'échelle) : nombre d'escaliers mécaniques (montants/descendants),
  largeur et nombre d'escaliers fixes, nombre d'ascenseurs pour 9 liaisons (3 accès ville vers accueil, 2 accueil vers
  mezzanines, 4 mezzanines vers quais). Exemple : quai L18 d'arrivée vers mezzanine, 4 EM montants, 2 escaliers fixes
  de 1,80 m, 2 ascenseurs.

## Tableau récapitulatif des gares de la ligne

Aucun tableau des profondeurs ou des niveaux de toutes les gares dans ce livret : rien à relever. Le texte général
(p. 16) donne seulement une profondeur moyenne des gares GPE de « 25 à 30 mètres en général ».

## Ce que contient ce livret pour les autres gares (d'après le sommaire et les légendes, non lu page à page)

Pour chacune des 8 autres gares (Antonypole p. 31, Massy Opéra p. 47, Massy-Palaiseau p. 66, Palaiseau p. 90,
Orsay-Gif p. 107, CEA Saint-Aubin p. 125, Saint-Quentin Est p. 143, Satory p. 167, Versailles-Chantiers p. 191) :
contexte, insertion urbaine, projet architectural, fonctionnalités voyageurs, flux, correspondances, intermodalité,
maintenance, génie civil et travaux. On y trouve en général un plan masse, une coupe (transversale, longitudinale ou
en perspective), une axonométrie éclatée ou programmatique, des schémas de flux par niveau, et dans le texte la liste
des niveaux avec leur altitude NGF ou leur profondeur sous l'entrée (par exemple Antonypole p. 36-37, Massy Opéra
p. 53, Saint-Quentin Est p. 151, Versailles-Chantiers p. 206 « Récapitulatif des niveaux et des dénivelés »), plus des
largeurs de quai et des nombres d'escaliers mécaniques. C'est un bon modèle de ce que donnerait le livret équivalent
d'une ligne du modèle (lignes 15, 16, 17 ou 14 Sud). Le chapitre d'Orly est le plus pauvre : la gare relevait de l'AVP
de la ligne 14 Sud (2017) et n'est présentée ici « au titre des systèmes gare uniquement ».

## Doutes et choix

- Entités : ENTITES.yaml ne contient rien pour Orly. Tous les faits ont `entites: []` ; les entités proposées sont
  dans le fichier `_entites.yaml` et nommées dans chaque note.
- État : `projected` partout (document de projet, 2022), y compris pour la ligne 14 alors ouverte depuis ; à revoir lors
  du rattachement.
- Preuve des valeurs de la figure 21 : `legend` (valeurs écrites sur un schéma de principe non à l'échelle), ni cote
  sur plan ni mesure.
- Escaliers fixes : le schéma écrit « 1x3,00mm » et « 1x1,40mm » ; lu comme des mètres (coquille supposée), confiance
  abaissée à 0,75.
- Rapprochement des libellés « T7/OLS », « Jonction OLW », « P0/GR » de la figure 21 avec les émergences Sud-Est,
  Sud-Ouest et Nord : déduit du texte p. 28, non écrit.
- Cote 78.84 (coupe) : sans unité ni référence ; si c'est une altitude NGF de la route de service à -8 m, la surface
  serait vers 86,8 m NGF : simple déduction, non écrite comme fait. Sigma fixé à 1 m au lieu de 10 % de la valeur
  (sans objet pour une altitude absolue). Une autre cote près des quais (« Niveau C +3.73 » et un nombre illisible)
  n'a pas été relevée.
- La figure 20 est dite « coupe transversale » mais montre une rame en long : plutôt longitudinale.
- « Elle s'insère sur 3 niveaux de ce parking reconstitué » (p. 28) : ces 3 niveaux ne sont pas identifiés.
- Sigma : règle appliquée, résolution plus 10 % de la valeur (état projeté), y compris pour les nombres d'équipements.
