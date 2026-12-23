"""HTTP routes for this service.

Put every route under the service's plural noun, e.g. prefix="/restaurants",
so the gateway can forward /api/restaurants/... here. Raise app.errors.ApiError
for errors, and give every route a summary and a description.
"""

from fastapi import APIRouter

router = APIRouter()
