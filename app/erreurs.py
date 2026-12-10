"""Format de réponse commun à toutes les routes."""
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

API_VERSION = "1.1.0"


def reponse(resultat: Any = None, erreur: str | None = None) -> dict[str, Any]:
    return {"resultat": resultat, "erreur": erreur, "version": API_VERSION}


async def _erreur_http(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=reponse(erreur=str(exc.detail)),
        headers=exc.headers,
    )


async def _erreur_validation(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    message = " ; ".join(
        f"{'.'.join(str(p) for p in e['loc'])} : {e['msg']}" for e in exc.errors()
    )
    return JSONResponse(status_code=422, content=reponse(erreur=message))


def installer_gestion_erreurs(app: FastAPI) -> None:
    app.add_exception_handler(HTTPException, _erreur_http)
    app.add_exception_handler(RequestValidationError, _erreur_validation)
