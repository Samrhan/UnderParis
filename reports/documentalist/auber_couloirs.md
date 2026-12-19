# Documentaliste, lot « auber_couloirs » : intérieur de la gare d'Auber et ses correspondances

Date : 2026-12-13. Sorties :
- `data/interim/documentalist/auber_couloirs_faits.jsonl` : 41 faits (citation de 12 mots au plus, page, URL, objet) ;
- `data/interim/new_sources/documentaliste_auber_couloirs.yaml` : 35 sources (13 lues, 13 inaccessibles,
  8 références imprimées sans copie en ligne, 1 bloquée).

## Ce qui a été fait

- Recherche web (moteur de recherche, API de HAL, de data.gouv.fr, de transport.data.gouv.fr et d'archive.org) sur Auber,
  le couloir vers Opéra, Havre-Caumartin, Haussmann-Saint-Lazare, les données d'accessibilité et les publications
  techniques.
- Téléchargements par `pipeline/adapters/download.py` (robots.txt contrôlé avant chaque hôte, SHA-256 et
  métadonnées à côté de chaque fichier), dans `data/raw/docs/<id>/`. Les documents téléchargés puis jugés hors sujet
  (deux avis TED, trois PDF sans contenu sur Auber, un doublon de la fiche Structurae déjà au registre sous
  `web_structurae_auber`) ont été retirés de `data/raw/` et ne sont pas déclarés.
- Citations contrôlées automatiquement : retrouvées mot pour mot dans le texte du fichier téléchargé. Exceptions
  marquées `citation_verifiee: false` : 8 légendes ou cotes lues sur des images de PDF (pas de couche texte) et
  3 libellés d'ascenseurs RATP lus dans les extraits du moteur de recherche (voir plus bas).
- Aucune entité de ce lot n'existe dans `ENTITIES.yaml` (il ne contient que Châtelet-Les Halles) : `entities` est vide,
  les identifiants proposés sont dans `proposed_entities` (liste en fin de rapport). Champ `station_id` renseigné.

## Documents trouvés

Classés selon ce qu'ils apportent : plans et coupes d'abord, puis le texte.

| Document | Éditeur, date | Licence | Accès | Contenu | Apport |
|---|---|---|---|---|---|
| `hal_03864184_gare_auber` : T. Gallichio, « La Gare d'Auber à Paris », revue Transversale n° 4, p. 102-107. https://hal.science/hal-03864184/document | ENSA Paris-Val de Seine / ENSAP Bordeaux, déc. 2019 (dépôt HAL 2023) | autorisation de dépôt HAL, pas de licence libre ; figures tirées des archives RATP (6D53) | ok | **Plan** des flux de la salle d'échanges (RATP, 1966) ; **profil en travers coté** (RATP, 1963) ; photo de 1972 ; texte | **Seul plan trouvé.** La salle d'échanges est un rectangle allongé dans l'axe de la gare. Un couloir part de chaque bout : à l'ouest « Côté stations Havre-Caumartin, lignes n° 3 et 9 », à l'est « Côté stations Opéra, lignes n° 3, 7 et 8 », chacun derrière une « Contrôle de correspondance ». Deux sorties latérales au milieu (« Contrôle sortie »), côté boulevard des Capucines et rue Scribe. Sol de la salle coté (8,00). Le profil donne l'extrados de la voûte (17,12), le quai (2,80 ?) et le rail (1,7x), repère non dit. Images à 900 px : seules ces cotes sont lisibles. |
| `hal_craup_3334` : Labrunye, Lescure, « La station Nation du RER A ». https://halshs.archives-ouvertes.fr/halshs-02557524v1/file/craup-3334.pdf | Cahiers de la recherche architecturale urbaine et paysagère, 2020 | CC BY-NC-ND 3.0 ; fig. 2 : archives Dufau (IFA) | ok | Article sur Nation ; une **coupe perspective schématique** d'Auber (fig. 2, p. 6 du PDF), sans cote ; trois phrases sur Auber | Topologie de la coupe : une voûte unique au-dessus des voies centrales et des deux quais latéraux, un plancher qui la traverse au-dessus des quais, des galeries latérales sur deux niveaux. Flux d'entrée et de sortie séparés, salles d'échanges dédiées à chaque flux. **Rien sur les couloirs.** Le PDF a bien été ouvert : il parle d'Auber, mais n'en contient ni plan ni coupe cotée. |
| `airparif_auber_2009` : « Campagne de mesure à la gare de RER Auber ». https://www.airparif.fr/sites/default/files/document_publication/Rauber_1009.pdf | Airparif et RATP, sept. 2010 | non précisée | ok | **Schéma des niveaux** (fig. 5, p. 11 du PDF) : rue, mezzanine, salle d'échange, quai RER A ; texte | La mezzanine est au-dessus de la salle d'échange, dans la même halle. On monte de la salle d'échange à la rue par deux étages d'escaliers mécaniques. Des ascenseurs se trouvent au bout de la mezzanine et de la salle, mais le schéma n'est pas orienté. |
| `malignea_fermeture_couloir_auber_opera_2019`. https://malignea.fr/fermeture-du-couloir-de-correspondance-entre-auber-et-opera-a-partir-du-15-avril/ | Blog officiel du RER A (RATP), 29/03/2019, avec les réponses de la RATP en commentaires | non précisée | ok | Texte ; un schéma de lignes sans géométrie | Le couloir relie le RER A aux lignes 7 et 8. L'ascenseur de la rue Scribe (entrée de la ligne 3 d'Opéra) « mène justement au couloir de correspondance ». L'accès accessible d'Auber est le « puits Mathurins » (rue Auber et rue des Mathurins), à « une cinquantaine de mètres » de l'ascenseur Scribe. Pour aller du RER A à la ligne 3, la RATP fait passer par Havre-Caumartin. |
| `malignea_reouverture_couloir_auber_opera_2021`. https://malignea.fr/reouverture-du-couloir-auber-opera-cest-pour-bientot/ | Blog officiel du RER A, 31/03/2021 | non précisée | ok | Texte | La RATP a remplacé « 7 escaliers mécaniques parmi les plus grands du réseau » et « 4 trottoirs roulants d'une longueur de 75 mètres ». Fin de tous les travaux en février 2022. En commentaire (déc. 2021) : un voyageur dit qu'il faut « traverser la zone métro » de Havre-Caumartin pour aller au RER E, et la RATP ne le contredit pas. |
| `malignea_auber_diapason`. https://malignea.fr/auber-se-met-diapason/ | Blog officiel du RER A, 05/12/2017 | non précisée | ok | Texte | 20 000 m² d'espaces voyageurs, « plus de 30 mètres sous terre ». Code couleur des émaux : bleus pour l'accès aux quais, blancs pour la salle des échanges, rouges pour les couloirs de correspondance. La rénovation du couloir vers Havre-Caumartin s'est achevée en juillet 2017. La salle d'échanges est voûtée. |
| `malignea_ouverture_du_couloir_auber_opera_pourquo` | Blog officiel du RER A, 09/04/2021 | non précisée | ok | Texte | Réouverture effective le jeudi 8 avril 2021. |
| `wikipedia_fr` (Havre - Caumartin) et `wikipedia_fr:Gare d'Haussmann - Saint-Lazare`, déjà au registre | Wikipédia | CC BY-SA 4.0 | ok (cache du projet) | Texte | Les quais de la ligne 3 de Havre-Caumartin sont « à l'aplomb du tunnel de la ligne A ». La salle d'échanges de Havre-Caumartin (1971) est sur deux niveaux au-dessus des quais de la ligne 9. Le RER E ne rejoint la ligne 3 qu'en passant par les quais de la ligne 9. Le pôle Haussmann a un couloir vers Havre-Caumartin (ligne 9) et Auber. |
| `timeout_havre_caumartin_2029` | Time Out Paris, nov. 2026 | presse, droits réservés | ok | Texte | Havre-Caumartin ferme de fin mars 2027 à 2029, et ses correspondances souterraines avec les RER A et E aussi. Cela confirme que ces deux liaisons traversent la station. |
| `pariszigzag_couloir_auber_opera`, `lebonbon_street_art_auber_opera` | presse, avril 2021 | droits réservés | ok | Texte | Recoupent les dates (fermeture le 15/04/2019, réouverture le 08/04/2021) et les lignes 7 et 8. Rien sur la géométrie. |
| `commons_cat_gare_auber` : catégories Commons « Gare d'Auber » et « Signs in Gare d'Auber » | Wikimedia Commons | CC BY-SA en général, à vérifier photo par photo | liste ok, images bloquées | Environ 80 photos, dont une vingtaine de couloirs (vers Opéra, vers Havre-Caumartin, une série de 19 vues du 10/03/2026) et des panneaux directionnels | Seule source **libre** d'observations dans les couloirs (signalétique, pentes, trottoirs). Aucun plan. Vignettes refusées (HTTP 429, trois fois) : non lues. |
| `malignea_gare_auber_entre_modernite_et_patrimoine`, `tf_eole_hsl_western_chamber` | blog RER A 2025 ; Taylor & Francis (accès ouvert) | non précisée | ok | Texte | Rien de nouveau. Le second traite de la chambre ouest d'Haussmann (raccordement du tunnelier), pas des couloirs. |

Déjà au registre et non relus : Wikipédia EN « Auber station » (hall de 225 x 24 m, cavité de 250 x 40 x 20 m,
culées de 10 m de haut qui abritent les escaliers mécaniques, 30 m sous la rue : lot `v4_rer_a`). L'altitude « 2 m »
d'Haussmann-Saint-Lazare est dans le lot `chasseur_rer`.

## Ce qui n'existe pas ou n'est pas accessible

- **Aucune source ouverte ne donne le tracé réel des couloirs.** Aucun plan de gare RATP ou IDFM n'a été trouvé en
  téléchargement libre. Le seul plan vu (salle d'échanges, 1966) est un document d'archives RATP reproduit dans un
  article sans licence libre, et il s'arrête à l'entrée des couloirs.
- **Aucune longueur de couloir n'est publiée** par la RATP, IDFM, Wikipédia ou la presse. Seuls indices : les
  4 trottoirs roulants de 75 m, et un commentaire d'usager (« 100m de couloir », confiance 0,2). Un site tiers
  (metro-map.net) annonce 320 m entre Haussmann et Auber, selon un extrait de recherche : estimation non sourcée et non
  téléchargée.
- ratp.fr répond 403 aux automates, bien que robots.txt l'autorise. Sont donc restés illisibles : les pages sur la
  rénovation d'Auber, le communiqué de réouverture et les fiches « état des ascenseurs ». Ces fiches donnent pourtant
  la situation de chaque appareil. J'en ai seulement lu les libellés dans les extraits du moteur de recherche (faits 039
  à 041, confiance 0,35 à 0,45). Des copies web.archive.org existent pour deux des pages, mais je ne les ai pas lues :
  D-010 n'admet les copies archivées que pour les sites disparus. C'est à l'utilisateur de décider.
- iledefrance.fr (fiches de la Région sur la rénovation) répond 403. transilien.com, bonjour-ratp.fr, gallica.bnf.fr,
  pantin.fr et iledefrance-mobilites.fr ont un robots.txt qui répond 403 : hôtes considérés fermés.
- **Données ouvertes d'accessibilité.** Sur data.gouv.fr, « Accessibilité en gare » (IDFM, Licence Mobilités) et
  « Équipements d'accessibilité en gare » (Région, ODbL) ne sont pas des miroirs. Leurs ressources pointent vers les API
  Opendatasoft d'IDFM et de la Région, interdites par robots.txt (D-005). D'après leurs descriptions, le premier donne
  un niveau d'accessibilité par gare ou zone d'arrêt, sans cheminement ni niveau. Le second couvre les gares SNCF, pas
  la RATP.
- **GTFS et NeTEx d'IDFM** (où pourraient se trouver des `pathways`). Le lien data.gouv.fr redirige vers
  eu.ftp.opendatasoft.com, dont robots.txt interdit tout. Restent : la copie Google, dont l'URL contient une clé d'API
  (refusée par principe) ; la copie ITO World (403) ; le NeTEx par proxy.transport.data.gouv.fr (robots.txt en 500).
  Je n'ai donc pas pu vérifier si des cheminements sont décrits pour Auber.
- Hôtes injoignables : le débat public RER E de 2010 (« Fonctionnalités des gares ») et l'avis CGEDD 004956. Aucune
  copie archivée.
- Publications d'époque : les articles techniques sur les « accès et intercommunications de la station Auber »
  (Travaux n° 429 de déc. 1970, n° 441, n° 453, n° 459-460) et le bulletin AFPC 1969-1970 ne sont en ligne ni sur
  archive.org, ni sur HAL, ni sur Persée. Gallica est fermé aux robots. Rien trouvé sur Eole 1991-1999 pour les couloirs
  d'Haussmann.
- Pas d'enquête publique ni d'étude d'impact pour les rénovations d'Auber ou de Havre-Caumartin : ce sont des travaux
  en volume existant, sans procédure d'environnement repérée.

## Ce qu'on sait maintenant, liaison par liaison

**Auber ↔ Opéra (lignes 7 et 8, et ligne 3).**
- Extrémités : le couloir part de l'**extrémité est de la salle d'échanges** d'Auber, au-dessus des quais, derrière un
  contrôle de correspondance (plan RATP de 1966, état de projet). Il aboutit aux lignes 7 et 8 (RATP 2019, presse 2021).
  Le plan de 1966 dit « lignes 3, 7 et 8 ». Un ascenseur venant de la rue Scribe débouche dans ce couloir (RATP, 2019).
- Niveau : le couloir part du niveau de la salle d'échanges (cote 8,00 sur le plan, environ 5 m au-dessus du quai coté
  2,80 ; repère non dit) et remonte vers des quais de métro moins profonds. Le rail de la ligne 8 est à 16 m de
  profondeur et celui de la ligne 7 à 11 m (lot `vague3`). La légende de 1972 parle d'un « tube de correspondance Opéra,
  partie haute », et la RATP a remplacé 7 très grands escaliers mécaniques en 2019-2021.
