# Mboa CI demo

[![Livraison](https://github.com/donaldte/mboa-ci-demo/actions/workflows/livraison.yml/badge.svg)](https://github.com/donaldte/mboa-ci-demo/actions/workflows/livraison.yml)
[![Sécurité](https://github.com/donaldte/mboa-ci-demo/actions/workflows/securite.yml/badge.svg)](https://github.com/donaldte/mboa-ci-demo/actions/workflows/securite.yml)

La démo du cours 8, **GitHub Actions : intégration et livraison continues** (Runbookly, Devenir ingénieur DevOps).
Une toute petite boutique en FCFA (une API Flask et son Redis), et tout ce qu'il faut autour pour l'intégrer et la
livrer en continu, avec les bonnes pratiques.

## Les workflows

| Fichier | Quand | Ce qu'il montre |
|---|---|---|
| `bonjour.yml` | à la main (Run workflow) | l'anatomie : événement, jobs, steps, runner, sorties, résumé |
| `ci.yml` | chaque pull request | des jobs en parallèle et en série, une matrice, un service Redis, Compose, un check final « CI ok » |
| `titre-pr.yml` | chaque pull request | notre action composite : un titre Conventional Commits |
| `livraison.yml` | chaque commit sur `main` | la CI réutilisée, la version SemVer calculée, le tag, la release, l'image sur ghcr.io, la production avec approbation |
| `nettoyage.yml` | chaque nuit, 00 h 07 à Douala | le ménage des branches fusionnées (simulation à la main) |
| `nuit.yml` | chaque nuit, 02 h 37 à Douala | la CI complète, et les failles connues des dépendances |
| `securite.yml` | PR, `main`, chaque lundi | CodeQL, zizmor sur nos workflows, la revue des dépendances |

Nos actions : `.github/actions/preparer-python` et `.github/actions/titre-conventionnel` (composites), appelées avec
`uses: $/…` : ce dépôt, au commit qui tourne.

## Les versions

Le titre de la pull request devient, à la squash merge, le message du commit sur `main`. La livraison en tire la
version (`scripts/prochaine_version.py`) :

| Depuis la dernière version | Nouvelle version |
|---|---|
| un `feat!:` ou `BREAKING CHANGE:` | majeure : `v1.4.2` → `v2.0.0` |
| un `feat:` | mineure : `v1.4.2` → `v1.5.0` |
| un `fix:` ou `perf:` | correctif : `v1.4.2` → `v1.4.3` |
| que des `docs:`, `ci:`, `test:`, `build:`, `chore:`… | pas de nouvelle version |

## En local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
ruff check . && ruff format --check .
python -m pytest tests/unit --cov                      # les tests unitaires, en une seconde

docker run -d --rm --name redis -p 127.0.0.1:6379:6379 redis:8-alpine
REDIS_URL=redis://127.0.0.1:6379/0 python -m pytest tests/integration
docker stop redis

docker compose up --build --detach --wait              # la boutique entière
BOUTIQUE_URL=http://127.0.0.1:8000 python -m pytest tests/e2e
docker compose down --volumes
```

`exemples/dangereux.yml` est un catalogue de failles, pour le cours : il n'est pas dans `.github/workflows` et ne
tourne jamais. `pip install zizmor && zizmor --persona=auditor exemples/dangereux.yml` les montre toutes.
