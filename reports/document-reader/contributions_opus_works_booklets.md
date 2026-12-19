# Lot « travaux_livrets » : lecture par Opus (D-031)

Sortie : `data/interim/document-reader/apports_opus/travaux_livrets.jsonl`, 266 faits (251 existants, 15 projets),
tous `statut: a_verifier`. Toutes les citations ont été retrouvées dans le texte PyMuPDF de la page indiquée
(`citation_dans_le_document: true` partout). 203 faits portent un `station_id` du modèle ; les autres sont hors
modèle (grande banlieue RER B, Massy, Versailles) ou portent sur un tronçon (tunnel, viaduc). Aucune cote NGF,
aucune altitude, aucune profondeur chiffrée en mètres n'existe dans ce lot, en dehors des classes du livret L12.
Images de pages rendues hors dépôt (scratchpad), rien n'est recopié.

## Par document

| Document (source_id) | Pages lues | Faits | Contenu utile |
|---|---|---|---|
| Livret accessibilité L12 (`apport_ratp_livrets_accessibilite_l4_l5_l7_l11_l12_l13`) | 37 p., texte de toutes ; images p. 10, 24, 35 | 91 | Le fichier ne contient que la **ligne 12** (le titre du registre annonce L4, 5, 7, 11, 12, 13 : faux). Classes de profondeur, escaliers/escalators, ascenseurs, quais en courbe, accès avec agent. |
| Livret RER B par station (`apport_ratp_livret_rer_b_par_station`) | 53 p., texte de toutes ; images p. 10, 22 | 111 | Même structure que L12, **sans classe de profondeur**. 31 gares RATP (escaliers/escalators, ascenseurs, accès), 16 gares SNCF (seulement « Présence d'ascenseur », confiance 0,6). Robinson et Saint-Rémy : accès de plain-pied au quai. |
| Présentation travaux S1/été 2026 métro-tram (`apport_hdfrzr1l4ev8w8lg…`) | p. 3-33 (texte) | 11 | Interstation Saint-Sulpice / Saint-Placide (L4) **390 ml** ; Saint-Michel L4 : amorces de tunnel en caissons métalliques d'environ **15 ml** de chaque côté, puits d'accès aux quais en caissons ; République L8 : niveau **-1** (salle SA200) et **-2** (couloirs) ; Lourmel voie 3 ; Châtillon-Montrouge escaliers EF031/EF032 et Q1/Q2/Q3. |
| Plan de quartier Paris-Nord 2026 (`apport_2026_arp_w_pn_car_pro_pq_ind_final`) | p. 1 (texte + 2 recadrages) | 10 | Les 9 sorties numérotées de la gare du Nord (cartouche « SORTIES ») ; gare routière au **niveau +1**. |
| Comité de ligne RER E 06/2026 (`apport_idfm_comite_ligne_rer_e_2026_06`) | p. 5-33 (texte) | 9 | Rosny-Bois-Perrier : passage souterrain, 4 voies ; Le Raincy : hall sous les voies et quais (ponts-rails) ; projets : salle d'échange souterraine de Val-de-Fontenay sous RER E et A86 (2034), liaison bipôle Est-Nord, ascenseurs du Raincy, accès Nord de Bondy. |
| Comité RER C 2021 (`apport_f5f965d3…`) | p. 6-14 | 6 | Tranchée couverte Invalides/Alma ; voie 3 bétonnée à Invalides ; ouvrage franchissant la Seine entre Kennedy et Champ de Mars ; **tunnel voûté RER C sous le T3b** à Porte de Clichy ; tranchée St-Bernard (Austerlitz - St-Michel) ; ponts-rails RER B et C à Massy-Verrières. |
| Comité RER C 10/2026 (`apport_v7fltyxreacwq0vp…`) | p. 6-62 (repérage par mots-clés) | 6 | Issy : quais allongés rouverts le 23/08/2026 ; Grésillons : passage souterrain ripé sous les voies (projet) ; Orly-Ville : passage souterrain existant, 2 ascenseurs à venir ; Massy-Verrières, Versailles-Chantiers (projets). |
| Comité RER C et V 05/2026 (`apport_lemis54htqnyjqsu…`) | p. 6-19 | 4 | **RER C sous les 13 voies de Saint-Lazare** (viaduc des Souverains, 80 m) ; tunnel intramuros St-Michel - St-Ouen (13 gares) ; tunnel Austerlitz - St-Michel. |
| SD RER A 2012 (`apport_5960492d…`) | p. 10-63 (texte) ; images p. 59, 60, 61 | 5 | Schémas de voies (non à l'échelle) : **La Défense 4 voies (1, A, B, 2) et 2 quais centraux**, trottoir de manœuvre ; Étoile 2 voies, 2 quais latéraux ; Val-de-Fontenay 2 voies, 2 quais latéraux ; Nanterre-Préfecture limite RATP/SNCF. |
| Tripôle Lyon-Bercy-Austerlitz 2018 (`apport_idfm_depliant_concertation_tripole`) | p. 1-2 | 5 | Salle d'échanges et tunnel Van Gogh à Gare de Lyon ; correspondance RER C - M5/M10 à Austerlitz ; liaisons de surface entre les trois gares. Rien de chiffré. |
| Dossier de presse Austerlitz 2024 (`apport_sncf_gc_book_press_austerlitz_2024`) | p. 3-8 | 3 | Grande halle (surface) : portée **52 m**, longueur **280 m** ; nouvelles circulations verticales (projet). |
| Comité travaux RER A 10/2026 (`apport_idfm_comite_travaux_rer_a_oct2026`) | p. 1-19 (sommaire de toutes) | 3 | Val-de-Fontenay : accès en tête du quai 2 ouvert le 24/08/2026, passage sous voies posé (ouverture mi-2029) ; Nation : plancher de 7 000 m² sous la voûte (ordre de grandeur seulement). |
| Comité travaux RER A 05/2026 (`apport_idfm_comite_travaux_rer_a_20260518_presentation`) | p. 1-29 (sommaire de toutes), image p. 13 | 2 | Nation sous voûte ; passage sous voies SNCF vers le RER E à Val-de-Fontenay (projet). Le reste porte sur le calendrier. |

## Faits les plus utiles

- **Profondeurs, livret L12 (classes, pas des mesures)** : seuils p. 35 : « peu profonde », dénivelé rue-quai
  < 6 m ; « moyenne », de 6 à 7,5 m ; « très profonde », > 7,5 m. Le livret ne donne la classe que pour les
  stations sans escalator : Saint-Georges peu profonde (≤ 6 m) ; Assemblée Nationale, Falguière, Pasteur,
  Volontaires moyennes (6 à 7,5 m) ; Rennes très profonde (≥ 7,5 m, « équivalent 3 à 4 étages »). Chaque plage
  est écrite en deux faits, chacun avec sa `bound`.
- **Ordre vertical** : RER C sous les voies de Saint-Lazare (Souverains) ; RER C voûté sous le T3b à Porte de
  Clichy ; hall du Raincy sous les voies ; projets de Val-de-Fontenay (sous RER E et A86) et des Grésillons
  (sous RER C).
- **Niveaux** : République L8 (-1 salle SA200, -2 couloirs) ; gare routière de Paris-Nord au niveau +1.
- **Longueurs** : interstation Saint-Sulpice / Saint-Placide 390 m ; amorces de Saint-Michel L4 d'environ
  15 m ; viaduc des Souverains 80 m.

## Doutes et choix

- Les livrets ne donnent ni nombre de marches ni le lien entre un accès et un quai. Seuls sont relevés : escaliers
  fixes seuls ou avec escalators, présence d'ascenseur, quai en courbe, accès cité sous l'icône « Agent RATP ».
  L'absence d'une icône n'est pas relevée comme fait.
- L12 : selon la légende, les ascenseurs signalés ne sont « pas utilisables par les personnes en fauteuil » ;
  c'est noté sans être interprété.
- RER B, gares SNCF : la mention « Présence d'ascenseur » figure sur toutes ces pages, donc confiance 0,6.
- Les schémas du SD RER A 2012 ne sont pas à l'échelle : seule la disposition est lue (`dans: image`). On ne sait
  pas si les communications proposées en 2012 ont été construites.
- Nation : 7 000 m² est la surface d'un plancher d'échafaudage, pas celle de la salle (confiance 0,6).
- État : les ouvrages posés mais fermés au public (passage sous voies de Val-de-Fontenay, passage des Grésillons)
  sont en `project`. Les nouveaux quais de Rosny annoncés pour août 2026 restent en `project`, faute de
  confirmation de leur ouverture.
- Aucun document du lot n'est resté sans lecture. Les documents sans apport de profondeur sont le Tripôle, le
  dossier de presse d'Austerlitz et les deux comités RER A.