- Longueur : **non publiée**. On sait qu'il y a 4 trottoirs roulants de 75 m, probablement dans ce couloir. Si deux se
  suivent dans chaque sens, la partie équipée fait environ 150 m, au-delà des 135 m de la liaison supposée en ligne
  droite. Ce n'est pas une mesure : seule une source décrivant la disposition des trottoirs permettrait de trancher.

**Auber ↔ Havre-Caumartin (lignes 3 et 9).**
- Extrémités : le couloir part de l'**extrémité ouest de la salle d'échanges** (plan de 1966 : « lignes n° 3 et 9 »).
  Côté Havre-Caumartin, il arrive dans la salle d'échanges construite en 1971 sur deux niveaux au-dessus des quais de la
  ligne 9 (Wikipédia). Les quais de la ligne 3 de Havre-Caumartin sont à l'aplomb du tunnel du RER A : le bout ouest
  d'Auber est donc presque sous la ligne 3. Les deux ascenseurs des quais d'Auber, en tête et en queue de quai, seraient
  signalés vers Havre-Caumartin (extrait RATP non vérifié).
- Longueur et profil : **non publiés**. Couloir rénové en juillet 2017. Il sera fermé de 2027 à 2029.

**Auber ↔ Haussmann-Saint-Lazare (RER E).**
- **Il n'y a pas de couloir direct.** Le cheminement passe par la zone métro de Havre-Caumartin, au niveau de la ligne 9.
  Trois sources concordent : Wikipédia FR Haussmann (le pôle Haussmann a un couloir vers « Havre - Caumartin de la
  ligne 9 et à la gare d'Auber ») ; Wikipédia FR Havre-Caumartin (RER E - ligne 3 seulement par les quais de la
  ligne 9) ; l'échange de 2021 sur le blog RER A.
