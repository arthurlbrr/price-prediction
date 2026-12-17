## Score sur 2025
| | MAE (€) | RMSE (€) | R² | Erreur médiane (%) |
|---|---|---|---|---|
| Modèle | 39808.0 | 60547.0 | 0.799 | 11.2 |
| Baseline | 57241.0 | 80333.0 | 0.646 | 17.5 |

Gain de MAE sur la baseline : **30.5 %** (11162 ventes)

## Importance par permutation (hausse de la MAE en € quand on mélange la colonne)
| | hausse_MAE_€ | ecart_type |
|---|---|---|
| surface_reelle_bati | 43759.0 | 275.0 |
| code_commune | 10889.0 | 233.0 |
| surface_terrain | 10241.0 | 105.0 |
| type_local | 10181.0 | 251.0 |
| latitude | 4920.0 | 130.0 |
| longitude | 4294.0 | 116.0 |
| nombre_pieces_principales | 2573.0 | 43.0 |
| date_mutation | 68.0 | 19.0 |

## Erreur par type de bien
| | ventes | MAE | erreur_mediane_pct |
|---|---|---|---|
| Maison | 5589.0 | 54056.0 | 11.8 |
| Appartement | 5573.0 | 25519.0 | 10.5 |

## Erreur par commune (15 communes les plus représentées)
| | ventes | MAE | erreur_mediane_pct |
|---|---|---|---|
| Argenteuil | 798.0 | 35171.0 | 12.6 |
| Cergy | 541.0 | 23507.0 | 8.2 |
| Franconville | 460.0 | 27837.0 | 10.1 |
| Herblay-sur-Seine | 338.0 | 41694.0 | 9.9 |
| Pontoise | 305.0 | 34890.0 | 13.0 |
| Cormeilles-en-Parisis | 286.0 | 48503.0 | 10.9 |
| Sannois | 267.0 | 39293.0 | 10.9 |
| Ermont | 265.0 | 45598.0 | 12.2 |
| Bezons | 265.0 | 39262.0 | 13.4 |
| Taverny | 262.0 | 37065.0 | 11.1 |
| Sarcelles | 252.0 | 25898.0 | 10.7 |
| Deuil-la-Barre | 249.0 | 36372.0 | 11.8 |
| Montmorency | 243.0 | 53008.0 | 13.1 |
| Eaubonne | 237.0 | 51484.0 | 12.5 |
| Saint-Ouen-l'Aumône | 214.0 | 27844.0 | 10.2 |

## Les 10 pires erreurs
| | date_mutation | nom_commune | type_local | surface_reelle_bati | nombre_pieces_principales | surface_terrain | valeur_fonciere | prediction | err_pct |
|---|---|---|---|---|---|---|---|---|---|
| 2025-1246662 | 2025-04-04 | Vétheuil | Maison | 200.0 | 6.0 | 2535.0 | 1260000.0 | 450295.0 | 64.0 |
| 2025-1252773 | 2025-08-22 | Saint-Gratien | Maison | 250.0 | 5.0 | 470.0 | 1450500.0 | 805312.0 | 44.0 |
| 2025-1255106 | 2025-10-09 | L'Isle-Adam | Maison | 244.0 | 6.0 | 1250.0 | 1445000.0 | 885719.0 | 39.0 |
| 2025-1246783 | 2025-04-01 | Montlignon | Maison | 198.0 | 8.0 | 1259.0 | 250000.0 | 789224.0 | 216.0 |
| 2025-1258113 | 2025-12-01 | Pontoise | Maison | 152.0 | 5.0 | 822.0 | 1000000.0 | 468952.0 | 53.0 |
| 2025-1244830 | 2025-02-20 | L'Isle-Adam | Maison | 300.0 | 8.0 | 1199.0 | 1470000.0 | 966717.0 | 34.0 |
| 2025-1248229 | 2025-04-30 | Saint-Prix | Maison | 207.0 | 5.0 | 1290.0 | 1293470.0 | 794930.0 | 39.0 |
| 2025-1257833 | 2025-12-12 | Cléry-en-Vexin | Maison | 155.0 | 8.0 | 3094.0 | 937400.0 | 444778.0 | 53.0 |
| 2025-1252925 | 2025-08-27 | Soisy-sous-Montmorency | Maison | 158.0 | 6.0 | 673.0 | 1100000.0 | 609049.0 | 45.0 |
| 2025-1251896 | 2025-07-10 | Beauchamp | Maison | 169.0 | 5.0 | 1079.0 | 1025000.0 | 549156.0 | 46.0 |
