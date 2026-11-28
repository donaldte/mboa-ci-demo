"""Tests unitaires : une fonction, sans réseau, sans base de données. Des millisecondes."""

import pytest

from boutique.prix import en_fcfa, frais_livraison, prix_ttc, remise


def test_le_prix_ttc_ajoute_la_tva():
    assert prix_ttc(4500) == 5366  # 4 500 × 1,1925 = 5 366,25


def test_le_prix_ttc_arrondit_au_franc_le_plus_proche():
    # 1 000 × 1,1925 = 1 192,5 → 1 193. Le round() de Python donnerait 1 192 (l'arrondi « du banquier »).
    assert prix_ttc(1000) == 1193


def test_un_prix_negatif_est_refuse():
    with pytest.raises(ValueError):
        prix_ttc(-1)


@pytest.mark.parametrize(
    ("prix", "pourcentage", "attendu"),
    [(4500, 0, 4500), (4500, 10, 4050), (4500, 100, 0), (1999, 50, 1000)],
)
def test_la_remise(prix, pourcentage, attendu):
    assert remise(prix, pourcentage) == attendu


def test_une_remise_de_plus_de_100_pourcent_est_refusee():
    with pytest.raises(ValueError):
        remise(4500, 120)


@pytest.mark.parametrize(
    ("total", "frais"),
    [(0, 1500), (19_999, 1500), (20_000, 0), (35_000, 0)],  # 20 000 pile : c'est offert
)
def test_les_frais_de_livraison(total, frais):
    assert frais_livraison(total) == frais


@pytest.mark.parametrize(
    ("montant", "texte"),
    [(0, "0 FCFA"), (450, "450 FCFA"), (4500, "4 500 FCFA"), (1250000, "1 250 000 FCFA")],
)
def test_l_affichage_en_fcfa(montant, texte):
    assert en_fcfa(montant) == texte