- Pour la carte : la liaison supposée « Havre-Caumartin M9 → Haussmann » (102 m) est juste en topologie ; Auber →
  Haussmann est la somme de deux liaisons. Longueur non publiée.

## Ce qui resterait à demander (sans rédiger de demande)

- Les plans de gare actuels d'Auber et de Havre-Caumartin (RATP, cellule architecture, dossiers de la rénovation
  2017-2022), et le profil en travers et le plan de 1963-1966 en pleine résolution (archives RATP, cote 6D53).
- La disposition et l'emplacement des 4 trottoirs roulants et des 7 escaliers mécaniques du couloir vers Opéra.
- Les données IDFM d'accessibilité et de cheminement (exports Opendatasoft ou NeTEx et `pathways`) : cela suppose que
  l'utilisateur lève la règle D-005, ou les télécharge lui-même.
- L'article de Travaux n° 429 (1970) sur les intercommunications d'Auber, à consulter en bibliothèque.
- La lecture des copies web.archive.org des pages RATP (décision de l'utilisateur sur l'extension de D-010).

## Doutes et choix

- **Pages RATP.** Le 403 vient d'un pare-feu applicatif, pas de robots.txt. Je l'ai traité comme un refus, sans changer
  d'outil ni passer par l'archive. Les trois faits tirés des extraits du moteur de recherche sont faibles et étiquetés
  comme tels.
