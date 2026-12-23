import os

import httpx

from app.errors import ApiError

CATALOG_URL = os.environ.get("CATALOG_URL", "http://catalog:8002")
TIMEOUT_SECONDS = 3


class CatalogClient:
    def __init__(self, base_url: str = CATALOG_URL, transport: httpx.BaseTransport | None = None):
        self.base_url = base_url.rstrip("/")
        self.transport = transport

    def menu(self, restaurant_id: int) -> dict[int, dict]:
        """Returns the restaurant's menu keyed by item id."""
        url = f"{self.base_url}/restaurants/{restaurant_id}/menu"
        try:
            with httpx.Client(transport=self.transport, timeout=TIMEOUT_SECONDS) as client:
                response = client.get(url)
        except httpx.RequestError as exc:
            raise ApiError(
                503, "CATALOG_UNAVAILABLE", "The catalog service is not answering."
            ) from exc

        if response.status_code == 404:
            raise ApiError(404, "RESTAURANT_NOT_FOUND", f"Restaurant {restaurant_id} not found.")
        if response.status_code != 200:
            raise ApiError(502, "CATALOG_ERROR", "The catalog service returned an error.")
        try:
            return {item["id"]: item for item in response.json()}
        except (ValueError, KeyError, TypeError) as exc:
            raise ApiError(
                502, "CATALOG_ERROR", "The catalog service sent an invalid menu."
            ) from exc


def get_catalog() -> CatalogClient:
    return CatalogClient()
