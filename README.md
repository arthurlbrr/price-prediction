# Estimation immobilière du Val-d'Oise

Ce projet estime le prix de vente d'un appartement ou d'une maison du Val-d'Oise (95), à partir des ventes publiques DVF de 2021 à 2025. Le modèle est accessible via une API.

**Résultat sur les ventes de 2025 : une erreur moyenne (MAE) de 39 808 €, soit 30,5 % de moins que la baseline** (57 241 €). L'objectif était de 15 %.

## Lancer le projet

Il faut [uv](https://docs.astral.sh/uv/) et Python 3.12.

```bash
uv sync                                 # installe les dépendances
uv run python -m src.telecharger        # télécharge les données
uv run python -m src.nettoyage          # nettoie les ventes
uv run python -m src.modele             # compare les modèles (quelques minutes)
uv run python -m src.entrainer          # entraîne et évalue le modèle final
uv run uvicorn api.main:app --reload    # lance l'API : http://127.0.0.1:8000/docs
uv run pytest                           # lance les tests
```

Le modèle entraîné est fourni dans `modeles/`. Pour lancer seulement l'API, Docker suffit :

```bash
docker build -t estimation-immo .
docker run -p 8000:8000 estimation-immo
```

## 1. Données et nettoyage

Les données viennent de [DVF géolocalisées](https://files.data.gouv.fr/geo-dvf/latest/csv/) (Etalab, DGFiP). Une vente y occupe souvent plusieurs lignes (logement, cave, parking, parcelles), qui répètent toutes le prix total. Le nettoyage garde une seule ligne par vente.

| Étape | Lignes restantes | Pourquoi |
|---|---:|---|
| Lignes brutes sans doublons | 208 988 | 20 126 lignes identiques supprimées |
| Nature « Vente » | 174 161 | Le neuf sur plan, les adjudications et les échanges sont hors périmètre |
| Une ligne par vente | 80 137 | Le prix total est répété sur chaque ligne |
| Un seul logement, sans local commercial | 64 526 | Sinon, le prix ne correspond pas à un logement précis |
| Prix > 0 | 64 502 | Sans prix, rien à prédire |
| Surface > 0 | 64 498 | La surface est la variable principale |
| Coordonnées présentes | 64 032 | Le modèle a besoin de la localisation |
| Prix au m² entre 1 094 € et 7 985 € | **62 782** | Écarte les prix symboliques et les erreurs de saisie (percentiles 1 et 99, calculés sur 2021-2024) |

## 2. Analyse exploratoire

Elle porte seulement sur 2021-2024, pour ne pas regarder les données de test. Le détail est dans [le notebook](notebooks/01_eda.ipynb).

![Distribution du prix et de log(prix)](reports/eda_distribution_prix.png)
![Carte du prix au m²](reports/eda_carte.png)

| Observation | Décision |
|---|---|
| Quelques biens très chers étirent la distribution des prix | Prédire log(prix) |
| La surface est très liée au prix (corrélation de 0,78), mais ne suffit pas | Ajouter le type de bien et la localisation |
| Être proche de Paris ne suffit pas à rendre une commune chère | Utiliser la latitude, la longitude et le prix au m² de la commune |
| Un quart des communes ont moins de 22 ventes | Regrouper les communes rares |
| Les prix montent en 2022, puis baissent en 2024 | Découper les données par date |

## 3. Méthode

- **Entraînement :** 51 620 ventes de 2021 à 2024.
- **Test :** 11 162 ventes de 2025, jamais utilisées pour entraîner, régler ou choisir le modèle.
- **Variables :** type, surface, pièces, terrain, commune, coordonnées, année, mois, distance à Paris et prix au m² médian de la commune.
- **Baseline :** prix au m² médian de la commune × surface.

**Pourquoi ne pas découper au hasard ?** Le modèle s'entraînerait sur des ventes de 2024 pour prédire des ventes de 2021 : il connaîtrait déjà l'évolution du marché, et son score serait trop optimiste. En vrai, on estime toujours un bien à partir de ventes passées. Le découpage par date reproduit cette situation.

**Pas de fuite de données :** tout ce qui s'apprend sur les données (valeurs manquantes, normalisation, encodage, prix médian par commune) est calculé dans le Pipeline, sur les données d'entraînement uniquement.

## 4. Comparaison des modèles

Validation croisée temporelle en 5 plis sur 2021-2024 (moyenne ± écart-type) :

| Modèle | MAE (€) | RMSE (€) | R² | Entraînement (s) |
|---|---:|---:|---:|---:|
| Baseline | 58 809 ± 793 | 83 644 ± 1 796 | 0,670 ± 0,015 | 0,0 |
| Ridge | 53 699 ± 1 731 | 146 575 ± 65 447 | −0,157 ± 0,989 | 0,1 |
| KNeighbors | 51 777 ± 2 386 | 78 431 ± 4 723 | 0,711 ± 0,021 | 0,1 |
| HistGradientBoosting | 43 196 ± 789 | 66 972 ± 2 228 | 0,789 ± 0,009 | 0,9 |
| RandomForest | 43 139 ± 1 471 | 67 478 ± 2 661 | 0,786 ± 0,006 | 2,8 |
| LightGBM | 42 320 ± 787 | 66 117 ± 1 684 | 0,794 ± 0,010 | 0,7 |
| **LightGBM réglé** | **41 612 ± 921** | **65 452 ± 1 694** | **0,798 ± 0,006** | 2,0 |

LightGBM a la MAE la plus basse : il est donc retenu, puis réglé avec 30 essais de `RandomizedSearchCV`.

**Pourquoi pas la RandomForest ?** C'était le premier modèle retenu, avant l'ajout de LightGBM. Une fois réglée, elle fait un peu moins bien en validation croisée (42 510 €) et un peu mieux sur 2025 (39 253 €). Le choix se fait sur la validation croisée, car choisir d'après 2025 fausserait le test. LightGBM est aussi bien plus léger : 7 Mo au lieu de 535 Mo.

## 5. Résultat final sur 2025

| | MAE (€) | RMSE (€) | R² | Erreur médiane |
|---|---:|---:|---:|---:|
| **LightGBM réglé** | **39 808** | **60 547** | **0,799** | **11,2 %** |
| Baseline | 57 241 | 80 333 | 0,646 | 17,5 % |

La moitié des estimations sont à moins de 11,2 % du prix réel.

![Prix réel et prix prédit](reports/reel_vs_predit.png)

**Variables les plus utiles :** la surface, de loin, puis la commune, le terrain et le type de bien. La date ne sert presque à rien.

**Où le modèle se trompe :**

- **Maisons :** elles sont plus difficiles à estimer (11,8 % d'erreur médiane) que les appartements (10,5 %).
- **Communes :** parmi les 15 qui ont le plus de ventes, l'erreur médiane va de 8,2 % à Cergy à 13,4 % à Bezons.
- **Les 10 pires erreurs :** neuf sont de grandes maisons vendues plus de 900 000 € et sous-estimées. Ces ventes sont rares (0,4 % de l'entraînement), et DVF ne dit rien du standing ou de l'état du bien. La dixième est une maison de 198 m² à Montlignon, vendue 250 000 € et estimée à 789 224 €, sans doute une vente atypique.

La liste des 10 erreurs et tous les chiffres sont dans [le rapport d'évaluation](reports/evaluation_finale.md).

## 6. API

- `GET /health` vérifie que l'API fonctionne.
- `POST /estimer` renvoie le prix estimé en euros.

Exemple de bien à envoyer à `/estimer` :

```json
{
  "type_local": "Appartement",
  "surface_reelle_bati": 60,
  "nombre_pieces_principales": 3,
  "surface_terrain": 0,
  "code_commune": "95018",
  "latitude": 48.947,
  "longitude": 2.248
}
```

Réponse : `{"prix_estime": 191700.0}`. Une entrée invalide, comme une surface négative ou un bien hors du 95, renvoie une erreur 422.

## Limites

- **Informations absentes de DVF :** état du bien, étage, DPE, travaux, standing.
- **Marché qui évolue :** le modèle s'arrête à 2024 et doit être réentraîné régulièrement.
- **Petites communes :** avec moins de 10 ventes, le modèle utilise le prix au m² médian du département, moins précis.
- **Score un peu optimiste :** les ventes de 2025 au prix au m² extrême ont été écartées du test.