- **Plan et profil de 1963-1966.** Ce sont des états de projet (`etat: projete`), lus sur des images de faible
  définition. Repère altimétrique non indiqué : je n'ai fait aucune conversion en NGF. Le dernier chiffre de la cote du
  rail est illisible (sigma 0,3 m). Les écarts entre niveaux (salle à environ 5 m au-dessus du quai) sont des
  déductions, pas des faits.
- **Trottoirs roulants.** Leur rattachement au couloir Auber-Opéra est probable (paragraphe sur ce couloir) mais non
  certain (la phrase voisine parle de l'étanchéité de toute la gare). C'est écrit dans la note du fait.
- **Ligne 3 à Opéra.** Elle figure sur le plan de 1966 mais pas dans les textes de 2019-2021, qui parlent des
  lignes 7 et 8 : j'ai gardé les deux faits, sans arbitrer.
- **Licences.** Aucun document de ce lot n'est republiable tel quel. Le seul sous licence libre (CC BY-NC-ND) interdit
  la modification. Les valeurs relevées restent des faits cités (D-016). Aucun tracé n'a été décalqué, aucune image
  reproduite.

## Entités proposées

`auber_gare_rer_a`, `auber_salle_echanges`, `auber_mezzanine`, `auber_quais_rer_a`, `auber_puits_mathurins`,
`auber_acces_1_rue_auber`, `auber_couloir_opera`, `auber_couloir_havre_caumartin`, `auber_couloir_haussmann`
(cheminement Havre-Caumartin M9 → Haussmann), `opera_ascenseur_scribe`, `opera_quais_m7`, `opera_quais_m8`,
`havre_caumartin_quais_m3`, `havre_caumartin_quais_m9`, `havre_caumartin_salle_echanges`, `haussmann_pole_haussmann`.
