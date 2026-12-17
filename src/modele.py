"""Missions 4 à 6 : variables, Pipeline sans fuite, baseline et comparaison des modèles.

Toutes les étapes apprises sur les données vivent dans le Pipeline : en validation croisée
elles sont réajustées sur chaque pli d'entraînement, jamais sur le pli de validation.
"""

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from scipy.stats import loguniform, randint, uniform
from sklearn.base import BaseEstimator, RegressorMixin, TransformerMixin, clone
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit, cross_validate
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

VENTES = Path("data/processed/ventes.parquet")
RAPPORTS = Path("reports")
ANNEE_TEST = 2025
SEED = 42
NOTRE_DAME = (48.8530, 2.3499)

ENTREES = ["type_local", "surface_reelle_bati", "nombre_pieces_principales", "surface_terrain",
           "code_commune", "latitude", "longitude", "date_mutation"]
NUMERIQUES = ["surface_reelle_bati", "nombre_pieces_principales", "surface_terrain",
              "latitude", "longitude", "annee", "mois", "distance_paris_km"]
CATEGORIELLES = ["type_local", "code_commune"]
CV = TimeSeriesSplit(n_splits=5)
SCORES = {"MAE": "neg_mean_absolute_error", "RMSE": "neg_root_mean_squared_error", "R2": "r2"}

def charger_train() -> tuple[pd.DataFrame, pd.Series]:
    """Ventes 2021-2024 triées par date (TimeSeriesSplit l'exige). 2025 n'est jamais lu ici."""
    df = pd.read_parquet(VENTES)
    df = df[df["date_mutation"].dt.year < ANNEE_TEST].sort_values("date_mutation")
    return df[ENTREES].reset_index(drop=True), df["valeur_fonciere"].reset_index(drop=True)


def distance_km(lat, lon, lat0=NOTRE_DAME[0], lon0=NOTRE_DAME[1]):
    """Distance haversine en km."""
    lat, lon, lat0, lon0 = map(np.radians, (lat, lon, lat0, lon0))
    a = np.sin((lat - lat0) / 2) ** 2 + np.cos(lat) * np.cos(lat0) * np.sin((lon - lon0) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def ajouter_variables(X: pd.DataFrame) -> pd.DataFrame:
    """Variables calculées ligne par ligne : rien n'est appris, donc aucune fuite possible."""
    X = X.copy()
    date = pd.to_datetime(X["date_mutation"])
    X["annee"] = date.dt.year
    X["mois"] = date.dt.month
    X["distance_paris_km"] = distance_km(X["latitude"], X["longitude"])
    return X.drop(columns="date_mutation")


class PrixM2Commune(BaseEstimator, TransformerMixin):
    """Log du prix au m² médian de la commune, appris au fit (donc sur le train seulement).

    Reçoit la cible en log (le Pipeline est enveloppé dans TransformedTargetRegressor).
    Une commune inconnue ou avec moins de `min_ventes` ventes prend la médiane globale.
    """

    def __init__(self, min_ventes=10):
        self.min_ventes = min_ventes

    def fit(self, X, y):
        log_m2 = pd.Series(np.asarray(y) - np.log(X["surface_reelle_bati"].to_numpy()))
        stats = log_m2.groupby(X["code_commune"].to_numpy()).agg(["median", "size"])
        self.globale_ = float(log_m2.median())
        self.par_commune_ = stats.loc[stats["size"] >= self.min_ventes, "median"].to_dict()
        return self

    def transform(self, X):
        valeurs = X["code_commune"].map(self.par_commune_).fillna(self.globale_)
        return valeurs.to_numpy().reshape(-1, 1)

    def get_feature_names_out(self, input_features=None):
        return np.array(["log_prix_m2_commune"])


def construire_pipeline(regresseur) -> TransformedTargetRegressor:
    preparation = ColumnTransformer([
        ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERIQUES),
        ("cat", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=30,
                              sparse_output=False), CATEGORIELLES),
        ("commune", make_pipeline(PrixM2Commune(), StandardScaler()),
         ["code_commune", "surface_reelle_bati"]),
    ])
    pipeline = Pipeline([
        ("variables", FunctionTransformer(ajouter_variables)),
        ("preparation", preparation),
        ("modele", regresseur),
    ])
    return TransformedTargetRegressor(regressor=pipeline, func=np.log, inverse_func=np.exp)


class BaselineCommune(BaseEstimator, RegressorMixin):
    """Sans ML : prix au m² médian de la commune (appris au fit) × surface."""

    def fit(self, X, y):
        m2 = pd.Series(np.asarray(y) / X["surface_reelle_bati"].to_numpy())
        self.globale_ = float(m2.median())
        self.par_commune_ = m2.groupby(X["code_commune"].to_numpy()).median().to_dict()
        return self

    def predict(self, X):
        m2 = X["code_commune"].map(self.par_commune_).fillna(self.globale_)
        return (m2 * X["surface_reelle_bati"]).to_numpy()

