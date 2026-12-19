# Lot apport_avp_l14n_livret2_a : AVP lignes 14 Nord, 16, 17 Sud, livret 2, pages 1 à 194

Source : `apport_170616_avp_du_maitre_d_ouvrage_lignes_14_sud_livret_2_1_194` (Société du Grand Paris, avant-projet du
maître d'ouvrage, 16 juin 2017), fichier déposé par l'utilisateur, lu en place sans le modifier. Document sous droits :
seuls des faits avec citation courte sont extraits. Tout est en état `projected`, sauf ce que le texte décrit comme existant
(gares RER B actuelles), noté `existing`. Aucune requête réseau, aucun téléchargement.

## Constat principal

**Cette moitié du livret ne contient aucune gare de la ligne 14 Nord.** Le sommaire (p. 3) range les gares dans
l'ordre de la ligne 16 depuis Noisy-Champs ; Saint-Denis Pleyel commence p. 333 (seconde moitié). Pont Cardinet,
Porte de Clichy, Saint-Ouen, Mairie de Saint-Ouen et les correspondances avec la ligne 13 ou le RER C n'y sont pas
décrites : le mot « Cardinet » ou « Clichy » (hors Clichy-Montfermeil) n'apparaît nulle part dans la couche texte des
194 pages. Les gares de cette moitié qui touchent le modèle sont **Sevran-Livry** et **Sevran-Beaudottes**, en
correspondance avec des gares RER B existantes présentes dans `stations_modele.txt`.

## Table des matières réelle (pages du PDF = pages imprimées)

| Pages | Contenu | Traitement |
|---|---|---|
| 1-3 | Couverture, sommaire général, sommaire du livret | texte |
| 4-34 | 4.1.1 Présentation générale des gares (référentiel, accessibilité, dimensionnement, ERP, sûreté, intermodalité) | texte (4-7, 13-16 lus en entier ; 17-34 balayés par mots clés, 18, 20-22, 24, 26, 27 lus) |
| 35-39 | 4.1.2 Gare de Noisy-Champs | hors modèle, texte extrait seulement |
| 40-77 | 4.1.3 Gare de Chelles | hors modèle, texte extrait seulement |
| 78-119 | 4.1.4 Gare de Clichy-Montfermeil | hors modèle, texte extrait seulement |
| 120-148 | 4.1.5 Gare de Sevran-Livry (L16 + RER B) | texte lu en entier ; images 128, 141, 144 |
| 149-184 | 4.1.6 Gare de Sevran-Beaudottes (L16 + RER B) | texte lu en entier ; images 159, 177 |
| 185-194 | 4.1.7 Gare d'Aulnay (début ; suite dans la seconde moitié) | hors modèle, texte lu |

Gares hors modèle, réglées en une ligne, sans faits :
- Noisy-Champs, p. 35-39 (RER A noisy_champs absente de la liste du modèle).
- Chelles, p. 40-77.
- Clichy-Montfermeil, p. 78-119 (correspondance T4 seulement).
- Aulnay (gare L16 sur l'ex-RN2, sans lien avec la gare RER B aulnay_sous_bois), p. 185-194 ; elle porte des niveaux NGF
  écrits p. 193 (RDC 57,82 ; mezzanine 50,46 ; quais 43,10) si le modèle l'intègre un jour.

## Pages

- Lues en image (200 dpi, regardées) : 128, 141, 144, 159, 177.
- Mises en image mais non regardées (texte suffisant) : 18, 122, 126, 127, 131, 143, 157, 158, 163, 164, 176.
- Lues en texte en entier : 2-7, 13-16, 18, 20-22, 24, 26, 27, 120-194.
- Texte extrait mais seulement balayé par mots clés (cotes, NGF, profondeur, noms de gares) : 8-12, 17, 19, 23, 25, 28-119.
- Non lues : aucune page n'est restée sans extraction de texte ; les figures des pages 35-119 (gares hors modèle) n'ont pas été regardées.

## Volumes

68 faits dans `data/interim/document-reader/apport_avp_l14n_livret2_a.jsonl` : 7 de présentation générale,
3 sur Saint-Denis Pleyel (ERP unique pour quatre lignes, quai central, correspondance avec le RER D par un
franchissement), 29 sur Sevran-Livry, 29 sur Sevran-Beaudottes. 11 entités proposées dans
`data/interim/document-reader/apport_avp_l14n_livret2_a_entites.yaml`. Tous les faits portent `republiable: non`.

## Cotes utiles au modèle

Sevran-Livry (gare RER B en surface, gare L16 profonde, repère NGF écrit) :
- L16 : hall 57,15 ; N-1 échange 50,70 ; N-2 43,90 (figure p. 128 seulement) ; quais 36,87 m NGF (p. 127, p. 128).
- RER B existant : quais entre 56,25 et 57,67 m NGF (p. 122) ; Figure 21 (p. 141, repère non écrit) : quai 1 56.75, quai 2 57.32, quai 3 57.6, rue 55.7.
- Passage sous voies existant 52,92 m NGF (p. 122, p. 131) ; nouveau passage souterrain 50,70 m NGF (p. 127) ; coupe p. 144 : 50.9 au fond côté nord.
- Correspondance RER B : 4 min 12 s ; escalier fixe de 2,22 m (calcul) entre le passage existant et le N-1.

Sevran-Beaudottes (gare RER B souterraine en ouvrage cadre) :
- L16 : N0 56,30 ; N-1 49,40 ; N-2 42,76 ; N-3 37,51 ; N-4 32,61 ; quais 26,81 m NGF (texte p. 158). La Figure 10
  (p. 159) donne 43,20 ; 37,90 ; 32,95 ; 27,15 : écart constant de 0,34 à 0,44 m (deux versions ou niveaux bruts et
  finis). Les deux valeurs sont gardées (règle de la section 5) ; médiane des quais : 26,98 m NGF.
- RER B existant : quais « Niveau S1 – 49,0 m NGF » (p. 152). La p. 177 donne le radier du passage sous voies à 42.38,
  7,72 m sous les quais et 6,57 m sous le rail : quai ≈ 50,10, rail ≈ 48,95 (calculs). Le 49,0 de la p. 152 est donc
  plus proche du rail que du dessus de quai. Profondeur du rail sous l'entrée (56,30) : environ 7,3 m.
- Correspondance au N-2 : rampe de 11 m à 3,5 % vers le passage SNCF (42,54), passage sous le cadre de 5 m × 40 m
  (hauteur libre ≥ 3,25 m), puits de part et d'autre avec 2 escaliers mécaniques, 1 escalier fixe et 1 ascenseur par quai ; 5 minutes.

## Recoupement avec reports/anchors.md

Aucun ancrage actuel ne porte sur Sevran-Livry, Sevran-Beaudottes ou une gare L16 : rien à confirmer ni à
contredire. Les ancrages de la ligne 14 (Pont Cardinet 16,0 ; Porte de Clichy 5,1 ; Saint-Ouen 11,6 ; Mairie de
Saint-Ouen 14,6 ; Saint-Denis Pleyel 9,2 m NGF au rail) ne sont pas recoupables avec cette moitié du livret, qui ne
traite pas ces gares. Seule contrainte générale : « tous les quais à moins de 30 mètres de profondeur » (p. 21), qui vaut
pour Saint-Denis Pleyel. Avec un rail à 9,2 m NGF et un sol vers 33-34 m NGF, l'ancrage actuel de Saint-Denis Pleyel
(profondeur du rail 27,9 m) respecte cette borne.

## Doutes et choix

- p. 127 : le souterrain existant est dit à 59,92 m NGF, contre 52,92 aux p. 122 et 131. Coquille quasi certaine (il serait
  au-dessus du sol) : fait gardé avec une confiance de 0,15, à ne pas utiliser.
- p. 158 : « situés à la cote- 26.81m NGF » : j'ai lu le tiret comme typographique et non comme un signe moins (la figure
  donne +27.15). La même page écrit « RER D » pour le RER B.
- p. 144 : la cote du fond du passage nord est en partie masquée par un dessin. « 50.9 » est lisible, mais pas le
  chiffre suivant : sigma_lecture 0,1.
- Les cotes des figures 21 et 24 (p. 141, 144) ne portent pas de repère écrit. Elles sont notées « repère non écrit »,
  même si le texte de la même section est en NGF.
- Le radier de Sevran-Livry (28,3 m) est une déduction : le radier « repose à la base des sables de Beauchamp », dont le
  sondage donne la base à 28,3 m. Confiance 0,5.
- La règle de sigma (+10 % de la valeur pour l'état projeté) donne environ 5 m sur des altitudes NGF de 50 m. Je l'ai
  appliquée telle quelle. Le champ `sigma_reading` porte l'incertitude propre de la lecture (0,005 à 0,5 m).
- Les champs `entities` sont vides (ENTITES.yaml ne couvre que Châtelet-Les Halles). Les identifiants proposés sont dans
  `proposed_entities`.
- p. 161 : une phrase de travail est restée dans le PDF : « Je ne pas pas graisser les chiffres du tableau comme
  demandé, il s'agit d'une image ». C'est un commentaire de rédaction, sans consigne pour moi. Je le signale seulement.

## Contrôles faits

- Chaque ligne du .jsonl se charge en JSON.
- Chaque citation fait au plus 12 mots. Les citations tirées du texte se retrouvent mot pour mot dans la couche texte
  de la page indiquée (espaces normalisés), vérifiées par script. Les 14 citations tirées des figures
  (`citation_dans_couche_texte: false`) ont été vérifiées à l'œil sur les images.
- Aucun chemin absolu dans les fichiers écrits.

## Non vérifié

- Les figures des gares hors modèle et les plans de masse des gares du modèle (p. 124, 153, 176) n'ont pas été regardés.
- La signification exacte de l'écart entre le texte et la Figure 10 de Sevran-Beaudottes n'est pas établie.

Scripts et textes de travail : `data/interim/document-reader/apport_avp_l14n_livret2_a/` (extraire_texte.py,
rendre_pages.py, faits.py, texte/, pages/).
