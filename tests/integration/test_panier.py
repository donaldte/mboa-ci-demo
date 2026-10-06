"""Tests d'intégration : notre code avec un vrai Redis (dans la CI, un conteneur de service).

En local : docker run -d --rm -p 127.0.0.1:6379:6379 redis:8-alpine
           REDIS_URL=redis://127.0.0.1:6379/0 python -m pytest tests/integration
"""

import os
import uuid

import pytest
import redis

from boutique.panier import Panier

pytestmark = pytest.mark.skipif("REDIS_URL" not in os.environ, reason="il faut un Redis : REDIS_URL")


@pytest.fixture
def panier():
    client = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
    le_panier = Panier(client, f"test-{uuid.uuid4().hex[:8]}")  # un panier neuf par test
    yield le_panier
    le_panier.vider()


def test_un_panier_neuf_est_vide(panier):
    assert panier.lignes() == []
    assert panier.total() == 0


def test_ajouter_puis_totaliser(panier):
    panier.ajouter("Riz parfumé 5 kg", 4500, 2)
    panier.ajouter("Savon de Marseille", 450)
    assert panier.total() == 9450


def test_ajouter_deux_fois_le_meme_produit_additionne(panier):
    panier.ajouter("Huile de palme 1 L", 1600)
    panier.ajouter("Huile de palme 1 L", 1600, 2)
    assert panier.lignes() == [{"produit": "Huile de palme 1 L", "prix": 1600, "quantite": 3}]


def test_le_panier_expire(panier):
    panier.ajouter("Poivre de Penja 100 g", 1500)
    assert 0 < panier.client.ttl(panier.quantites) <= 7 * 24 * 3600


def test_vider(panier):
    panier.ajouter("Savon de Marseille", 450)
    panier.vider()
    assert panier.lignes() == []


def test_une_quantite_nulle_est_refusee(panier):
    with pytest.raises(ValueError):
        panier.ajouter("Savon de Marseille", 450, 0)
