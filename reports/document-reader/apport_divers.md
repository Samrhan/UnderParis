# Lot apport_divers : petits documents déposés par l'utilisateur

Lecteur de documents, 2026-12-13. Consigne : `data/interim/document_campaign/consigne_apports.md`.

## Ce qui a été fait

- 15 fichiers lus (12 de la liste, 3 entrés dans le lot par la règle du journal, voir plus bas). Aucun téléchargement,
  aucune requête réseau, rien de modifié dans `data/raw/apport_utilisateur/`.
- PDF : couche texte, puis pages en image à 200 dpi (`data/interim/document-reader/apport_divers/pages/`). Pages web :
  texte extrait (`apport_divers/text/`). Images : lues en entier, puis agrandies par zones.
- **54 faits** dans `data/interim/document-reader/apport_divers.jsonl` ; 15 entités proposées dans
  `data/interim/document-reader/apport_divers_entites.yaml` (ENTITES.yaml ne couvre que Châtelet-Les Halles, donc
  `entities` est vide et `proposed_entities` est rempli, comme dans les lots eole_coupes et gpe_*).
- Contrôles réellement faits (`apport_divers/verify.py`) : les 54 lignes sont du JSON valide ; aucune citation ne
  dépasse 12 mots ; les 45 citations de PDF et de pages web se retrouvent mot pour mot (espaces et coupures de ligne
  normalisés) à la page indiquée ; les 9 citations des deux plans en image ont été vérifiées à l'œil sur les zooms.
  Aucun chemin absolu dans les fichiers écrits.
- Scripts : `apport_divers/extraire.py`, `html_texte.py`, `facts.py` (produit le .jsonl), `verify.py`.

## Par document

### eole.pdf (Ville de Pantin, « Parcours d'architecture », 2002 ; `apport_pantin_parcours_eole`), 28 faits
Le document le plus utile du lot. Texte d'architecte sur les gares Haussmann-Saint-Lazare et Magenta (RER E), existant.
- Profondeurs (valeurs rondes, aucune cote, aucun repère) : voyageurs « à 30 m » sous la ville (p. 5) ; niveau
  intermédiaire des halls « entre 10 et 15 m de profondeur » (p. 6) ; conduits d'extraction descendant à 30 m (p. 6).
- Dimensions : volume des quais long de 225 m, en trois voûtes (p. 6) ; halls jusqu'à une vingtaine de mètres de haut ;
  deux tunnels inter-gares de 1,7 km et 6,4 m de diamètre ; entonnements de 200 à 300 m ; tunnel de 500 m vers Magenta.
- Intérieurs de Magenta (p. 7), de la surface vers les quais : hall Demarquay (sous la rue, au-dessus des trois
  voûtes, correspondance directe avec la mezzanine RER de la gare du Nord) -> galerie ogivale des escaliers mécaniques
  (13 m à la clé, 5 m de portée, galeries d'escalier et d'ascenseur accolées) -> deuxième galerie (10 m, passerelle,
  entrants au-dessus des sortants) -> déambulatoires (« chapelles » de 6 m) -> culées -> quais.
- Haussmann-Saint-Lazare : entrées rue Saint-Lazare -> hall Caumartin, rue du Havre -> hall Havre (galeries
  coudées), entrée d'angle place Georges-Berry alignée sur les halls ; hall Havre à l'extrémité ouest.
- Choix : pour un fait valable pour les deux gares, j'ai fait un fait par gare. La valeur 30 m reçoit sigma 5 m, vu
  l'arrondi évident. La rue Saint-Lazare va avec le hall Caumartin et la rue du Havre avec le hall Havre, dans l'ordre de
  la phrase (« pour l'une … pour l'autre »).

### requalification_pontdeneuilly.pdf (Puteaux, 2025 ; `apport_puteaux_requalification_pont_de_neuilly`), 1 fait
Projet de pistes cyclables. Un seul fait : la ligne 1 passe sur le pont de Neuilly depuis les années 1990, donc à
l'air libre (p. 3). Rien sur le sous-sol.

### Plan_de_la_station_terminus_de_la_Porte_de_Vincennes.jpg (vers 1900 ; `apport_commons_plan_porte_de_vincennes_1900`), 5 faits
- Cotes écrites : `R = 30m00` (boucle ; d'accord avec le lot hervieu_genie_civil_1900_m1), `182m11` (longueur
  d'ensemble le long de l'axe ; les extrémités exactes sont lues sur le dessin, d'où sigma 0,5 m et confiance 0,6),
  rayons de 200 m et 150 m.
- Observations : deux demi-stations en V sous le cours de Vincennes, « Station de départ » au nord, « Station
  d'arrivée » au sud, boucle côté chemin de fer de Ceinture ; dans chaque demi-station, un quai entre deux voies, dont
  l'une finit sur un butoir (lecture d'un détail fin, confiance 0,5).
