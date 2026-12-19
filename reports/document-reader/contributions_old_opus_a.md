# Lecture Opus, lot « anciens_a » (D-031)

Sortie : `data/interim/document-reader/apports_opus/anciens_a.jsonl` : 32 faits, tous `to_verify`.
Les 32 citations ont été contrôlées : couche texte PyMuPDF pour Le Génie civil 1921, OCR Vision de macOS plus image
pour les Annales 1934 (couche texte Gallica décalée de 3 pages et lacunaire), lecture directe pour les figures.
Les pages ont été rendues dans le scratchpad, aucune image dans le dépôt. Aucun accès réseau.

Règle des anciens repères : les cotes du Génie civil 1921 sont données entre parenthèses, sans repère nommé. Elles sont
relevées telles quelles (champ `datum`), sans conversion en NGF. Seules les différences entre deux cotes de la même
figure (fig. 18) sont reprises, avec `methode = difference_de_cotes`.

## 1. Annales des Ponts et Chaussées 1934, fascicule V (`apport_gallica_annales_ponts_1934_bardout_pont_de_sevres`) : 5 faits
- **Ce fichier ne contient pas l'article Bardout sur la station Pont de Sèvres.** C'est le fascicule V (septembre et
  octobre 1934), dont la table (p. 4 du PDF) est la suivante : signalisation maritime, Travaux de Paris (Fontaine),
  Suppression des fortifications (Boutteville), revêtements à Madagascar, pont sur l'Ardèche, poutre continue,
  bétons vibrés, étanchement des voûtes de tunnels, revue des périodiques. La vue f115 est la p. 274 (pont sur l'Ardèche).
  Le titre et l'adresse donnés par Antigravity sont donc faux. L'article Bardout reste à trouver dans un autre fascicule.
- Pages lues : 4 (table), 20-59 (OCR), 74-91, 156-188 (OCR).
- Faits utiles (Boutteville, p. 235 et 238-239) :
  - Porte de Champerret (M3) : 4 galeries du métro en exploitation sous le passage souterrain routier ; **rail du métro
    abaissé de 20 cm** (en même temps, chaussée relevée de 33 cm, 4 m de hauteur libre). D'où le métro **sous** le
    souterrain routier (déduction, confiance 0,6).
  - Porte de la Villette (M7) : deux galeries en exploitation et une en projet, « à faible profondeur ». Le souterrain
    routier passe au-dessus et **écrête les voûtes** des galeries à voie unique ; la galerie à double voie passe sous
    un ouvrage à trois bow-strings.
- Pas de fait relevé : la Porte Maillot (le profil en long du souterrain routier est « arrêté en conséquence » du
  prolongement de la ligne 1, sans chiffre) ; la liste des 15 prolongements déclarés d'utilité publique et les
  raccordements La Motte-Picquet–Duroc et Duroc–Bienvenue (de la topologie de réseau, sans niveau). La fig. 15
  (p. 234) est légendée « ligne N° 7 bis » sous la Villette ; elle n'est pas cotée et son identification est douteuse,
  je ne l'ai pas relevée comme fait (seulement en note).

## 2. Le Génie civil, t. LXII, n° 2, 9 novembre 1912 (`apport_le_genie_civil_t62_n02_1912_bpt6k64898517`) : 0 fait
- Sommaire lu (OCR p. 3) et planche-contact des 22 pages. Le numéro traite du Salon de l'aéronautique, d'essais des
  matériaux, du gaz d'huile des gares de Berlin (planche II), des explosifs militaires et d'ozonisateurs.
  **Rien sur le métro.** La piste « ligne 7, Porte de la Villette / Riquet » était fausse.

## 3. Le Génie civil, t. LXXVIII, n° 13, 26 mars 1921, Biette, 2e partie (`apport_le_genie_civil_t78_n13_1921_bpt6k6490073j`) : 26 faits
- Pages lues : 3 (sommaire) et 5-9 (pages imprimées 267-271), texte et figures 13 à 23. Ce n'est pas la planche II
  annoncée : le profil en long de la ligne 9 n'est pas dans ce fichier (il doit être dans la 1re partie, n° 12 du
  19 mars 1921).
