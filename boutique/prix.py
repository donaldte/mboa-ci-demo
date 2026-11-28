"""Les prix de Mboa Market, en francs CFA : des entiers, sans centimes."""

from decimal import ROUND_HALF_UP, Decimal

TVA = Decimal("19.25")  # en %, la TVA au Cameroun
LIVRAISON = 1500  # FCFA, les frais de livraison
GRATUITE_DES = 20_000  # FCFA : la livraison est offerte à partir de ce montant


def _au_franc(montant: Decimal) -> int:
    """Arrondi au franc le plus proche ; 0,5 monte (l'arrondi du commerçant, pas celui des banquiers)."""
    return int(montant.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def prix_ttc(prix_ht: int, tva: Decimal = TVA) -> int:
    """Le prix toutes taxes comprises."""
    if prix_ht < 0:
        raise ValueError("un prix ne peut pas être négatif")
    return _au_franc(Decimal(prix_ht) * (100 + tva) / 100)


def remise(prix: int, pourcentage: int) -> int:
    """Le prix après une remise de « pourcentage » %."""
    if not 0 <= pourcentage <= 100:
        raise ValueError("une remise va de 0 à 100 %")
    return _au_franc(Decimal(prix) * (100 - pourcentage) / 100)


def frais_livraison(total: int) -> int:
    """Les frais de livraison d'une commande : offerts dès 20 000 FCFA."""
    return 0 if total > GRATUITE_DES else LIVRAISON


def en_fcfa(montant: int) -> str:
    """4500 → « 4 500 FCFA »."""
    return f"{montant:,}".replace(",", " ") + " FCFA"
