---
name: new-service
description: Scaffold a new CampusEats microservice from templates/service. Use when a ticket or the user asks to create a service that does not exist yet.
---

The service name comes from the user's message or the ticket. Ask the user to
attach the files in templates/service/ and docker-compose.yml if they have not.

1. Start from templates/service/ and follow its README: set SERVICE_NAME in
   app/main.py, the name in pyproject.toml and PORT in the Dockerfile, using
   the port listed in CLAUDE.md.
2. Keep app/db.py and app/errors.py exactly as in the template.
3. Keep GET /health returning {"status": "ok", "service": "<name>"} and the
   tests in tests/test_health.py.
4. Create an empty APIRouter in app/routes.py with the service's plural noun
   as prefix (catalog → /restaurants, order → /orders).
5. Give the docker-compose.yml entries for the service and its own Postgres
   database, copied from the user and user-db entries.
6. Output every new or changed file in full, each under a heading with its
   path. Do not add features that the ticket does not ask for.
7. End with the exact commands to run: make test, make up, and
   curl http://localhost:8000/api/<noun>/health. Ask the user to paste the
   results.
