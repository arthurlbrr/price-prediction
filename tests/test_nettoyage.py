import pandas as pd
import pytest

from src.nettoyage import SORTIE, nettoyer


def ligne(id_mut, type_local, surface=None, pieces=None, prix=200_000, annee=2022, **autres):
    return {
        "id_mutation": id_mut, "date_mutation": f"{annee}-03-01", "nature_mutation": "Vente",
        "valeur_fonciere": prix, "type_local": type_local, "surface_reelle_bati": surface,
        "nombre_pieces_principales": pieces, "code_commune": "95018", "nom_commune": "Argenteuil",
        "latitude": 48.95, "longitude": 2.25, "id_parcelle": "P1", "nature_culture": None,
        "surface_terrain": None, **autres,
    }


def faux_brut():
    lignes = [
        ligne("A", "Appartement", 50, 2, prix=250_000),
        ligne("A", "Dépendance", prix=250_000),
        ligne("A", "Dépendance", prix=250_000),
        ligne("M", "Maison", 100, 5, prix=400_000, nature_culture="sols", surface_terrain=200),
        ligne("M", "Maison", 100, 5, prix=400_000, nature_culture="jardins", surface_terrain=300),
        ligne("B", "Appartement", 40, 2), ligne("B", "Appartement", 60, 3),
        ligne("C", "Maison", 80, 4, prix=1),
        ligne("D", "Appartement", 0, 1),
        ligne("E", "Maison", 90, 4, latitude=None),
    ]
    lignes += [ligne(f"N{i}", "Appartement", 50, 2, prix=180_000 + 1_000 * i) for i in range(200)]
    return pd.DataFrame(lignes)


@pytest.fixture(scope="module")
def ventes():
    return nettoyer(faux_brut())[0]


def test_vente_trois_lignes_donne_une_ligne_au_bon_prix(ventes):
    a = ventes[ventes["id_mutation"] == "A"]
    assert len(a) == 1
    assert a["valeur_fonciere"].iloc[0] == 250_000


def test_maison_multi_cultures_et_terrain_somme(ventes):
    m = ventes[ventes["id_mutation"] == "M"]
    assert len(m) == 1
    assert m["surface_terrain"].iloc[0] == 500


def test_ventes_ecartees(ventes):
    assert not ventes["id_mutation"].isin(["B", "C", "D", "E"]).any()


def test_id_unique(ventes):
    assert ventes["id_mutation"].is_unique


def test_prix_positifs_et_surfaces_non_nulles(ventes):
    assert (ventes["valeur_fonciere"] > 0).all()
    assert (ventes["surface_reelle_bati"] > 0).all()


@pytest.mark.skipif(not SORTIE.exists(), reason="lancer src/nettoyage.py d'abord")
def test_fichier_reel():
    df = pd.read_parquet(SORTIE)
    assert df["id_mutation"].is_unique
    assert (df["valeur_fonciere"] > 0).all()
    assert (df["surface_reelle_bati"] > 0).all()
