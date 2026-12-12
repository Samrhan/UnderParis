# Chasseur de profondeurs, lot « v4_rer_bd_m7_m12 » (vague 4, 2026-12-12)

RER B, RER D, lignes 7 et 12. Script : `data/interim/depth-hunter/v4_rer_bd_m7_m12_construire.py`. Il écrit
les deux fichiers de sortie et contrôle chaque citation : 12 mots au plus, retrouvée mot pour mot dans le fichier en
cache (page HTML, page du PDF ou texte OCR djvu). Exceptions notées dans `check_quote` : les cotes lues sur une
figure, et deux phrases absentes de la couche texte ou mal lues par l'OCR, lues sur l'image.

## Volumes

| Fichier | Lignes |
|---|---|
| `data/interim/depth-hunter/v4_rer_bd_m7_m12.jsonl` | 11 ancrages (`v4_x_001` à `v4_x_011`) |
| `data/interim/depth-hunter/v4_rer_bd_m7_m12_faits.jsonl` | 48 faits (`v4_f_001` à `v4_f_048`), dont 24 ordres verticaux ; par ligne M12 31, M7 7, RER D 6, RER B 3 |
| `data/interim/new_sources/chasseur_v4_rer_bd_m7_m12.yaml` | 45 entrées : 27 pages Wikipédia DE, 3 documents utiles, 4 Structurae, 4 Génie civil, 6 inaccessibles ou introuvables |

Ancrages par ligne : **M12 11**, RER B 0, RER D 0, M7 0.

| Id | Station | Objet | Valeur | Sigma | Source | Méthode |
|---|---|---|---|---|---|---|
| v4_x_001 | Assemblée nationale (origine des tubes) | dessous du tube | 21,28 m (cote) | 0,5 | Van Bonn 1910, fig. 2 | lecture |
| v4_x_002 | point bas sous la Seine | dessous du tube | 11,07 m | 0,5 | idem | lecture |
| v4_x_003 | Concorde (arrivée des tubes) | dessous du tube | 19,32 m | 0,5 | idem | lecture |
| v4_x_004 | Assemblée nationale (origine des tubes) | rail | 22,50 m | 0,5 | Van Bonn + Revue électrique 1911 fig. 3 | **déduction** |
| v4_x_005 | point bas | rail | 12,29 m | 0,5 | idem | **déduction** |
| v4_x_006 | Concorde (arrivée des tubes) | rail | 20,54 m | 0,5 | idem | **déduction** |
| v4_x_007 | Pigalle | quai | 13 m sous le sol | 1,0 | Revue électrique 1911, p. 82 | lecture |
| v4_x_008 | Abbesses | inconnu | 25 m (projet 1911) | 5,0 | idem | lecture |
| v4_x_009 | Lamarck - Caulaincourt | inconnu | 12 m (projet 1911) | 3,7 | idem | lecture |
| v4_x_010 | Abbesses | inconnu | 30 m | 2,5 | Wikipédia DE, Métrolinie 12 | lecture |
| v4_x_011 | Lamarck - Caulaincourt | inconnu | 24 m sous la rue | 2,5 | Wikipédia DE, page de la station | lecture |

## Ligne 12 sous la Seine (Van Bonn 1910) : les cotes du rail

Le document a été relu page par page (vues 2, 3, 20, 21, 23, 30, 37, 41, texte et image).

1. **Aucune cote de rail n'est écrite**, ni dans le texte ni sur le profil (fig. 2, vue 3). Le texte s'arrête à la vue 42
   (« A suivre ») ; la suite n'a pas été trouvée en ligne.
