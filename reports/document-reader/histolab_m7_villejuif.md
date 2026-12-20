# Lecteur de documents, lot histolab_m7_villejuif

Date : 2026-12-13. Trois numéros de revues RATP, téléchargés par le Documentaliste de la ligne 7
(ses faits : `data/interim/documentalist/campagne_m7_faits.jsonl`). Documents sous droits : seuls des faits sont repris, aucune image.

## Ce qui a été fait
- **Pages lues sur l'image** : rendu à 300 dpi, puis recadrages de 600 à 1400 dpi sur les inscriptions. Les images sont
  restées hors du dépôt, dans le dossier temporaire de session.
  - `histolab_ratp_per003_198407` (1984) : PDF p. 8-9 (lot 3), p. 12-13 (lot 4), p. 14-15 (lot 5). Dans le même numéro,
    PDF p. 60 (Pré-Saint-Gervais, ligne 7 bis).
  - `histolab_ratp_per001_198207` (1982) : PDF p. 8-9, 13, 14, 15 et 16.
  - `histolab_ratp_per003_198504` (1985) : PDF p. 5-11.
- **Volume** : 35 faits dans `data/interim/document-reader/histolab_m7_villejuif.jsonl`.
  - Les quatre stations visées : 26 faits (cotes de rail, nappes, dimensions, déclivités) ;
  - Maison Blanche (débranchement) : 3 faits ;
  - Pré-Saint-Gervais : 6 faits.
- **Faits du Documentaliste** :
  - confirmés sur l'image : m7_063 (cadre de 13,33 m du Kremlin-Bicêtre, coté sur la coupe) ;
  - m7_069, m7_070, m7_076 et m7_077 sont des faits du texte, sans contradiction.
- **Correction** : la fiche source de `histolab_ratp_per003_198504` annonce « Plan des trois stations en p. 8 ». C'est faux.
  - La PDF p. 8 ne contient que trois photographies de quais et du texte. La p. 7 porte un schéma de ligne sans cote.
  - Ce numéro n'a donc aucun plan coté des stations et n'apporte aucun fait nouveau.

## Point d'appui ? (cote écrite de rail ou de quai)

| Station | Point d'appui ? | Ce qui est écrit | Faits |
|---|---|---|---|
| Le Kremlin-Bicêtre | **Oui, sous réserve du repère** | « Rail(55.53) » sur la coupe en travers de la station (ill. 16, 1982). Au sud, « Rail (56.00) » sur la coupe du tunnel de garage (ill. 17), décimales douteuses. Nappe 43.30. Aucune cote de terrain. | hm7_001, hm7_007 |
| Villejuif - Léo Lagrange | **Non** | Aucune ordonnée de rail ni de terrain sur le profil du lot 3. Une seule cote de rail : « Rail(72.60) » sur la coupe type de la section III (tunnel au sud de la station, position non écrite). Nappes 63.90 / 65.23 / 75.00. Déclivité « 2 mm » en station, lecture douteuse. | hm7_014, hm7_018 |
| Villejuif - Paul Vaillant-Couturier | **Non** | Seule cote : « Nappe (97.97) », juste au nord du cadre de la station. Rampe de 2 mm vers le sud. Ni rail ni terrain. | hm7_021 à hm7_023 |
| Villejuif - Louis Aragon | **Non** | Seule cote : « Nappe (92.31) » à l'origine du lot 5. Ni rail ni terrain sur le profil. Le plan de 1985 attendu n'existe pas. | hm7_026 |

## Repère et prudence
- **Aucun repère n'est dit** pour les cotes de Villejuif et du Kremlin-Bicêtre. Le numéro de 1984 écrit « NGF » dans un autre
  article (PDF p. 41), ce qui laisse penser que la RATP cote en NGF. Je ne l'ai pas tenu pour acquis : `datum_altimetric`
  vaut « non dit ».
- **Kremlin-Bicêtre** :
  - Rail 55.53 est cohérent avec Rail 56.0x au sud (le profil monte vers Villejuif). Il est aussi cohérent avec le texte de
    1982 : la voie s'établit « environ à 10 m sous la chaussée ».
  - Un ordre de grandeur, déduit et non cité : en additionnant la chaîne verticale de la coupe au-dessus du niveau bas, on
    trouve une chaussée vers 63-64 m. Ce calcul n'est pas un fait et n'est pas enregistré.
  - Il faut contrôler 55.53 contre le terrain du RGE ALTI avant de l'employer comme ancrage.
- **État** : les articles de 1982 et de 1984 précèdent les mises en service. Les faits sont donc `projected`, comme le veut la
  règle des documents de projet, et `sigma` est majoré de 10 % : environ 5,6 m pour 55.53. C'est la convention des lots voisins
  (genie_civil_1906_m4). `sigma_reading` (0,005, ou 0,1 pour 56.0x) donne la précision réelle de lecture. Le Modélisateur
  choisira : si la cote est confirmée comme cote d'exécution, il pourra resserrer `sigma`.
- **Déclivités et longueurs** des profils de 1984 : écrites en caractères de 1 à 2 pt, elles sont lues avec une confiance de
  0,35 à 0,45. Elles servent à interpoler, pas à ancrer.
  - Une contradiction possible : le profil du lot 5 porte « sur 84,30m » (station), le texte dit 78 m de quais.
- **Aucune mesure sur le dessin** n'a été faite (D-015). Les profils de 1984 ont une échelle verticale exagérée et pas
  d'échelle graphique.

## Hors des quatre stations
- **Maison Blanche, débranchement** (1982, PDF p. 13) : Rail(40.63) et Nappe (38.30) sur la coupe 1.1 (voie 2) ;
  Rail (35.88) sur la coupe 2.2 (voie 2 en saut-de-mouton). L'autre cote de rail de cette coupe est illisible.
- **Pré-Saint-Gervais (7 bis)** (1984, PDF p. 60) : des cotes existantes, cohérentes entre elles.
  - Sol 100.28 et 99.52, palier 97.40, salle des billets 95.80, palier bas des ascenseurs « vers quai » 80.92.
  - Contrôle : 95.80 - 80.92 = 14.88, la dénivelée écrite.
  - C'est un **point d'appui probable de la 7 bis**, si le repère est admis. Il porte sur le couloir vers le quai, pas sur le
    rail.
- **Pistes non relevées** (même numéro, autres lignes) : « Église d'Auteuil » (ligne 10, PDF p. 57 : quai vers 31.38/31.39,
  recette vers 40.2-40.4) et « Cambronne » (ligne 6, PDF p. 58 : « Rail (43.61) »). Elles sont à confier aux lots des lignes 10
  et 6.

## Choix d'ambiguïté
- Rattachement des nappes intermédiaires : à la station la plus proche dans le sens du profil, avec une note.
- Pas de nouvelle source à déclarer : rien n'a été téléchargé.
- Aucun fichier modifié hors de ces trois livrables.
