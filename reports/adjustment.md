# Ajustement des altitudes du rail

Produit par `uv run python -m pipeline.inference.altitudes`.

- Nœuds : 60251 ; segments : 60595 ; ancrages : 129.
- Croisements en plan : 800 ; ordre vertical par {'layer_osm': 675, 'texte': 50, 'layer_osm_contradictoire': 24, 'indetermine': 20, 'profondeur_type': 20, 'classe_osm': 4, 'retire:layer_osm': 3, 'ancrages': 3, 'retire:profondeur_type': 1}.
- Ordres verticaux retirés car intenables : 4 (reports/crossings_removed.csv).
- Nœuds de tunnel sous l'eau : 183 ({'La Seine': 141, 'Canal Saint-Martin': 25, 'Canal Saint-Denis': 13, "Canal de l'Ourcq": 4}).
- Solveur : solved ; inégalités (nombre, violées de plus de 5 cm, maximum en m) : {'aerien_au_dessus_du_sol': (2613, 0, 3.9541703245049575e-11), 'croisement': (674, 0, 3.944418084600443e-06), 'escaliers_borne': (67, 0, 1.3467484905049787e-09), 'pente': (121190, 0, 8.580094038590502e-07), 'sous_l_eau': (183, 0, 2.8117181471998265e-08), 'sous_le_sol': (34330, 0, 7.409308722117203e-08), 'tranchee_sous_le_sol': (1433, 0, 0.0)}.
- Méthodes (part des nœuds) : {'cite': 0.359, 'interpole': 0.277, 'heuristique': 0.227, 'niveau_converti': 0.128, 'cote_document': 0.009}.
- Incertitude médiane (souterrain) : 3.43 m.
- Validation croisée : {"n_ancrages": 129, "empreinte_ancrages": "f3118ea3969ae104", "erreur_mediane_naif": 3.314727910099819, "erreur_mediane_ajuste": 2.262250118858308, "erreur_moyenne_naif": 4.759072953030278, "erreur_moyenne_ajuste": 3.0179846646329325, "biais_naif": 0.6951171341082575, "biais_ajuste": 0.07381560077784764, "ecart_type_score_z": 1.798905815745398, "methode": "une station retirée à la fois (tous ses ancrages), réajustement complet, écart à la valeur publiée", "facteur_sigma": 1.803589400498508}
