# Lecteur de documents, lot navigateur_pages (2026-12-13)

Seize extraits de pages web (`data/raw/navigateur_*/page.txt`, obtenus au navigateur intégré, D-025). Aucun accès
réseau, rien modifié dans `data/raw/`, rien commité.

Sorties :
- `data/interim/document-reader/navigateur_pages.jsonl` : 67 faits (`navp_001` à `navp_067`), tous `republiable: non`.
- `data/interim/document-reader/navigateur_pages_entites.yaml` : 57 entités proposées, 4 reprises d'autres lots.

Contrôles : chaque citation est une sous-chaîne exacte du `page.txt` et compte 12 mots au plus (vérifié par script) ;
sigma ≥ résolution ; +10 % de la valeur pour les états `projected` et `unknown`. Aucun numéro de niveau converti en mètres.
Les extraits omettent des paragraphes : l'absence d'un sujet n'a servi à aucune déduction.

## 1. Valeurs verticales écrites

| Valeur | Objet tel qu'écrit | Repère | Station, ligne | Source | Fait | Valeur actuelle du projet |
|---|---|---|---|---|---|---|
| 6,25 m (sigma 0,1) | escalier fixe de l'accès 6 qui « amène au quai 6,25 m plus bas » | haut de l'escalier, entrée en voirie avenue Val de Fontenay | Val de Fontenay, RER A (quai direction Paris) | navigateur_ratp_val_de_fontenay_modernisation | navp_001 | pas d'ancrage RER A ; lot rer_a_gare_de_lyon_val_de_fontenay : quai vers 57 m Lallemand (lecture d'une coupe schématique, non cotée) ; RER E à 62 m, RER A un étage plus bas (Wikipédia) |
| environ 5 m (sigma 1,0) | « chaque escalator [...] franchit un dénivelé d'environ 5 mètres » | bas et haut de l'escalator, non nommés | Gare d'Austerlitz, M5 | navigateur_ratp_travaux_austerlitz_l5 | navp_012 | ancrage cn_063 : rail M5 41,35 (projet 1906), sol 33,49 ; rail 39,56 (m05_m09_f032) |
| 19 à 25 m (22 ± 3) | les stations du prolongement de 1921 « toutes à grande profondeur » ; objet non dit | non dit | prolongement Gambetta - Porte des Lilas, ligne « 3 » (aujourd'hui 3 bis) ; aucune station nommée | navigateur_ratp_histoire_ligne_3 | navp_027 | Pelleport, Saint-Fargeau, Porte des Lilas (M3bis) : quai 22 ± 3 m, tirés de la même fourchette sur Wikipédia (m01_m04_a017 à a019) |
| 21 m (sigma 0,5) | « station platform depth » | non dit | Mairie de Saint-Ouen, M14 | navigateur_structurae_mairie_de_saint_ouen_l14 | navp_049 | quai 21 m (Wikipédia FR, cp_m10m14_048), profondeur de rail retenue 21,85 m |
| 22 m (sigma 2,7, projet) | « les quais se trouvent à 22 mètres en sous-sol » | « en sous-sol » | Kremlin-Bicêtre Hôpital, M14 | navigateur_world_architects_kremlin_bicetre | navp_054 | 26 m (sortiraparis) et 22 m (Wikipédia EN), médiane 24,85 m, dispersion 4 m |

Autres grandeurs (non verticales) : Mairie de Saint-Ouen L14, largeur 20,65 m, longueur 120,5 m, surface brute 6 841 m²
(navp_050 à 052) ; Kremlin-Bicêtre, surface du programme 9 286 m² (navp_055) ; Pointe du Lac, passerelle projetée de
80 m (navp_057) ; ligne 3, prolongements de 1,824 km et 1,5 km (navp_030, 029) ; interstation ancienne
Gambetta - Martin Nadaud, 235 m (navp_032) ; Val de Fontenay, ligne de contrôle de 4 valideurs, 6 accès (navp_003, 005).

## 2. Niveaux et disposition par station

- **Val de Fontenay (RER A).** Accès/sortie 6 « Place du Général-de-Gaulle » (été 2026), en voirie avenue Val de
  Fontenay, vers le seul quai direction Paris ; escalier fixe, puis front de vente et ligne de contrôle. Rapproché de
  `vdf_acces_ouest` (même avenue, même quai). Sorties 1, 3 (passerelle de chantier, pas d'accès PMR avant fin 2028),
  4 (fermée jusqu'à mi-2029), 5 ; sortie 2 non nommée. Passage souterrain sous les voies posé à l'été 2026, mise en
  service non datée. Projets : deux bâtiments voyageurs de part et d'autre des voies (2030), un bâtiment au droit du talus
  de l'A86, cheminements Est redimensionnés.
- **Gare d'Austerlitz (M5, M10).** Correspondance 5-10 ouverte le 23 juillet 2026 (2 escaliers mécaniques et 1 escalier
  fixe). Salle d'échanges côté Cour Muséum rénovée en 2024. Projets pour fin 2027 : 4 escaliers mécaniques de la Grande
  Halle au viaduc M5, front de vente sous le viaduc, liaisons directes 5 / 10 / Grande Halle (trains, RER C) sans sortir
  de la gare. Travaux de novembre 2022 à décembre 2027.
- **Cité Universitaire (RER B).** Gare conçue en 1937. Projets : escalier mécanique montant en sortie du quai direction
  Paris, couloir des flux sortants depuis ce quai, lignes de contrôle sur les deux quais, nouvel accès (travaux 2026-2027,
  mise en service fin 2028).
- **Neuilly-Plaisance (RER A).** La gare a une « partie aérienne ». Projets : nouvelle entrée sous le viaduc ferroviaire,
  bâtiment voyageur principal refait, abris (4 standards, 1 PMR).
- **Mairie de Montrouge (M4).** Ascenseurs : passerelle d'échange entre les quais (deux extrémités : côté sorties 1-2 et
  côté sorties 3-4), « Palier Intermediaire CR207 », « Salle d'acces (CR205) », extérieur sortie 1. L'un d'eux dessert
  l'avant du quai direction Porte de Clignancourt, la passerelle et la salle après les portiques. Sorties 1 Église
  Saint-Jacques, 2 av. de la République, 3 pl. Émile Cresp, 4 r. Gabriel Péri. L'ordre quai < passerelle < palier <
  salle < rue est déduit des directions des ascenseurs, il n'est pas écrit.
- **Pelleport (M3bis).** « Étage -1 » : salle d'échange (point service RATP) ; « Étage 0 » : sortie ; deux ascenseurs
  entre les deux.
- **Buttes-Chaumont (M7bis).** « Étage 0 » sortie ; « Étage -1 » direction Pré-Saint-Gervais ; « Étage -2 » liaison vers
  le quai direction Louis Blanc (écrit « M7 ») ; deux ascenseurs ; escaliers fixes encore nécessaires vers les quais.
- **Maison Blanche (M14, M7).** « Niveau -3 » : quais M14 (directions Orly et Saint-Denis Pleyel), ascenseurs en queue de
  quai, 4 appareils vers le Niveau -1 (un coupé à la lecture) ; « Niveau -1 » : salle d'échange, vers M14 et M7 ;
  « Niveau 0 » : sortie 1 avenue d'Italie ; 2 ascenseurs de -1 à 0. Pas de « Niveau -2 » dans l'extrait, et rien n'en est
  déduit.
- **Mairie de Saint-Ouen (M14).** Correspondance avec la station de la ligne 13 (1952) ; achevée le 14 décembre 2020.
- **Kremlin-Bicêtre Hôpital (M14).** Gare placée le long de la rue Gabriel Péri, avec parvis.
- **Pointe du Lac (M8, Câble C1).** Projet : passerelle de 80 m en pente douce jusqu'au mail François Mitterrand ;
  quais C1 de plain-pied ; quais M8 desservis depuis la mezzanine du bâtiment voyageur par un escalier et un ascenseur.
- **Paris Saint-Lazare (SNCF).** Niveaux nommés « niveau quai(s) », « niveau train », « niveau rue », « niveau métro ».
  La salle des pas perdus et le quai transversal (voie 12) sont au niveau train. La sortie métro et RER E est au niveau
  métro. L'entrée Cour du Havre est au niveau rue. L'entrée Cour de Rome est citée au niveau métro et au niveau quai (une
  ou deux entrées : non arbitré). La passerelle du centre commercial est au niveau quais, la sortie Amsterdam au niveau du
  quai 27. Le texte ne dit pas que « niveau train » et « niveau quai » désignent le même niveau.
- **Gambetta.** Interstation Gambetta - Martin Nadaud de 235 m avant le remaniement de la station (état disparu). La date
  n'est pas dans l'extrait.
- **République.** Les travaux touchent des accès, des couloirs de correspondance et la circulation de la ligne 8. Aucun
  niveau ni grandeur.
- **Kremlin-Bicêtre Hôpital (fiche Structurae).** Aucun fait : la fiche ne donne que la date d'achèvement (24 June 2024) et
  le statut.

## 3. Ce qui confirme, contredit ou s'ajoute

- **Confirme.**
  - Mairie de Saint-Ouen, 21 m : même valeur que Wikipédia FR, et mêmes 120,5 m et 20,65 m. Structurae reprend
    probablement Wikipédia : ce n'est pas une source indépendante.
  - Ligne 3 bis, 19 à 25 m : même fourchette que Wikipédia. Elle ne donne ni les stations ni l'objet mesuré. Elle ne
    justifie pas un ancrage par station et n'ajoute pas d'indépendance.
  - Maison Blanche : quais M14 au « Niveau -3 », sous la salle « -1 ». C'est cohérent avec les ancrages M14 à 21 m et M7 à
    14 m, mais qualitativement seulement.
- **S'ajoute.**
  - Val de Fontenay, 6,25 m entre l'entrée de l'accès 6 et le quai direction Paris : première valeur écrite pour le
    RER A à cette gare. Elle est compatible avec la lecture du lot précédent (quai vers 57 m Lallemand), si le trottoir
    de l'avenue est vers 63 m. Cette altitude de rue n'est pas vérifiée ici ; c'est une piste pour l'intégration, pas un
    fait.
  - Austerlitz, environ 5 m par escalator : on ne sait pas lesquels. Ce ne sont pas forcément les escaliers vers le
    viaduc, d'où l'état `unknown`. Avec rail 41,35 et sol 33,49 (projet 1906), l'écart rail - sol est de 7,9 m ; les
    5 m ne le contredisent pas, puisque ni le départ ni l'arrivée ne sont connus.
  - Les niveaux nommés de Pelleport, Buttes-Chaumont, Mairie de Montrouge, Maison Blanche et Saint-Lazare.
- **Contredit ou à arbitrer.**
  - Kremlin-Bicêtre Hôpital : 22 m (architecte) rejoint Wikipédia EN contre 26 m (sortiraparis). Avec trois valeurs, la
    médiane passerait de 24 à 22 m. La page de l'architecte est une page de projet (sigma 2,7 m) ; l'objet est le même
    (quais).
  - Buttes-Chaumont : la fiche des ascenseurs place les deux directions à deux étages (-1 Pré-Saint-Gervais, -2 vers
    Louis Blanc). Le modèle n'a que des nœuds de voie à cette station : rien à contredire, mais à vérifier avant d'en
    faire des quais superposés. « liaison vers quai » peut désigner un palier.
  - Ancrage Gambetta : il porte sur la ligne 3 bis (cote_document 75,27). La fourchette de 19 à 25 m ne concerne pas
    Gambetta (le prolongement part de Gambetta) et ne doit pas lui être appliquée.

## 4. Sources, doutes et choix

- **Source non déclarée.** `navigateur_ratp_travaux_austerlitz_l5` n'est ni dans
  `data/interim/new_sources/navigateur_pages.yaml` ni dans `SOURCES.yaml`. Ce fichier appartient à l'agent
  principal, je ne l'ai pas modifié. À ajouter : url https://www.ratp.fr/travaux-gare-austerlitz-ligne-5, texte de page
  web (extrait), licence non précisée, republiable non, date 2026-12-13, sha256
  9838886b520d7ea1d864cd854059e9061719400526c8567756e30e80264fd9ff, etat_acces ok.
- **Rattachement aux entités.** `ENTITIES.yaml` ne couvre que Châtelet-Les Halles. Dans les faits, `entities` est donc vide
  et `proposed_entities` est rempli ; les identifiants existants sont repris (`vdf_acces_ouest`, `vdf_quai2_rer_a`,
  `l14n_station_mairie_de_saint_ouen`, `m13_station_mairie_de_saint_ouen`).
- **Identifiants de station.** Val de Fontenay utilise `val_de_fontenay_rer_a`, comme le lot précédent. Kremlin-Bicêtre
  Hôpital utilise `hopital_bicetre`. Saint-Lazare SNCF utilise `gare_saint_lazare`.
- **États.** États historiques (navette 1921-1939, interstation de 235 m) : `existing` avec une note de période, faute
  d'une valeur « historique » dans le schéma. Les 6,25 m de Val de Fontenay ont un sigma de 0,1 m et non de 0,005 m : le
  repère haut n'est pas défini.
- **Citations.** Les tabulations de la fiche Structurae sont conservées dans les citations, pour qu'elles restent exactes.
