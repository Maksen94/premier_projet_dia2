# app/outils/conversion.py
import math

TAUX_EUR = {
    "USD": 1.08,
    "GBP": 0.86,
    "JPY": 163.0,
}


def _verifier_fini(valeur: float) -> float:
    if not math.isfinite(valeur):
        raise ValueError("la valeur doit être un nombre fini")
    return valeur


def celsius_fahrenheit(celsius: float) -> float:
    if celsius < -273.15:
        raise ValueError("la température ne peut pas être sous le zéro absolu")
    return _verifier_fini(celsius * 9 / 5 + 32)


def km_miles(km: float) -> float:
    if km < 0:
        raise ValueError("la distance ne peut pas être négative")
    return _verifier_fini(km * 0.621371)


def euros_devise(montant: float, devise: str) -> float:
    if montant < 0:
        raise ValueError("le montant ne peut pas être négatif")
    devise = devise.upper()
    if devise not in TAUX_EUR:
        raise ValueError(f"devise non supportée : {devise}")
    return _verifier_fini(montant * TAUX_EUR[devise])


def kg_livres(kg: float) -> float:
    if kg < 0:
        raise ValueError("la masse ne peut pas être négative")
    return _verifier_fini(kg * 2.20462)
