# Documentaliste : pôles Concorde et Madeleine (lot concorde_madeleine, préfixe cma_eq), 2026-12-14

## Ce qui a été fait
- Inventaire du dépôt : 29 faits déjà présents (campagne_m1, campagne_m8, apport_divers, hervieu, ligne14_nord_avis,
  chasseurs m01_m04, m05_m09, m10_m14, v4). Aucun ne donnait un équipement chiffré pour ces deux pôles.
- Recherche plein texte de « Concorde » et « Madeleine » dans tous les PDF et textes OCR en cache (bulletins RATP
  PER001 1963-1982, Études-Projets PER003, Génie civil, Mémoires des ingénieurs civils, Nord-Sud 1910).
- Portail Histolab : recherches « Madeleine », « Concorde », « PER003 ». La revue Études-Projets s'arrête au
  3e trimestre 1991 : aucun numéro sur la construction de Météor. Deux numéros téléchargés (1990-07, 1991-01) : rien
  de géométrique. Les dossiers Météor de Madeleine (APD 4N5) sont des archives non numérisées.
- Web : Wikipédia, Structurae, POP, recherches sur Météor et sur les couloirs de Concorde. Peu de résultats.
- 52 faits, toutes citations vérifiées par script (`data/interim/documentalist/concorde_madeleine_equipements_construire.py`).

## Ce qui est écrit (principaux faits)
| Grandeur | Objet | Source et page | Fait |
|---|---|---|---|
| 11 m sous le sol | quais M12, Madeleine | Bulletin RATP 1971-04, PDF p. 26 | cma_eq_001 |
| M12 passe sous M8 | Madeleine | Bulletin 1971-04 p. 27 ; 1969-03 p. 18 ; Génie civil 1905 p. 446 | cma_eq_011, 018, 038 |
| 7,55 m et 7,95 m d'élévation | 2 escaliers mécaniques quais M12 - niveau salle des billets M12 | Bulletin 1971-04, PDF p. 27 | cma_eq_014, 015 |
| 7,55 côté ouest, 7,95 côté est | même objet (plan, lu en mots) | Bulletin 1971-04, PDF p. 26 | cma_eq_016 |
| 2,50 m de large | 2 couloirs de sortie M12 | Bulletin 1971-04, PDF p. 27 | cma_eq_012 |
| 3 m de large ; à 25 m du bout du quai | 2 couloirs de sortie M8 | Bulletin 1971-04, PDF p. 27 | cma_eq_008, 009 |
| 7 à 8 m ; arrivée à 3 m sous la chaussée (projet) | escaliers mécaniques M12 | Bulletin 1969-03, PDF p. 18 | cma_eq_019, 020 |
| 8 m x 8 m ; premier sous-sol | salle de contrôle Tronchet (1970) | Bulletin 1971-11, PDF p. 22 | cma_eq_022, 023 |
| 5,5 m de large ; escalier mécanique de 4,40 m | galerie sous la rue Tronchet | Bulletin 1971-11, PDF p. 23 | cma_eq_024, 025 |
| couloir M12 débouchant sur la mezzanine M14 | Madeleine | Wikipédia | cma_eq_036 |
| 75 m (1969) ; projet 105 m | quais M8, Madeleine et Concorde | Bulletin 1969-01, PDF p. 13 | cma_eq_029 à 032 |
| 75 m | quais M8 et M12, Concorde | Wikipédia | cma_eq_051, 052 |
| couloirs du parc aboutissant dans l'accès | accès ouest rue Royale, Concorde | Bulletin 1972-06, PDF p. 16 | cma_eq_046, 047 |
| 11,50 m sous la chaussée | fond de fouille M1 sous le collecteur d'Asnières | Génie civil 1900, p. 212 | cma_eq_045 |

Déduit (dit tel dans les fiches) : 3 m + 7,55 ou 7,95 m = 10,55 à 10,95 m, cohérent avec les quais M12 à 11 m.
Concorde : sol (32.28) - radier (19.32) du Nord-Sud = 12,96 m (faits anciens v4_f_004, v4_x_003, même figure).

## Ce qui se contredit
- **Modèle contre textes à Madeleine** : poles.json met les quais M12 à 22,4 m et les quais M8 à 16,6 m (M12 au-dessus).
  Quatre textes écrivent que la M12 passe sous la M8. À corriger avant toute intégration (proposition dans la fiche).
- Bulletin 1976 : « Madeleine — lignes 8 et 13 » (sic, la ligne 12).
- Allongement des quais M8 (projet 1969) contre 75 m dans Wikipédia : réalisation non attestée.
- Écart de 0,40 m entre les deux escaliers mécaniques M12 : non expliqué.

## Introuvable
- Concorde : aucune dénivelée d'escalier mécanique, aucune longueur de couloir de correspondance, aucun nombre de
  marches, aucune salle des billets décrite. Ordre M8 / M12 non écrit.
- Madeleine M14 : profondeur de la mezzanine, nombre et dénivelée des escaliers mécaniques du puits, longueurs des
  couloirs M8 - M14 et M12 - M14. Aucune cote écrite (ni NGF, ni ancien nivellement) pour ce pôle.
- Profondeur des quais M8 à Madeleine et à Concorde.

## Documents non obtenus (`data/interim/document_campaign/a_telecharger_concorde_madeleine.jsonl`)
- Archives RATP 4N5, APD de la station Madeleine (Météor) : https://ratp.histolab.fr/index.php/a-p-d-pour-la-station-madeleine (non numérisé).
- Archives RATP 1F268, station Madeleine 1962-1977 : https://ratp.histolab.fr/index.php/station-madeleine-4 (non numérisé).
- Page RATP des ascenseurs M14 de Madeleine : https://www.ratp.fr/services/etat-equipement/metro/14/ITIV_IDFM_C01384_A_1745407019/ART_IDFM_43898 (403 au client du projet).
- Revue Travaux n° 720 (1996), « L'opération Météor I - Le tronçon Bastille-Madeleine » : notice https://structurae.net/en/literature/journal-article/operation-meteor (pas de copie en ligne).
- Bonjour RATP, fiches Madeleine et Concorde : robots.txt en 403 (hôte fermé).
- Génie civil 1910-1914 (ouverture du Nord-Sud, ligne 8 à Concorde) : seulement sur Gallica, fermé aux robots ;
  adresse exacte des fascicules non identifiée, donc non inscrite.

## Choix
- Les faits « projet 1969 » restent `projected` (sigma +10 %).
- L'escalier de la sortie Duphot (1976) n'a pas de nombre : la phrase en compte deux pour deux stations.
- Les identifiants de faits des chasseurs (rel_h_006, v4_x_003, m01_m04_a035/a036) sont cités dans les fiches mais
  sont hors des dossiers contrôlés par les tables documentées : à ne pas mettre dans un champ `facts`.
- Aucun commit. Aucun fichier de `data/canonical/` ni des tables `data/interim/hubs/*documented.yaml` modifié.
