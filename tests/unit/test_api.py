"""Tests unitaires de l'API, avec le client de test de Flask : pas de serveur, et une doublure de Redis."""

from boutique.app import app

client = app.test_client()


def test_la_sante():
    reponse = client.get("/sante")
    assert reponse.status_code == 200
    assert reponse.json["statut"] == "ok"


def test_le_prix_ttc():
    reponse = client.get("/prix?ht=4500")
    assert reponse.json == {"ht": 4500, "ttc": 5366, "affiche": "5 366 FCFA"}


def test_un_prix_manquant_ou_faux_est_refuse():
    assert client.get("/prix").status_code == 400
    assert client.get("/prix?ht=beaucoup").status_code == 400
    assert client.get("/prix?ht=-5").status_code == 400


def test_les_frais_de_livraison():
    assert client.get("/livraison?total=5000").json["frais"] == 1500
    assert client.get("/livraison?total=25000").json["affiche"] == "0 FCFA"
    assert client.get("/livraison").status_code == 400


def test_remplir_puis_lire_un_panier(faux_redis):
    reponse = client.post("/panier/awa", json={"produit": "Riz parfumé 5 kg", "prix": 4500, "quantite": 2})
    assert reponse.status_code == 201
    reponse = client.get("/panier/awa")
    assert reponse.json["total"] == 9000
    assert reponse.json["affiche"] == "9 000 FCFA"


def test_un_article_incomplet_est_refuse(faux_redis):
    sans_prix = {"produit": "Savon"}
    quantite_nulle = {"produit": "Savon", "prix": 450, "quantite": 0}
    assert client.post("/panier/awa", json=sans_prix).status_code == 400
    assert client.post("/panier/awa", json=quantite_nulle).status_code == 400


def test_un_identifiant_de_panier_bizarre_est_refuse(faux_redis):
    assert client.get("/panier/A%20B").status_code == 404
    assert client.get("/panier/" + "x" * 41).status_code == 404
