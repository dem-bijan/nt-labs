"""API gateway: checks the JWT and forwards /api/<noun>/... to the owning service."""

import os

import httpx
import jwt
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

JWT_ALGORITHM = "HS256"

# /api/<noun>/... is forwarded to the service that owns <noun>.
SERVICE_URLS = {
    "users": os.environ.get("USER_URL", "http://user:8001"),
    "restaurants": os.environ.get("CATALOG_URL", "http://catalog:8002"),
    "orders": os.environ.get("ORDER_URL", "http://order:8003"),
}

# Requests that do not need a token: (method, noun, path after the noun).
PUBLIC_ROUTES = {("POST", "users", "signup"), ("POST", "users", "login")}
PUBLIC_GET_NOUNS = {"restaurants"}

# Headers that must not be copied between client and service.
HOP_BY_HOP = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
    "content-length",
}

app = FastAPI(title="CampusEats API gateway")
app.state.transport = None  # tests swap in an httpx.MockTransport


def error(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status_code)


def is_public(method: str, noun: str, rest: str) -> bool:
    if rest == "health":
        return True
    if (method, noun, rest) in PUBLIC_ROUTES:
        return True
    return method == "GET" and noun in PUBLIC_GET_NOUNS


def user_id_from(request: Request) -> str | None:
    """Returns the user id from a valid Bearer token, or None."""
    header = request.headers.get("authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    try:
        claims = jwt.decode(token, os.environ["JWT_SECRET"], algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        return None
    return claims.get("sub")


@app.get("/health", summary="Health check", description="Returns ok when the gateway is up.")
def health() -> dict:
    return {"status": "ok", "service": "gateway"}


@app.api_route(
    "/api/{noun}/{rest:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    summary="Forward to a service",
    description="Forwards /api/<noun>/<path> to the service that owns <noun>.",
)
async def forward(noun: str, rest: str, request: Request) -> Response:
    base_url = SERVICE_URLS.get(noun)
    if base_url is None:
        return error(404, "NOT_FOUND", f"No service handles /api/{noun}.")

    headers = {
        k: v
        for k, v in request.headers.items()
        if k.lower() not in HOP_BY_HOP and k.lower() != "x-user-id"
    }

    if not is_public(request.method, noun, rest):
        user_id = user_id_from(request)
        if user_id is None:
            return error(401, "UNAUTHORIZED", "A valid Bearer token is required.")
        headers["x-user-id"] = user_id
    else:
        # Optional login on public routes (e.g. browsing the menu while logged in).
        user_id = user_id_from(request)
        if user_id is not None:
            headers["x-user-id"] = user_id

    target = f"{base_url}/health" if rest == "health" else f"{base_url}/{noun}/{rest}".rstrip("/")

    try:
        async with httpx.AsyncClient(transport=app.state.transport, timeout=10) as client:
            upstream = await client.request(
                request.method,
                target,
                params=request.query_params,
                headers=headers,
                content=await request.body(),
            )
    except httpx.RequestError:
        return error(503, "SERVICE_UNAVAILABLE", f"No service is answering for /api/{noun} yet.")

    response_headers = {
        k: v
        for k, v in upstream.headers.items()
        if k.lower() not in HOP_BY_HOP and k.lower() != "content-encoding"
    }
    return Response(upstream.content, status_code=upstream.status_code, headers=response_headers)
