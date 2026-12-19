# Lecteur de documents : lot gpe_plaquette_vgr

Document : `data/raw/apport_utilisateur/PlaquetteGare_VLA.pdf`, source_id `apport_sgp_plaquette_villejuif_gustave_roussy_2020`
(SHA-256 `dbc4866d…550a8d`, vérifié). Plaquette de la Société du Grand Paris (conception QUAI#3, janvier 2020) sur la gare
Villejuif - Institut Gustave Roussy, lignes 14 Sud et 15 Sud. 2 pages au format affiche. Fournie par l'utilisateur
(D-020) : lecture seule, faits cités, aucun plan recopié ni décalqué, rien publié. Déjà déclarée dans
`data/interim/new_sources/apport_utilisateur.yaml` : aucune source nouvelle.

## Ce qui a été fait

- Couche texte des deux pages (PyMuPDF), puis rendu à 200 dpi de chaque page et des zones utiles (coupe, plan de
  localisation, étiquettes de cotes). Images de travail dans un dossier temporaire de session, hors dépôt.
- Lecture de la coupe : les deux cotes sont écrites (preuve `elevation_on_plan`, méthode `elevation_document`) ; la coupe n'a
  pas d'échelle graphique, rien n'y est mesuré.
- Une seule mesure sur image : le diamètre du bâtiment gare sur le plan de localisation, qui porte une échelle de 20 m
  (lue sur les objets vectoriels du PDF). Plan schématique en perspective : confiance 0,3.
- Sorties : `data/interim/document-reader/gpe_plaquette_vgr.jsonl` (29 faits) et
  `data/interim/document-reader/gpe_plaquette_vgr_entites.yaml` (8 entités proposées). `ENTITIES.yaml`,
  `SOURCES.yaml`, `data/canonical/`, `pipeline/`, `viewer/` non modifiés.
- Contrôle automatique : citations de 12 mots au plus et de moins de 90 caractères, retrouvées mot pour mot dans la
  couche texte de leur page (espaces et coupures de ligne normalisés ; deux étiquettes voisines séparées par « / ») ;
  sigma = résolution + 10 % (projeté) + 15 % (mesure sur image).

## Volumes

| | Nombre |
|---|---|
| Faits | 29 (p. 1 : 15 ; p. 2 : 14) |
| État | 29 projetés (document de projet de 2020 ; la ligne 14 Sud a ouvert depuis) |
| Type | 8 espaces, 8 dimensions, 5 profondeurs, 4 niveaux, 2 accès, 2 liaisons |
| Preuve | 21 texte, 2 cote sur plan, 1 légende, 4 observations sur image, 1 mesure sur image |

## Profondeurs (l'essentiel)

| Objet | Valeur | Référence | Preuve | Page |
|---|---|---|---|---|
| Quais ligne 14 (niveau fini du quai) | −36,77 m | « 0 m » de la coupe = sol de la gare | cote écrite sur la coupe | 1 |
| Quais ligne 14 | 36,7 m, niveau −7 | « profondeur », sans référence écrite | texte | 1 |
| Quais ligne 15 Sud (niveau fini du quai) | −48,80 m | « 0 m » de la coupe | cote écrite sur la coupe | 1 |
| Quais ligne 15 Sud | 48,8 m, niveau −9 | « de profondeur » | texte | 1 |
| Parois moulées (pied) | 51 m | depuis la surface | texte | 2 |

- Sur la coupe, les traits de rappel des deux cotes aboutissent au niveau du plancher des trains, au-dessus de la bande
  verte « quais » : ce sont des niveaux de quai, pas de rail ni de radier. Le rail est donc environ 1 m plus bas
  (hauteur de quai type, non écrite ici).
- Le « 0 m » est posé au niveau du sol extérieur, à droite de la gare. Le document ne donne aucune altitude NGF.
- Le texte arrondit (ou tronque) 36,77 en 36,7. Les deux faits sont gardés.
- Le radier, « plancher au fond du puits », n'a pas de cote. Il est sous le quai L15 (48,80 m) et au-dessus du pied des
  parois (51 m).

## Intérieur

- 9 niveaux souterrains ; L14 au −7, L15 Sud au −9 (p. 1). La page 2 parle de « 7 étages souterrains » dont les
  planchers sont coulés après les tunnels. Hypothèse : les deux niveaux de quais sont dans les ouvrages cadres et ne sont
  pas comptés. Les deux faits sont gardés, rien n'est tranché.
- Puits central de la surface aux quais, sous une toiture auvent ; la ligne 14 franchit le puits sur un pont-cadre porté
  par des piles ; la ligne 15 passe dessous, dans un ouvrage cadre. Les deux lignes se croisent à angle droit (L14
  nord-sud, L15 est-ouest, d'après le plan).
- Escaliers mécaniques (observation sur la coupe, dessin de principe) : deux volées depuis le rez-de-chaussée, une
  batterie centrale jusqu'au niveau L14, des volées de part et d'autre du pont-cadre, puis un appareil court jusqu'au
  quai L15. Le nombre d'appareils et d'ascenseurs n'est pas donné. « Tous les cheminements d'un niveau à l'autre sont
  mécanisés. »
- 6 accès sur l'extérieur, répartis autour du bâtiment circulaire (plan) ; aucun n'est nommé.
- Dimensions : 9 900 m² d'espaces ; 7 500 m² d'emprise urbaine en surface ; parois de 0,64 m d'épaisseur (converti
  de 64 cm) sur 51 m, en panneaux de 7 m, 5 600 m³ ; contre-voile de 0,9 à 1,5 m ; 300 000 m³ excavés ; bâtiment
  d'environ 45 m de diamètre (mesure sur image, sigma 11,7 m).

## Choix et doutes

- Entités : `ENTITIES.yaml` ne contient que le pôle de Châtelet. Tous les faits ont `entites: []`, avec une note qui
  porte `station_id=villejuif_gustave_roussy` (jointure des stations) et `proposed_entity=` (fichier `_entites.yaml`).
- Valeurs déduites et signalées comme telles dans les notes, jamais en `value` : écart de 12,03 m entre les deux quais ;
  développé de l'enceinte d'environ 172 m tiré du volume des parois.
- Le plan de localisation et la coupe ne sont pas reproduits : seules des observations en mots sont consignées.
- Pages 1 et 2 sans fait : textes sur le quartier, le réseau, l'architecte, le calendrier (mise en service annoncée
  en 2024 pour L14 Sud et en 2025 pour L15 Sud).

## Ce qui n'y est pas

Aucune altitude NGF, aucune profondeur de rail ni de radier, aucun nombre d'escaliers mécaniques ni d'ascenseurs, aucune
mezzanine ni salle des billets nommée, aucune hauteur d'étage. Les autres gares de la ligne 14 (Saint-Denis Pleyel,
Aéroport d'Orly, etc.) n'y sont citées que comme terminus ou noms sur la carte.
