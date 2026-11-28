"""Tests de bout en bout : la vraie boutique (l'image de l'API et son Redis), démarrée par Compose.

En local : docker compose up --build --detach --wait
           BOUTIQUE_URL=http://127.0.0.1:8000 python -m pytest tests/e2e
"""

import json
import os
import urllib.request
import uuid

import pytest

URL = os.environ.get("BOUTIQUE_URL", "")
pytestmark = pytest.mark.skipif(not URL, reason="il faut la boutique démarrée : BOUTIQUE_URL")


def appel(methode: str, chemin: str, donnees: dict | None = None) -> tuple[int, dict]:
    corps = json.dumps(donnees).encode() if donnees is not None else None
    requete = urllib.request.Request(
        URL + chemin, data=corps, method=methode, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(requete, timeout=5) as reponse:
        return reponse.status, json.load(reponse)


def test_la_boutique_repond():
    statut, corps = appel("GET", "/sante")
    assert statut == 200
    assert corps["statut"] == "ok"


def test_un_prix_passe_par_toute_la_chaine():
    _, corps = appel("GET", "/prix?ht=1000")
    assert corps["affiche"] == "1 193 FCFA"


def test_la_livraison_est_offerte_des_20_000_fcfa():
    _, corps = appel("GET", "/livraison?total=20000")
    assert corps["frais"] == 0


def test_un_panier_de_bout_en_bout():
    client = f"e2e-{uuid.uuid4().hex[:8]}"
    article = {"produit": "Riz parfumé 5 kg", "prix": 4500, "quantite": 2}
    statut, _ = appel("POST", f"/panier/{client}", article)
    assert statut == 201
    _, corps = appel("GET", f"/panier/{client}")  # relu dans Redis : l'API ne garde rien en mémoire
    assert corps["total"] == 9000
    assert corps["affiche"] == "9 000 FCFA"
