import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.outils.validation import code_postal, email_valide, mdp_robuste, telephone_valide

client = TestClient(app)


def test_email_valide_normal():
    assert email_valide("maltaarianne6@mail.fr") is True


def test_email_valide_limite_sans_arobase():
    assert email_valide("maltaarianne6mail.fr") is False


def test_email_valide_erreur_vide():
    with pytest.raises(ValueError):
        email_valide("")




def test_mdp_robuste_normal():
    assert mdp_robuste("Abcdef1!") is True


def test_mdp_robuste_limite_7_caracteres():
    assert mdp_robuste("Abcde1!") is False


def test_mdp_robuste_faible_sans_special():
    assert mdp_robuste("abcdefgh") is False


def test_mdp_robuste_erreur_vide():
    with pytest.raises(ValueError):
        mdp_robuste("")




def test_code_postal_normal():
    assert code_postal("94000") is True


def test_code_postal_limite_4_chiffres():
    assert code_postal("9400") is False


def test_code_postal_lettres():
    assert code_postal("94A00") is False


def test_code_postal_erreur_vide():
    with pytest.raises(ValueError):
        code_postal("")


def test_route_sante():
    r = client.get("/sante")
    assert r.status_code == 200
    assert r.json() == {"resultat": "ok", "erreur": None, "version": "1.1.0"}


def test_route_email_valide():
    r = client.get("/validation/email-valide", params={"email": "lea@mail.fr"})
    assert r.status_code == 200
    assert r.json() == {"resultat": True, "erreur": None, "version": "1.1.0"}
    assert client.get("/validation/email-valide", params={"email": ""}).status_code == 400


def test_route_mdp_robuste():
    r = client.get("/validation/mdp-robuste", params={"mdp": "Abcdef1!"})
    assert r.status_code == 200
    assert r.json() == {"resultat": True, "erreur": None, "version": "1.1.0"}
    assert client.get("/validation/mdp-robuste", params={"mdp": ""}).status_code == 400


def test_route_code_postal():
    r = client.get("/validation/code-postal", params={"cp": "94000"})
    assert r.status_code == 200
    assert r.json() == {"resultat": True, "erreur": None, "version": "1.1.0"}
    assert client.get("/validation/code-postal", params={"cp": ""}).status_code == 400


def test_telephone_valide_normal():
    assert telephone_valide("06 12 34 56 78") is True


def test_telephone_valide_trop_court():
    assert telephone_valide("061234567") is False


def test_telephone_valide_vide():
    with pytest.raises(ValueError):
        telephone_valide("  ")


def test_route_telephone_valide():
    r = client.get("/validation/telephone-valide", params={"numero": "06.12.34.56.78"})
    assert r.json()["resultat"] is True
    r = client.get("/validation/telephone-valide", params={"numero": " "})
    assert r.status_code == 400
