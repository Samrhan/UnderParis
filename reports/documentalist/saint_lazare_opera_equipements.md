# Documentaliste : équipements de Saint-Lazare et d'Opéra (lot saint_lazare_opera_equipements)

Date : 2026-12-14. Pôle du modèle : saint_lazare_auber_opera. Stations : saint_lazare (M3, M12, M13, M14) et opera
(M3, M7, M8). Auber, Haussmann - Saint-Lazare et Havre-Caumartin ne sont pas refaits (lots auber_couloirs et
haussmann_auber_jonction).

## Ce qui a été fait

- Inventaire des faits déjà au dépôt pour ces deux stations (hl_*, hlra_*, m3_*, gc03_m3m6_*, v3_f*, apport_eole_eia_2018_*,
  apport_gares_poles_hsl_*, etrer_*, navp_*) pour ne pas les refaire.
- Lecture du texte de tous les bulletins RATP en cache (Histolab), du Génie civil, des chapitres de l'étude d'impact Eole
  fournis par l'utilisateur, et des pages Wikipédia en cache.
- Deux pages web nouvelles téléchargées par l'outil du projet (robots.txt respecté) : fiche Structurae de la station M14
  et page de projet de l'architecte (Arte Charpentier).
- 88 faits écrits (slo_eq_001 à slo_eq_088) : 55 pour saint_lazare, 33 pour opera. 84 citations vérifiées par script
  dans le texte du document ; 4 lues sur l'image de la page (cotes de figure : slo_eq_007, slo_eq_075 à slo_eq_077).
- Une fiche de propositions (21 entrées, une section par station), presque toutes à « annoter » : OpenStreetMap décrit
  déjà finement les deux stations.

## Résultats principaux

- Sortie M12 vers la gare (1973) : chaîne de dénivelées écrites -5,30 m (sous la rotonde), +9,30 m, puis +7,80 m vers la
  rue d'Amsterdam ou +2,70 m vers la galerie de liaison.
- Gare : cotes de figure (38,40) pas perdus, 33,50 galerie marchande, 29,20 galerie en sous-sol (repère non dit) ; volées
  de 4 m et 4,40 m.
- Ligne 14 : puits circulaire, mezzanine au-dessus des quais, quais « cinq niveaux » sous la voirie ; aucune profondeur
  en mètres ni dénivelée d'escalier trouvée en ligne.
- Question D-027 : Wikipédia FR (Ligne 14) écrit que la ligne passe « sous les tunnels de la ligne A du RER et de la
  ligne 9 » au sud de Saint-Lazare. Paragraphe sans référence. Contredit les cotes du dépôt au droit de Saint-Lazare,
  mais la ligne descend vers Madeleine : rien n'est tranché (slo_eq_051).
- Opéra : escaliers de 1971-1972 chiffrés (6,75 / 2,75 / 3,30 / 4,78 / 10,84 / 7,50 / 3,10 m), salle de contrôle
  à dix tourniquets, niveaux cerclés 29, 23, 21 du schéma de 1972 ; les nombres non cerclés sont des numéros d'escaliers.

## Désaccords gardés

- Trottoirs roulants Auber - Opéra : 70, 77, 78, 80 m.
- Hauteur maximale des escaliers RER - M7/M8 : 20,30 m (1971) contre 17 m (1972).
- Escalier M7 -> M3 : 4,78 contre 4,80 m. Escalier vers la rue d'Amsterdam : 8 m (projet) contre 7,80 m (réalisé).
- Lentille de la cour de Rome : 15,8 x 4,3 m contre 15,5 x 4 m.
- Gare : volées de 4 et 4,40 m contre écarts de cotes 4,30 et 4,90 m.
- Ouverture du couloir M14 - Saint-Augustin : 9 ou 16 décembre 2003 (même article).

## Doutes et choix d'ambiguïté

- hl_063 (lot campagne_histolab) range les escaliers de 9,30 m « sous la cour de Rome ». Dans le bulletin de 1971 (p. 12),
  la sortie de la cour de Rome est le paragraphe a) (3,80 et 3,90 m), et le paragraphe a) écrit « ligne n° 12 » alors que
  Miromesnil est sur la ligne 13 : coquille probable. Lecture retenue : sortie M13 pour a), sortie M12 (tréfonds, place du
  Havre) pour b). Le fichier hl_* n'est pas modifié ici.
- « inclined escalator for people with reduced mobility » (architecte) : probablement un ascenseur incliné ; pas écrit ainsi.
- Les niveaux d'une page RATP (Niveau -5 quai, -4 salle, 0 cour de Rome) ne viennent que d'un extrait de moteur de
  recherche : piste, pas de fait.
- OSM met la « Salle des Pas Perdus » au level -2 : contraire aux textes (niveau des quais SNCF). Signalé, non corrigé.

## Sources inaccessibles

- Page RATP d'état des ascenseurs de la ligne 14 à Saint-Lazare : robots.txt autorise, le serveur répond 403. Rien
  écrit, pas de nouvel essai sur ratp.fr.
- Gares & Connexions : hôte fermé (noté avant ce lot), non redemandé.
- Revues techniques sur la station M14 (Travaux n° 705 et n° 783, Tunnels et Ouvrages Souterrains n° 153, Construction
  métallique n° 3 2005, Formes et Structures n° 127) : pas de copie en ligne. Liste dans
  data/interim/document_campaign/a_telecharger_saint_lazare_opera.jsonl.

## Fichiers

- data/interim/documentalist/saint_lazare_opera_equipements_faits.jsonl
- data/interim/new_sources/saint_lazare_opera_equipements.yaml
- data/interim/document_campaign/a_telecharger_saint_lazare_opera.jsonl
- data/interim/hubs/propositions/saint_lazare_opera.yaml
- data/raw/structurae_saint_lazare_m14/page.html et data/raw/arte_charpentier_meteor_saint_lazare/page.html (avec .sha256 et .meta.json)
