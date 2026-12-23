# CampusEats

A food-ordering app for a university campus, built as microservices: browse
restaurant menus, place orders, get a confirmation.

```
client ──► gateway (8000) ──► user (8001)          ──► user_db
                          ├─► catalog (8002)       ──► catalog_db   (to build)
                          ├─► order (8003)         ──► order_db     (to build)
                          └─► notification (8004)  ──► notify_db    (stretch)
                                     ▲
              order ── order.created ─┘  via RabbitMQ
```

## What is here

| Path | What it is |
| --- | --- |
| `services/gateway/` | Checks the JWT and forwards `/api/<noun>/...` to the right service |
| `services/user/` | Signup, login and JWT issuing — a complete example service |
| `templates/service/` | The starting point for every new service |
| `skills/` | Claude skills: `new-service` and `work-ticket` |
| `docs/ticket-template.md` | How to write a Jira ticket for this project |
| `CLAUDE.md` | Architecture and conventions; load it into your Claude Project |
| `docker-compose.yml` | Gateway, services, one Postgres per service, RabbitMQ |
| `Makefile` | `install`, `test`, `lint`, `format`, `up`, `down`, `logs` |

## Set up

You need Git, Python 3.12+, Docker Desktop and `make`
(on Windows, use Git Bash or WSL).

```bash
git clone <your-fork-url> campuseats
cd campuseats
cp .env.example .env          # then put a random string in JWT_SECRET
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate
make install
make test                     # all tests should pass
make up                       # builds and starts everything in Docker
```

Then open <http://localhost:8000/api/users/health>. You should see
`{"status":"ok","service":"user"}`.

## Try the API

```bash
# create an account
curl -X POST localhost:8000/api/users/signup \
  -H 'Content-Type: application/json' \
  -d '{"email":"amina@campus.edu","name":"Amina","password":"s3cret-pass"}'

# log in and keep the token
TOKEN=$(curl -s -X POST localhost:8000/api/users/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"amina@campus.edu","password":"s3cret-pass"}' \
  | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# call a protected route
curl localhost:8000/api/users/me -H "Authorization: Bearer $TOKEN"
```

Each service also serves interactive docs at `/docs`, for example
<http://localhost:8001/docs> for the user service.

## How requests flow

- The gateway forwards `/api/<noun>/<path>` to `<service>/<noun>/<path>`
  and `/api/<noun>/health` to `<service>/health`.
- `POST /api/users/signup`, `POST /api/users/login`, every
  `GET /api/restaurants/...` and every `/health` are public. Everything else
  needs `Authorization: Bearer <token>`.
- The gateway removes any `X-User-Id` header sent by the client and sets it
  from the token. Services read `X-User-Id` to know who is calling.
- A service that is not running yet answers `503 SERVICE_UNAVAILABLE` through
  the gateway.

## Troubleshooting

- **`JWT_SECRET` error on `make up`:** you have not created `.env`
  (`cp .env.example .env`).
- **Port already in use:** another program uses 8000, 8001 or 5432/5672;
  stop it or change the left-hand port in `docker-compose.yml`.
- **Code changes do not show up in Docker:** run `make up` again; it rebuilds.
- **Start from a clean database:** `docker compose down -v` deletes the
  database volumes.
