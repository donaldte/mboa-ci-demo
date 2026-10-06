"""Le panier d'un client, rangé dans Redis : il survit au redémarrage de l'API."""

import os

import redis

DUREE = 7 * 24 * 3600  # un panier oublié disparaît après 7 jours


def connexion() -> redis.Redis:
    """La connexion à Redis, d'après REDIS_URL (redis://hôte:6379/0)."""
    url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    return redis.Redis.from_url(url, decode_responses=True)


class Panier:
    def __init__(self, client: redis.Redis, identifiant: str):
        self.client = client
        self.prix = f"panier:{identifiant}:prix"
        self.quantites = f"panier:{identifiant}:quantites"

    def ajouter(self, produit: str, prix: int, quantite: int = 1) -> None:
        if prix < 0:
            raise ValueError("un prix ne peut pas être négatif")
        if quantite < 1:
            raise ValueError("une quantité commence à 1")
        with self.client.pipeline() as transaction:  # MULTI … EXEC : tout ou rien
            transaction.hset(self.prix, produit, prix)
            transaction.hincrby(self.quantites, produit, quantite)
            transaction.expire(self.prix, DUREE)
            transaction.expire(self.quantites, DUREE)
            transaction.execute()

    def lignes(self) -> list[dict]:
        prix = self.client.hgetall(self.prix)
        quantites = self.client.hgetall(self.quantites)
        return [
            {"produit": produit, "prix": int(prix[produit]), "quantite": int(quantite)}
            for produit, quantite in sorted(quantites.items())
        ]

    def total(self) -> int:
        return sum(ligne["prix"] * ligne["quantite"] for ligne in self.lignes())

    def vider(self) -> None:
        self.client.delete(self.prix, self.quantites)