- Les plus utiles :
  - **Croisement du boulevard Haussmann (fig. 18, 19, 20)** : sol du boulevard Haussmann (31,97), rail de la ligne 3
    (25,33), rail de la ligne 9 (20,109), rail du Nord-Sud (15,60), cote probable de l'eau (21,35). Différences sur la
    fig. 18 : rail de la ligne 3 à **6,64 m** sous le sol, ligne 9 à **11,86 m**, Nord-Sud à **16,37 m** ; ligne 3
    5,22 m au-dessus de la ligne 9, ligne 9 4,51 m au-dessus du Nord-Sud. L'ordre vertical est confirmé par le texte :
    la ligne 9 passe sous la ligne 3, ses deux souterrains à voie unique ont des voûtes liées au radier de la ligne 3,
    et elle passe sur le Nord-Sud par des tabliers métalliques.
  - **Collecteur de Clichy (rue de Mogador, fig. 21)** : rail de la ligne 9 (18,69), naissances (20,92) ; le collecteur
    est à 0,80 m au-dessus de l'extrados.
  - **Chaussée d'Antin - La Fayette** : la ligne 9 passe sous la ligne 7, dont les voies sont portées par un tablier
    métallique. La surélévation de 0,25 m n'a duré que le temps du chantier (état `history`).
  - **Alma-Marceau** : rail à plus de 2 m sous la nappe (`bound` minimum) ; voûte en anse de panier de 12,70 m
    d'ouverture et 3,40 m de montée, naissances à 1,20 m au-dessus de l'arc renversé du radier. À l'est, sous la place
    de l'Alma, la ligne passe sous le collecteur Marceau.
  - **Saint-Augustin (abords)** : la ligne passe sous le collecteur d'Asnières ; la cote (23,39) près des naissances est
    peu lisible (confiance 0,5).
- Doutes :
  - « Rail (20,109) » a trois décimales et un « 1 » mal imprimé. La même lecture se répète sur les fig. 18 et 19 ;
    on ne peut pas exclure 20,09.
  - Sur la fig. 21, la cote écrite entre le rail et les naissances est 2,43, alors que la différence des deux cotes
    donne 2,23 : désaccord interne, les deux sont consignés.
  - Les différences de la fig. 18 portent sur une coupe schématique : les croisements de la ligne 3 et du Nord-Sud
    sont à quelques mètres l'un de l'autre, et le sol n'est coté qu'en un point.
  - Repère des cotes non nommé. La cote du sol (31,97) est voisine du sol du modèle à Havre-Caumartin (32,3), mais rien
    n'a été converti.

## 4. Wuhrer 1910, « Abords de la station Place de la Concorde » (`apport_commons_wuhrer_abords_concorde_1910`) : 1 fait
- JPG de 8296 × 9144 px réduit à 1500 px, puis deux zones lues à mi-résolution (Concorde, Madeleine). Plan
  planimétrique au 1:2000, sans profondeur, sans niveau ni ordre vertical. Un seul fait, de type `observation_image`
  sans valeur : la station du Nord-Sud est dessinée à l'angle nord-est de la place, en travers du tracé de la ligne 1
  (rue de Rivoli).
  Apport faible.

## Rattachements et alias
- `station_id` est renseigné seulement quand le lieu est sûr : porte_de_champerret, porte_de_la_villette, alma_marceau,
  chaussee_d_antin_la_fayette, concorde. Les croisements entre stations (boulevard Haussmann, rue de Mogador,
  Saint-Augustin) ont `station_id` vide et le lieu décrit dans `station`.
- Alias rencontrés : « Trocadéro-Opéra » = ligne 9 ; « Chemin de fer Nord-Sud » = ligne 12 ; « Place de
  l'Alma-Marceau » = Alma-Marceau ; « Chambre des Députés » (Wuhrer) = Assemblée nationale.
