# Vérification E : relecture des cotes Hervieu (`relecture_hervieu.jsonl`, 7 lignes)

Contrôle à 100 % (CONSIGNE §12), contexte neuf, sans lancer les tests, sans commit. Le lot comptait 5 lignes au lancement ; les lignes rel_h_006 et rel_h_007, ajoutées en cours de route, sont contrôlées de la même façon.

Les conclusions de `ancrages_d.md` n'ont pas été reprises : chaque chiffre a été relu sur l'image, et chaque mesure à l'échelle a été refaite avec mes propres coordonnées de pixels.

Vues de travail : `<dossier temporaire de session>/verif_rel/`.

## Méthode

- **Tome 1** (fig. 24 et 25) : image JBIG2 à 600 dpi. J'ai tramé la page en niveaux de gris à 600 dpi, puis découpé les zones, tourné les cotes verticales et agrandi au plus proche voisin, sans interpolation. Les traits et graduations sont repérés par analyse de colonnes de pixels (numpy).
- **Tome 2** (fig. 135, 145, 174) : le dessin n'existe que dans un calque JPX d'environ 150 dpi (536×1162 px pour la fig. 135, 760×1168 pour la fig. 145). Je l'ai rendu à 600-1200 dpi. Les petits chiffres (4-5 px dans la source) ne suffisent pas seuls : j'ai recoupé chacun.
- **Recoupements utilisés** :
  - texte OCR djvu ;
  - règle du texte p. 362 (vue 419) : « La face supérieure du quai est placée à 0,85 m au-dessus des rails, comme dans les autres stations » ;
  - mesure à l'échelle des hauteurs ;
  - double occurrence d'une même cote sur la figure ;
  - profondeur sous le `ground` de `rail_stations.parquet`.

## Résultats

| id | objet | lot | relu | recoupement | profondeur / sol IGN | verdict |
|---|---|---|---|---|---|---|
| rel_h_001 | Opéra M3 rail | 29,73 | 29,7? | texte p. 346 « 29,73 » ; quai 30,58 − 0,85 | 6,06 m | accord |
| rel_h_002 | Opéra M3 quai | 30,58 | 30,58 (×2) | 29,73 + 0,85 | 5,21 m | accord |
| rel_h_003 | Sentier M3 rail | 29,63 | 29,?3 | 30,48 − 0,85 | 7,01 m | accord |
| rel_h_004 | Châtelet M1 rail | 28,65 | 28,65 (×2 bornes du palier) | forme du « 6 » = celle de 22,69 (texte) ; échelle 28,50-28,51 | 7,31 m | accord |
| rel_h_005 | Gambetta M3bis rail | 75,27 | 75,27 (×2) | coupe commune aux deux demi-stations ; Wikipédia | 11,91 m | accord |
| rel_h_006 | Concorde M1 rail | 27,38 | 27,3(8) | échelle 27,25-27,34 | 5,86 m | accord, sigma → 0,15 |
| rel_h_007 | Sentier M3 quai | 30,48 | 30,48 (×2, net) | 29,63 + 0,85 | 6,16 m | accord |

Mesures à l'échelle (600 dpi) :
- **Fig. 24** :
  - échelle : 79,5 px/m ;
  - plan 10,00 au dernier trait du cartouche (y = 3707) ;
  - contrôle : le rail du point bas sous le collecteur Sébastopol donne 22,70, contre 22,69 dans le texte (p. 90) ;
  - rail de la station du Châtelet : 28,51.
- **Fig. 25** :
  - échelle : 79,85 px/m ;
  - plan à y = 3637 ;
  - point bas : 21,82, contre 21,73 dans le texte ;
  - rail de la station de la Concorde : 27,34, ou 27,25 par différence au point bas.
- **Bilan** : le dessin est fidèle à environ 0,1-0,15 m près. La mesure tranche des erreurs de 0,4 m ou plus (comme la lecture 28,15 du lot rejeté), pas un dernier chiffre.

## Points demandés

- **Opéra, « était prévu »** :
  - la phrase (p. 346) pose le problème du croisement avec le collecteur de Clichy (rues Auber et Scribe) ;
  - la solution décrite ensuite (voûte du collecteur coupée et remplacée par un plancher métallique « sur lequel reposerait directement le chemin de fer ») sert précisément à garder ce niveau de rail ;
  - la fig. 135, plan de la station telle qu'établie, porte la même cote « Rail (29.73) » dans la station.
  - Conclusion : la cote vaut pour la station Opéra M3 construite, pas seulement pour un projet. Le croisement est à l'extrémité ouest de la station, sur le même palier.
- **Gambetta** :
  - la fig. 174 est une coupe type commune aux deux demi-stations (largeurs de quai 4,20 pour l'arrivée et 4,08 pour le départ) ; elle porte une seule cote de rail, 75,27, lue sous chaque rail ;
  - le départ était sous l'avenue Gambetta. Selon Wikipédia (pages en cache), c'est la demi-station nord ou nord-est, le « quai départ », qui est devenue en 1971 le terminus 3 bis ; l'autre a été supprimée et les quais M3 de 1969 sont neufs ;
  - aucune mention d'un changement de niveau en 1969-1971 ; le quai central entre deux voies existait déjà ;
  - rattachement à M3bis correct ; la cote ne doit pas servir pour M3. Le sigma de 0,5 m est gardé : il couvre la coupe type et l'incertitude sur les travaux de 1969-1971.
- **Profondeurs** : toutes entre 5,2 et 11,9 m, dans la plage attendue. Le sol écrit à Opéra (35,54) est à 0,25 m de l'IGN, ce qui est cohérent avec l'étiquette « nivellement de l'époque (non converti) ».

## Taux de désaccord

**0 / 7 = 0 %. Lot accepté.**
- Aucun fait à retirer.
- Correction proposée : rel_h_006, sigma 0,10 → 0,15, parce que le dernier chiffre est incertain et que la mesure tombe 0,04 à 0,13 m plus bas que la cote.

## Doutes et choix

- Pour les chiffres des fig. 135 et 145 (tome 2), l'image seule ne permet pas d'exclure 29,78 ou 29,68 pour les rails. Chaque valeur retenue repose sur un recoupement indépendant (texte ou quai lisible + 0,85 m), et non sur la lecture seule.
- Concorde : la valeur de gauche du palier est illisible et celle de droite hésite entre 27,35 et 27,38. J'ai pris l'accord, car tous les candidats tiennent dans le sigma élargi.
- Aucune source inaccessible. Aucun téléchargement.