2. **La ligne basse du profil est le dessous du tube.** Le paragraphe sous la figure (présent dans l'image, absent de
   l'OCR) dit : « le dessous du tube, au point bas, étant à 16 mètres environ en contrebas du niveau de l'étiage ». Sur
   la figure, une flèche « 16,00 environ » va de l'étiage (27,20) à la cote (11,07). Les cotes (21.28), (11.07) et
   (19.32) sont donc celles du dessous extérieur des tubes, à l'origine côté Chambre des Députés, au point bas et à
   l'arrivée côté Concorde. Je les mets en ancrages, avec l'objet « radier » (le schéma n'a pas mieux).
3. **Rail déduit par une règle écrite, mais dans un autre document.** La Revue électrique du 28 juillet 1911 (p. 79,
   fig. 3) donne une coupe cotée du tube : diamètre extérieur 5.240 (Van Bonn, vue 30, donne aussi 5,34 − 0,10),
   écartement 1.440, et une cote verticale entre l'axe du tube et le rail, que je lis « 1.400 ». L'impression est
   empâtée, « 1.600 » n'est pas exclu. Une mesure sur l'image donne 1,39 m. Règle : rail = dessous + 2,62 − 1,40 =
   dessous + 1,22, d'où 22,50, 12,29 et 20,54. Ces trois ancrages sont marqués `methode: deduction`, avec une
   confiance de 0,5 à 0,55. Contrôle de cohérence (pas une donnée) : avec la pente de 4 % sur les 25 m de
   raccordement, le rail des quais d'Assemblée nationale serait vers 23,5, soit 1,4 m au-dessus du fond de fouille de
   la station (22,10).
4. **Repère altimétrique** : nivellement de Paris de 1906-1910. À Assemblée nationale, la chaussée cotée 33,10 se
   compare à un sol IGN de 32,7 dans le modèle, soit environ +0,4 m. D'où sigma 0,5. Aucune conversion n'a été faite.

## Stations sans valeur

- **RER B** : Gare du Nord, Saint-Michel Notre-Dame, Luxembourg, Port-Royal, Denfert-Rochereau, Cité Universitaire,
  tunnel Châtelet - Gare du Nord (rien de plus que les 13 à 25 m du lot rer), tranchées de banlieue (Bagneux, Arcueil,
  Sevran - Beaudottes). Seulement des ordres ou des valeurs relatives : RER B sous le RER C à Saint-Michel, Luxembourg
  « half a meter deeper » que l'ancienne gare.
  **Antony** : pas refait. Aucune nouvelle source ; la valeur de 52 m de Wikipédia reste sans référence.
- **RER D** : Gare du Nord, Gare de Lyon, Stade de France. **Gare de Lyon : l'ordre est confirmé par écrit**
  (IGEDD 2006, p. 12 : RER A « au niveau inférieur de l'ouvrage », voies SNCF « au niveau directement supérieur »),
  mais **aucune valeur de l'écart vertical** (les « environ 10 m » de l'utilisateur) n'a été trouvée. Tunnel
  Châtelet - Gare de Lyon : « Profondeur du tunnel : 20 mètres » (fait, valeur ronde) ; il est surtout au niveau de la
  ligne A et passe au-dessus d'elle entre Bastille et Gare de Lyon. Stade de France : seule l'altitude de 39 m de
  l'infobox existe, au niveau du sol du modèle (39,1) et sans source ; non retenue.
- **M7** : aucune valeur nouvelle. Opéra et Maison Blanche sont déjà ancrées par les lots précédents. Il n'y a que des
  ordres verticaux, versés en faits : au-dessus de la ligne 5 (Stalingrad), au-dessus de la ligne 9 (Chaussée
  d'Antin), au-dessus de la ligne 14 (Châtelet à Sully), sous la ligne 10 (Jussieu), deux niveaux à Louis Blanc.
- **M12** : Solférino, Rue du Bac, Sèvres-Babylone, Rennes, Notre-Dame-des-Champs, Montparnasse, Pasteur, Volontaires,
  Vaugirard, Convention, Porte de Versailles, Corentin Celton, Mairie d'Issy, Falguière, Madeleine, Saint-Lazare,
  Trinité, Notre-Dame-de-Lorette, Saint-Georges, Jules Joffrin, Marcadet, Marx Dormoy, Porte de la Chapelle.
  Ordres versés en faits : sous la ligne 1 (Concorde), sous la ligne 6 (Pasteur), sous la ligne 4 et au-dessus de la
  ligne 13 (Montparnasse), au-dessus de la ligne 10 (Sèvres-Babylone), sous la ligne 3 et au-dessus des RER A et E
  (Saint-Lazare). Seule règle de la Revue électrique : la ligne court « à 4 m » sous le sol hors croisements (fait).

## Planches à mesurer

1. **Van Bonn 1910, fig. 2, profil en long de la traversée** : `data/raw/archiveorg_travauxpublicsch00vanb/travauxpublicsch00vanb.pdf`,
   page 3 (image native d'environ 2 919 x 4 338 px, à rendre à 500 dpi). Échelle des longueurs : barre « 150 m » et
   « Longueur moyenne 540 m ». **Échelle des hauteurs non écrite** : le profil est déformé, il faut la caler sur les
   cotes écrites (étiage 27,20 ; 21,28 ; 11,07 ; 19,32 ; sol 32,28 ; 33,10 tronqué). Le profil montre aussi le haut des
   tubes et les ouvrages de raccordement des deux stations.
2. **La Revue électrique 1911, fig. 3, coupe transversale cotée du tube** : `data/raw/archiveorg_la-revue-electrique-vol-16/vue087.jpg`
   (5 008 x 6 160 px), en bas à droite de la page 79. Pas d'échelle imprimée : le diamètre extérieur coté 5.240 sert
   d'échelle. **À mesurer en priorité** : la hauteur du rail au-dessus du bas intérieur du tube. Elle confirmera ou
   corrigera la cote lue « 1.400 », dont dépendent les trois rails déduits.
3. Même page, fig. 2, coupe du souterrain courant du Nord-Sud (gabarit, 4,52 m du rail à la clé) : peu utile pour la
   profondeur.
4. Non téléchargée : L'Année scientifique 1907, p. 552-553, « Coupe des souterrains à la bifurcation des lignes 7 et
   7 bis » (Louis Blanc). Elle est peut-être cotée, mais seul le texte OCR est en cache.

## Sources consultées

- Wikidata (entités en cache) : aucune P4511 ni P2044 nouvelle pour les quatre lignes. Les P2044 des gares de
  banlieue du RER B et du RER D reprennent les infobox.
- Wikipédia : FR et EN en cache, relues par motif (valeurs et ordres) ; **27 pages DE téléchargées par ce lot**
  (stations de la ligne 12, Métrolinie 12, Bahnhof Paris-Nord, Stade de France, La Plaine). Les pages DE des gares RER
  et des stations de la ligne 7 étaient déjà en cache.
- Archive.org : 9 recherches plein texte (`fts_v4c_*`), La Revue électrique t. XVI (trouvaille principale),
  L'Année scientifique 1907, Le Génie civil t. 47, 53, 86 et 9 (rien), Van Bonn et Bull. Muséum 1933 relus.
- IGEDD, bilan LOTI de l'interconnexion du RER D (2006) ; Structurae (4 pages, rien) ; Inventaire des tunnels
  ferroviaires 75101.1 (relu en entier, rien de chiffré pour les gares).

## Sources fermées ou introuvables

- garesetconnexions.sncf (dossier Gare du Nord 2015) : robots.txt en 403.
- igedd.documentation.developpement-durable.gouv.fr : robots.txt sans réponse.
- gallica.bnf.fr (Bechmann et Masson 1913, Nord-Sud sous la Seine) : robots.txt en 403. C'est la source de référence
  qui manque.
- ratp.fr, iledefrance-mobilites.fr, cpdp.debatpublic.fr : fermés selon les lots précédents, non retentés.
- Archive.org, ouvrages sous droits (Le patrimoine de la RATP 1996, Paris Metro Handbook 1993, Du Madeleine-Bastille à
  Météor 1991) : prêt numérique avec compte, non consultés.
- Articles AFTES et Travaux sur Saint-Michel (1984-1988), Gare de Lyon et Paris-Nord souterraines (1977), RGCF sur
  l'interconnexion : références seules (Structurae), aucune copie en ligne trouvée.
- jonroma.net : pas d'index public de la RGCF ; aucun article sur le lot trouvé par recherche.

## Doutes

- La cote « 1.400 » (fig. 3) n'a qu'une lecture. Les trois rails déduits peuvent être trop hauts de 0,2 m si elle vaut
  1.600.
- Longueur des tubes : 540 m (Van Bonn, « longueur moyenne ») contre « 700 m environ » (Revue électrique). Les deux
  valeurs sont en faits.
- Abbesses : 25 m (projet 1911), 30 m (Wikipédia DE, page de ligne, contredit par la même page) et 36 m (toutes les
  autres sources). Lamarck : 12 m (projet 1911, repère : le sol), 24 m (DE), 25 m (FR/EN, sous l'entrée). Une ligne par
  valeur, sans moyenne.
- La Revue électrique : « haut du tube à 16 m au-dessous du quai » ne colle pas avec Van Bonn (environ 17 m) ; gardé
  comme ordre de grandeur, confiance 0,5.
- IGEDD : « l'ouvrage de Gare du Nord est conçu comme celui de Gare de Lyon ». Ambigu, puisque les quatre voies du RER
  B et du RER D y sont sur un même niveau. Confiance 0,4.

## Choix d'ambiguïté

- Valeurs de Wikipédia DE identiques à des ancrages existants (Abbesses 36 m, Front Populaire 20 m) : versées en
  faits, pas en ancrages, pour ne pas créer de doublons (motif de rejet du lot rer).
- Les cotes du dessous du tube sont rattachées aux stations voisines (`assemblee_nationale`, `concorde`) avec
  l'entité proposée `ouv_m12_traversee_seine_concorde`. Le point bas n'a pas de `station_id`.
- État « projeté » pour Abbesses et Lamarck (« sera située ») ; « existant » pour Pigalle (station ouverte en avril
  1911).
- Projet ou ancien nivellement : sigma porté à 0,5 m, aucune conversion en NGF.

## entites_proposees

`ouv_m12_traversee_seine_concorde`, `rer_d_tunnel_chatelet_gare_de_lyon`, `gdl_gare_rer_a`, `gdl_gare_rer_d`,
`smn_gare_rer_b`, `smn_gare_rer_c`, et `st_<station_id>_<ligne>` (convention des lots précédents) pour les stations
citées dans les faits d'ordre. `ENTITIES.yaml` ne contient que des entités `clh_` ; aucune n'a servi.
