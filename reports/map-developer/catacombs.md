# Carte : couche « Catacombes (parcours public) »

Date : 2026-12-14. Lot : catacombes. Données : `viewer/public/data/layers/catacombs.json` (export existant, non rejoué).

## Ce qui a été fait

- `viewer/src/data.ts` : couche `catacombs` dans `LAYERS`, libellé « Catacombes (parcours public) », couleur
  ivoire [226, 214, 186]. `state.ts` : allumée par défaut dans les trois modes. `layers3d.ts` : `stats` construit
  depuis `LAYERS` (`emptyStats()`), plus de liste recopiée.
- Rendu : tous les objets de la couche prennent la couleur de la couche (la galerie, de type `tunnel`, ne prend plus le
  vert des tunnels de liaison). Traits de la couche dans une couche deck.gl à part (`lignes-reperes`), largeur minimale
  3,5 px (ensemble) et 4 px (station, voies). Objets `sup` pâles (alpha 0,6) comme ailleurs.
- Choix 1 : la galerie est dessinée en trait seul, sans boîte de section (1,5 × 1,9 m translucide, elle couvrait le trait
  et l'éteignait). Les deux puits d'escalier gardent leur colonne.
- Choix 2 : en mode station, les objets des catacombes ne sont pas « voisinage estompé » (ils ne sont rattachés à
  aucune station ; la galerie de 585 m sortait presque entière du rayon d'atténuation de 260 m). Ils restent soumis à la
  case « contexte ».
- Infobulle (`main.ts`) : rubrique « Ce qu'on sait » au lieu de « Texte publié » ; « Marches » (nombre et sens, relevés
  dans `doc`) ; « Tracé » : « supposé — parcours réel d'environ 1,5 km, tracé non connu » (longueur relevée dans `doc`) ;
  mention finale « tracé supposé : parcours réel d'environ 1,5 km, tracé non connu » pour la galerie, « puits supposé :
  forme et emprise non connues » pour les escaliers. Aucun chiffre fixé dans le code.
- Légende (`panel.ts`) : « catacombes, parcours public : tracé supposé, niveau écrit ».
- `viewer/scripts/captures.mjs` : couche ajoutée au contrôle ; capture `reports/captures/catacombs.png` (mode station,
  Denfert-Rochereau, vue oblique depuis le sud-sud-ouest, sans survol).

## Volumes

- `reports/viewer_check.json` : catacombes = 3 objets rendus (mode ensemble), 0 erreur dans les trois modes.

## Doutes

- La galerie croise le M4 (environ 13 m sous l'axe de la voie) et le RER B (environ 14 m sous l'axe, au sommet 14),
  puis longe le RER B à 10-12 m à l'ouest en plan, 14 à 19 m plus bas, le long de l'avenue René-Coty. Tracé supposé.
- Les deux accès (porte d'entrée, porte de sortie) ne sont pas encore exportés (registre des sources à régénérer).
