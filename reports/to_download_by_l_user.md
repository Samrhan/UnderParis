# Documents publics à télécharger par l'utilisateur

Ces documents sont publics, mais leur site refuse les robots du projet (robots.txt ou réponse 403). L'agent ne
contourne pas ce refus (D-020) : il suffit de les ouvrir dans un navigateur et de les déposer dans
`data/raw/apport_utilisateur/` (hors dépôt). Liste produite par
`uv run python -m pipeline.inference.document_campaign a_telecharger`.

Chaque adresse est celle du document lui-même quand elle est connue. Les liens directs ont été tentés avec
curl et les pages avec le navigateur intégré (D-025) : ce qui a été obtenu ainsi, ou déjà reçu de
l'utilisateur, n'est plus dans la liste. Les adresses qui ne répondent plus à personne sont à la fin.

Les jeux de données d'Île-de-France Mobilités sont sous licence ouverte : ils pourraient entrer tels quels dans
la carte. Les autres documents restent sous droits : on n'en tire que des faits cités.

## À télécharger en premier

Choix de l'agent principal parmi la liste complète qui suit (fichier `data/interim/document_campaign/priorities.json`).

### 1. Avant-projets du Grand Paris Express et de la ligne 14 (2)

Fiches par gare avec niveaux en altitude et coupes : points d'appui pour Saint-Denis Pleyel, Villejuif, Aéroport d'Orly, Pont de Sèvres et les gares en correspondance.

- Ligne 15 Sud, avant-projet du maître d'ouvrage : livrets 2 à 5 (fiches par gare, chapitres 4.1.2 à 4.1.17 ; avant-projets des correspondances RATP et SNCF, chapitre 4.5 ; anciennes carrières, 6.2.3) : <https://www.iledefrance-mobilites.fr/ (avant-projet du maître d'ouvrage de la ligne 15 Sud, livrets 2 à 5)>
- Ligne 14 Sud (Olympiades - Aéroport d'Orly), avant-projet : livret de description des gares : <https://www.iledefrance-mobilites.fr/ (avant-projet de la ligne 14 Sud, 2017)>

### 2. Portfolio des gares du Grand Paris Express (1)

Une fiche par gare (profondeur des quais, niveaux) ; la version obtenue cette nuit était partielle.

- Société des grands projets : fiches des gares de la ligne 15 en correspondance (Villejuif - Louis Aragon, Créteil - L'Échat, Pont de Sèvres, Fort d'Aubervilliers) : <https://www.societedugrandparis.fr/>

### 3. Ligne 11 : schéma de principe de 2013 (1)

Adaptation des stations existantes (sorties, escaliers) et stations du prolongement.

- STIF, délibération 2013-025, schéma de principe du prolongement à l'est de la ligne 11 (2e partie, février 2013) : <https://www.iledefrance-mobilites.fr/wp-content/uploads/2017/04/Deliberation_no2013-025-Schema_de_principe_pour_le_prolongement_a_l_est_de_la_Ligne_11-2eme_partie.pdf>

### 4. Le Génie civil sur Gallica (1897-1934) (3)

Profils en long et coupes de stations des lignes 7, 9 et de la ligne d'Orsay : même type de planches que celles qui ont donné les points d'appui de la ligne 4 cette nuit.

- Le Génie civil 1897-1902 : gare du quai d'Orsay et prolongement de la ligne d'Orléans (Dumas, Boudon) : <https://gallica.bnf.fr/ (Le Génie civil, t. XXXII n° 6 p. 89-95 et n° 24 p. 390 ; t. XXXV n° 26 p. 417-423 ; t. XL n° 13 p. 201-217)>
- L. Biette, « Le chemin de fer métropolitain de Paris. Ligne de la Porte de Saint-Cloud au Trocadéro et prolongement jusqu'à Opéra » (1re partie), Le Génie civil, t. LXXVIII, n° 12, 1921, p. 245-251 : <https://gallica.bnf.fr/ark:/12148/bpt6k64900724/f1.vertical>
- L. Biette, même article (2e partie), Le Génie civil, t. LXXVIII, n° 13, 1921, p. 267-271, avec planche II : <https://gallica.bnf.fr/ark:/12148/bpt6k6490073j/f3.vertical>

# Liste complète, par site

## data.iledefrance-mobilites.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Île-de-France Mobilités, jeu de données « État des ascenseurs » | <https://data.iledefrance-mobilites.fr/explore/dataset/etat-des-ascenseurs/> | robots.txt interdit /api/ et les téléchargements. Ajouté à a_telecharger.jsonl. |  |

## www.iledefrance-mobilites.fr (6)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Site iledefrance-mobilites.fr (pages projets) | <https://www.iledefrance-mobilites.fr/> | robots.txt renvoie 403 : hôte tenu pour fermé. |  |
| Ligne 15 Sud, avant-projet du maître d'ouvrage : livrets 2 à 5 (fiches par gare, chapitres 4.1.2 à 4.1.17 ; avant-projets des correspondances RATP et SNCF, chapitre 4.5 ; anciennes carrières, 6.2.3) | <https://www.iledefrance-mobilites.fr/ (avant-projet du maître d'ouvrage de la ligne 15 Sud, livrets 2 à 5)> | Adresse exacte non trouvée pour les livrets 3 et 5 (recherche du 2026-12-13) ; les livrets 1 et 2 sont déjà reçus, le livret 4 a son adresse exacte dans cette liste | Niveaux et profondeurs gare par gare, position relative des lignes existantes en correspondance, couloirs |
| Ligne 14 Sud (Olympiades - Aéroport d'Orly), avant-projet : livret de description des gares | <https://www.iledefrance-mobilites.fr/ (avant-projet de la ligne 14 Sud, 2017)> | Site fermé aux robots ; adresse exacte inconnue | Niveaux en altitude NGF des gares de la ligne 14 sud, dont Aéroport d'Orly, Thiais - Orly, Chevilly-Larue, L'Haÿ-les-Roses, Hôpital Bicêtre, Maison Blanche |
| STIF, délibération 2013-025, schéma de principe du prolongement à l'est de la ligne 11 (2e partie, février 2013) | <https://www.iledefrance-mobilites.fr/wp-content/uploads/2017/04/Deliberation_no2013-025-Schema_de_principe_pour_le_prolongement_a_l_est_de_la_Ligne_11-2eme_partie.pdf> | www.iledefrance-mobilites.fr répond 403 à robots.txt (hôte considéré fermé, site vivant) | Schéma de principe : stations du prolongement et adaptation des stations existantes (p. 52 : nouvel accès Porte des Lilas, rue des Glaïeuls, cité par Wikipédia) ; vraisemblablement plans et coupes plus détaillés que la pièce E de la DUP. |
| Ligne 15 Sud, avant-projet du maître d'ouvrage : livrets 3, 4 et 5 (le livret 2, reçu et lu, ne couvre que les gares de l'est, de Noisy - Champs à Vitry Centre) | <https://www.iledefrance-mobilites.fr/ (avant-projet du maître d'ouvrage de la ligne 15 Sud, livrets 3 à 5)> | Adresse exacte non trouvée pour les livrets 3 et 5 (recherche du 2026-12-13) ; les livrets 1 et 2 sont déjà reçus, le livret 4 a son adresse exacte dans cette liste | Gares de l'ouest : Villejuif - Gustave Roussy (ligne 14, mal calée dans le modèle), Villejuif - Louis Aragon (ligne 7), Arcueil - Cachan (RER B), Bagneux (ligne 4), Châtillon - Montrouge (ligne 13), Issy (RER C), Pont de Sèvres (ligne 9) ; chapitre 4.5 sur les correspondances |
| Prolongement de la ligne 14 de Saint-Lazare à Mairie de Saint-Ouen : dossier technique avec les fiches des stations (schéma de principe, enquête publique ou avant-projet du STIF et de la RATP) | <https://www.iledefrance-mobilites.fr/ (prolongement de la ligne 14 de Saint-Lazare à Mairie de Saint-Ouen : schéma de principe, dossier d'enquête publique ou avant-projet, 2011-2013)> | Adresse exacte non trouvée (recherche du 2026-12-13) ; la page du projet https://www.iledefrance-mobilites.fr/le-reseau/projets/metro14-saintouen ne lie plus que le dossier de presse de 2020 | Pont Cardinet, Porte de Clichy, Saint-Ouen, Mairie de Saint-Ouen : niveaux, profondeurs, correspondances avec la ligne 13 et le RER C ; profil en long entre Saint-Lazare et Mairie de Saint-Ouen |

