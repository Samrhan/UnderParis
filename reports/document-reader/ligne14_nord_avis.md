# Lecteur de documents, lot ligne14_nord_avis

Faits : `data/interim/document-reader/ligne14_nord_avis.jsonl` (40 faits, `l14n_001` à `l14n_040`).
Entités proposées : `data/interim/document-reader/ligne14_nord_avis_entites.yaml` (ENTITES.yaml non modifié).
Pages lues en couche texte puis en image à 200 dpi (images hors dépôt, dans le bloc-notes de la session).

## Documents

| source_id (dossier) | même fichier que (SHA-256 identique) | pages | faits |
|---|---|---|---|
| direct_www_igedd_…_141008_stationclichy_saint_ouen_rer_ligne_14_delib | igedd_ae_m14_clichy_2014 | 7 | 8 (l14n_001 à 008) |
| direct_www_igedd_…_140423_station_mairie_de_st_ouen_ligne_14_delibere | igedd_ae_m14_mso_2014 | 6 | 1 (l14n_009) |
| direct_www_hauts_de_seine_fr_26312_ratp_depliant_l14_mso_2015_hd | hds_m14_mso_depliant_2015 | 2 | 20 (l14n_010 à 029) |
| direct_upload_wikimedia_org_…_traversee_sous_fluviale_ligne_8_profil_en_plan | image de commons_m8_traversee_sous_fluviale | 1 image 2742 x 999 | 11 (l14n_030 à 040) |

