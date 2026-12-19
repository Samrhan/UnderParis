# Contrôles de réalisme

Produit par `uv run python -m pipeline.checks`.

| Contrôle | Règle | Violations |
|---|---|---|
| pentes | Pente de chaque segment de voie <= pente maximale de la ligne. | 0 |
| quais_horizontaux | Quais horizontaux ; voies le long d'un quai horizontales (10 cm de tolérance par tronçon). | 0 |
| croisements | Ordre vertical aux croisements conforme à la source retenue, avec la garde exigée. | 0 |
| sol_et_eau | Aérien au-dessus du sol, souterrain sous le sol, tunnels sous le lit de l'eau. | 0 |
| rien_au_dessus_du_relief | Aucun objet souterrain (toutes couches) au-dessus du relief. | 0 |
| profondeurs | Profondeur du rail dans la fourchette sourcée de la famille d'ouvrage, élargie de 20 %. | 0 |
| niveaux_ordonnes | Dans un pôle, les niveaux se superposent dans l'ordre : un niveau plus bas a une altitude plus basse. | 0 |
| couloirs_et_temps | Longueurs de cheminement compatibles avec les temps de correspondance publiés (0,4 à 1,8 m/s). | 0 |
| dimensions | Dimensions des objets dans les fourchettes des gabarits. | 0 |
| etiquettes | Aucune valeur déduite ne passe pour une mesure : toute altitude a une méthode, un sigma, une source ou règle. | 0 |
| catacombes_hors_ouvrages | Le parcours des catacombes ne coupe en volume ni voie, ni quai, ni couloir, ni salle du réseau. | 0 |

Ordres verticaux d'OSM abandonnés car intenables (exceptions listées) : 2.

