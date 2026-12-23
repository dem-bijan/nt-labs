# CampusEats

Food-ordering app for a university campus. Four services behind an API gateway.

## Architecture
- services/gateway       — routes /api/* to services, validates JWT (port 8000)
- services/user          — signup, login, JWT issuing (port 8001)
- services/catalog       — restaurants and menu items (port 8002)
- services/order         — cart and orders (port 8003)
- services/notification  — consumes events, sends emails (port 8004)
- Each service owns its own Postgres database. No service reads another's DB
  and no service imports another service's code.
- Services talk to each other over REST using the URLs in their environment
  (e.g. CATALOG_URL), never through the gateway.
- Async events go through RabbitMQ, exchange `campuseats.events`.

## Routing through the gateway
- A service exposes `GET /health` and its routes under its plural noun:
  user → /users/..., catalog → /restaurants/..., order → /orders/...
- The gateway forwards /api/<noun>/<path> to <service>/<noun>/<path>,
  and /api/<noun>/health to <service>/health.
- Public (no token): POST /api/users/signup, POST /api/users/login,
  any GET /api/restaurants/..., every /health. Everything else needs
  `Authorization: Bearer <token>`.
- The gateway removes any X-User-Id sent by the client and sets X-User-Id
  from the token. Services trust X-User-Id and never decode JWTs themselves.

## Conventions
- Python 3.12, FastAPI, SQLAlchemy 2, Pydantic v2, pytest, ruff.
- One folder per service: app/, tests/, Dockerfile, pyproject.toml.
  Copy templates/service/ for a new service.
- REST: plural nouns, JSON, errors as {"error": {"code", "message"}}.
  Error codes are UPPER_SNAKE_CASE (e.g. RESTAURANT_NOT_FOUND).
- Every endpoint has an OpenAPI description and at least one test.
- Tests use SQLite in memory (DATABASE_URL is set in tests/conftest.py);
  Docker uses Postgres.
- Money is stored as an integer number of centimes, never as a float.
- Secrets only via environment variables; never commit .env.
- Calls between services use httpx with a 3 second timeout. If the other
  service does not answer, return 503 <SERVICE>_UNAVAILABLE; if it answers
  with an error or bad JSON, return 502 <SERVICE>_ERROR. Never return 500.
- Integer ids in paths, bodies and headers are checked to be between 1 and
  2147483647 (Postgres INTEGER). Bigger values crash Postgres but pass in
  SQLite tests.
- A service that reads X-User-Id is not published on a host port in
  docker-compose.yml, so the header can only come from the gateway.

## Commands
- make install   — install dev dependencies
- make test      — run every service's tests
- make lint      — ruff check
- make up / down — start / stop everything with Docker Compose

## Working with me (the student)
- You cannot run commands. Give complete files with their paths,
  then the exact commands for me to run.
- When I paste errors or test output, fix only what they show.
- Every change starts from a Jira ticket in project CE.
- Branch name: CE-<number>-short-slug. Commit prefix: "CE-<number>: ".