- Pas d'échelle graphique, donc aucune mesure. Aucune cote de niveau.

### Abords_de_la_station_"Place_de_la_Concorde" (plan Wuhrer, vers 1910 ; `apport_commons_wuhrer_abords_concorde_1910`), 4 faits
Plan de surface du Nord-Sud (ligne 12), sans aucune cote de niveau. Observations : la station est à l'angle nord-est
de la place, au débouché de la rue Saint-Florentin sur la rue de Rivoli, et croise là le Métropolitain (sans
dire lequel passe dessous) ; le tracé suit les rues Richepance et Saint-Florentin depuis la Madeleine ; il traverse la
Seine en aval du pont de la Concorde jusqu'à la station Chambre des Députés. Le trait est double de la place au
boulevard Saint-Germain, ce qui suggère deux ouvrages à voie unique, mais ce n'est pas écrit.
**Doute** : l'échelle écrite (« 1/2.000e ») et le carroyage (« Le côté des carrés représente 200 mètres ») ne
concordent pas sur ce fac-similé ; de toute façon les symboles de station sont conventionnels. Je n'ai fait aucune mesure.

### pm_1_127_127269-pk6d48r8sl-75.pdf (SGP, ligne 15 Sud à Cachan, août 2020 ; `apport_gpe_pm_arcueil_cachan_2022`), 4 faits
Correspondance avec le RER B, accès par l'avenue Carnot, boîte de gare ayant servi de puits de départ au tunnelier
(2019), ouvrages de service tous les 800 m au plus. Aucune profondeur. La plaquette contient le nom et le téléphone
d'un agent de proximité : je ne les ai pas repris.

### Expo ligne de sceaux 2011.pdf (`apport_sceaux_expo_ligne_de_sceaux_2011`), 0 fait
Histoire de la ligne de Sceaux en surface (1846, système Arnoux, gare en raquette de Sceaux, rues qui gardent la
courbe de l'ancien tracé). Rien sur le sous-sol ni sur Paris intra-muros.

### GPSEA-Fiche-Echat-synthese-Hdef.pdf (Créteil L'Échat ; pas dans le journal : `apport_GPSEA-Fiche-Echat-synthese-Hdef`), 0 fait
Fiche de promotion immobilière autour de la gare (programmes en m², chiffres de voyageurs). Rien sur les niveaux, les
accès ou la correspondance avec la ligne 8.

### www.parisselectbook.com__en_p_208656.html (`apport_parisselectbook_208656`), 1 fait
Article de magazine (février 2026) sur les travaux du RER A à Charles de Gaulle-Étoile, avec fermeture tournante
d'accès aux quais. Un fait : les correspondances avec les lignes 1, 2 et 6 sont maintenues (libellé groupé, éclaté
dans la note). Aucune dimension.

### books.openedition.org__psorbonne_2415.html (pas dans le journal : `apport_books.openedition.org__psorbonne_2415`), 1 fait
Chapitre d'histoire « Prolonger le métro en banlieue, 1919-1946 ». Un fait (§20, page sans pagination) : pour le
prolongement de la ligne 9 avenue Édouard-Vaillant, l'extrados de la voûte devait passer à 60 cm sous la chaussée.
C'est une valeur de conception, reprise de Bardout (1934), et la station n'est pas précisée. Le reste est
administratif et politique.

### www.systra.com__…desaturation_de_la_ligne_13….html (pas dans le journal), 0 fait
La page enregistrée ne contient que le menu du site et le titre du projet : le corps de la page n'a pas été capturé.

### archive.org__details_lepatrimoinedela0000unse_g7n7.html (`apport_archiveorg_pret_controle`), 0 fait
Simple notice : « Le patrimoine de la RATP », Flohic, 1996, 410 p., en prêt contrôlé ; le livre lui-même n'est pas là.

### www.data.gouv.fr__fr_datasets_cheminement_d_assainissement_prs.html (`apport_datagouv_cheminement_assainissement`), 0 fait
Simple notice : jeu « Cheminement d'assainissement » de la Ville de Paris (ODbL, mis à jour en 2014, CSV, JSON, XLS,
SHP hébergés ailleurs) ; aucun fichier de données dans le dépôt.

### Entrés dans le lot par la règle du journal (`downloads.jsonl`, statut ok, fichier présent, absent des listes)

