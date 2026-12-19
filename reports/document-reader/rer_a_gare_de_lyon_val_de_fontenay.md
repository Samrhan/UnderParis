# Lecteur de documents, lot `rer_a_gare_de_lyon_val_de_fontenay`

Lecture : 2026-12-13. Aucune requête réseau ; documents déjà dans `data/raw/docs/` (lot Documentaliste `rer_a`).
Pages rendues à 200 dpi (zooms à 300 dpi sur la figure AREP) dans le dossier temporaire de la session, hors dépôt :
aucune image de page n'est versionnée. Documents sous droits : seuls des faits sont repris, aucun tracé.

Livrables :
- `data/interim/document-reader/rer_a_gare_de_lyon_val_de_fontenay.jsonl` : 24 faits (Gare de Lyon 13, Val de Fontenay 11).
  Champ `quote_in_layer_text` : vrai pour 14 citations (vérifiées automatiquement dans le texte de la page) ;
  les 10 autres sont des étiquettes lues sur image (`citation_lue_sur_image: true`).
- `data/interim/document-reader/rer_a_gare_de_lyon_val_de_fontenay_entites.yaml` : 14 entités proposées.

## Documents lus

| source | pages lues | apport |
|---|---|---|
| `sncfgc_casparcas_aile_bercy_gdl_2023` (37 p.) | toutes en texte ; en image p. 4, 26, 27, 28, 34 | niveaux, coupe et axonométrie AREP |
| `vdm_ep_pole_vdf_plans_parcellaires` (9 p.) | toutes en texte ; en image p. 5, 6, 9 | 56,80 m Lallemand, quai 2, coupe A-A' |
| `fontenay_pem_vdf_plan_general_travaux` (8 p.) | toutes ; en image p. 4, 5, 6 | PASO, débouchés, liaisons (plan seulement) |

## 1. Gare de Lyon : les numéros de niveau sont-ils des altitudes ?

**Réponse : le document ne le prouve pas.** Aucune unité, aucune mention « NGF », « altitude » ou « cote » n'accompagne
les numéros 17, 21, 26, 30, 33, 38, ni dans le texte (p. 2, 3, 4, 5), ni sur la coupe et l'axonométrie AREP (p. 26), ni sur
les plans N38 et N33 (p. 27-28). Aucune altitude de la rue de Bercy ni des quais n'est écrite. La seule « altitude » du
document (p. 6, PPRI) n'a pas de valeur. On ne peut donc pas s'en servir comme point d'appui.

Ce qui va dans le sens « altitudes en mètres », sans le prouver : les numéros croissent vers le haut ; N33 = rue de Bercy et
N38 = quais de surface, écart de 5, plausible pour la surélévation des quais ; ordre de grandeur compatible avec le relief.
Ce qui va contre, ou au moins n'aide pas : le tableau p. 4 (relu sur image : c'est bien « 40 m ») donne une « Profondeur du
projet (entre niveaux 38 et 26) » de 40 m, alors que 38 - 26 = 12. Soit cette « profondeur » est horizontale (p. 3 : façade
reculée d'environ 16 m), soit les numéros ne sont pas des mètres. Dans les deux cas, ce tableau n'appuie pas la lecture « altitudes ».
La coupe n'a ni échelle ni cote : aucune mesure n'a été faite dessus.

Ce que montre la coupe (p. 26), de haut en bas :
- **N38** : quais SNCF de surface (voies M et L dessinées) et dalle de l'allée de Bercy (texte p. 2 et p. 3 : « au niveau des quais ») ;
- **N33** : rue de Bercy (ligne tiretée au niveau de la chaussée, bus dessinés ; texte p. 2) ;
- un « NIVEAU TECHNIQUE » juste sous N33, puis **N30** (« galerie technique » p. 2, « Galerie Mixte » sur la figure) ;
- **N26** : salle d'échanges RATP (texte p. 5 et légende de la figure) ;
- sous la salle d'échanges, un étage de quais étiqueté « RER » (l'axonométrie dit « RER D », deux plateaux) ;
- au plus bas, un étage de quais « RER A » ;
- **ligne 14** : tunnel sur le côté (côté rue de Bercy), à peu près à hauteur de l'étage RER D, sous la salle d'échanges ;
  l'axonométrie place le plateau « Métro 14 » entre la salle d'échange et le RER D. Les deux sont gardés : M14 sous N26 et
  au-dessus du RER A, sans plus ;
- **ligne 1** : pas dessinée ; seuls des pictogrammes d'accès « M 1 » (galerie Diderot) aux niveaux hauts de l'axonométrie.

**N21 et N17 ne figurent sur aucune figure.** L'attribution N21 = RER D et N17 = RER A n'est écrite nulle part : c'est une
déduction par élimination, et elle suppose en plus la lecture « altitudes ».

## 2. Val de Fontenay

