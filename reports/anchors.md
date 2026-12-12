# Ancrages de profondeur

Produit par `uv run python -m pipeline.inference.anchors`.

- Valeurs publiées relevées : 235 ; retenues : 151 ; écartées : 84 ({'vérificateur': 72, 'station x ligne absente du graphe': 9, 'objet « dessous_tube »': 2, 'pas le rail': 1}).
- Ancrages par station x ligne : 121 (stations distinctes : 105) ; avec plusieurs valeurs : 21 ; dispersion maximale 6.4 m.
- Par ligne : {'M1': 7, 'M10': 1, 'M11': 16, 'M12': 6, 'M14': 11, 'M2': 7, 'M3': 15, 'M3bis': 4, 'M4': 4, 'M5': 6, 'M6': 18, 'M7': 2, 'M7bis': 1, 'M8': 2, 'RER A': 4, 'RER B': 1, 'RER C': 11, 'RER D': 1, 'RER E': 4}.

| Station | Ligne | Rail (m NGF) | Sigma (m) | Profondeur du rail (m) | Valeurs | Source |
|---|---|---|---|---|---|---|
| chatelet | M1 | 28.6 | 0.1 | 7.3 | 1 | archiveorg_lechemindefermt01biengoog |
| concorde | M1 | 27.4 | 0.1 | 5.9 | 1 | archiveorg_lechemindefermt01biengoog |
| franklin_d_roosevelt | M1 | 26.9 | 1.0 | 8.2 | 1 | archiveorg_lechemindefermt01biengoog |
| george_v | M1 | 38.4 | 1.0 | 8.9 | 1 | archiveorg_lechemindefermt01biengoog |
| hotel_de_ville | M1 | 28.0 | 1.0 | 6.4 | 1 | archiveorg_lechemindefermt01biengoog |
| porte_de_vincennes | M1 | 43.6 | 1.0 | 7.5 | 1 | archiveorg_lechemindefermt01biengoog |
| saint_paul | M1 | 26.6 | 1.3 | 8.2 | 1 | archiveorg_lechemindefermt01biengoog |
| javel_andre_citroen | M10 | 25.3 | 1.0 | 7.0 | 1 | archiveorg_la-technique-moderne-vol-3 |
| arts_et_metiers | M11 | 22.5 | 0.5 | 11.7 | 1 | jonroma_rgcf_1935_m11 |
| belleville | M11 | 42.5 | 0.5 | 10.3 | 1 | jonroma_rgcf_1935_m11 |
| chatelet | M11 | 23.4 | 0.5 | 12.8 | 1 | jonroma_rgcf_1935_m11 |
| goncourt | M11 | 30.0 | 0.5 | 15.5 | 1 | jonroma_rgcf_1935_m11 |
| hotel_de_ville | M11 | 23.2 | 0.5 | 12.2 | 1 | jonroma_rgcf_1935_m11 |
| jourdain | M11 | 76.2 | 0.5 | 21.0 | 2 | jonroma_rgcf_1935_m11;wikipedia_en |
| la_dhuys | M11 | 85.4 | 5.1 | 25.8 | 1 | web_ffgb_la_dhuys |
| montreuil_hopital | M11 | 93.2 | 5.1 | 20.8 | 1 | wikipedia_fr |
| place_des_fetes | M11 | 82.2 | 0.5 | 26.6 | 2 | jonroma_rgcf_1935_m11 |
| porte_des_lilas | M11 | 97.5 | 0.5 | 16.4 | 1 | jonroma_rgcf_1935_m11 |
| pyrenees | M11 | 66.0 | 0.5 | 24.0 | 3 | jonroma_rgcf_1935_m11 |
| rambuteau | M11 | 25.9 | 0.5 | 9.7 | 1 | jonroma_rgcf_1935_m11 |
| republique | M11 | 20.3 | 0.5 | 14.9 | 1 | jonroma_rgcf_1935_m11 |
| romainville_carnot | M11 | 93.3 | 1.4 | 26.3 | 2 | web_ffgb_place_carnot;wikipedia_fr |
| serge_gainsbourg | M11 | 96.8 | 5.1 | 20.8 | 1 | wikipedia_fr |
| telegraphe | M11 | 95.8 | 3.2 | 26.8 | 4 | jonroma_rgcf_1935_m11;wikipedia_en;wikipedia_fr |
| abbesses | M12 | 46.1 | 3.6 | 36.9 | 1 | wikipedia_fr |
| aime_cesaire | M12 | 20.2 | 1.8 | 22.9 | 1 | web_20minutes_aime_cesaire_2022 |
| front_populaire | M12 | 19.0 | 3.2 | 20.9 | 1 | wikipedia_fr |
| lamarck_caulaincourt | M12 | 60.5 | 7.2 | 25.9 | 1 | wikipedia_fr |
| mairie_d_aubervilliers | M12 | 10.2 | 3.2 | 26.9 | 1 | wikipedia_en |
| pigalle | M12 | 48.6 | 2.5 | 13.9 | 1 | archiveorg_la-revue-electrique-vol-16 |
| chevilly_larue | M14 | 67.1 | 7.1 | 20.8 | 1 | pref_idf_m14sud_ep_t2 |
| hopital_bicetre | M14 | 44.9 | 4.1 | 24.9 | 2 | web_sortiraparis_315299_hopital_bicetre;wikipedia_en |
| madeleine | M14 | 8.0 | 1.4 | 26.9 | 1 | web_pop_merimee_acr0000727 |
| mairie_de_saint_ouen | M14 | 14.6 | 1.4 | 21.9 | 1 | wikipedia_fr |
| maison_blanche | M14 | 33.4 | 3.4 | 21.9 | 1 | wikipedia_fr |
| pont_cardinet | M14 | 16.0 | 2.8 | 20.9 | 1 | wikipedia_fr |
| porte_de_clichy | M14 | 5.1 | 1.4 | 26.9 | 1 | wikipedia_fr |
| saint_denis_pleyel | M14 | 9.2 | 1.4 | 27.9 | 2 | web_sortiraparis_303442_m14_gares;wikipedia_fr |
| saint_ouen | M14 | 11.6 | 1.1 | 19.1 | 1 | wikipedia_fr |
| thiais_orly | M14 | 58.3 | 1.4 | 26.9 | 1 | wikipedia_fr |
| villejuif_gustave_roussy | M14 | 74.8 | 4.4 | 37.5 | 1 | wikipedia_fr |
| anvers | M2 | 60.3 | 1.0 | 7.1 | 1 | archiveorg_lechemindefermt01biengoog |
| belleville | M2 | 47.5 | 1.5 | 7.3 | 1 | archiveorg_lechemindefermt01biengoog |
| blanche | M2 | 54.2 | 1.0 | 7.3 | 1 | archiveorg_lechemindefermt01biengoog |
| charles_de_gaulle_etoile | M2 | 41.8 | 1.6 | 13.9 | 2 | archiveorg_geniecivil4819unse;archiveorg_mmoires92frangoog |
| couronnes | M2 | 46.2 | 1.5 | 8.6 | 1 | archiveorg_lechemindefermt01biengoog |
| pere_lachaise | M2 | 44.5 | 3.4 | 13.9 | 1 | archiveorg_mmoires92frangoog |
| pigalle | M2 | 56.7 | 1.0 | 7.5 | 1 | archiveorg_lechemindefermt01biengoog |
| arts_et_metiers | M3 | 27.4 | 1.0 | 6.9 | 1 | archiveorg_geniecivil4219unse |
| bourse | M3 | 28.7 | 1.0 | 6.9 | 1 | archiveorg_geniecivil4219unse |
| europe | M3 | 36.7 | 1.0 | 8.1 | 1 | archiveorg_geniecivil4219unse |
| havre_caumartin | M3 | 26.5 | 1.0 | 6.2 | 1 | archiveorg_geniecivil4219unse |
| opera | M3 | 29.7 | 0.1 | 6.1 | 3 | archiveorg_lechemindefermt00biengoog;archiveorg_mmoires92fra |
| parmentier | M3 | 28.9 | 1.4 | 13.5 | 1 | archiveorg_geniecivil4219unse |
| pere_lachaise | M3 | 51.3 | 1.0 | 6.4 | 1 | archiveorg_geniecivil4219unse |
| quatre_septembre | M3 | 28.1 | 1.0 | 6.4 | 1 | archiveorg_geniecivil4219unse |
| reaumur_sebastopol | M3 | 24.3 | 1.0 | 9.8 | 1 | archiveorg_geniecivil4219unse |
| republique | M3 | 23.5 | 1.3 | 13.4 | 1 | archiveorg_geniecivil4219unse |
| rue_saint_maur | M3 | 39.2 | 1.0 | 9.1 | 1 | archiveorg_geniecivil4219unse |
| saint_lazare | M3 | 25.6 | 1.0 | 6.2 | 1 | archiveorg_geniecivil4219unse |
| sentier | M3 | 29.6 | 0.1 | 7.0 | 2 | archiveorg_lechemindefermt00biengoog |
| temple | M3 | 27.4 | 1.0 | 6.6 | 1 | archiveorg_geniecivil4219unse |
| villiers | M3 | 39.1 | 1.1 | 10.7 | 1 | archiveorg_geniecivil4219unse |
| gambetta | M3bis | 75.3 | 0.5 | 11.9 | 1 | archiveorg_lechemindefermt00biengoog |
| pelleport | M3bis | 74.2 | 3.7 | 22.8 | 1 | wikipedia_fr |
| porte_des_lilas | M3bis | 95.7 | 3.3 | 22.8 | 1 | wikipedia_fr |
| saint_fargeau | M3bis | 84.5 | 3.2 | 22.8 | 1 | wikipedia_fr |
| bagneux_lucie_aubrac | M4 | 74.1 | 1.1 | 8.8 | 2 | drieat_m4_dossier_presse;wikipedia_fr |
| barbara | M4 | 58.8 | 2.5 | 25.9 | 3 | aftes_pl4_2022;drieat_m4_dossier_presse;wikipedia_fr |
| cite | M4 | 15.2 | 1.6 | 20.3 | 4 | archiveorg_geniecivil4819unse;archiveorg_mmoires92frangoog;w |
| saint_michel | M4 | 18.0 | 1.3 | 16.2 | 3 | archiveorg_geniecivil4819unse;archiveorg_mmoires92frangoog;w |
| campo_formio | M5 | 48.2 | 1.0 | 6.8 | 1 | archiveorg_geniecivil4219unse |
| eglise_de_pantin | M5 | 41.3 | 2.0 | 14.6 | 1 | archiveorg_biostor-270427 |
| gare_du_nord | M5 | 38.2 | 1.5 | 18.3 | 1 | archiveorg_biostor-270427 |
| place_d_italie | M5 | 52.3 | 1.0 | 9.3 | 1 | archiveorg_geniecivil4219unse |
| quai_de_la_rapee | M5 | 35.7 | 0.5 | -1.0 | 1 | wikipedia_de |
| saint_marcel | M5 | 39.9 | 1.0 | 6.9 | 1 | archiveorg_geniecivil4219unse |
| bir_hakeim | M6 | 43.0 | 1.0 | -9.7 | 1 | archiveorg_geniecivil4219unse |
| boissiere | M6 | 51.9 | 1.0 | 7.5 | 1 | archiveorg_lechemindefermt01biengoog |
| cambronne | M6 | 44.2 | 1.0 | -8.0 | 1 | archiveorg_geniecivil4219unse |
| corvisart | M6 | 53.0 | 1.0 | -2.1 | 1 | archiveorg_geniecivil4219unse |
| denfert_rochereau | M6 | 48.5 | 1.0 | 14.4 | 1 | archiveorg_geniecivil4219unse |
| dupleix | M6 | 40.6 | 1.0 | -7.9 | 1 | archiveorg_geniecivil4219unse |
| edgar_quinet | M6 | 47.5 | 1.0 | 8.4 | 1 | archiveorg_geniecivil4219unse |
| glaciere | M6 | 51.4 | 1.0 | -8.2 | 1 | archiveorg_geniecivil4219unse |
| kleber | M6 | 49.6 | 1.0 | 8.2 | 1 | archiveorg_lechemindefermt01biengoog |
| la_motte_picquet_grenelle | M6 | 43.0 | 1.0 | -7.5 | 1 | archiveorg_geniecivil4219unse |
| montparnasse_bienvenue | M6 | 44.3 | 1.0 | 7.8 | 1 | archiveorg_geniecivil4219unse |
| passy | M6 | 43.0 | 1.0 | -1.4 | 1 | archiveorg_geniecivil4219unse |
| pasteur | M6 | 38.6 | 1.0 | 7.7 | 1 | archiveorg_geniecivil4219unse |
| place_d_italie | M6 | 52.3 | 1.0 | 7.4 | 1 | archiveorg_geniecivil4219unse |
| raspail | M6 | 47.5 | 1.0 | 7.0 | 1 | archiveorg_geniecivil4219unse |
| saint_jacques | M6 | 51.5 | 1.0 | 1.2 | 1 | archiveorg_geniecivil4219unse |
| sevres_lecourbe | M6 | 44.2 | 1.0 | -8.7 | 1 | archiveorg_geniecivil4219unse |
| trocadero | M6 | 52.8 | 1.0 | 7.4 | 2 | archiveorg_geniecivil4219unse;archiveorg_lechemindefermt01bi |
| maison_blanche | M7 | 40.5 | 2.7 | 14.9 | 1 | wikipedia_fr |
| opera | M7 | 24.5 | 1.1 | 10.3 | 2 | archiveorg_geniecivil4219unse;archiveorg_lemtropolitaind00bi |
| buttes_chaumont | M7bis | 58.4 | 5.9 | 31.9 | 1 | wikipedia_de |
| la_motte_picquet_grenelle | M8 | 28.2 | 1.5 | 7.6 | 1 | archiveorg_geniecivil4219unse |
| opera | M8 | 20.1 | 1.6 | 15.5 | 1 | archiveorg_geniecivil4219unse |
| auber | RER A | 3.1 | 5.1 | 31.1 | 1 | web_archive_wpen_auber_2016 |
| chatelet_les_halles | RER A | 11.4 | 0.5 | 24.7 | 1 | igedd_ae_clh_2011 |
| nation | RER A | 25.4 | 1.4 | 26.6 | 2 | hal_craup_3334_rer_a;web_archive_wp_v4ra:fr_nation_2016 |
| saint_maur_creteil | RER A | 43.3 | 0.5 | -4.8 | 1 | wikipedia_fr:Gare de Saint-Maur - Créteil |
| chatelet_les_halles | RER B | 11.4 | 0.5 | 24.7 | 1 | igedd_ae_clh_2011 |
| avenue_du_president_kennedy_maison_de_radio_france | RER C | 36.1 | 2.5 | -2.1 | 1 | wikipedia_fr:Gare de l'avenue du Président-Kennedy |
| avenue_foch | RER C | 39.1 | 2.5 | 8.6 | 1 | wikipedia_fr:Gare de l'avenue Foch |
| avenue_henri_martin | RER C | 45.1 | 2.5 | 6.8 | 1 | wikipedia_fr:Gare de l'avenue Henri-Martin |
| boulainvilliers | RER C | 39.1 | 2.5 | 11.8 | 1 | wikipedia_fr:Gare de Boulainvilliers |
| champ_de_mars_tour_eiffel | RER C | 29.9 | 2.0 | 7.0 | 1 | wikipedia_fr:Gare du Champ de Mars - Tour Eiffel |
| invalides | RER C | 27.1 | 2.0 | 7.3 | 1 | wikipedia_fr:Gare des Invalides |
| neuilly_porte_maillot | RER C | 33.1 | 2.5 | 6.6 | 1 | wikipedia_fr:Gare de Neuilly - Porte Maillot |
| paris_austerlitz_rer | RER C | 27.1 | 2.5 | 7.2 | 1 | wikipedia_fr:Gare de Paris-Austerlitz |
| pont_de_l_alma | RER C | 27.6 | 2.0 | 6.7 | 1 | wikipedia_fr:Gare du Pont de l'Alma |
| pont_du_garigliano | RER C | 36.0 | 2.0 | -0.4 | 1 | wikipedia_fr:Gare du Pont du Garigliano - Hôpital européen G |
| saint_ouen | RER C | 19.7 | 2.5 | 11.5 | 2 | icop_travaux_956_cso;wikipedia_fr:Gare de Saint-Ouen |
| chatelet_les_halles | RER D | 11.6 | 0.5 | 24.4 | 1 | igedd_ae_clh_2011 |
| haussmann_saint_lazare | RER E | 1.1 | 2.5 | 31.9 | 1 | wikipedia_fr:Gare d'Haussmann - Saint-Lazare |
| la_defense_grande_arche | RER E | 15.8 | 5.5 | 34.9 | 2 | wikipedia_fr:Gare de la Défense |
| magenta | RER E | 26.0 | 2.4 | 30.9 | 2 | web_structurae_magenta;wikipedia_fr:Gare de Magenta |
| porte_maillot | RER E | 8.9 | 2.5 | 30.9 | 3 | afgc_porte_maillot_2020;pref_idf_eole_dp_tunnelier;wikipedia |
