# Documentaliste, vague 3 : profils en long et coupes cotées

Date : 2026-12-12. Sorties :
- `data/interim/documentalist/vague3_documents.jsonl` (5 documents, pages utiles détaillées) ;
- `data/interim/documentalist/vague3_faits.jsonl` (11 faits, cotes en clair) ;
- `data/interim/new_sources/documentaliste_vague3.yaml` (12 entrées), fusionné dans `SOURCES.yaml` par
  `uv run python -m pipeline.export.sources` (339 sources).

Téléchargé : environ 85 Mo en tout (plafond 600 Mo), aucun fichier de plus de 150 Mo, tout via
`pipeline/adapters/download.py` (robots.txt, SHA-256, méta). Rien dans `data/private`.

## Retenus

| source_id | Document | Pages utiles (vue) | Lignes |
|---|---|---|---|
| archiveorg_geniecivil4219unse | Le Génie civil t. XLII (1902-1903) | 432-433 : pl. XXIII, profil en long de la Circulaire Sud, Trocadéro-Italie et Italie-bd Saint-Marcel, **avec lignes de tableau « Ordonnées du projet (cotes du rail) » et « Ordonnées du terrain »** ; 456-457 : pl. XXV, profil en long de la ligne 3, Villiers-Gambetta, même tableau ; 460 : coupes de l'ouvrage commun de l'Opéra (fig. 6-8) et cote du rail de la ligne 8 en clair | M6 (environ 15 stations), M5 (Italie, Campo-Formio, Saint-Marcel), M3 (17 stations), M7/M8 (Opéra) |
| archiveorg_travauxpublicsch00vanb | Van Bonn, souterrain de la Concorde, Nord-Sud, 1910 | 3 : profil en long coté du tunnel sous la Seine (cotes écrites, échelle des longueurs seulement) ; 20, 21, 23, 37 : cotes en clair | M12 (Assemblée nationale, Concorde) |
| archiveorg_biostor-271366 | Soyer 1955, ligne 13 prolongée | 1 : radier à 15 m au plus sous la surface ; 1-4 : cotes géologiques | M13 nord (Garibaldi, Mairie de Saint-Ouen, Carrefour Pleyel) |
| archiveorg_biostor-270058 | Bull. Muséum 1933 (Issy ligne 12 ; ligne 9 prolongée) | 7 : coupe cotée d'une fouille de la ligne 12 ; 9-14 : notice ligne 9 (cotes de la craie, pas de rail) | M12, M9 (faible) |
| archiveorg_sim_la-revue-de-paris_may-june-1906_75_9-12 | La Revue de Paris 1906, « Le Métropolitain » | texte seul | M7, M8 (Opéra) |

Pour le Génie civil, le PDF complet (96 Mo) n'a pas été pris : les feuillets utiles ont été téléchargés en pleine
résolution (environ 3 500 x 4 630 px) sous la forme `vueNNN.jpg`. Le numéro de vue est le leafNum d'archive.org
(page/n(vue-1)), contrôlé sur `geniecivil4219unse_page_numbers.json`. Attention : l'index de pages hOCR
d'archive.org est décalé d'un feuillet à partir des planches ; ne pas s'en servir pour numéroter.
Les échelles des planches (longueurs 1/12 500, hauteurs 1/500) ont été vues sur une vignette et sont à confirmer
par le lecteur. Les cotes fines n'ont pas été lues.

## Cotes en clair (faits)

- Opéra, ligne 8 : rail à la cote 20,13, soit 16 m sous le sol (Génie civil 1903, projet). La Revue de Paris 1906
  confirme « à plus de 16 mètres » et donne environ 11 m pour la ligne 7 (concordant avec l'ancrage Biette).
- Assemblée nationale (station « Université », M12) : fond de fouille 22,10 ; extrados 29,40 ; chaussée 33,10 ;
  chambre de raccordement 20,145 ; départ des tunnels 21,28.
- Ligne 13, Porte de Saint-Ouen à Carrefour Pleyel : radier à 15 m au plus sous la surface (borne).
- Issy, ligne 12 : sol à 33,30, fouille jusqu'à 19,20 au moins ; station non identifiée avec certitude (probablement
  Corentin Celton), sans station_id.

Toutes les cotes sont dans le nivellement de l'époque, non converties en NGF (écart constaté d'environ +0,4 m à
Assemblée nationale et +0,4 m à l'Opéra par rapport au sol IGN). La règle « +10 % de la valeur » pour l'état projeté
donne un sigma de 2 m sur une altitude ; elle a été appliquée telle quelle et signalée dans la note.

Entités proposées (convention `st_<station>_<ligne>` des lots précédents, absente de ENTITES.yaml) :
st_opera_m7, st_opera_m8, st_assemblee_nationale_m12, st_garibaldi_m13, st_mairie_de_saint_ouen_m13,
st_carrefour_pleyel_m13.

## Écartés après criblage (textes dans data/raw/archiveorg_v3_criblage)

- Génie civil t. 41, 45, 47, 53, 86 et vol. 43 : aucun profil du métro de Paris ; le t. 53 traite seulement du
  viaduc de Passy. Dans le t. 42, la pl. XXII (viaduc de la Circulaire Nord) est sans profil.
- Le Génie civil 1909-1914 et 1920-1939 (Nord-Sud, lignes 8, 9, 10) : absent d'archive.org, sauf t. 86.
- Biette 1906 (déjà en cache) : aucune planche de profil.
- Revue électrique vol. 16, La locomotive et les chemins de fer (1912), Annales des ponts (vol. 22 et 23),
  Bull. Muséum t. 8 : dimensions ou géologie, aucune cote de rail.
- Notices géologiques de Soyer pour les lignes 7, 10, 12 et 9 : profils édités à part par le Service technique,
  absents en ligne.
- ITBTP Annales sur archive.org : s'arrêtent en 1960, avant le RER. « Le Métro » (1968), « Du Madeleine-Bastille à
  Météor », « Le patrimoine de la RATP » : prêt sur compte, non consultés.
- jonroma.net : la recherche web n'a trouvé que des articles de la RGCF sur la signalisation, plus ceux déjà
  inscrits (lignes 11 et Sceaux). Aucun index public (404).

## Domaines fermés ou interdits

- Wikimedia Commons : l'API (`/w/api.php`), `Special:Search` et `Special:MediaSearch` sont interdits par robots.txt.
  Seules les pages de catégories ont été lues ; elles ne contiennent que des photos et des plans de réseau.
- HathiTrust : robots.txt en 403, hôte considéré fermé.
- e-rara, Internet Archive Scholar, Persée : interdits par robots.txt.
- Bibliothèque patrimoniale de l'École des ponts : robots.txt injoignable, hôte considéré fermé.
- CNUM : déjà noté inaccessible. Gallica : non touché.

## Reste introuvable

- M8, M9, M10 : aucun profil en long ni aucune cote publiés en ligne librement ; seule l'Opéra (M8) est couverte.
- M13 : seule la borne de 15 m sur le prolongement nord ; rien sur le Nord-Sud ligne B d'origine.
- M12 hors Assemblée nationale et Concorde : rien.
- M4, M7bis, RER A, B et D : aucun document nouveau. Les articles sur la construction du RER (1961-1977) ne sont pas
  sur archive.org en accès libre.