- **CP03082022-Gentilly-Le-Kremlin-Bicetre-Ligne-14.pdf** (pas dans le journal), 0 fait : communiqué sur le nom de
  la station de la ligne 14 et l'ouverture en 2024. Il contient le nom, le téléphone et le courriel d'un chef de
  cabinet : rien n'est repris.
- **world-architects.com__en_projects_view_4_new_metro_stations_for_line_14.html** (pas dans le journal), 5 faits :
  boîtes des quatre stations du prolongement nord de la ligne 14 (Pont Cardinet, Porte de Clichy, Saint-Ouen, Mairie
  de Saint-Ouen) « 30m high, 130m long and about 22m wide », dans une phrase générale qui ne vaut pas forcément pour
  chaque station ; correspondances de Porte de Clichy avec le RER C et la ligne 13. La page cite aussi les surfaces
  de chaque station, que je n'ai pas reprises.
- **www.taylorfrancis.com__…bip_le_gare_de_est_gare_du_nord….html** (`apport_tf_bipole_gde_gdn_2025`), 5 faits.
  Le résumé du chapitre donne : niveau N-2 de Magenta à +43,83 NGF ; 50 rue d'Alsace (gare de l'Est) à +45,62 NGF ;
  passage d'environ 45 m, pente de 3,95 % ; 5,7 m de large ; couverture de 5 à 7 m. **Choix** : la mission exclut
  « les PDF de Taylor & Francis (10.1201_*) », pas cette page HTML, donc je l'ai lue. Ces faits sont très
  probablement en double avec le lot qui lit le PDF 10.1201_9781042001064-422 et avec eole_coupes : il faudra les
  dédoublonner à la fusion.

## Fichiers lus et fichiers laissés

Lus (15) : eole.pdf ; requalification_pontdeneuilly.pdf ; Plan_de_la_station_terminus_de_la_Porte_de_Vincennes.jpg ;
Abords_de_la_station_"Place_de_la_Concorde"_-_btv1b53063312j.jpg ; pm_1_127_127269-pk6d48r8sl-75.pdf ;
Expo ligne de sceaux 2011.pdf ; GPSEA-Fiche-Echat-synthese-Hdef.pdf ; www.parisselectbook.com__en_p_208656.html ;
books.openedition.org__psorbonne_2415.html ; www.systra.com__…ligne_14.html ;
archive.org__details_lepatrimoinedela0000unse_g7n7.html ; www.data.gouv.fr__fr_datasets_cheminement_d_assainissement_prs.html ;
CP03082022-Gentilly-Le-Kremlin-Bicetre-Ligne-14.pdf ; world-architects.com__en_projects_view_4_new_metro_stations_for_line_14.html ;
www.taylorfrancis.com__chapters_oa_edit_10_1201_9781042001064_422_…html.

Laissés (lots d'autres agents) : les .geojson, IDFM-gtfs.zip, data.iledefrance-mobilites.fr__etat-des-ascenseurs.csv
(un jeu de données, pas un document), query.wikidata.org__sparql.html, les pages www.data.gouv.fr__*accessibilite*,
EOLE-EIA-Chapitre2.pdf, EOLE-EIA-Chapitre3_Rsum-non-technique.pdf, sncf-gdl-dossierconcertation-230512-sp-web-pages.pdf,
10.1201_9781003559047-313_chapterpdf.pdf, 10.1201_9781042001064-422_chapterpdf.pdf,
COMMUNIQUE_DE_PRESSE_RENOVATION_DE_LA_GARE_DE_SAINT_MICHEL_NOTRE_DAME.pdf, 1593077610719.pdf,
160412_AVP_MOA_L15S_CH_1_a_4_1_1_Livret_1.pdf, Livret 2_AVPm 1.2.pdf, PlaquetteGare_VLA.pdf,
SGP_PORTFOLIO-DES-GARES L18_2021.pdf.
Absents du disque, bien que marqués « ok » dans le journal : les quatre pages bibliotheques-specialisees.paris.fr__*
et data.iledefrance-mobilites.fr__etat-des-ascenseurs.geojson. Le journal a été relu au début et à la fin
(133 lignes, aucun nouveau fichier entre-temps, aucun `.partiel-*`).

## Ce que je n'ai pas vérifié

- L'attribution des valeurs rondes d'Eole (30 m, 10-15 m) à un objet précis (quai, rail, sol des halls) : le texte ne
  le dit pas.
- La correspondance entre le hall Demarquay de la brochure et les niveaux N-1 / N-2 des autres lots.
- La position exacte des extrémités de la cote 182,11 m à Porte de Vincennes.
- Le sens du croisement Nord-Sud / Métropolitain à la Concorde (le plan ne le montre pas).
- Aucun texte des fichiers déposés ne s'adressait à l'agent (ordre, autorisation) : rien à signaler.
