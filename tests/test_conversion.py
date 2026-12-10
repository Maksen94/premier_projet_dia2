import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.outils.conversion import celsius_fahrenheit, km_miles, euros_devise, kg_livres

client = TestClient(app)

# --- celsius_fahrenheit ---
def test_celsius_fahrenheit_ebullition():
    assert celsius_fahrenheit(100) == pytest.approx(212)


def test_celsius_fahrenheit_zero_absolu():
    assert celsius_fahrenheit(-273.15) == pytest.approx(-459.67)


def test_celsius_fahrenheit_sous_zero_absolu():
    with pytest.raises(ValueError):
        celsius_fahrenheit(-300)


# --- km_miles ---
def test_km_miles_normal():
    assert km_miles(10) == pytest.approx(6.21371)


def test_km_miles_zero():
    assert km_miles(0) == 0


def test_km_miles_negatif():
    with pytest.raises(ValueError):
        km_miles(-1)


# --- euros_devise ---
def test_euros_devise_normal():
    assert euros_devise(100, "USD") == pytest.approx(108)


def test_euros_devise_minuscules():
    assert euros_devise(100, "usd") == pytest.approx(108)


def test_euros_devise_montant_negatif():
    with pytest.raises(ValueError):
        euros_devise(-5, "USD")


def test_euros_devise_devise_inconnue():
    with pytest.raises(ValueError):
        euros_devise(100, "XXX")

# --- routes ---
def test_route_celsius_fahrenheit():
    r = client.get("/conversion/celsius-fahrenheit/100")
    assert r.status_code == 200
    assert r.json()["resultat"] == 212


def test_route_celsius_fahrenheit_invalide():
    r = client.get("/conversion/celsius-fahrenheit/-300")
    assert r.status_code == 400


def test_route_km_miles():
    r = client.get("/conversion/km-miles/10")
    assert r.status_code == 200
    assert r.json()["resultat"] == pytest.approx(6.21371)


def test_route_km_miles_invalide():
    r = client.get("/conversion/km-miles/-1")
    assert r.status_code == 400


def test_route_euros_devise():
    r = client.get("/conversion/euros-devise/100/usd")
    assert r.status_code == 200
    assert r.json() == {
        "resultat": pytest.approx(108.0),
        "erreur": None,
        "version": "1.1.0",
    }


def test_route_euros_devise_inconnue():
    r = client.get("/conversion/euros-devise/100/XXX")
    assert r.status_code == 400


def test_format_erreur_400():
    r = client.get("/conversion/km-miles/-1")
    assert r.json() == {
        "resultat": None,
        "erreur": "la distance ne peut pas être négative",
        "version": "1.1.0",
    }


@pytest.mark.parametrize(
    "url, code", [("/conversion/km-miles/abc", 422), ("/inconnue", 404)]
)
def test_format_erreurs_automatiques(url, code):
    r = client.get(url)
    assert r.status_code == code
    assert r.json()["resultat"] is None
    assert r.json()["erreur"]
    assert r.json()["version"] == "1.1.0"


# --- kg_livres ---
def test_kg_livres_normal():
    assert kg_livres(10) == pytest.approx(22.0462)


def test_kg_livres_zero():
    assert kg_livres(0) == 0


def test_kg_livres_negatif():
    with pytest.raises(ValueError):
        kg_livres(-1)


def test_route_kg_livres():
    r = client.get("/conversion/kg-livres/10")
    assert r.status_code == 200
    assert r.json()["resultat"] == pytest.approx(22.0462)


def test_route_kg_livres_invalide():
    assert client.get("/conversion/kg-livres/-1").status_code == 400


@pytest.mark.parametrize(
    "url",
    [
        "/conversion/celsius-fahrenheit/{}",
        "/conversion/km-miles/{}",
        "/conversion/kg-livres/{}",
        "/conversion/euros-devise/{}/USD",
    ],
)
@pytest.mark.parametrize("valeur", ["nan", "inf"])
def test_route_conversion_valeur_non_finie(url, valeur):
    r = client.get(url.format(valeur))
    assert r.status_code == 400
    assert r.json()["erreur"] == "la valeur doit être un nombre fini"


@pytest.mark.parametrize(
    "url",
    [
        "/conversion/celsius-fahrenheit/1e308",
        "/conversion/kg-livres/1e308",
        "/conversion/euros-devise/1e308/JPY",
    ],
)
def test_route_conversion_depassement(url):
    assert client.get(url).status_code == 400
