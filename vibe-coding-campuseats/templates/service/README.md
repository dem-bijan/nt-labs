# Service template

Copy this folder to `services/<name>/` to start a new service, then:

1. Set `SERVICE_NAME` in `app/main.py` (e.g. `"catalog"`).
2. Set `name` in `pyproject.toml` (e.g. `campuseats-catalog`).
3. Set `PORT` in the `Dockerfile` to the port listed in `CLAUDE.md`.
4. Add the service and its own Postgres database to `docker-compose.yml`
   (copy the `user` and `user-db` entries and change the names and port).
5. Put routes in `app/routes.py` under the service's plural noun and
   models in `app/models.py`.
6. Run `make test`.

`app/db.py` and `app/errors.py` are the same in every service: the
database session and the `{"error": {"code", "message"}}` format.