Les trois PDF sont des doublons exacts de sources déjà inscrites au registre sous un autre identifiant. Chaque fait
porte `source_id` (nom du dossier, comme demandé) et `source_id_registry` (identifiant déjà inscrit). Aucune source
nouvelle n'est déclarée dans `new_sources/` : les trois PDF sont déjà au registre ; l'image JPEG (absente du
registre, qui n'avait que la page HTML) est à rattacher à `commons_m8_traversee_sous_fluviale` par l'agent principal.
Le registre indique « profondeur et quais p.5 » pour l'avis de Clichy Saint-Ouen : c'est un faux positif du repérage
automatique par mots-clés (« quai de Seine », etc.). L'avis ne contient aucune profondeur.

## Cotes et profondeurs écrites

Aucune altitude, aucune profondeur de rail, de quai, de radier ou de salle, aucun nombre de niveaux n'est écrit dans ces
quatre documents. La seule valeur verticale :

| valeur | objet | repère | page | lisibilité | fait |
|---|---|---|---|---|---|
| environ 20 m | hauteur des parois moulées de la station Clichy Saint-Ouen RER traitées par injection (Marnes et Caillasses) | non écrit (hauteur de paroi, pas de cote) | avis 8 oct. 2014, p. 6, note 17 | bonne (texte) | l14n_001 |

Le plan de la ligne 8 est une vue en plan, malgré son titre : aucune cote de rail, du lit, de l'eau ni du sol ; aucun
repère de nivellement. On ne peut donc tirer aucune profondeur de ce document. Valeurs écrites, toutes horizontales :
rayons R 250 m (sous la Seine), R 100, R 75 m, R 75?.00 (un chiffre illisible ; 750 retenu, confiance 0,35), R 200 m,
R 60, R 65 m, R 40 m (raccordement vers la ligne 1), angle 17° 45' 30" sur une ligne de construction de la courbe R 250
(objet non écrit). Points kilométriques : « K.6 » près d'Invalides ; origine du raccord lue « 6.8?8,89 » (douteuse) ;
fin du raccord « K.0.269.7… » coupée au bord de l'image. Rien n'a été mesuré sur le dessin (D-015).

## Autres faits chiffrés

- Volume excavé par station : environ 85 000 m3 (l14n_006, l14n_009 ; même étude d'impact, pas deux confirmations).
- Volume total à excaver : 870 000 m3, la différence venant des tunnels (l14n_007).
- 24 sondages à Clichy Saint-Ouen, « un sondage pour 250m² » (l14n_003). L'emprise de 6 000 m² en découle par calcul :
  elle est déduite, pas écrite.
- Trains MP14 de 8 voitures (l14n_025) : indice de longueur de quai, la longueur elle-même n'est pas écrite.
- Quatre nouvelles stations (l14n_026).

## Disposition

- Les stations sont construites en boîte à parois moulées (l14n_002).
- Pont Cardinet : sous le parc Martin Luther King ; tous les accès en rez-de-chaussée d'immeubles ; accès principal face
  au square des Batignolles (l14n_010 à 012).
- Porte de Clichy : sous des immeubles de Clichy-Batignolles ; accès secondaires au parvis du tribunal et à l'îlot Berthier,
  ce dernier pour la correspondance avec le T3b (l14n_013 à 015). L'accès principal n'est pas décrit.
- Clichy Saint-Ouen : sur les communes de Saint-Ouen et de Clichy, sous le boulevard Victor Hugo. L'accès principal est
  proche de la gare RER et du BUCSO, avec deux autres accès, place Pierre Dreyfus et rue Madame de Sanzillon
  (l14n_008, 016 à 019). La station RER C existante fait barrage à la nappe pour 60 cm sur les ±80 cm prévus, donc elle
  descend dans la nappe, sans cote (l14n_004).
- Mairie de Saint-Ouen : sous le carrefour boulevard Jean-Jaurès / rue Albert Dhalenne. Accès en rez-de-chaussée
  d'immeubles : le principal à l'angle nord, un secondaire plus au sud sur le boulevard Jean-Jaurès (l14n_020 à 023).
- Tunnel : la ligne est entièrement souterraine (l14n_024) et passe sous un immeuble de logements de la place de la
  République à Saint-Ouen (l14n_005).
- Correspondances lues sur la carte du dépliant, sans échelle (observation_image) : M13 à Mairie de Saint-Ouen, RER C à
  Clichy Saint-Ouen, RER C et M13 à Porte de Clichy (l14n_027 à 029).
- Ligne 8 : le tunnel passe sous la Seine en amont du pont de la Concorde (l14n_040). Une voie de raccordement relie la
  ligne 8 à la ligne 1 à Concorde (l14n_039).

## Ce que les documents ne contiennent pas

- Aucune profondeur ni altitude, pour aucune station (Pont Cardinet, Porte de Clichy, Saint-Ouen L14 ou RER C, Mairie de
  Saint-Ouen L14 ou L13) ni pour le tunnel.
- Pas de salle des billets, de mezzanine, de nombre de niveaux, d'ascenseur ni d'escalier mécanique décrit. Pas de
  longueur ni de largeur de station ou de quai.
- Les avis renvoient à l'étude d'impact de 2011, au dossier loi sur l'eau et au mémoire en réponse (rapport
  hydrogéologique, annexe 1). Ces pièces ne sont pas dans le lot.
- Les deux avis n'ont qu'une illustration, la même carte schématique du tracé (p. 3), sans échelle et non exploitée.
- Les photomontages du dépliant (quai de Pont Cardinet avec escalier fixe vers un niveau supérieur, panneau « Sortie »)
  sont des images d'ambiance : aucun fait n'en est tiré.

## Choix et doutes

- Les avis et le dépliant sont des documents de projet : état `projected`, sauf pour la gare RER C (`existing`). Le plan de
  la ligne 8 est daté « vers 1905 » par la page Commons, sans que l'on sache s'il s'agit d'un projet ou de l'exécution :
  état `unknown`, sigma égal à la résolution plus 10 %.
- La licence de l'image est inconnue d'après la consigne reçue (le registre indique « domaine public » d'après la page
  Commons). Je l'ai traitée comme non republiable : faits seulement, `republiable: non` partout.
- L'affectation de chaque rayon à une courbe précise de la ligne 8 vient de la position du libellé : elle est incertaine,
  d'où des confiances de 0,6 à 0,8.
- La hauteur de 20 m porte sur les parois. Ce n'est ni une profondeur de quai ni une profondeur de radier ; au mieux, une
  borne grossière de la profondeur de la boîte.
