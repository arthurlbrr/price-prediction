"""Mission 1 : télécharge les fichiers DVF géolocalisés du Val-d'Oise (95), 2021 à 2025."""

import urllib.request
from pathlib import Path

import pandas as pd

URL = "https://files.data.gouv.fr/geo-dvf/latest/csv/{annee}/departements/95.csv.gz"
ANNEES = range(2021, 2026)
RAW = Path("data/raw")


def telecharger() -> list[Path]:
    RAW.mkdir(parents=True, exist_ok=True)
    chemins = []
    for annee in ANNEES:
        chemin = RAW / f"dvf_95_{annee}.csv.gz"
        if chemin.exists():
            print(f"{chemin} déjà présent")
        else:
            print(f"Téléchargement {annee}...")
            tmp = chemin.with_suffix(".part")
            urllib.request.urlretrieve(URL.format(annee=annee), tmp)
            tmp.rename(chemin)
        chemins.append(chemin)
    return chemins


def charger_brut() -> pd.DataFrame:
    """Concatène les années et supprime les lignes en double exact."""
    df = pd.concat(
        [pd.read_csv(c, dtype={"code_commune": str, "id_parcelle": str}, low_memory=False)
         for c in sorted(RAW.glob("dvf_95_*.csv.gz"))],
        ignore_index=True,
    )
    avant = len(df)
    df = df.drop_duplicates()
    print(f"Doublons supprimés : {avant - len(df)}")
    return df


if __name__ == "__main__":
    telecharger()
    df = charger_brut()
    print("\nLignes par année :")
    print(df["date_mutation"].str[:4].value_counts().sort_index().to_string())
    print(f"\nTotal : {len(df)} lignes, {df.shape[1]} colonnes")
    print(list(df.columns))
