# app/main.py
from collections.abc import Callable
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.outils.math import est_premier, factorielle, pgcd
from app.outils.conversion import celsius_fahrenheit, euros_devise, km_miles
from app.outils.texte import compter_voyelles, est_palindrome, inverser
from app.outils.validation import code_postal, email_valide, mdp_robuste

API_VERSION = "1.1.0"

app = FastAPI(title="Mini API", version=API_VERSION)


class LotRequete(BaseModel):
    operation: str = Field(..., min_length=1, max_length=64)
    valeurs: list[Any] = Field(..., max_length=1000)


class LotElementReponse(BaseModel):
    valeur: Any
    resultat: Any = None
    erreur: str | None = None


class LotReponse(BaseModel):
    resultat: list[LotElementReponse] | None = None
    erreur: str | None = None
    version: str = API_VERSION


OPERATIONS_LOT: dict[str, tuple[Callable[[Any], Any], type | tuple[type, ...]]] = {
    "factorielle": (factorielle, int),
    "est-premier": (est_premier, int),
    "inverser": (inverser, str),
    "palindrome": (est_palindrome, str),
    "voyelles": (compter_voyelles, str),
    "celsius-fahrenheit": (celsius_fahrenheit, (int, float)),
    "km-miles": (km_miles, (int, float)),
    "email-valide": (email_valide, str),
    "mdp-robuste": (mdp_robuste, str),
    "code-postal": (code_postal, str),
}


def _executer_operation_lot(
    fn: Callable[[Any], Any],
    type_attendu: type | tuple[type, ...],
    valeur: Any,
) -> LotElementReponse:
    """Exécute une opération sur une valeur et capture les erreurs individuelles."""
    if isinstance(valeur, bool) or not isinstance(valeur, type_attendu):
        return LotElementReponse(
            valeur=valeur,
            erreur=f"type invalide pour cette opération : {type(valeur).__name__}",
        )
    try:
        return LotElementReponse(valeur=valeur, resultat=fn(valeur))
    except ValueError as e:
        return LotElementReponse(valeur=valeur, erreur=str(e))


# --- ROUTE COMMUNE ---
@app.get("/sante")
def route_sante():
    return {"statut": "ok"}


# --- ROUTES TEXTE ---
@app.get("/texte/inverser/{chaine}")
def route_inverser(chaine: str):
    try:
        return {"chaine": chaine, "resultat": inverser(chaine)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/texte/palindrome/{texte}")
def route_palindrome(texte: str):
    try:
        return {"texte": texte, "est_palindrome": est_palindrome(texte)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/texte/voyelles/{texte}")
def route_voyelles(texte: str):
    try:
        return {"texte": texte, "nombre_voyelles": compter_voyelles(texte)}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# --- ROUTES VALIDATION ---
@app.get("/validation/email-valide")
def route_email_valide(email: str):
    try:
        return {"email": email, "valide": email_valide(email)}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


@app.get("/validation/mdp-robuste")
def route_mdp_robuste(mdp: str):
    try:
        return {"valide": mdp_robuste(mdp)}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


@app.get("/validation/code-postal")
def route_code_postal(cp: str):
    try:
        return {"code_postal": cp, "valide": code_postal(cp)}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


# --- ROUTES MATHS ---
@app.get("/math/factorielle/{n}")
def route_factorielle(n: int):
    try:
        return {"n": n, "resultat": factorielle(n)}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


@app.get("/math/est-premier/{n}")
def route_est_premier(n: int):
    try:
        return {"n": n, "resultat": est_premier(n)}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


@app.get("/math/pgcd/{a}/{b}")
def route_pgcd(a: int, b: int):
    try:
        return {"a": a, "b": b, "resultat": pgcd(a, b)}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


# --- ROUTES CONVERSION ---
@app.get("/conversion/celsius-fahrenheit/{celsius}")
def route_celsius_fahrenheit(celsius: float):
    try:
        return {"celsius": celsius, "fahrenheit": celsius_fahrenheit(celsius)}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


@app.get("/conversion/km-miles/{km}")
def route_km_miles(km: float):
    try:
        return {"km": km, "miles": km_miles(km)}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


@app.get("/conversion/euros-devise/{montant}/{devise}")
def route_euros_devise(montant: float, devise: str):
    try:
        return {
            "montant": montant,
            "devise": devise.upper(),
            "resultat": euros_devise(montant, devise),
        }
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


# --- ROUTE LOT ---
@app.post("/lot", response_model=LotReponse)
def route_lot(requete: LotRequete):
    """Applique une opération à une liste de valeurs en respectant le format commun."""
    entree = OPERATIONS_LOT.get(requete.operation)
    if entree is None:
        contenu = LotReponse(
            resultat=None,
            erreur=f"Opération inconnue : {requete.operation}",
        )
        return JSONResponse(status_code=400, content=contenu.model_dump())
    fn, type_attendu = entree
    resultats = [_executer_operation_lot(fn, type_attendu, v) for v in requete.valeurs]
    return LotReponse(resultat=resultats)