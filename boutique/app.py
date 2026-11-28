"""L'API de la boutique : /sante, /prix, /panier."""

import functools
import os
import re

import redis
from flask import Flask, abort, request

from boutique.panier import Panier, connexion
from boutique.prix import en_fcfa, frais_livraison, prix_ttc

# La version de l'image, posée par la livraison (docker build --build-arg VERSION=v1.2.0).
VERSION = os.environ.get("MBOA_VERSION", "dev")

app = Flask(__name__)


@functools.cache
def client() -> redis.Redis:
    return connexion()


def panier(identifiant: str) -> Panier:
    if not re.fullmatch(r"[a-z0-9-]{1,40}", identifiant):
        abort(404)
    return Panier(client(), identifiant)


@app.get("/sante")
def sante():
    return {"statut": "ok", "version": VERSION}


@app.get("/prix")
def prix():
    ht = request.args.get("ht", type=int)
    if ht is None or ht < 0:
        abort(400, "ht : un prix hors taxes en FCFA, un entier positif")
    ttc = prix_ttc(ht)
    return {"ht": ht, "ttc": ttc, "affiche": en_fcfa(ttc)}


@app.get("/livraison")
def livraison():
    total = request.args.get("total", type=int)
    if total is None or total < 0:
        abort(400, "total : le montant de la commande en FCFA, un entier positif")
    frais = frais_livraison(total)
    return {"total": total, "frais": frais, "affiche": en_fcfa(frais)}


@app.post("/panier/<identifiant>")
def ajouter(identifiant: str):
    le_panier = panier(identifiant)
    donnees = request.get_json(silent=True) or {}
    try:
        le_panier.ajouter(str(donnees["produit"]), int(donnees["prix"]), int(donnees.get("quantite", 1)))
    except (KeyError, TypeError, ValueError):
        abort(400, "il faut produit, prix (en FCFA) et, si besoin, quantite")
    return voir(identifiant), 201


@app.get("/panier/<identifiant>")
def voir(identifiant: str):
    le_panier = panier(identifiant)
    total = le_panier.total()
    return {"lignes": le_panier.lignes(), "total": total, "affiche": en_fcfa(total)}
