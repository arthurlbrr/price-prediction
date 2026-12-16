from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import MODELE, app

pytestmark = pytest.mark.skipif(not Path(MODELE).exists(), reason="lancer src/entrainer.py d'abord")

BIEN = {
    "type_local": "Appartement", "surface_reelle_bati": 60, "nombre_pieces_principales": 3,
    "surface_terrain": 0, "code_commune": "95018", "latitude": 48.947, "longitude": 2.248,
}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:  # le with déclenche le chargement du modèle
        yield c


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "modele_charge": True}


def test_requete_valide(client):
    r = client.post("/estimer", json=BIEN)
    assert r.status_code == 200
    assert r.json()["prix_estime"] > 0


@pytest.mark.parametrize("champ, valeur", [
    ("surface_reelle_bati", -10), ("nombre_pieces_principales", 0),
    ("type_local", "Château"), ("latitude", 45.76), ("code_commune", "75001"),
])
def test_entree_invalide_renvoie_422(client, champ, valeur):
    assert client.post("/estimer", json=BIEN | {champ: valeur}).status_code == 422
