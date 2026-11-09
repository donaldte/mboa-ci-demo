"""Une doublure de Redis, en mémoire : les tests unitaires de l'API n'ont pas besoin d'un vrai Redis.

Le vrai Redis, on le teste à part : tests/integration (dans la CI, un conteneur de service).
"""

import pytest

import boutique.app


class FauxRedis:
    """Juste ce que Panier utilise : hset, hincrby, hgetall, delete, expire, et la transaction."""

    def __init__(self):
        self.donnees: dict[str, dict[str, str]] = {}

    def pipeline(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *erreur):
        return False

    def execute(self):
        pass

    def expire(self, cle, duree):
        pass

    def hset(self, cle, champ, valeur):
        self.donnees.setdefault(cle, {})[champ] = str(valeur)

    def hincrby(self, cle, champ, combien):
        table = self.donnees.setdefault(cle, {})
        table[champ] = str(int(table.get(champ, 0)) + combien)

    def hgetall(self, cle):
        return dict(self.donnees.get(cle, {}))

    def delete(self, *cles):
        for cle in cles:
            self.donnees.pop(cle, None)


@pytest.fixture
def faux_redis(monkeypatch):
    """L'API parle à la doublure au lieu de Redis, le temps d'un test."""
    faux = FauxRedis()
    monkeypatch.setattr(boutique.app, "client", lambda: faux)
    return faux