## www.societedugrandparis.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Société des grands projets : fiches des gares de la ligne 15 en correspondance (Villejuif - Louis Aragon, Créteil - L'Échat, Pont de Sèvres, Fort d'Aubervilliers) | <https://www.societedugrandparis.fr/> | Déjà noté inaccessible par le documentaliste : non retenté ; les valeurs de la ligne 15 viennent de Wikipédia. |  |

## www.ratp.fr (6)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Site ratp.fr (pages de stations, communiqués) | <https://www.ratp.fr/> | HTTP 403 pour le client du projet. Non contourné. |  |
| RATP, « En direct de la rénovation de la gare d'Auber » | <https://www.ratp.fr/decouvrir/coulisses/modernisation-du-reseau/en-direct-de-la-renovation-de-la-gare-dauber> | robots.txt autorise, mais le serveur répond 403 aux automates (2 essais le 2026-12-13). Non contourné. Une copie web.archive.org existe (2024-10-15) : non lue,  |  |
| RATP, « Réouverture de la correspondance entre Auber et Opéra le 8 avril 2021 » (FR/EN) | <https://www.ratp.fr/en/discover/coulisses/network-modernisation/reopening-connection-corridor-between-auber-and-opera-8> | 403 aux automates (2 essais). Copie web.archive.org du 2021-07-29 non lue (même raison). Contenu connu par le blog RER A qui reprend le texte. |  |
| ratp.fr : fiche de la gare de Châtelet - Les Halles | <https://www.ratp.fr/gares/chatelet-les-halles> | HTTP 403 (voir ratp_etat_ascenseurs_clh). | Fiche de gare, plans de quartier et de station. |
| RATP, page patrimoine « histoire de la station Place d'Italie » (adresse supposée sur le modèle des pages Place Monge et Maison Blanche ; existence non vérifiée) | <https://www.ratp.fr/decouvrir/patrimoine/histoire-station-place-d-italie> | réponse 403 du serveur au client du projet (chemin permis par robots.txt) ; pas de seconde tentative | historique des accès et couloirs (1906, 1930, 1966, 1975), éventuellement nombre d'escaliers |
| RATP, « Votre station Champs-Elysées-Clemenceau se modernise » (2017) | <https://www.ratp.fr/ (notice « Votre station Champs-Elysées-Clemenceau se modernise », mai 2017, citée par Wikipédia ; adresse exacte non relevée)> | hôte ratp.fr noté fermé ; non tenté |  |

