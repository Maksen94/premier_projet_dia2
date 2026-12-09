from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_lot_valide_math():
    r = client.post("/lot", json={"operation": "factorielle", "valeurs": [3, 5]})
    assert r.status_code == 200
    assert r.json() == {
        "resultat": [
            {"valeur": 3, "resultat": 6, "erreur": None},
            {"valeur": 5, "resultat": 120, "erreur": None},
        ],
        "erreur": None,
        "version": "1.1.0",
    }


def test_lot_valide_tous_modules():
    r_texte = client.post("/lot", json={"operation": "inverser", "valeurs": ["abc", "bonjour"]})
    assert r_texte.status_code == 200
    assert r_texte.json()["resultat"] == [
        {"valeur": "abc", "resultat": "cba", "erreur": None},
        {"valeur": "bonjour", "resultat": "ruojnob", "erreur": None},
    ]

    r_conv = client.post("/lot", json={"operation": "celsius-fahrenheit", "valeurs": [0, 100]})
    assert r_conv.status_code == 200
    assert r_conv.json()["resultat"] == [
        {"valeur": 0, "resultat": 32.0, "erreur": None},
        {"valeur": 100, "resultat": 212.0, "erreur": None},
    ]

    r_val = client.post(
        "/lot", json={"operation": "email-valide", "valeurs": ["lea@mail.fr", "invalide"]}
    )
    assert r_val.status_code == 200
    assert r_val.json()["resultat"] == [
        {"valeur": "lea@mail.fr", "resultat": True, "erreur": None},
        {"valeur": "invalide", "resultat": False, "erreur": None},
    ]


def test_lot_avec_valeur_invalide():
    r = client.post("/lot", json={"operation": "factorielle", "valeurs": [3, 5, -1]})
    assert r.status_code == 200
    corps = r.json()
    assert corps["erreur"] is None
    assert corps["version"] == "1.1.0"
    assert corps["resultat"][0] == {"valeur": 3, "resultat": 6, "erreur": None}
    assert corps["resultat"][1] == {"valeur": 5, "resultat": 120, "erreur": None}
    assert corps["resultat"][2]["valeur"] == -1
    assert corps["resultat"][2]["resultat"] is None
    assert corps["resultat"][2]["erreur"] is not None


def test_lot_avec_type_invalide_et_chaine_vide():
    r_num = client.post("/lot", json={"operation": "factorielle", "valeurs": [3, "abc", True]})
    assert r_num.status_code == 200
    items = r_num.json()["resultat"]
    assert items[0] == {"valeur": 3, "resultat": 6, "erreur": None}
    assert items[1]["resultat"] is None and items[1]["erreur"] is not None
    assert items[2]["resultat"] is None and items[2]["erreur"] is not None

    r_str = client.post("/lot", json={"operation": "email-valide", "valeurs": ["lea@mail.fr", ""]})
    assert r_str.status_code == 200
    items_str = r_str.json()["resultat"]
    assert items_str[0] == {"valeur": "lea@mail.fr", "resultat": True, "erreur": None}
    assert items_str[1]["resultat"] is None and items_str[1]["erreur"] is not None


def test_lot_operation_inconnue():
    r = client.post("/lot", json={"operation": "inconnue", "valeurs": [1, 2]})
    assert r.status_code == 400
    assert r.json() == {
        "resultat": None,
        "erreur": "Opération inconnue : inconnue",
        "version": "1.1.0",
    }


def test_lot_corps_invalide_pydantic():
    assert client.post("/lot", json={"operation": "", "valeurs": [1]}).status_code == 422
    assert client.post("/lot", json={"operation": "factorielle"}).status_code == 422
    assert client.post("/lot", json={"operation": "factorielle", "valeurs": "123"}).status_code == 422
