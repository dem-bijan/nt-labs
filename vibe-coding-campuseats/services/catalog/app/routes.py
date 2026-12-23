from typing import Annotated

from fastapi import APIRouter, Depends, Path
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.errors import ApiError
from app.models import MenuItem, Restaurant

router = APIRouter(prefix="/restaurants", tags=["restaurants"])

# Ids are Postgres INTEGER columns; larger values would crash the query.
RestaurantId = Annotated[int, Path(gt=0, le=2_147_483_647)]


class RestaurantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    location: str


class MenuItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    price_centimes: int
    available: bool


@router.get(
    "",
    response_model=list[RestaurantOut],
    summary="List restaurants",
    description="Returns every restaurant on campus, ordered by id.",
)
def list_restaurants(db: Session = Depends(get_db)) -> list[Restaurant]:
    return list(db.scalars(select(Restaurant).order_by(Restaurant.id)))


@router.get(
    "/{restaurant_id}/menu",
    response_model=list[MenuItemOut],
    summary="Menu of a restaurant",
    description=(
        "Returns every item of the restaurant, unavailable ones included with "
        "available=false. Returns 404 RESTAURANT_NOT_FOUND for an unknown id."
    ),
)
def get_menu(restaurant_id: RestaurantId, db: Session = Depends(get_db)) -> list[MenuItem]:
    if db.get(Restaurant, restaurant_id) is None:
        raise ApiError(404, "RESTAURANT_NOT_FOUND", f"Restaurant {restaurant_id} not found.")
    return list(
        db.scalars(
            select(MenuItem).where(MenuItem.restaurant_id == restaurant_id).order_by(MenuItem.id)
        )
    )