##  (6)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| AFTES 1977, gare souterraine de Paris-Lyon | <AFTES, journées d'études, Paris, 9-11 mai 1977 : « La construction de la gare souterraine de Paris-Lyon »> | aucune copie en ligne (déjà au registre : aftes_1977_gare_de_lyon, introuvable) | coupes cotées et équipements de la gare SNCF souterraine |
| Le chemin de fer métropolitain municipal de Paris, suite (ligne 4) | <introuvable : aucun troisième tome d'Hervieu (ligne 4) trouvé sur archive.org (recherche par titre du 2026-12-14)> | non trouvé en ligne |  |
| « La station Pyramides de la ligne Météor », revue Travaux n° 709, mai 1995 | <introuvable en ligne : référence relevée sur la fiche https://structurae.net/fr/ouvrages/station-de-metro-pyramides (Travaux, n° 709, mai 1995, p. 27)> | article de revue professionnelle non numérisé en accès libre ; aucune copie trouvée |  |
| « Météor - Construction des stations Pyramides et Châtelet », actes des journées d'études AFTES, Chambéry, 1996 | <introuvable en ligne : référence relevée sur structurae.net (journées AFTES de Chambéry, 1996, p. 259-268)> | actes de congrès non trouvés en ligne |  |
| STIF / RATP, étude d'impact de l'adaptation des stations existantes de la ligne 14 (enquête publique du 17 octobre au 22 novembre 2013) | <introuvable en ligne : étude d'impact citée par l'avis Ae https://www.igedd.developpement-durable.gouv.fr/IMG/pdf/009056-01_avis-delibere_ae_cle1f5c16.pdf> | dossier d'enquête non retrouvé par recherche web |  |
| Description du couloir de correspondance des lignes 1 et 9 (1942) | <introuvable : aucun document public trouvé sur le couloir de correspondance mis en service le 6 octobre 1942 (Marbeuf - Rond-Point des Champs-Élysées)> | non trouvé en ligne (la RATP n'existe qu'en 1949 ; pas de bulletin de la CMP de 1942 en cache) |  |

## babel.hathitrust.org (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| HathiTrust (babel et catalog) | <https://babel.hathitrust.org/> | robots.txt en 403 : hôte considéré fermé (RFC 9309). |  |

## cabougedanslestransports.com (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Présentation Châtelet-Les Halles du 25/05/2009 (citée par Wikipédia comme document STIF) | <http://cabougedanslestransports.com/media/pdf/presentation-Chatelet-les-Halles-25-05-09.pdf> | robots.txt en HTTP 403 : hôte considéré fermé. | Présentation STIF du schéma de principe (mai 2009). |

## capgeo.sig.paris.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Atlas des anciennes carrières (IGC), 458 planches PDF au 1/1000 | <https://capgeo.sig.paris.fr/PdfEtImages/AtlasAnciennesCarrieres/<n>/<n>_<année>.pdf> | Aucun téléchargement. robots.txt de capgeo.sig.paris.fr répond HTTP 500 (3 essais le 2026-12-12) : hôte considéré fermé aux robots (RFC 9309). Diagnostic : erre |  |

## cgedd.documentation.developpement-durable.gouv.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| CGEDD, avis délibéré et rapport 004956-01 (Eole) | <https://cgedd.documentation.developpement-durable.gouv.fr/documents/Affaires-0004635/004956-01_avis-delibere_et_rapport.pdf> | Hôte injoignable (délai de connexion). Aucune copie archivée. |  |

## cnum.cnam.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| CNUM (Cnam) : Hervieu, Le chemin de fer métropolitain municipal de Paris (avec planches) | <https://cnum.cnam.fr/> | robots.txt : « Disallow: /PDF/ » et pages de visionneuse dans un fichier aux groupes mal formés ; lu de façon prudente comme une interdiction (choix consigné). |  |

