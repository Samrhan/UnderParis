# Catacombes de Paris : parcours de visite public, extraction OSM et faits textuels

Cartographe OSM, 2026-12-14. Périmètre : seulement l'ossuaire municipal ouvert au public. Le réseau non ouvert
au public est hors projet : aucun tracé n'en a été cherché ni gardé.

## 1. Extraction OpenStreetMap

Module rejouable : `uv run python -m pipeline.adapters.osm_catacombs` (il lit le cache s'il existe, sinon fait une
seule requête par `pipeline.adapters.overpass` : verrou, délai de 20 s, empreinte).

| Brut (`data/raw/osm/`) | Contenu | SHA-256 |
|---|---|---|
| `catacombes_regard_comptes` | premier regard : `out count` par catégorie (sans géométrie ni nom) | voir `.json.sha256` |
| `catacombes_parcours` | requête principale, rayon 800 m autour de 48,8338 N 2,3324 E, `out body geom` | voir `.json.sha256` |

Ce que la requête demande : `tourism=attraction|museum`, `historic=*`, nom contenant « catacomb » ou « ossuaire »,
chemins `highway=footway|steps|corridor|path|elevator` avec `tunnel`, objets `indoor=*`, `layer<0`, `level<0`.
Pour les entrées, seulement celles à moins de 200 m des objets nommés Catacombes ou Ossuaire, car le rayon compte
environ 1 800 portes d'immeubles. Données OSM datées du 2026-12-14T11:09Z. 689 éléments rendus.

Exclusion du réseau non public : la requête retire d'avance de la réponse les chemins souterrains à accès
`no|private`. Ils sont seulement comptés (`out count`) : **4 chemins**, ni géométrie ni nom dans le brut. Un autre
site souterrain (un point, visite sur rendez-vous) ne fait pas partie de l'ossuaire : il est compté et non retenu.

Sortie utile : `data/interim/catacombs/osm_objects.jsonl`, 17 objets au schéma du Cartographe
(`osm_type, osm_id, tags, geometry, nodes, lot`) avec deux champs de plus, `category` et `distance_anchor_m`.
Les comptes sont dans `data/interim/catacombs/osm_audit.json`.

