"""Mission 2 : passe des lignes DVF brutes à une ligne par vente (data/processed/ventes.parquet)."""

from pathlib import Path

import pandas as pd

from src.telecharger import charger_brut

SORTIE = Path("data/processed/ventes.parquet")
LOGEMENTS = ["Appartement", "Maison"]
COMMERCIAL = "Local industriel. commercial ou assimilé"
ANNEE_TEST = 2025


def nettoyer(brut: pd.DataFrame) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    """Renvoie (ventes, étapes) où étapes liste le nombre de lignes après chaque filtre."""
    etapes = [("Lignes brutes (après dédoublonnage)", len(brut))]

    df = brut[brut["nature_mutation"] == "Vente"]
    etapes.append(("Lignes de nature « Vente »", len(df)))

    logements = df[df["type_local"].isin(LOGEMENTS)].drop_duplicates(
        ["id_mutation", "id_parcelle", "type_local", "surface_reelle_bati",
         "nombre_pieces_principales"]
    )
    nb_logements = logements.groupby("id_mutation").size()
    a_commercial = set(df.loc[df["type_local"] == COMMERCIAL, "id_mutation"])
    gardees = nb_logements[(nb_logements == 1) & ~nb_logements.index.isin(a_commercial)].index
    etapes.append(("Ventes (1 vente = 1 ligne)", df["id_mutation"].nunique()))

    terrain = (
        df.drop_duplicates(["id_mutation", "id_parcelle", "nature_culture", "surface_terrain"])
        .groupby("id_mutation")["surface_terrain"].sum(min_count=1)
    )

    ventes = logements[logements["id_mutation"].isin(gardees)].set_index("id_mutation")
    ventes = ventes[["date_mutation", "valeur_fonciere", "type_local", "surface_reelle_bati",
                     "nombre_pieces_principales", "code_commune", "nom_commune",
                     "latitude", "longitude"]].copy()
    ventes["surface_terrain"] = terrain.reindex(ventes.index).fillna(0)
    ventes["date_mutation"] = pd.to_datetime(ventes["date_mutation"])
    ventes = ventes.reset_index()
    etapes.append(("Exactement 1 appartement ou 1 maison, sans local commercial", len(ventes)))

    ventes = ventes[ventes["valeur_fonciere"] > 0]
    etapes.append(("Prix renseigné et > 0", len(ventes)))

    ventes = ventes[ventes["surface_reelle_bati"] > 0]
    etapes.append(("Surface bâtie renseignée et > 0", len(ventes)))

    ventes = ventes.dropna(subset=["latitude", "longitude"])
    etapes.append(("Coordonnées renseignées", len(ventes)))

    prix_m2 = ventes["valeur_fonciere"] / ventes["surface_reelle_bati"]
    train = ventes["date_mutation"].dt.year < ANNEE_TEST
    bas, haut = prix_m2[train].quantile([0.01, 0.99])
    ventes = ventes[prix_m2.between(bas, haut)]
    etapes.append((f"Prix au m² entre P1 ({bas:.0f} €) et P99 ({haut:.0f} €)", len(ventes)))

    return ventes.reset_index(drop=True), etapes


if __name__ == "__main__":
    ventes, etapes = nettoyer(charger_brut())
    print("| Étape | Lignes |\n|---|---:|")
    for nom, n in etapes:
        print(f"| {nom} | {n} |")
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    ventes.to_parquet(SORTIE, index=False)
    print(f"\n{len(ventes)} ventes écrites dans {SORTIE}")
