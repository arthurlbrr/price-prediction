## Score sur 2025
| | MAE (€) | RMSE (€) | R² | Erreur médiane (%) |
|---|---|---|---|---|
| Modèle | 39253.0 | 60596.0 | 0.799 | 10.7 |
| Baseline | 57241.0 | 80333.0 | 0.646 | 17.5 |

Gain de MAE sur la baseline : **31.4 %** (11162 ventes)

## Importance par permutation (hausse de la MAE en € quand on mélange la colonne)
| | hausse_MAE_€ | ecart_type |
|---|---|---|
| surface_reelle_bati | 45177.0 | 243.0 |
| type_local | 14668.0 | 352.0 |
| code_commune | 13587.0 | 220.0 |
| surface_terrain | 8134.0 | 117.0 |
| latitude | 5499.0 | 185.0 |
| longitude | 4977.0 | 107.0 |
| nombre_pieces_principales | 2132.0 | 72.0 |
| date_mutation | 77.0 | 40.0 |

## Erreur par type de bien
| | ventes | MAE | erreur_mediane_pct |
|---|---|---|---|
| Maison | 5589.0 | 54119.0 | 11.6 |
| Appartement | 5573.0 | 24344.0 | 9.9 |

## Erreur par commune (15 communes les plus représentées)
| | ventes | MAE | erreur_mediane_pct |
|---|---|---|---|
| Argenteuil | 798.0 | 34872.0 | 12.0 |
| Cergy | 541.0 | 22488.0 | 7.8 |
| Franconville | 460.0 | 25941.0 | 8.8 |
| Herblay-sur-Seine | 338.0 | 41874.0 | 9.5 |
| Pontoise | 305.0 | 35160.0 | 11.7 |
| Cormeilles-en-Parisis | 286.0 | 49250.0 | 11.4 |
| Sannois | 267.0 | 39847.0 | 10.9 |
| Ermont | 265.0 | 45413.0 | 12.5 |
| Bezons | 265.0 | 38200.0 | 11.5 |
| Taverny | 262.0 | 36578.0 | 11.2 |
| Sarcelles | 252.0 | 25132.0 | 11.2 |
| Deuil-la-Barre | 249.0 | 38034.0 | 11.8 |
| Montmorency | 243.0 | 52303.0 | 13.0 |
| Eaubonne | 237.0 | 51834.0 | 12.1 |
| Saint-Ouen-l'Aumône | 214.0 | 26514.0 | 8.0 |

## Les 10 pires erreurs
| | date_mutation | nom_commune | type_local | surface_reelle_bati | nombre_pieces_principales | surface_terrain | valeur_fonciere | prediction | err_pct |
|---|---|---|---|---|---|---|---|---|---|
| 2025-1246662 | 2025-04-04 | Vétheuil | Maison | 200.0 | 6.0 | 2535.0 | 1260000.0 | 480348.0 | 62.0 |
| 2025-1252773 | 2025-08-22 | Saint-Gratien | Maison | 250.0 | 5.0 | 470.0 | 1450500.0 | 830426.0 | 43.0 |
| 2025-1257833 | 2025-12-12 | Cléry-en-Vexin | Maison | 155.0 | 8.0 | 3094.0 | 937400.0 | 397392.0 | 58.0 |
| 2025-1255106 | 2025-10-09 | L'Isle-Adam | Maison | 244.0 | 6.0 | 1250.0 | 1445000.0 | 905078.0 | 37.0 |
| 2025-1248229 | 2025-04-30 | Saint-Prix | Maison | 207.0 | 5.0 | 1290.0 | 1293470.0 | 777389.0 | 40.0 |
| 2025-1246783 | 2025-04-01 | Montlignon | Maison | 198.0 | 8.0 | 1259.0 | 250000.0 | 761345.0 | 205.0 |
| 2025-1258113 | 2025-12-01 | Pontoise | Maison | 152.0 | 5.0 | 822.0 | 1000000.0 | 498546.0 | 50.0 |
| 2025-1252925 | 2025-08-27 | Soisy-sous-Montmorency | Maison | 158.0 | 6.0 | 673.0 | 1100000.0 | 601876.0 | 45.0 |
| 2025-1244830 | 2025-02-20 | L'Isle-Adam | Maison | 300.0 | 8.0 | 1199.0 | 1470000.0 | 987795.0 | 33.0 |
| 2025-1251896 | 2025-07-10 | Beauchamp | Maison | 169.0 | 5.0 | 1079.0 | 1025000.0 | 590968.0 | 42.0 |