MODELES = {
    "Ridge": Ridge(alpha=1.0),
    "RandomForest": RandomForestRegressor(n_estimators=100, min_samples_leaf=3, n_jobs=-1,
                                          random_state=SEED),
    "HistGradientBoosting": HistGradientBoostingRegressor(random_state=SEED),
    "KNeighbors": KNeighborsRegressor(n_neighbors=15, weights="distance"),
    "LightGBM": LGBMRegressor(n_estimators=500, learning_rate=0.05, n_jobs=4, random_state=SEED,
                              verbose=-1),
}

P = "regressor__modele__"
ESPACES = {
    "Ridge": {P + "alpha": loguniform(1e-3, 1e3)},
    "RandomForest": {
        P + "n_estimators": randint(100, 300),
        P + "min_samples_leaf": randint(1, 20),
        P + "max_features": [0.2, 0.3, 0.5, 0.7, 1.0],
        P + "max_depth": [None, 15, 25, 40],
    },
    "HistGradientBoosting": {
        P + "learning_rate": loguniform(0.02, 0.3),
        P + "max_iter": randint(200, 1000),
        P + "max_leaf_nodes": randint(15, 127),
        P + "min_samples_leaf": randint(10, 100),
        P + "l2_regularization": loguniform(1e-3, 10),
    },
    "KNeighbors": {P + "n_neighbors": randint(3, 60), P + "weights": ["uniform", "distance"]},
    "LightGBM": {
        P + "learning_rate": loguniform(0.02, 0.2),
        P + "n_estimators": randint(300, 1200),
        P + "num_leaves": randint(15, 127),
        P + "min_child_samples": randint(5, 80),
        P + "subsample": uniform(0.6, 0.4),
        P + "subsample_freq": [1],  # sans lui, LightGBM ignore subsample
        P + "colsample_bytree": uniform(0.4, 0.6),
        P + "reg_lambda": loguniform(1e-2, 10),
    },
}


def en_markdown(df: pd.DataFrame) -> str:
    lignes = ["| | " + " | ".join(df.columns) + " |", "|---" * (len(df.columns) + 1) + "|"]
    lignes += [f"| {i} | " + " | ".join(map(str, r)) + " |" for i, r in zip(df.index, df.values)]
    return "\n".join(lignes)


def meilleur_modele(params: dict | None = None):
    """Le modèle retenu en mission 6, avec ses hyperparamètres réglés."""
    if params is None:
        params = json.loads((RAPPORTS / "meilleur_modele.json").read_text(encoding="utf-8"))
    modele = clone(MODELES[params["modele"]]).set_params(**params["params"])
    return construire_pipeline(modele)


def evaluer(estimateur, X, y) -> dict:
    res = cross_validate(estimateur, X, y, cv=CV, scoring=SCORES)
    ligne = {}
    for nom in SCORES:
        s = res[f"test_{nom}"] * (1 if nom == "R2" else -1)
        ligne[nom] = f"{s.mean():,.0f} ± {s.std():,.0f}" if nom != "R2" else \
            f"{s.mean():.3f} ± {s.std():.3f}"
        ligne[f"_{nom}"] = s.mean()
    ligne["Entraînement (s)"] = f"{res['fit_time'].mean():.1f}"
    return ligne


def comparer(X, y) -> pd.DataFrame:
    lignes = {"Baseline (m² médian commune × surface)": evaluer(BaselineCommune(), X, y)}
    for nom, modele in MODELES.items():
        print(f"Validation croisée : {nom}")
        lignes[nom] = evaluer(construire_pipeline(modele), X, y)
    return pd.DataFrame(lignes).T


def regler(nom: str, X, y) -> RandomizedSearchCV:
    recherche = RandomizedSearchCV(
        construire_pipeline(MODELES[nom]), ESPACES[nom], n_iter=30, cv=CV,
        scoring="neg_mean_absolute_error", random_state=SEED,
        n_jobs=4,  # × 4 threads par modèle LightGBM
    )
    return recherche.fit(X, y)


if __name__ == "__main__":
    X, y = charger_train()
    tableau = comparer(X, y)
    nom = tableau.iloc[1:]["_MAE"].astype(float).idxmin()
    print(f"Réglage de {nom} (30 essais)...")
    t0 = time.perf_counter()
    recherche = regler(nom, X, y)
    duree = time.perf_counter() - t0
    params = {k.removeprefix(P): (v.item() if hasattr(v, "item") else v)
              for k, v in recherche.best_params_.items()}
    choix = {"modele": nom, "params": params}
    tableau.loc[f"{nom} réglé"] = evaluer(meilleur_modele(choix), X, y)

    RAPPORTS.mkdir(exist_ok=True)
    md = en_markdown(tableau[[c for c in tableau.columns if not c.startswith("_")]])
    gain = 1 - tableau.iloc[-1]["_MAE"] / tableau.iloc[0]["_MAE"]
    md += f"\n\nMeilleur modèle : **{nom}**, paramètres retenus : `{params}`"
    md += f"\n\nGain de MAE du modèle réglé sur la baseline (CV) : **{gain:.1%}**"
    md += f"\n\nRecherche aléatoire : 30 essais × 5 plis en {duree:.0f} s\n"
    (RAPPORTS / "comparaison_modeles.md").write_text(md, encoding="utf-8")
    (RAPPORTS / "meilleur_modele.json").write_text(json.dumps(choix, indent=2), encoding="utf-8")
    print(md)
