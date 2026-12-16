| | MAE | RMSE | R2 | Entraînement (s) |
|---|---|---|---|---|
| Baseline (m² médian commune × surface) | 58,809 ± 793 | 83,644 ± 1,796 | 0.670 ± 0.015 | 0.0 |
| Ridge | 53,699 ± 1,731 | 146,575 ± 65,447 | -0.157 ± 0.989 | 0.1 |
| RandomForest | 43,139 ± 1,471 | 67,478 ± 2,661 | 0.786 ± 0.006 | 3.2 |
| HistGradientBoosting | 43,196 ± 789 | 66,972 ± 2,228 | 0.789 ± 0.009 | 0.9 |
| KNeighbors | 51,777 ± 2,386 | 78,431 ± 4,723 | 0.711 ± 0.021 | 0.1 |
| RandomForest réglé | 42,510 ± 1,627 | 66,722 ± 3,086 | 0.791 ± 0.007 | 4.1 |

Meilleur modèle : **RandomForest**, paramètres retenus : `{'max_depth': 40, 'max_features': 0.5, 'min_samples_leaf': 3, 'n_estimators': 292}`

Gain de MAE du modèle réglé sur la baseline (CV) : **27.7%**

Recherche aléatoire : 30 essais × 5 plis en 603 s