| Classe | Nb | Objets OSM |
|---|---|---|
| parcours_public | 3 | node 493870538 `tourism=museum` « Catacombes de Paris » (1 av. du Colonel-Henri-Rol-Tanguy, `wheelchair=no`) ; node 6496084588 `entrance=main` à la même adresse ; node 4816418121 `tourism=attraction` « Sortie des Catacombes » (21 bis av. René-Coty) |
| indice_parcours | 2 | défibrillateurs : node 8004204385 (« local sécurité de l'entrée », `level=0`), node 8004211187 (« sortie », `level=0`) |
| contexte_denfert | 12 | couloirs et accès de la station Denfert-Rochereau à moins de 150 m de l'entrée : ways 32216216, 32216217, 32216219 (`layer=-2`) ; 1446829547, 1446829548 (`layer=-1`) ; 365465755, 365466425, 548239436 (escalier, `level=-1;0`) ; ascenseurs 3694786684, 3694786692 ; accès 929179137, 3694768615 |

Ce qui n'est pas retenu, compté seulement : 135 objets `historic`, 429 entrées d'immeubles, 23 voies ferrées
souterraines (M4, M6, M13, RER B), 10 chemins souterrains plus loin (couloirs de stations éclairés, sans lien avec
l'ossuaire) et 60 autres objets `indoor` ou `layer<0` (câbles RTE, aqueduc Médicis, défibrillateurs).

## 2. Audit : le parcours de visite est-il tracé ?

**Non.** OpenStreetMap ne contient aucun chemin du parcours public.

- Chemins tracés : 0. Longueur tracée : 0 m. Escaliers : 0. Aucun `level` ni `layer`. Aucune continuité entre
  l'entrée et la sortie.
- Seuls existent trois points : le musée, la porte d'entrée et la sortie. Les relier en ligne droite donne
  **497 m** (distance déduite avec pyproj, pas une mesure du parcours).
- Le musée est un simple point, sans contour du pavillon.
- Incohérence notée : le way 1446829548 (couloir de la station, `layer=-1`) porte la note
  « Corriger la destination du tunnel vers les plateforme du métro ». Elle concerne le métro, pas l'ossuaire.
- Écart avec la demande : la sortie n'est **plus rue Rémy-Dumoncel**. Elle s'y trouvait jusqu'en 2017. Elle est
  aujourd'hui au **21 bis avenue René-Coty**, ce que disent OSM, le site officiel et Wikipédia. La galerie à 18 m
  sous la rue Rémy-Dumoncel fait toujours partie de la visite, côté sortie.

## 3. Faits textuels (`data/interim/catacombs/facts.jsonl`, 24 faits)

Ils sont au schéma des lots du Documentaliste. Toutes les preuves sont des textes. Toutes les citations font
12 mots au plus et ont été retrouvées mot pour mot dans le `page.txt` de leur source. Les entités sont seulement
proposées (`proposed_entities`) : `cat_parcours_public`, `cat_escalier_descente`, `cat_escalier_remontee`,
`cat_pavillon_entree`, `cat_pavillon_sortie`, `cat_galerie_fontis_remy_dumoncel`, `cat_ossuaire`,
`cat_ancienne_sortie_remy_dumoncel`. Elles ne sont pas encore dans ENTITES.yaml.

| Grandeur | Valeurs publiées | Sources | Proposition de consolidation |
|---|---|---|---|
| Profondeur du parcours | 20 m (× 3), escalier d'entrée « vingt mètres plus bas » | site officiel, paris.fr (« sous l'avenue du Colonel Rol-Tanguy »), Wikipédia | 20 m, sigma 2 m (valeur ronde ; objet mesuré et surface de référence non précisés) |
| Galerie sous la rue Rémy-Dumoncel | 18 m | Wikipédia | fait local, côté sortie ; à ne pas fondre avec les 20 m |
| Marches à la descente | 131 (site officiel, × 2) ; 130 (paris.fr, Wikipédia) | 4 | médiane 130,5, sigma 1 (règle des désaccords) |
| Marches à la remontée | 112 | site officiel, paris.fr, Wikipédia | 112 ± 0,5 |
| Longueur du parcours | 1,5 km (site officiel, paris.fr 2026) ; 1,7 km et 2 km (Wikipédia, état incertain) | 4 | la règle donne une médiane d'environ 1,6 km, sigma 250 m ; je conseille 1 500 m (source officielle, parcours de 2026) |
| Entrée vers sortie | « près de 700 mètres » | site officiel | probablement le trajet à pied en surface ; la ligne droite fait 497 m |
| Superficie de l'ossuaire | 11 000 m² | paris.fr | |
| Altitude NGF écrite | **aucune** | | à déduire : relief à l'entrée et à la sortie, moins 20 m |

Contexte daté : les Catacombes ont **rouvert le 8 avril 2026 avec un nouveau parcours** (paris.fr). Les chiffres
de Wikipédia peuvent donc décrire l'ancien parcours. La page publique de l'Inspection générale des carrières sur
paris.fr ne donne rien sur la profondeur ou le parcours de l'ossuaire.

Contrôle déduit, à ne pas prendre pour une mesure : 20 m pour 131 marches donnent 0,153 m par marche, et 20 m pour
112 marches donnent 0,179 m. Les deux valeurs sont plausibles. L'écart peut venir d'un relief différent entre
Denfert et René-Coty ou de paliers en pente : à vérifier par le Modeleur avec le relief.

## 4. Sources et licences

Elles sont déclarées dans `data/interim/new_sources/catacombs.yaml` : 13 pages web et 2 bruts OSM. Pour
chaque page, `data/raw/<id>/page.html` est accompagnée de son `.sha256` et de son `.meta.json`, et
`page.txt` (texte extrait) a son `.sha256`. robots.txt a été lu et autorise tout : catacombes.paris.fr, paris.fr,
fr.wikipedia.org (`/wiki/`).

- OSM : ODbL, republiable.
- Wikipédia : CC BY-SA 4.0, republiable.
- catacombes.paris.fr et paris.fr : licence non précisée, donc **non republiables** comme documents. Les valeurs
  relevées restent des faits cités (D-016).

Je n'ai **pas** régénéré SOURCES.yaml. La commande qui le fait est
`uv run python -m pipeline.export.sources`.

## 5. Ce qu'il faut au Modeleur et au Développeur de la carte

1. **Aucun tracé OSM n'existe pour le parcours.** Une géométrie ne peut être que **supposée**, et il faut
   l'étiqueter ainsi (méthode `heuristic` et tracé supposé). Les points d'ancrage sont :
   - entrée : node 6496084588, avec node 493870538 à côté (surface, `level=0` implicite) ;
   - sortie : node 4816418121 (surface).

   Contraintes pour ce tracé :
   - longueur 1 500 m ± 50 (officielle) ;
   - sens unique ;
   - passage sous l'avenue du Colonel-Henri-Rol-Tanguy au début ;
   - passage sous la rue Rémy-Dumoncel (galerie à 18 m) vers la fin.

   Aucun tracé ne doit être copié de plans non publics, d'axonométries ou de cartometro.
2. **Niveaux** :
   - surface au pavillon d'entrée ;
   - niveau du parcours à environ 20 m sous la surface (sigma 2 m) ;
   - surface à la sortie.

   L'altitude NGF se déduit du relief du projet à chacune des deux extrémités (méthode `interpolated` ou `cited`
   selon le cas, jamais `elevation_document`).
3. **Liaisons verticales** :
   - escalier de descente : 131 marches (130 à 131), dénivelé d'environ 20 m, à l'entrée ;
   - escalier de remontée : 112 marches, à la sortie (escalier plus large depuis 2017).

   Il n'y a pas d'ascenseur : le musée est en `wheelchair=no` et le site dit que l'accès se fait « uniquement par
   un escalier ».
4. **Garde verticale** : les couloirs de la station Denfert-Rochereau (classe `context_denfert`, `layer` -1 et
   -2) sont à 30 à 70 m de l'entrée. Les voies M4, M6 et RER B sont proches. Le parcours, à environ 20 m, est
   probablement sous les couloirs du métro : à contrôler dans l'ordre vertical.
5. **Couche** : les objets relèvent de `quarries` dans la consigne. Une couche `catacombs` distincte ou une
   sous-couche marquée « parcours public » est une décision à prendre (non prise ici).
