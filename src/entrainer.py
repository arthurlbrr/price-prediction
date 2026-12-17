"""Mission 7 : réentraîne le meilleur modèle sur 2021-2024, l'évalue UNE fois sur 2025, le sauvegarde.

C'est le seul fichier du projet qui lit les ventes de 2025.
"""

import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

from src.modele import (
    ANNEE_TEST,
    ENTREES,
    RAPPORTS,
    SEED,
    VENTES,
    BaselineCommune,
    charger_train,
    en_markdown,
    meilleur_modele,
)

SORTIE = Path("modeles/meilleur.joblib")


def metriques(y, pred) -> dict:
    return {
        "MAE (€)": round(mean_absolute_error(y, pred)),
        "RMSE (€)": round(root_mean_squared_error(y, pred)),
        "R²": round(r2_score(y, pred), 3),
        "Erreur médiane (%)": round(float(np.median(np.abs(pred - y) / y) * 100), 1),
    }


def erreur_par(groupe: pd.Series, test: pd.DataFrame, n=None) -> pd.DataFrame:
    t = test.groupby(groupe).agg(ventes=("err_abs", "size"), MAE=("err_abs", "mean"),
                                 erreur_mediane_pct=("err_pct", "median"))
    t = t.sort_values("ventes", ascending=False).head(n)
    return t.round({"MAE": 0, "erreur_mediane_pct": 1})


if __name__ == "__main__":
    X, y = charger_train()
    ventes = pd.read_parquet(VENTES)
    test = ventes[ventes["date_mutation"].dt.year == ANNEE_TEST].reset_index(drop=True)
    X_test, y_test = test[ENTREES], test["valeur_fonciere"]

    modele = meilleur_modele().fit(X, y)
    pred = modele.predict(X_test)
    base = BaselineCommune().fit(X, y).predict(X_test)
    res = {"modele": metriques(y_test, pred), "baseline": metriques(y_test, base)}
    res["gain_mae_pct"] = round((1 - res["modele"]["MAE (€)"] / res["baseline"]["MAE (€)"]) * 100, 1)
    res["ventes_test"] = len(test)

    test["prediction"] = pred
    test["err_abs"] = (pred - y_test).abs()
    test["err_pct"] = test["err_abs"] / y_test * 100

    print("Importance par permutation...")
    imp = permutation_importance(modele, X_test, y_test, scoring="neg_mean_absolute_error",
                                 n_repeats=5, random_state=SEED, n_jobs=-1)
    importance = pd.DataFrame({"hausse_MAE_€": imp.importances_mean.round(0),
                               "ecart_type": imp.importances_std.round(0)},
                              index=ENTREES).sort_values("hausse_MAE_€", ascending=False)

    RAPPORTS.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(y_test, pred, s=4, alpha=0.25)
    lim = [y_test.min(), y_test.max()]
    ax.plot(lim, lim, color="black", lw=1, label="prédiction parfaite")
    ax.set(xscale="log", yscale="log", xlabel="Prix réel (€)", ylabel="Prix prédit (€)",
           title="Ventes 2025 : prix réel et prix prédit")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RAPPORTS / "reel_vs_predit.png", dpi=120)

    pires = test.nlargest(10, "err_abs")[
        ["id_mutation", "date_mutation", "nom_commune", "type_local", "surface_reelle_bati",
         "nombre_pieces_principales", "surface_terrain", "valeur_fonciere", "prediction",
         "err_pct"]
    ].round({"prediction": 0, "err_pct": 0})
    pires["date_mutation"] = pires["date_mutation"].dt.date

    md = ["## Score sur 2025", en_markdown(pd.DataFrame([res["modele"], res["baseline"]],
                                                         index=["Modèle", "Baseline"])),
          f"\nGain de MAE sur la baseline : **{res['gain_mae_pct']} %** ({len(test)} ventes)",
          "\n## Importance par permutation (hausse de la MAE en € quand on mélange la colonne)",
          en_markdown(importance),
          "\n## Erreur par type de bien", en_markdown(erreur_par(test["type_local"], test)),
          "\n## Erreur par commune (15 communes les plus représentées)",
          en_markdown(erreur_par(test["nom_commune"], test, 15)),
          "\n## Les 10 pires erreurs", en_markdown(pires.set_index("id_mutation"))]
    (RAPPORTS / "evaluation_finale.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (RAPPORTS / "resultats_test.json").write_text(json.dumps(res, indent=2, ensure_ascii=False),
                                                  encoding="utf-8")

    SORTIE.parent.mkdir(exist_ok=True)
    joblib.dump(modele, SORTIE)
    print("\n".join(md))
    print(f"\nModèle sauvegardé dans {SORTIE}")