## cpdp.debatpublic.fr (9)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Débat public Arc Express 2010 : notes techniques de stations arc nord-ouest (SETEC-Ingérop-Xelis), dont correspondances ligne 13 | <https://cpdp.debatpublic.fr/cpdp-arcexpress/docs/etudes/etudes-insertion-traces-setec-ingerop-xelis/4-arc-nord-ouest/> | robots.txt de cpdp.debatpublic.fr injoignable (délai dépassé) : hôte considéré fermé. Pas de copie Wayback. |  |
| CPDP (débats Eole 2010, CDG Express) | <https://cpdp.debatpublic.fr/> | Statut en cache : délai de connexion dépassé (lot rer) ; non retenté. |  |
| CPDP prolongement RER E (2010), « Fonctionnalités des gares » (étude complémentaire) | <https://cpdp.debatpublic.fr/cpdp-rer-e/DOCS/ETUDES_COMPLEMENTAIRES/FONCTIONNALITES_DES_GARES___ETU.PDF> | Hôte injoignable (délai de connexion, statut en cache depuis le 2026-12-12, nouvel essai le 2026-12-13). Aucune copie web.archive.org. |  |
| Débat public Eole 2010 : dossier du maître d'ouvrage, étude « fonctionnalités des gares », notes de stations Arc Express (niveaux de La Défense) | <https://cpdp.debatpublic.fr/cpdp-rer-e/DOCS/ETUDES_COMPLEMENTAIRES/FONCTIONNALITES_DES_GARES___ETU.PDF> | cpdp.debatpublic.fr ne répond pas (délai dépassé sur robots.txt, 2 essais) : hôte considéré fermé. | D'après les moteurs de recherche : schémas des gares Eole, et pour La Défense un tableau de niveaux (quais RER A vers 38,0, quais ligne 1 vers 45,0, salle d'échanges vers 51,5, référentiel non confirmé). Rien n'a été lu. |
| CPDP Grand Paris (2010), document NTSP_DOCUMENT_FILE_DOWNLOADA0C1 (étude citée par le moteur de recherche : niveaux de la salle des échanges, des quais de la ligne 1 et du RER A) | <https://cpdp.debatpublic.fr/cpdp-grandparis/site/DEBATPUBLIC_GRANDPARIS_ORG/_SCRIPT/NTSP_DOCUMENT_FILE_DOWNLOADA0C1.PDF> | Hôte cpdp.debatpublic.fr sans réponse (robots.txt en délai dépassé, deux essais à 20 s et 40 s) ; hôte considéré fermé, comme dans les lots précédents. Contenu  | coupes ou texte coté (niveaux de la salle, des quais M1 et RER A) |
| CPDP Grand Paris (2010), document NTSP_DOCUMENT_FILE_DOWNLOADA624 | <https://cpdp.debatpublic.fr/cpdp-grandparis/site/DEBATPUBLIC_GRANDPARIS_ORG/_SCRIPT/NTSP_DOCUMENT_FILE_DOWNLOADA624.PDF> | Même hôte injoignable. Proposé par le moteur pour « salle d'échanges La Défense ». | inconnu |
| CPDP Arc Express (2010), setec-ingérop-xélis, note technique station (arc nord-ouest, tracé éloigné) 003-24259-I-P-EP2-313-C | <https://cpdp.debatpublic.fr/cpdp-arcexpress/docs/etudes/etudes-insertion-traces-setec-ingerop-xelis/4-arc-nord-ouest/4-1_trace-eloigne/4-1-1_notes-technique-stations/003-24259-I-P-EP2-313-C.pdf> | Même hôte injoignable. D'après l'extrait du moteur, décrit le pôle « sur quatre niveaux souterrains » sous l'esplanade. | texte descriptif, peut-être coupe |
| CPDP RN13 (2006), dossier du maître d'ouvrage, chapitre 2 (et annexes.pdf) | <https://cpdp.debatpublic.fr/cpdp-rn13/docs/pdf/dossier-mo/chapitre2.pdf> | hôte injoignable (délai de connexion) | ligne 1 sous l'avenue Charles-de-Gaulle à Neuilly : profondeur, emprise des stations |
| CPDP Arc Express, Arc Nord-Ouest, tracé proche : note technique de station 417-D (Setec-Ingérop-Xelis) | <https://cpdp.debatpublic.fr/cpdp-arcexpress/docs/etudes/etudes-insertion-traces-setec-ingerop-xelis/4-arc-nord-ouest/4-2_trace-proche/4-2-1_notes-techniques-stations/003-24259-I-P-EP2-417-D.pdf> | robots.txt injoignable (délai dépassé) : hôte considéré fermé | Possible insertion d'une gare près des Agnettes ou de Gabriel Péri (ligne 13) : coupes de la station existante éventuelles |

## educnet-rec.enpc.fr (2)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| ENPC, journée pédagogique du 11/12/2017 (diaporama mentionnant Eole et l'arrière-gare d'Haussmann - Saint-Lazare) | <https://educnet-rec.enpc.fr/pluginfile.php/50400/mod_resource/content/1/ENPC%202017-12-11%20Journ%C3%A9e%20p%C3%A9dagogique.pdf> | robots.txt en délai dépassé (hôte considéré fermé) ; plateforme pédagogique, accès probablement réservé. Non ajouté à la liste. | inconnu |
| ENPC 11/12/2017 journée pédagogique | <https://educnet-rec.enpc.fr/pluginfile.php/50400/mod_resource/content/1/ENPC%202017-12-11%20Journ%C3%A9e%20p%C3%A9dagogique.pdf> | robots.txt inaccessible (erreur ConnectTimeout) : hôte considéré fermé | Non obtenu : contenu attendu d'après le titre seulement (diaporamas SEURA et RATP de 2005-2007 sur les accès, les liaisons verticales et la voirie souterraine ; coupes et plans de la cartothèque ; plans Commons). |

## gallica.bnf.fr (15)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Gallica (BnF) : Le Génie civil, profils en long du Métropolitain, Hervieu | <https://gallica.bnf.fr/> | robots.txt renvoie 403 : hôte tenu pour fermé. Les planches de profils en long (Hervieu pl. IV, XIV, XXXVII ; Le Génie civil t. 48 pl. V) y seraient lisibles. |  |
| Bechmann et Masson, « Double passage tubulaire sous la Seine [...] Nord-Sud », Annales des ponts et chaussées, 1913, p. 7-48 | <https://gallica.bnf.fr/> | gallica.bnf.fr : robots.txt en 403, hôte fermé. Source de référence pour les cotes de la traversée sous la Seine de la ligne 12 (citée par Wikipédia). |  |
| Gallica (BnF) | <https://gallica.bnf.fr/> | robots.txt en 403 (statut en cache) : non tenté. |  |
| Bechmann et Masson, Annales des ponts et chaussées 1913 (traversée du Nord-Sud sous la Seine) | <https://gallica.bnf.fr/> | robots.txt en 403 (diagnostic du lot m10_m14), non retenté. |  |
| Gallica / BnF (revues techniques 1968-1973) | <https://gallica.bnf.fr/> | robots.txt en 403 : hôte fermé (statut en cache depuis le 2026-12-12). |  |
| Le Génie civil, t. CV, 18 août 1934, L. Stahl, état du réseau et prolongements (dont ligne 1 à Château de Vincennes) | <https://gallica.bnf.fr/ark:/12148/bpt6k614214f> | Gallica : robots.txt en 403. Piste Antigravity. Ajouté à a_telecharger.jsonl. | texte descriptif |
| Gallica (BnF) : presse et revues techniques 1964-1972 sur la gare Étoile du RER | <https://gallica.bnf.fr/> | robots.txt de gallica.bnf.fr répond 403 (statut en cache) : hôte considéré fermé. |  |
| Le Génie civil 1897-1902 : gare du quai d'Orsay et prolongement de la ligne d'Orléans (Dumas, Boudon) | <https://gallica.bnf.fr/ (Le Génie civil, t. XXXII n° 6 p. 89-95 et n° 24 p. 390 ; t. XXXV n° 26 p. 417-423 ; t. XL n° 13 p. 201-217)> | Gallica derrière une page de contrôle Cloudflare ; volumes absents d'archive.org | Profil en long des quais de Seine (Austerlitz - Saint-Michel - Orsay), cotes du rail, coupes de la gare d'Orsay (article de 1902, 17 p.) |
| L. Biette, « Le chemin de fer métropolitain de Paris. Ligne de la Porte de Saint-Cloud au Trocadéro et prolongement jusqu'à Opéra » (1re partie), Le Génie civil, t. LXXVIII, n° 12, 1921, p. 245-251 | <https://gallica.bnf.fr/ark:/12148/bpt6k64900724/f1.vertical> | gallica.bnf.fr répond 403 aux robots ; adresse fournie par Antigravity, non vérifiée ; volume 1921 absent d'archive.org | description des stations du tronçon ouest de la ligne 9 (types voûtés et à tablier métallique, Alma), profils possibles |
| L. Biette, même article (2e partie), Le Génie civil, t. LXXVIII, n° 13, 1921, p. 267-271, avec planche II | <https://gallica.bnf.fr/ark:/12148/bpt6k6490073j/f3.vertical> | gallica.bnf.fr répond 403 aux robots ; adresse fournie par Antigravity, non vérifiée | coupes et plans des stations et ouvrages du tronçon Porte de Saint-Cloud - Trocadéro - Opéra (planche hors-texte annoncée) |
| Le Génie civil, articles sur la construction des lignes 8 et 9 sous les Grands Boulevards (ouvrage à deux niveaux) | <https://gallica.bnf.fr/ (collection du Génie civil ; identifiant ark et numéros de 1930-1933 non relevés)> | hôte gallica.bnf.fr noté fermé au client du projet (403, test anti-robot) ; non retenté ; archive.org n'a pas ces volumes |  |
| Le Génie civil, prolongements de la ligne 7 au Palais-Royal et au-delà | <https://gallica.bnf.fr/ (Le Génie civil, articles sur le prolongement de la ligne 7 Opéra - Palais-Royal (1916) et Palais-Royal - Hôtel de Ville (numéro du 1er janvier 1921) ; identifiants ark non relevés)> | hôte gallica.bnf.fr noté fermé ; non retenté ; archive.org n'a pas les volumes 1914-1925 (recherche du 2026-12-14 : seuls v. 86 et antérieurs à 1908) |  |
| Le Génie civil, n° 12 du 19 mars 1921 : L. Biette, ligne 9 (1re partie, profil en long) | <https://gallica.bnf.fr/services/engine/search/sru?operation=searchRetrieve&version=1.2&query=gallica%20all%20%22G%C3%A9nie%20civil%22%20and%20gallica%20all%20%22Biette%22%20and%20dc.date%20all%20%221921%22> | le fichier déposé est la 2e partie (n° 13) ; la 1re partie, avec le profil en long de la ligne 9, n'est pas dans le dépôt ; Gallica non interrogé par l'agent ; adresse = recherche Gallica (numéro exact inconnu) | profil en long coté de la ligne 9 (Trocadéro - Opéra), croisements des lignes 3, 7, 12 |
| Annales des Ponts et Chaussées, 1934 : G. Bardout, station Pont de Sèvres (ligne 9) — autre fascicule que le V | <https://gallica.bnf.fr/services/engine/search/sru?operation=searchRetrieve&version=1.2&query=gallica%20all%20%22Annales%20des%20ponts%20et%20chauss%C3%A9es%22%20and%20gallica%20all%20%22Bardout%22%20and%20dc.date%20all%20%221934%22> | le fichier déposé (fascicule V, sept.-oct. 1934) ne contient pas l'article ; le bon fascicule est à trouver dans l'année 1934 ; adresse = recherche Gallica (numéro exact inconnu) | coupes cotées de la station Pont de Sèvres |
| Revue générale des chemins de fer, 1937 : mise en service de la ligne Porte de Vanves - Bienvenüe — autre numéro que celui du 1er avril | <https://gallica.bnf.fr/services/engine/search/sru?operation=searchRetrieve&version=1.2&query=gallica%20all%20%22Revue%20g%C3%A9n%C3%A9rale%20des%20chemins%20de%20fer%22%20and%20gallica%20all%20%22Porte%20de%20Vanves%22%20and%20dc.date%20all%20%221937%22> | le numéro déposé (1er avril 1937) ne contient pas l'article ; numéro à trouver dans l'année 1937 ; adresse = recherche Gallica (numéro exact inconnu) | profil et coupes de la ligne 13 ancienne (ligne 14 de 1937) |

## igedd.documentation.developpement-durable.gouv.fr (2)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| IGEDD, affaire 2004-0268 (bilan lié au RER D, résultat de recherche) | <https://igedd.documentation.developpement-durable.gouv.fr/documents/Affaires-0004245/2004-0268-01.pdf> | robots.txt sans réponse (délai dépassé) : hôte considéré fermé. |  |
| IGEDD, rapport n° 015101-01 (2024), bilan LOTI du prolongement du T2 à Porte de Versailles | <https://igedd.documentation.developpement-durable.gouv.fr/documents/Affaires-0013274/015101-01_rapport-publie.pdf> | hôte de documentation noté fermé (ConnectTimeout) | Accès et accessibilité de Balard réalisés avec le T2 (passerelle, ascenseurs, escalier mécanique différé) |

## inventaire.iledefrance.fr (2)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Inventaire du patrimoine Île-de-France : dossier PDF ivr1120157500222 (piste « place Denfert-Rochereau ») | <https://inventaire.iledefrance.fr/illustration/pdf/e5c30fc4-7859-4311-b6ea-5ffd6204270f/ivr1120157500222nuc4a.pdf> | Le serveur renvoie une page de défi anti-robot (« protégé par haphash ») au lieu du PDF. Fichier retiré de data/raw (pas un document). | inconnu |
| Inventaire général Île-de-France, dossier « Dalle du Mont d'Est » (1975-1977) | <https://inventaire.iledefrance.fr/illustration/pdf/5ec60265-bd9b-4120-ac01-c044dd6ec9a6/ivr1120159300081nuc4a.pdf> | page anti-robots exigeant JavaScript (fichier reçu = page de défi, supprimé) |  |

## ipfs.aleph.im (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Miroir IPFS 2017 de Wikipédia EN (Auber) | <https://ipfs.aleph.im/ipfs/QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco/wiki/Auber_(Paris_RER).html> | HTTP 418. Remplacé par l'instantané Wayback. |  |

## ipfs.ssi.eecc.de (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Miroir IPFS de Wikipédia EN (ipfs.ssi.eecc.de) | <https://ipfs.ssi.eecc.de/ipns/en.wikipedia-on-ipfs.org/wiki/Gare_d'Auber> | robots.txt illisible (SSL) : fermé. |  |

## kaweah.freedombox.rocks (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Kiwix wikipedia_en_all_maxi_2023-10 (kaweah.freedombox.rocks) | <https://kaweah.freedombox.rocks/kiwix/wikipedia_en_all_maxi_2023-10/Gare_d%27Auber> | HTTP 404. |  |

## patrimoine.enpc.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Bibliothèque patrimoniale de l'École des ponts | <https://patrimoine.enpc.fr/> | robots.txt injoignable (délai dépassé) : hôte considéré fermé. |  |

## scholar.archive.org (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Internet Archive Scholar | <https://scholar.archive.org/> | Recherche interdite par robots.txt. |  |

## upload.wikimedia.org (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Wikimedia Commons, vignettes des photos de couloirs et de panneaux d'Auber | <https://upload.wikimedia.org/wikipedia/commons/thumb/> | HTTP 429 (trop de requêtes) sur 5 essais en 3 tentatives, avec l'agent générique du projet (la politique de Wikimedia demande un contact dans l'agent, que le pr |  |

## web.archive.org (3)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Site du projet pôle RER (RATP), cartothèque : Coupe des accès (26/03/2013) | <https://web.archive.org/web/20170222050048im_/http://www.p%C3%B4lerer-ch%C3%A2teletleshalles.fr/sites/default/files/coupe-accecs-260313-01-01.jpg> | Connexion refusée par web.archive.org après une série de requêtes, trois essais ; à retenter plus tard. | Non obtenu : contenu attendu d'après le titre seulement (diaporamas SEURA et RATP de 2005-2007 sur les accès, les liaisons verticales et la voirie souterraine ; coupes et plans de la cartothèque ; plans Commons). |
| Site du projet pôle RER (RATP), cartothèque : Coupe schématique Marguerite de Navarre simplifiée (26/03/2013) | <https://web.archive.org/web/20170222050048im_/http://www.p%C3%B4lerer-ch%C3%A2teletleshalles.fr/sites/default/files/coupe_schematique_mdn_simplifieue-260313-01.jpg> | Connexion refusée par web.archive.org après une série de requêtes, trois essais ; à retenter plus tard. | Non obtenu : contenu attendu d'après le titre seulement (diaporamas SEURA et RATP de 2005-2007 sur les accès, les liaisons verticales et la voirie souterraine ; coupes et plans de la cartothèque ; plans Commons). |
| Revue Travaux n° 744 (1998), « Eole : les bétons architecturaux de la gare Magenta », PDF de l'article (copie web.archive.org) | <http://web.archive.org/web/20200412071955/http://www.revue-travaux.fr/telechargement/eole--les-betons-architecturaux-de-la-gare-magenta/eole--les-betons-architecturaux-de-la-gare-magenta-608/> | téléchargement refusé par le contrôle des permissions de l'agent (pas par le site) ; non retenté | description de la gare Magenta (volumes, halls, galeries d'escaliers mécaniques) |

## wiki2.org (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| wiki2.org (miroir Wikipédia) | <https://wiki2.org/en/Gare_d%27Auber> | robots.txt en 403 : fermé. |  |

## www.bulletin-officiel.developpement-durable.gouv.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Bulletin officiel MEDDE : décision au cas par cas, reconfiguration du quai 3 et de la voie 3 de Denfert-Rochereau (2013) | <https://www.bulletin-officiel.developpement-durable.gouv.fr/documents/Bulletinofficiel-0027064/met_20130015_0100_0013.pdf> | Non téléchargé : robots.txt inaccessible (délai dépassé). Inscrit dans data/interim/document_campaign/a_telecharger.jsonl. | à lire après dépôt par l'utilisateur |

## www.desaturerlaligne13.com (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| RATP / STIF, « Plaquette d'information » du prolongement de la ligne 14 (site desaturerlaligne13.com, vers 2011-2013) | <http://www.desaturerlaligne13.com/IMG/pdf/plaquette_d_information.pdf> | Redirection vers https puis HTTP 403 au client du projet. Une copie existe sur web.archive.org (2013-11-10) mais le domaine répond encore, donc pas de lecture a | texte descriptif (stations du prolongement) |

## www.e-rara.ch (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| e-rara | <https://www.e-rara.ch/> | Interdit par robots.txt. |  |

## www.info.gouv.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| info.gouv.fr (communiqués sur le prolongement de la ligne 4) | <https://www.info.gouv.fr/> | HTTP 403. Non contourné. |  |

## www.leparisien.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Le Parisien, 14 avril 2026, chantier de République | <https://www.leparisien.fr/ (article du 14 avril 2026 de S. Compagnon, « La station République rongée par les infiltrations d'eau : à Paris, un chantier monstre pendant 8 ans, ligne par ligne » ; adresse exacte non relevée)> | non tenté : presse à accès restreint ; adresse exacte non connue (citée par Wikipédia sans lien relevé) |  |

## www.persee.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Persée | <https://www.persee.fr/> | robots.txt « User-agent: * Disallow: / » : non tenté. |  |

## www.prefectures-regions.gouv.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Préfecture IDF : dossier de presse « Prolongement et modernisation de la ligne 11 » (12/12/2016) | <https://www.prefectures-regions.gouv.fr/content/download/31032/201202/file/DP_Ligne11_12122016.pdf> | Piste m2_1. La page renvoie « Accès refusé » avec formulaire d'identification (compte exigé) : non contourné. La réponse HTML est gardée dans data/raw/pref_idf_ |  |

## www.prolongerligne14-mairie-saint-ouen.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| RATP / STIF, « Dossier d'information sur le prolongement de la ligne 14 », juin 2014 (source de Wikipédia pour les sept niveaux, 120,5 x 20,65 m et les quais à 26 m de Porte de Clichy, p. 8) | <http://www.prolongerligne14-mairie-saint-ouen.fr/download/L14_MSO_Dossier-dinformation.pdf> | HTTP 403 au client du projet (le site répond 403 aussi à sa page d'accueil) ; site vivant, donc pas de lecture par web.archive.org (D-010) ; aucune copie archiv | texte descriptif coté (niveaux, dimensions, profondeur des quais de Porte de Clichy) |

## www.rerb-leblog.fr (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Le site du RER B : « Quai n° 3 de Denfert-Rochereau, pour quelles utilisations ? » (17/12/2014), cité par Wikipédia | <https://www.rerb-leblog.fr/> | Hôte injoignable (robots.txt : erreur de connexion). Adresse exacte de l'article non trouvée ; une lecture par web.archive.org (D-010) reste possible si l'adres | inconnu |

## www.sncf.com (1)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| SNCF, communiqué de presse « Le balcon vert de la rue d'Alsace », 26 janvier 2015 | <http://www.sncf.com/ressources/cp_balcon_vert_26-01-15.pdf> | non tenté (adresse ancienne, probablement morte ; www.groupe-sncf.com fermé aux robots) | escalier mécanique et ascenseur entre la gare et le jardin (hauteur ?) |

## www.val-de-marne.gouv.fr (2)

| Document | Adresse | Pourquoi il manque | Ce qu'on en attend |
|---|---|---|---|
| Préfectures 92, 93, 94 : dossiers d'enquête (ligne 1, ligne 4, Eole) | <https://www.val-de-marne.gouv.fr/> | Connexion refusée par le serveur (ENHANCE_YOUR_CALM) sur robots.txt pour val-de-marne.gouv.fr, seine-saint-denis.gouv.fr, hauts-de-seine.gouv.fr : hôtes considé | Pièces de dossiers d'enquête publique. |
| Préfecture du Val-de-Marne, rapport et conclusions de la commission d'enquête, prolongement de la ligne 1 (2022) | <https://www.val-de-marne.gouv.fr/Actions-de-l-Etat/Environnement-et-prevention-des-risques/Enquetes-publiques-et-concertations> | hôte injoignable (erreur de connexion) | seconde copie du rapport d'enquête, fermé chez IDFM : ouvrages à l'arrière-gare de Château de Vincennes |

## Adresses mortes (7)

Rien à télécharger : ces adresses ne répondent plus, quel que soit le navigateur. Une nouvelle adresse reste à trouver.

| Document | Adresse | Constat |
|---|---|---|
| RATP (Bonjour RATP), PDF de la station Champs-Élysées - Clemenceau | <https://res.cloudinary.com/ratp-smart-systems/image/upload/v1669201275/bonjour-web/champs-elysees-clemenceau.pdf> | Le serveur répond 401 « cloud_name ratp-smart-systems is disabled » (constaté le 2026-12-13 avec curl et au navigateur) : le compte d'hébergement est fermé. |
| FNTP : publication « Travaux souterrains » (985) | <https://www.fntp.fr/sites/default/files/content/publication/985-travaux_souterrains_site_light.pdf> | 404 (constaté le 2026-12-13). |
| RATP, plan d'accès de la station Créteil - L'Échat | <https://res.cloudinary.com/ratp-smart-systems/image/upload/v1727183951/bonjour-cms/stations_metro_creteil_l_echat_access_Plan_Pdf_176d5dbee9.pdf> | Le serveur répond 401 « cloud_name ratp-smart-systems is disabled » (constaté le 2026-12-13 avec curl et au navigateur) : le compte d'hébergement est fermé. |
| RATP, « Ligne 8 : du nouveau à Créteil l'Échat » (avril 2021) | <https://www.ratp.fr/decouvrir/coulisses/au-quotidien/ligne-8-du-nouveau-a-creteil-lechat> | Le site répond « Accès non autorisé » (403) au navigateur aussi, alors que ses autres pages s'ouvrent : page retirée, probablement (constaté le 2026-12-13). |
| Grand Paris Express, fiche gare Créteil l'Échat (2023) ; aussi https://www.grandparisexpress.fr/sites/default/files/2021-07/Depliantsect_Cr%C3%A9teil_A4_BD.pdf | <https://www.grandparisexpress.fr/sites/default/files/2023-01/Fiche%20gare_Cr%C3%A9teil%20l%27%C3%89chat.pdf> | 404 (constaté le 2026-12-13). |
| RATP, « L4 - livret par station » (accessibilité : cheminements, escaliers, ascenseurs) | <https://res.cloudinary.com/ratp-smart-systems/image/upload/v1692617308/bonjour-web/Site-L4-LivretParStationDb.pdf> | Le serveur répond 401 « cloud_name ratp-smart-systems is disabled » (constaté le 2026-12-13 avec curl et au navigateur) : le compte d'hébergement est fermé. |
| RATP, « L13 - livret par station » (accessibilité : cheminements, escaliers, ascenseurs) | <https://res.cloudinary.com/ratp-smart-systems/image/upload/v1686301989/bonjour-web/L13-LivretParStationDb.pdf> | Le serveur répond 401 « cloud_name ratp-smart-systems is disabled » (constaté le 2026-12-13 avec curl et au navigateur) : le compte d'hébergement est fermé. |
