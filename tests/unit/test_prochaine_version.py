"""Les scripts de la livraison ont aussi leurs tests : une erreur ici, et la mauvaise version part."""

import pytest

from prochaine_version import CORRECTIF, MAJEURE, MINEURE, RIEN, niveau, prochaine


@pytest.mark.parametrize(
    ("message", "attendu"),
    [
        ("feat: livraison gratuite dès 20 000 FCFA", MINEURE),
        ("feat(panier): vider le panier", MINEURE),
        ("fix: arrondi de la TVA", CORRECTIF),
        ("perf: un seul aller-retour vers Redis", CORRECTIF),
        ("feat!: les prix passent en centimes", MAJEURE),
        ("refactor: les prix\n\nBREAKING CHANGE: prix_ttc prend des centimes", MAJEURE),
        ("docs: le mode d'emploi", RIEN),
        ("ci(deps): bump actions/checkout", RIEN),
        ("Ajout de la livraison", RIEN),  # pas Conventional Commits : ne compte pas
    ],
)
def test_ce_que_demande_un_message(message, attendu):
    assert niveau(message) == attendu


def test_la_premiere_version():
    assert prochaine(None, ["feat: tout"]) == "v1.0.0"


def test_un_feat_monte_la_version_mineure_et_remet_le_correctif_a_zero():
    assert prochaine("v1.2.3", ["fix: a", "feat: b", "docs: c"]) == "v1.3.0"


def test_un_fix_monte_le_correctif():
    assert prochaine("v1.2.3", ["fix: a", "docs: b"]) == "v1.2.4"


def test_une_rupture_monte_la_version_majeure():
    assert prochaine("v1.2.3", ["feat!: a", "fix: b"]) == "v2.0.0"


def test_rien_a_publier():
    assert prochaine("v1.2.3", ["docs: a", "ci: b", "test: c"]) is None