- **Seule altitude écrite : 56,80 m, nivellement Lallemand** (titre de la planche 4, p. 5 : « PLAN DU TREFONDS JUSQU'AU NIVEAU
  56.80m » ; même planche : « L'altitude indiquée est définie dans le système de nivellement Lallemand. »). Non convertie.
  Note seulement : l'écart usuel entre Lallemand orthométrique et NGF-IGN69 en Île-de-France est de quelques décimètres
  (ordre 0,3 m souvent cité), à prendre localement sur la grille IGN ; non appliqué.
- **Ce que désigne 56,80** : la coupe A-A' (p. 9) montre le tréfonds PC0 (le même PC0 de 140 m² que la planche 4) sous la dalle
  basse du 2e sous-sol de l'immeuble, et « Sans limitation de profondeur » vers le bas. 56,80 est donc la limite **haute** du
  tréfonds, à peu près sous le plancher du 2e sous-sol : c'est une limite de volume juridique, pas un quai ni un rail.
- **Quai 2 du RER A** (direction Paris) : sur le plan du 2e sous-sol (p. 6), il longe le bord nord de l'immeuble, le long de
  l'avenue du Val de Fontenay. Sur la coupe, son sol est dessiné à peu près au niveau du plancher du 2e sous-sol, deux niveaux
  sous l'avenue, juste au-dessus de la limite 56,80 L. Lire « quai vers 57 m Lallemand, à une épaisseur de dalle près » est
  une **interprétation** : aucune cote de quai ni de rail n'est écrite, la coupe est dite schématique, et aucune mesure n'a été
  faite dessus.
- Accès Ouest : emprise PC1 de 28 m² entre le quai 2 et le 2e sous-sol (p. 6).
- Plan général Egis 2020 (p. 4-6) : deux quais latéraux RER A, PASO Nord perpendiculaire aux voies, PASO Nord-Sud, débouchés
  Ouest (avenue des Olympiades), Nord-Est (Péripôle), Sud-Est (allée des Sablons), liaisons quais RER A - RER E, liaison vers
  la M1 et la M15. Le plan montre la position en plan du croisement RER A / RER E, pas l'ordre vertical : ce dernier vient de
  l'avis de l'Ae (campagne_rer_a_001 à 003). **Aucun niveau ni largeur dans ce document.**
- Largeurs : aucune largeur de quai ni de passage n'est écrite dans les trois documents lus ici ; restent 3,25 m (quais RER A,
  partie ouest), 5,30 m (quai RER E) et 8 m (PASO projetés) de l'avis de l'Ae, non relu dans ce lot.

## Point d'appui : quai ou rail coté, objet clair, repère dit ?

| station | ligne | point d'appui ? |
|---|---|---|
| Gare de Lyon | RER A | **non** : niveau 17 seulement par élimination, sans unité ni repère écrits |
| Gare de Lyon | RER D | **non** : même raison (niveau 21) |
| Gare de Lyon | M14 | **non** : position relative seulement (sous N26, au-dessus du RER A) |
| Gare de Lyon | M1 | **non** : absente de la coupe |
| Gare de Lyon | salle d'échanges | **non** : « niveau 26 » sans unité ni repère |
| Val de Fontenay | RER A | **non, au mieux un candidat faible** : la seule cote (56,80 m Lallemand) est la limite haute d'un tréfonds ; le quai est à peu près à ce niveau sur une coupe schématique. Si le modèle veut s'en servir : méthode au plus `floor_level_converted` (D-015), sigma d'au moins 1 m plus la conversion de repère, et confirmation du Vérificateur au préalable |
| Val de Fontenay | RER E | **non** : aucune cote |

## Lot Documentaliste : confirmations et corrections

- Confirmés : campagne_rer_a_020, 022, 023, 024, 026 (Gare de Lyon) ; 014 (quai 2) ; 001 (cohérent avec le plan).
- **campagne_rer_a_021** : la citation est exacte, mais l'unité « niveau (probablement m NGF) » n'a aucun appui écrit ; la valeur
  est un numéro de niveau.
- **campagne_rer_a_013** : « limite basse du plan de tréfonds » est faux : 56,80 est la limite haute du tréfonds (le tréfonds va
  vers le bas « sans limitation de profondeur »). Reste vrai : ce n'est pas le quai.
- **campagne_rer_a_015** : la phrase citée (nivellement Lallemand) est sur la planche 4 (page 5), pas sur la coupe A-A' (page 9),
  qui ne porte aucune altitude.
- Valeur « 40 m » (p. 4) : relue sur image, c'est bien 40 m ; voir plus haut.

## Doutes et choix consignés

- Sigma des numéros de niveau : 0,5 (résolution), unité `number_floor_level` ; ce n'est pas une grandeur physique.
- Sigma de 56,80 : 0,005 pour la limite juridique elle-même ; tout usage pour un objet physique demande un sigma propre.
- Étiquette « Accès Métro 1 Galerie Diderot » lue sur une image très floue : confiance 0,45.
- Faits d'observation sans valeur (règle 2) ; citation = légende de la figure quand l'étiquette ne prouve pas seule le fait.
- Aucune entité de `ENTITIES.yaml` ne convient : `entities` vides, 14 entités proposées avec `station_id` de l'état de campagne.
- Le document ne dit pas quel dossier donnerait la correspondance niveau / altitude ; le dossier de concertation SNCF G&C
  (déjà sur la liste à télécharger du Documentaliste) reste la meilleure piste.
