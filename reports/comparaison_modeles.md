| | MAE | RMSE | R2 | Entraînement (s) |
|---|---|---|---|---|
| Baseline (m² médian commune × surface) | 58,809 ± 793 | 83,644 ± 1,796 | 0.670 ± 0.015 | 0.0 |
| Ridge | 53,699 ± 1,731 | 146,575 ± 65,447 | -0.157 ± 0.989 | 0.1 |
| RandomForest | 43,139 ± 1,471 | 67,478 ± 2,661 | 0.786 ± 0.006 | 2.8 |
| HistGradientBoosting | 43,196 ± 789 | 66,972 ± 2,228 | 0.789 ± 0.009 | 0.9 |
| KNeighbors | 51,777 ± 2,386 | 78,431 ± 4,723 | 0.711 ± 0.021 | 0.1 |
| LightGBM | 42,320 ± 787 | 66,117 ± 1,684 | 0.794 ± 0.010 | 0.7 |
| LightGBM réglé | 41,612 ± 921 | 65,452 ± 1,694 | 0.798 ± 0.006 | 2.0 |

Meilleur modèle : **LightGBM**, paramètres retenus : `{'colsample_bytree': 0.5192294089205034, 'learning_rate': 0.020255926514662966, 'min_child_samples': 15, 'n_estimators': 798, 'num_leaves': 95, 'reg_lambda': 1.361525746400651, 'subsample': 0.9160702162124823, 'subsample_freq': 1}`

Gain de MAE du modèle réglé sur la baseline (CV) : **29.2%**

Recherche aléatoire : 30 essais × 5 plis en 127 s
