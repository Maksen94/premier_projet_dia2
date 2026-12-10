# Mini API Python

![CI](https://github.com/Maksen94/premier_projet_dia2/actions/workflows/ci.yml/badge.svg)

API de petits outils (maths, texte, conversion, validation) développée en équipe avec FastAPI.

## Installation

Prérequis : Python 3.12 ou plus récent.

```bash
git clone https://github.com/Maksen94/premier_projet_dia2.git
cd premier_projet_dia2
python -m pip install -r requirements.txt
```

## Lancement

### En local

```bash
python -m uvicorn app.main:app --reload
```

L'API est disponible sur http://localhost:8000 et sa documentation interactive sur http://localhost:8000/docs.

### Avec Docker

Prérequis : Docker installé sur votre machine.

Construire l'image et lancer le conteneur en local :

```bash
docker build -t mini-api .
docker run -p 8000:8000 mini-api
```

Le conteneur exécute l'API avec un utilisateur non-root (`appuser`) sur le port `8000`. L'API est ensuite accessible sur http://localhost:8000 (et `/docs` pour Swagger UI).

Une image Docker est également construite et publiée automatiquement sur GitHub Container Registry (`ghcr.io/maksen94/premier_projet_dia2`) à chaque création d'un tag `v*` via le workflow [deploy.yml](.github/workflows/deploy.yml) :

```bash
docker pull ghcr.io/maksen94/premier_projet_dia2:latest
docker run -p 8000:8000 ghcr.io/maksen94/premier_projet_dia2:latest
```

## Utilisation

Toutes les routes de l'API suivent la convention **kebab-case** avec préfixe de module (`/<module>/<action-en-kebab-case>`), à l'exception de la route commune `/sante`.

Format de réponse commun : `{"resultat": ..., "erreur": null, "version": "1.1.0"}`. En cas d'erreur, `resultat` vaut `null` et `erreur` contient le message.

Exemples de requêtes :

| Route | Exemple | Réponse |
|---|---|---|
| `GET /sante` | `/sante` | `{"resultat": "ok", "erreur": null, "version": "1.1.0"}` |
| `GET /validation/email-valide` | `/validation/email-valide?email=lea@mail.fr` | `{"resultat": true, "erreur": null, "version": "1.1.0"}` |
| `GET /validation/mdp-robuste` | `/validation/mdp-robuste?mdp=Abcdef1!` | `{"resultat": true, "erreur": null, "version": "1.1.0"}` |
| `GET /validation/code-postal` | `/validation/code-postal?cp=94000` | `{"resultat": true, "erreur": null, "version": "1.1.0"}` |
| `GET /validation/telephone-valide` | `/validation/telephone-valide?numero=0612345678` | `{"resultat": true, "erreur": null, "version": "1.1.0"}` |
| `GET /texte/inverser/{chaine}` | `/texte/inverser/bonjour` | `{"resultat": "ruojnob", "erreur": null, "version": "1.1.0"}` |
| `GET /texte/palindrome/{texte}` | `/texte/palindrome/kayak` | `{"resultat": true, "erreur": null, "version": "1.1.0"}` |
| `GET /texte/voyelles/{texte}` | `/texte/voyelles/bonjour` | `{"resultat": 3, "erreur": null, "version": "1.1.0"}` |
| `GET /texte/compter-mots/{texte}` | `/texte/compter-mots/bonjour%20le%20monde` | `{"resultat": 3, "erreur": null, "version": "1.1.0"}` |
| `GET /math/factorielle/{n}` | `/math/factorielle/5` | `{"resultat": 120, "erreur": null, "version": "1.1.0"}` |
| `GET /math/est-premier/{n}` | `/math/est-premier/13` | `{"resultat": true, "erreur": null, "version": "1.1.0"}` |
| `GET /math/pgcd/{a}/{b}` | `/math/pgcd/48/18` | `{"resultat": 6, "erreur": null, "version": "1.1.0"}` |
| `GET /math/ppcm/{a}/{b}` | `/math/ppcm/4/6` | `{"resultat": 12, "erreur": null, "version": "1.1.0"}` |
| `GET /conversion/celsius-fahrenheit/{celsius}` | `/conversion/celsius-fahrenheit/100` | `{"resultat": 212.0, "erreur": null, "version": "1.1.0"}` |
| `GET /conversion/km-miles/{km}` | `/conversion/km-miles/10` | `{"resultat": 6.21371, "erreur": null, "version": "1.1.0"}` |
| `GET /conversion/kg-livres/{kg}` | `/conversion/kg-livres/10` | `{"resultat": 22.0462, "erreur": null, "version": "1.1.0"}` |
| `GET /conversion/euros-devise/{montant}/{devise}` | `/conversion/euros-devise/100/USD` | `{"resultat": 108.0, "erreur": null, "version": "1.1.0"}` |

### Traitement par lot (`POST /lot`)

Permet d'appliquer une opération à une liste de valeurs en un seul appel (format de réponse commun `{"resultat": ..., "erreur": null, "version": "1.1.0"}`). Une valeur invalide produit son propre message d'erreur sans faire échouer le reste du lot ; une opération inconnue renvoie une erreur **400**.

Opérations disponibles :
- **math** : `factorielle`, `est-premier`
- **texte** : `inverser`, `palindrome`, `voyelles`
- **conversion** : `celsius-fahrenheit`, `km-miles`
- **validation** : `email-valide`, `mdp-robuste`, `code-postal`

Exemple :
```json
POST /lot
{"operation": "factorielle", "valeurs": [3, 5, -1]}
```

Une entrée invalide (par exemple vide) renvoie une erreur **400** avec un message explicatif.
La documentation interactive complète est disponible sur `/docs`.

## Tests

```bash
python -m pytest
python -m pytest --cov=app --cov-fail-under=80
python -m ruff check .
```

La CI GitHub Actions lance ruff et pytest (couverture minimale de 80 %) à chaque push et pull request.

## Contribuer

1. Créer une issue décrivant la tâche.
2. Créer une branche depuis `main` à jour : `type/numéro-description` (ex. `feat/12-code-postal`).
3. Faire des commits atomiques au format Conventional Commits : `feat(validation): ajoute code_postal`.
4. Ouvrir une pull request vers `main` avec `Closes #numéro`.
5. Attendre la CI verte et l'approbation d'un autre membre, puis fusionner.

Personne ne pousse directement sur `main`.

## Structure du projet

```
app/            code de l'API (main.py, erreurs.py, outils/ avec conversion.py, math.py, texte.py, validation.py)
tests/          tests automatisés
.github/        workflows CI/CD et modèle de pull request
Dockerfile      image Docker de l'API
LICENSE         licence MIT
requirements.txt
ruff.toml
```

## Équipe

| Membre | Module |
|---|---|
| maltaarianne6-sudo | validation |
| Maksen94 | texte |
| Selyanmtl | conversion |
| siham2006-HUB | math |

## Licence

Ce projet est distribué sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.